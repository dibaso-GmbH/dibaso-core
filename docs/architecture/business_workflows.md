# Business Workflow Module — Architecture

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-26

## Purpose

The Business Workflow Module (`dibaso_workflows`) provides a YAML-defined, DAG-based workflow engine for multi-step business processes. It supports human tasks, agent-driven tasks, system steps, gateways with CEL conditions, timers, retries, and real-time notifications through the collaboration substrate.

---

## Design principles

1. **Deterministic execution** — Workflow progression is driven by pure functions; no LLM writes to workflow state.
2. **YAML-first definitions** — Workflows are authored as YAML, validated by Pydantic, compiled into a DAG at registration time.
3. **INSERT-ONLY immutability** — Once registered, `definition_yaml` and `definition_hash` are immutable (enforced by a database trigger).
4. **Append-only audit** — `biz_run_event` and `biz_task_attempt` are never deleted.
5. **CEL for conditions** — Gateway branching uses Common Expression Language via `cel-python`. Never `eval()` or `exec()`.
6. **Collaboration-native** — All notifications flow through `collab.notification_event` → inbox → job_worker delivery. No direct push/email.

---

## Database tables (`workflow` schema)

| Table | Purpose |
|-------|---------|
| `biz_workflow_definition` | Registered workflow YAML, slug, version, SHA-256 hash, schedule, enabled flag |
| `biz_workflow_run` | Individual execution instance with status, trigger, payload, revision counter |
| `biz_task_instance` | Per-node task state: status, assignee, actor kind, deadline, payload, output |
| `biz_task_attempt` | Append-only record of each execution attempt (started/ended, error, executor output) |
| `biz_run_event` | Append-only timeline: status transitions, actor, metadata |

All tables are RLS-scoped by `tenant_id`. Migration: `0004_business_workflow_schema.py`.

---

## Workflow DSL

A workflow definition YAML contains:

- **metadata** — `slug`, `version`, `description`, `owner`, `source_kind`, `enabled`
- **schedule** — optional cron/interval trigger
- **nodes** — typed node definitions:
  - `human_form` — requires human input or approval
  - `agent_tool` — invokes an MCP tool via an AI agent (placeholder; full tool-calling loop is on the Phase 1.6 backlog)
  - `ai_step` — calls an LLM through `dibaso_ai_runtime`; supports a JSON-Schema-validated structured-output mode with a bounded repair loop
  - `system_step` — deterministic function execution
  - `gateway` — conditional branching with CEL expressions
  - `timer` — delay node
  - `subworkflow` — delegates to another workflow
- **edges** — directed connections between nodes, with optional `condition` (CEL expression) and `label`
- **retry_policy** / **timeout_policy** — per-node or global policies

Validation (via Pydantic `model_validator`):
- All edge endpoints reference existing nodes
- Exactly one start node (no incoming edges)
- All nodes are reachable from the start node
- Node keys are unique

---

## Compilation

`compiler.py` transforms a validated `WorkflowDefinitionDSL` into a `CompiledWorkflow`:

- Builds adjacency and reverse adjacency maps
- Identifies the unique start node
- Computes topological order via Kahn's algorithm (loop-gateway aware)
- Result: fast O(1) lookup for next-node resolution

---

## Runtime logic (`runtime.py`)

Pure functions, no side effects:

| Function | Purpose |
|----------|---------|
| `compute_next_tasks` | Given a completed node, returns the set of successor nodes to activate |
| `evaluate_gateway` | Evaluates CEL conditions on outgoing edges, returns matching targets |
| `compute_retry_at` | Exponential backoff with jitter for failed tasks |
| `check_timeout` | Determines if a task has exceeded its deadline |
| `transition_run_status` | State machine for run-level status transitions |

---

## Scheduler (`scheduler.py`)

Database-aware scheduling primitives using `SELECT ... FOR UPDATE SKIP LOCKED`:

| Function | Purpose |
|----------|---------|
| `claim_ready_tasks` | Moves due QUEUED/RETRY_WAIT tasks to RUNNING in one UPDATE (no double pickup) |
| `start_task_attempt` | Counts the attempt and opens its record with a first heartbeat |
| `complete_task` | Records success output, transitions to COMPLETED |
| `fail_task` | Records error, applies retry policy or transitions to FAILED |
| `timeout_tasks` | Scans for tasks past deadline, marks TIMED_OUT |
| `emit_run_event` | Appends to the run event timeline |
| `heartbeat_task_attempt` / `sweep_stuck_heartbeats` | Keep a running attempt alive; fail or retry tasks whose worker went silent |

---

## Executors

Pluggable task executors registered by node type:

