# dibaso_workflows

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-26

## Purpose
`dibaso_workflows` is the shared library for business workflow orchestration. It contains contracts (status enums, DSL models, API DTOs), a DAG compiler, runtime logic, scheduler primitives, pluggable executors, and collaboration notification integration — consumed by `core_api` routes and `job_worker` jobs.

## Responsibilities
- Pydantic contracts for the workflow API surface (statuses, DSL, request/response DTOs)
- YAML-based workflow definition DSL with graph validation
- DAG compiler: parse YAML → validated node graph with topological ordering
- Runtime: compute next tasks, evaluate CEL gateway conditions, retry logic, status transitions
- Scheduler: claim ready tasks, start attempts, complete/fail tasks, timeout sweeps
- Pluggable executors: human_form, agent_tool, system_step, robot_call (stub), external_call
- Notification helpers delegating to `dibaso_collaboration` (no direct push/email)
- Audit trail via append-only `biz_run_event` and `biz_task_attempt` tables

## Key modules
- `contracts/statuses.py` — WorkflowRunStatus, TaskStatus, ActorKind, TriggerKind, AssigneeKind, SourceKind
- `contracts/dsl.py` — WorkflowDefinitionDSL, TaskNode, GatewayNode, TimerNode, Edge, etc.
- `contracts/api.py` — Request/response DTOs for the workflow API
- `compiler.py` — YAML → CompiledWorkflow DAG compilation
- `runtime.py` — Pure-function runtime logic (next tasks, gateway eval, retry, status transitions)
- `scheduler.py` — DB-aware scheduling primitives (claim, start, complete, fail, timeout)
- `notifications.py` — Collab notification helpers (uses collab.notification_event, never direct push)
- `executors/` — Pluggable task executors per task_kind (`human_form`, `agent_tool`, `ai_step`, `system_step`, `robot_call`, `external_call`)

## Related docs
- `_devel/dibaso_business_workflow_collaboration_plan.yaml`
- `_devel/dibaso_business_workflow_execution.yaml`
- `docs/architecture/business_workflows.md`
- `libs/dibaso_workflows/AGENT_CHECKLIST.md`