| Executor | Node type | Behavior |
|----------|-----------|----------|
| `HumanFormExecutor` | `human_form` | Returns `WAITING_INPUT`; resumes on submit/approve |
| `AgentToolExecutor` | `agent_tool` | Invokes MCP tool (placeholder) |
| `AIStepExecutor` | `ai_step` | Calls an LLM via `dibaso_ai_runtime`; optional JSON-Schema structured output with bounded repair loop. Reads the task envelope's `mapping`; `system`/`user` render `{{ run.input_json.<path> }}` and `{{ upstream.<node>.<path> }}` (missing path: `WF_AI_TEMPLATE_PATH_MISSING`). Honors `AITaskBudget` (max_tokens, deadline_ms, max_repair_attempts, temperature), stored in the mapping. Maps provider failures to `WF_AI_PROVIDER_FAILED`; schema-repair exhaustion to `WF_AI_OUTPUT_INVALID`. Never imports `httpx` directly. |
| `SystemStepExecutor` | `system_step` | Calls a deterministic function |
| `RobotCallExecutor` | `robot_call` | STUB — raises `NotImplementedError` |
| `ExternalCallExecutor` | `external_call` | Delegates to gateway client (placeholder) |

New executors are added by subclassing `TaskExecutor` and registering in the executor registry.

---

## Notifications (`notifications.py`)

All notifications use the collaboration substrate:

| Function | Trigger |
|----------|---------|
| `notify_task_waiting` | Task enters WAITING_APPROVAL or WAITING_INPUT |
| `notify_run_completed` | Run reaches COMPLETED |
| `notify_run_failed` | Run reaches FAILED |
| `notify_task_timed_out` | Task exceeds deadline |
| `create_run_thread` | New run starts — creates a collaboration thread |
| `add_task_comment` | Adds a comment to the run thread for a task event |

---

## API endpoints (`core_api`)

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/v1/workflows` | List workflow definitions |
| POST | `/v1/workflows` | Register a new workflow definition |
| POST | `/v1/workflows/{slug}/runs` | Start a new run |
| GET | `/v1/workflow-runs/{run_id}` | Get run detail (tasks, events) |
| POST | `/v1/workflow-runs/{run_id}/cancel` | Cancel a running workflow |
| POST | `/v1/workflow-runs/{run_id}/rewind` | Rewind to a previous node |
| POST | `/v1/workflow-tasks/{task_id}/approve` | Approve a waiting task |
| POST | `/v1/workflow-tasks/{task_id}/submit` | Submit form data for a task |
| POST | `/v1/workflow-tasks/{task_id}/retry` | Retry a failed task |
| POST | `/v1/workflow-runs/{run_id}/comment` | Add a comment to the run thread |

---

## Job worker loops

Three background loops in `job_worker`:

| Loop | Interval | Purpose |
|------|----------|---------|
| `workflow_trigger_loop` | 5 s | Checks interval-scheduled definitions and starts runs |
| `workflow_ready_task_loop` | 1 s | Claims READY tasks and dispatches to executors |
| `workflow_timeout_sweeper_loop` | 5 s | Marks timed-out tasks and updates run status |

---

## MCP tools

Six tools exposed to AI agents. They call the same `dibaso_workflows.control`
functions as the REST routes, so both surfaces enforce identical invariants:

| Tool | Purpose |
|------|---------|
| `start_workflow` | Start a workflow run by slug |
| `get_workflow_status` | Get run status and task list |
| `list_pending_approvals` | List tasks awaiting approval |
| `approve_task` | Approve a waiting task. **Off by default**, enable with `DIBASO_MCP_ALLOW_TASK_APPROVAL=1`; see [mcp_task_approval_gate.md](mcp_task_approval_gate.md) |
| `rewind_run` | Rewind a run to a previous node |
| `add_workflow_comment` | Add a comment to a run thread |

---

## UI pages

| Route | Purpose |
|-------|---------|
| `/workflows` | List all workflow definitions |
| `/workflow-runs/[id]` | Run detail: status, tasks, timeline, approve/submit actions |

---

## Status enums

| Enum | Values |
|------|--------|
| `WorkflowRunStatus` | PENDING, RUNNING, PAUSED, WAITING_INPUT, CANCELLED, COMPLETED, FAILED, TIMED_OUT, REWINDING |
| `TaskStatus` | READY, RUNNING, COMPLETED, FAILED, SKIPPED, WAITING_APPROVAL, WAITING_INPUT, PAUSED, CANCELLED, TIMED_OUT, RETRYING |
| `ActorKind` | HUMAN, AGENT, SYSTEM, ROBOT |
| `TriggerKind` | MANUAL, SCHEDULED, EVENT, API, SUBWORKFLOW |
| `AssigneeKind` | USER, GROUP, ROLE, QUEUE |
| `SourceKind` | YAML, API, MIGRATION |

---

## Related files

- `libs/dibaso_workflows/` — package root
- `apps/core_api/alembic/versions/0004_business_workflow_schema.py` — migration
- `apps/core_api/src/core_api/workflow_api.py` — API endpoints
- `apps/job_worker/src/job_worker/workflow_jobs.py` — background loops
- `apps/mcp_server/src/mcp_server/main.py` — MCP tools
- `examples/workflows/` — example workflow definitions
- `tests/unit/test_workflow_contracts.py` — contract tests
- `tests/unit/test_workflow_runtime.py` — runtime tests
