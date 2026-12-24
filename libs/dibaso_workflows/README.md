# dibaso_workflows

> A small, deterministic, replay-safe, **Temporal-compatible-by-contract** native workflow engine for Python — built to ship inside a monorepo without an external orchestrator, and to be promoted to Temporal later without rewriting your workflow definitions.

**Last reviewed:** 2026-12-09
**Status:** production-ready native track (N0–N6, N9, N10 complete — see `_devel/130_native_vs_temporal.yaml`)
**Audience:** humans and AI agents

---

## TL;DR

```python
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.scheduler import materialize_next_tasks
from dibaso_workflows.clock import SystemClock

# `compile` takes the raw YAML *text* (it parses + validates internally).
compiled = compile_workflow(definition_yaml)  # validates DAG, topo-sorts, rejects unsupported task_kinds
ready = await materialize_next_tasks(   # idempotent, cancellation-aware, RLS-safe
    pool, ctx, run_id, tenant_id, compiled, clock=SystemClock(),
)
```

That is the entire surface you need to **run** a workflow. The rest of this README explains why each piece exists and how to port the engine to another repo.

---

## Why the platform has a workflow engine

The rule of dibaso is: AI proposes; deterministic gates or humans decide. The workflow engine is where that rule runs. A run is a proposal on its way to a decision: steps check it (`system_step`), a model or an agent may add to it (`ai_step`, `agent_tool`), a person approves or rejects it (`human_form`), and every transition lands in the append-only `biz_run_event` history.

So every process that orders steps, waits, asks a person or a model, or records a decision is a workflow definition run by this engine:

- the promotion of an extension (`extension-approval`: admission, preview, artifact verification, approval, stage, promote)
- business approvals and reviews (for example `address-ref-review`)
- AI and agent steps, whose results take effect only through a later gate or step
- planned: business scenarios that test an extension in the preview (plan 197)

Do not build a second runner, state machine, approval path or test driver beside it. A new gate is a `system_step` handler, a new decision is a `human_form` node, a new process is a definition. If the engine lacks what a process needs, extend the engine or raise the Temporal question (`_devel/130_native_vs_temporal.yaml`). Do not work around it.

---

## Why a native engine?

We needed:

1. **No external orchestrator** during dev/CI — must run inside a single Python process backed only by Postgres.
2. **Append-only, replayable history** — `biz_run_event` is the source of truth; runs can be replayed deterministically with `NativeReplayer`.
3. **Deterministic interpreter** — `runtime.py`, `compiler.py`, `replayer.py`, `contracts/engine.py` form a *deterministic zone* statically enforced by an AST scanner (`_sandbox_check.py`). No `random`, no `datetime.now()`, no I/O.
4. **Status as data, not strings** — `WorkflowRunStatus` / `TaskStatus` are `StrEnum` with a `StatusMeta` table (outcome, terminality, color, i18n key). SQL binds status sets as parameters (`status = ANY($n::text[])`) so the string `'COMPLETED'` lives in exactly one place.
5. **Promotion path to Temporal** — every type that crosses the interpreter / scheduler boundary is in `contracts/engine.py` (`CompiledSnapshot`, `TaskInput`, `TaskResult`, `EventProjection`, `SignalEnvelope`, `SubmitEnvelope`, `RunStateEnvelope`). A Temporal adapter consumes the same shapes; workflow definitions do not change.

Everything else in the file is a consequence of these five constraints.

---

## Architecture at a glance

```
                ┌──────────────────────────────┐
                │   YAML  →  WorkflowDefinitionDSL
                │   (contracts/dsl.py)
                └──────────────┬───────────────┘
                               │ compile_workflow()
                               ▼
                ┌──────────────────────────────┐
                │   CompiledWorkflow  ──►  CompiledSnapshot   │  deterministic
                │   (compiler.py)         (contracts/engine.py)│  zone
                └──────────────┬───────────────┘              │  (AST-checked)
                               │                              │
   ┌───────────────────────────┼──────────────────────────────┘
   │                           ▼
   │           ┌──────────────────────────────┐
   │           │   runtime.py   (pure)         │  ← no clock, no DB, no random
   │           │   compute_next_tasks, …       │
   │           └──────────────┬───────────────┘
   │                           │
   ▼                           ▼
┌────────────────────┐   ┌──────────────────────────────────────┐
│  scheduler.py       │◄──┤  Clock / JitterSource (clock.py)     │
│  - claim/start/      │   │  SystemClock + RandomJitter in prod  │
│    complete/fail     │   │  FrozenClock + FixedJitter in tests  │
│  - materialize_next  │   └──────────────────────────────────────┘
│  - cancellation gate │
│  - heartbeat / sweep │
└─────────┬────────────┘
          │
          ▼
   ┌──────────────────┐       ┌──────────────────────────────────┐
   │  executors/*     │──────►│  Postgres (workflow.* schema)    │
   │  human_form,     │       │  biz_workflow_run                │
   │  ai_step,        │       │  biz_task_instance               │
   │  system_step,    │       │  biz_task_attempt                │
   │  agent_tool,     │       │  biz_run_event   (append-only)   │
   │  robot_call,     │       └──────────────────────────────────┘
   │  external_call   │
   └──────────────────┘
```

The **deterministic zone** (everything inside the dashed box on the diagram above) is the part you replay. The scheduler is the only place that reads wall-clock or random sources and persists those choices into `biz_run_event` before they are observed by the interpreter.

---

## Module map

| Module                                  | Role                                                                                            |
| --------------------------------------- | ----------------------------------------------------------------------------------------------- |
| `contracts/statuses.py`                 | Enums + `StatusMeta` (outcome/terminal/color/i18n_key), `derive_task_outcome()` |
| `contracts/dsl.py`                      | Pydantic models for the YAML workflow DSL (`TaskNode`, `GatewayNode`, `TimerNode`, `Edge`, `compensation_task_key`, …) |
| `contracts/engine.py`                   | Engine-neutral types (`CompiledSnapshot`, `TaskInput`, `TaskResult`, `EventProjection`, `SignalEnvelope`, `SubmitEnvelope`, `RunStateEnvelope`), `format_event_key()`, `assert_no_secrets()`, `assert_payload_size()` |
| `contracts/api.py`                      | Request/response DTOs for the HTTP surface                                                       |
| `compiler.py`                           | YAML → validated DAG, topological order, rejects task kinds not in `NATIVE_SUPPORTED_TASK_KINDS` |
| `runtime.py`                            | **Pure** decision helpers: `compute_next_tasks`, `evaluate_gateway`, `compute_retry_at`, `check_timeout`, `transition_run_status` |
| `clock.py`                              | `Clock` / `JitterSource` protocols + `SystemClock` / `RandomJitter` (prod) and `FrozenClock` / `FixedJitter` (tests / replay) |
| `replayer.py`                           | `CURRENT_INTERPRETER_VERSION`, `INTERPRETER_PATCHES`, `patched()`, `NativeReplayer.replay()` with `ReplayReport.raise_if_diverged()` |
| `_sandbox_check.py`                     | AST scanner: deterministic-zone files MUST NOT import `random`/`httpx`/`asyncpg`/… or call `datetime.now()`/`uuid.uuid4()`/etc. |
| `testing.py`                            | `native_time_skipping` pytest fixture (FrozenClock + FixedJitter)                                |
| `scheduler.py`                          | DB-aware boundary: `claim_ready_tasks`, `start_task_attempt`, `complete_task`, `fail_task`, `materialize_next_tasks`, `run_context` (the CEL context of a run), `request_run_cancellation`, `heartbeat_task_attempt`, `sweep_stuck_heartbeats` |
| `measure.py`                            | `measure_cases()`: for one definition and period, the cases that complete with and without a person, and for each human task its wait time and the false terms of the gateway edges before it (plan 213 M1, M3). Read only, filtered on the tenant, no task output and no actor. |
| `executors/`                            | Per-`task_kind` executors (`human_form`, `ai_step`, `system_step`, `agent_tool`, `robot_call`, `external_call`). `get_executor()` raises `AppError("WF_UNKNOWN_TASK_KIND")` for an unregistered kind; the compiler rejects kinds outside `NATIVE_SUPPORTED_TASK_KINDS` with `WF_TASK_KIND_UNSUPPORTED`. |
| `notifications.py`                      | Indirection to `dibaso_collaboration` — no direct push/email                                     |
| `launcher.py`                           | `start_workflow_run()`: the single run-start path (definition lookup, idempotency, root task envelope, `RUN_STARTED`) |
| `control.py`                            | Control-plane operations shared by every surface (core_api REST **and** the MCP server): `start_run` (launcher + collab thread), `approve_task` (the run input decides who may approve: with `require_distinct_approver` not the run's author, with `require_assignee_role` only a holder of the role the task is assigned to; without them any user of the tenant; decision record, resume), `reject_task`, both recording the HITL decision metric, `rewind_run`, `resume_run`, `materialize_run`, `recompute_run_status`. Surface-specific policy, such as the MCP approval opt-in ([mcp_task_approval_gate.md](../../docs/architecture/mcp_task_approval_gate.md)), stays in the surface. |

---

## The deterministic zone (and why it matters)

The four files listed in `_sandbox_check.DETERMINISTIC_ZONE_FILES` are the **interpreter**. They must produce the same result on a fresh run and on a replay of `biz_run_event`. To make that mechanically enforceable:

- **Forbidden imports**: `random`, `httpx`, `requests`, `socket`, `urllib*`, `asyncpg`, `psycopg*`.
- **Forbidden calls**: `datetime.now`, `datetime.utcnow`, `time.time`, `time.monotonic`, `time.perf_counter`, `uuid.uuid4`, `uuid.uuid1`, `os.urandom`.
- **Forbidden builtins**: `open`, `input`.

These are checked by `scan_deterministic_zone()`, wired into `tests/unit/test_workflow_native_hardening.py`. A violation fails CI.

If you need *time* in the interpreter, take a `Clock` parameter. If you need *jitter*, take a `JitterSource`. The scheduler injects production implementations; tests and the replayer inject `FrozenClock`/`FixedJitter`.

---

## Status, outcome, and i18n — one source of truth

Status values are **enums**, not strings:

```python
from dibaso_workflows.contracts.statuses import (
    WorkflowRunStatus, TaskStatus, derive_task_outcome, TERMINAL_TASK_STATUSES,
)
```

Each status carries metadata:

```python
TASK_STATUS_META[TaskStatus.COMPLETED]
# StatusMeta(outcome=SUCCESS, is_terminal=True,
#            color="#16a34a", i18n_key="ui.workflow.status.COMPLETED")
```

Two derivations users care about:

- `derive_task_outcome(status, error_code)` returns `SUCCESS` / `FAILURE` / `PENDING` / `RUNNING`. **A non-null `error_code` always wins over a terminal status** — a task can be marked `COMPLETED` and still classified as `FAILURE` if an executor recorded an error code.
- Status sets go into SQL as parameters: `conn.fetch("... WHERE status = ANY($1::text[])", list(TERMINAL_TASK_STATUSES))`. **Never inline an `IN`-list**. A repo-wide guard (`tests/unit/test_workflow_statuses.py::test_no_call_site_uses_hardcoded_status_in_lists`) blocks regressions.

i18n keys are looked up via `dibaso_common.locale.formatters`. English and German are bundled (`libs/dibaso_common/src/dibaso_common/ui_messages/{en,de}.json`); add a locale by adding another file.

---

## Idempotency: event keys

Every row in `biz_run_event` carries an `event_key` of the form:

```
wf:{run_id}:node:{node_key}:attempt:{attempt_no}:event:{event_type}
```

Use `format_event_key(run_id, node_key, attempt_no, event_type)`. A partial unique index `(tenant_id, run_id, event_key) WHERE event_key IS NOT NULL` guarantees that a retried INSERT is a no-op. This is what lets the scheduler crash mid-write and recover without double-emission.

Validate untrusted input with `is_valid_event_key(value)`.

---

## Replay and versioning

```python
from dibaso_workflows.replayer import NativeReplayer, CURRENT_INTERPRETER_VERSION, patched

report = NativeReplayer(compiled).replay(captured_events)
report.raise_if_diverged()  # AppError("WF_REPLAY_DIVERGED") with the diff
```

When you change interpreter semantics in a backwards-incompatible way, bump `CURRENT_INTERPRETER_VERSION` and add an entry to `INTERPRETER_PATCHES`:

```python
INTERPRETER_PATCHES["fix_gateway_short_circuit"] = frozenset({"2"})

# inside the interpreter:
if patched(run.interpreter_version, "fix_gateway_short_circuit"):
    new_path()
else:
    legacy_path()
```

Runs pinned to v1 see `legacy_path()` forever; new runs (pinned to v2 at compile time) see `new_path()`. This mirrors Temporal's `workflow.patched()` semantics — no DB read, no clock, pure string compare, safe in the deterministic zone.

---

## Task input envelope and `ai_step`

Every task row stores `input_json = {task_kind, mapping, run_input, upstream}` (`build_task_input_envelope`). The launcher (root task) and the scheduler (downstream tasks) build `mapping` with `task_mapping(node)`: the node's `input_mapping` plus its `ai_budget` and `output_schema` JSON Schema, so an executor and a retry read stored data, never the recompiled definition.

`ai_step` reads `user`, `system`, `provider_alias`, `model_alias`, `ai_budget` and `output_schema` from `mapping`. `system` and `user` may hold `{{ run.input_json.<path> }}` and `{{ upstream.<node_key>.<path> }}`: a dotted lookup only (no expressions, no eval), strings inserted as is and other values as JSON text; a missing path fails the task with `WF_AI_TEMPLATE_PATH_MISSING`. Inserted run data has the class of its column, `CONFIDENTIAL`, unless the node states another in `mapping.classification`. The model is outside the premises unless `DIBASO_AI_ZONE=LOCAL`; with `DIBASO_AI_CLEARANCE_MODE=enforce`, data such a model may not read fails the task with `WF_AI_DATA_NOT_CLEARED` before any call. Every step leaves an `AI_DATA_CLEARANCE` row in `audit.event_log`: run, node, provider, model, zone, mode, each inserted path with its classification and level, every path under `withheld` when the call was refused, and the SHA-256 of the prompt, never its text ([plan 199](../../_devel/archive/199_ai_data_clearance.yaml)). `agent_tool` still reads its prompt from the top level of `input_json` (plan 196 B14).

---

## Cancellation and human-in-the-loop

- `await request_run_cancellation(pool, ctx, run_id)` flips `biz_workflow_run.cancellation_requested_at`.
- `materialize_next_tasks()` checks this gate **before** inserting any downstream task. Already-running tasks finish; new ones are not created.
- `compensation_task_key` on a `TaskNode` declares which node should run if the task is canceled or fails terminally (bounded saga, not generic compensation choreography).
- Signal / submit / state envelopes are defined as frozen dataclasses in `contracts/engine.py` (`SignalEnvelope`, `SubmitEnvelope`, `RunStateEnvelope`). The HTTP routes that bind them live in `core_api` (TODO — see `_devel/130_native_vs_temporal.yaml` open_followups).

---

## Operations

- **Heartbeats**: `start_task_attempt` stamps the first heartbeat and the job worker calls `heartbeat_task_attempt(...)` every `DIBASO_WF_HEARTBEAT_SECONDS` (30) while an executor runs; its timeout sweeper calls `sweep_stuck_heartbeats(...)`, which fails the attempt after 300 s of silence and fails or retries the task with `WF_HEARTBEAT_TIMEOUT`.
- **Visibility**: `biz_workflow_run` carries `source_engine` (`'native'` / `'temporal'`), `runtime`, `interpreter_version`, plus indexes on `(tenant_id, status)` and `(tenant_id, started_at)`.
- **Payload policy**: `assert_no_secrets(payload)` rejects forbidden keys (`password`, `api_key`, `bearer_token`, …). `assert_payload_size(payload, limit_bytes=…)` enforces a 256 KiB inline cap by default.

---

## Schema and migrations

The library expects a `workflow.*` schema with at least:

- `biz_workflow_run`, `biz_task_instance`, `biz_task_attempt`, `biz_run_event`
- Partial unique index `(tenant_id, run_id, event_key) WHERE event_key IS NOT NULL`
- `source_engine`, `runtime`, `interpreter_version`, `cancellation_requested_at` columns on `biz_workflow_run`
- `last_heartbeat_at` and `heartbeat_timeout_seconds` on `biz_task_attempt`

The full DDL lives in this repo's Alembic chain:

- `apps/core_api/alembic/versions/0004_business_workflow_schema.py` — base schema.
- `apps/core_api/alembic/versions/0008_native_workflow_engine_hardening.py` — hardening additions (event_key index, heartbeat columns, runtime attribution, cancellation, visibility indexes).
- `apps/core_api/alembic/versions/0010_workflow_task_iteration.py` — `iteration` on `biz_task_instance` for loops and rewinds.

Copy all three into your target repo's migration chain when porting.

---

## Testing

Unit:

```bash
.venv/bin/python -m pytest tests/unit/test_workflow_native_hardening.py \
                           tests/unit/test_workflow_statuses.py \
                           tests/unit/test_workflow_runtime.py -q
```

Docker-backed integration (requires Postgres 17):

```bash
.venv/bin/python -m pytest tests/integration/test_workflow_native_hardening.py -q
```

The `native_time_skipping` fixture (from `dibaso_workflows.testing`) gives you a `(FrozenClock, FixedJitter)` pair so timer / retry tests run in microseconds:

```python
async def test_retry_schedule(native_time_skipping):
    clock, jitter = native_time_skipping
    ts = compute_retry_at(policy, attempt_no=2, now=clock.now(), jitter=jitter)
    clock.advance(60.0)
    ...
```

---

## Porting to another repository

Minimum set you need to copy:

```
libs/dibaso_workflows/                          # the engine itself
libs/dibaso_common/src/dibaso_common/errors.py  # AppError + resolve_message
libs/dibaso_common/src/dibaso_common/locale/    # formatters & i18n loader
libs/dibaso_common/src/dibaso_common/security/security_context.py  # SecurityContext
libs/dibaso_common/src/dibaso_common/db/rls.py  # rls_connection
libs/dibaso_common/src/dibaso_common/error_messages/{en,de}.json
libs/dibaso_common/src/dibaso_common/ui_messages/{en,de}.json
apps/core_api/alembic/versions/0004_business_workflow_schema.py
apps/core_api/alembic/versions/0008_native_workflow_engine_hardening.py
apps/core_api/alembic/versions/0010_workflow_task_iteration.py
```

External Python dependencies (all permissively licensed):

```
asyncpg          # used by scheduler.py only
pydantic >= 2    # contracts
pyyaml           # DSL loader
cel-python       # gateway condition evaluation (NEVER eval/exec)
jsonschema       # agent tool and AI output validation
```

Then:

1. Apply the three Alembic migrations to your Postgres.
2. Provide a `SecurityContext` (`tenant_id`, `principal`, `locale`) per request.
3. Wire your job worker loop to call `claim_ready_tasks` → executor → `complete_task` / `fail_task` → `materialize_next_tasks` in a loop.
4. Run `scan_deterministic_zone()` from your CI to enforce the interpreter boundary on any extension you add.

There is no other coupling. No `core_api`, no `ui_shell`, no `collab` dependency at runtime (notifications are optional and indirected through `notifications.py`).

---

## Design intent: Temporal compatibility

`contracts/engine.py` was designed so that a Temporal adapter can:

- Consume the same `CompiledSnapshot` (no DSL rewrite).
- Emit `EventProjection` rows with `source_engine='temporal'` into the same `biz_run_event` table (so dashboards and audits work uniformly).
- Receive `SignalEnvelope` / `SubmitEnvelope` from the same HTTP surface.
- Honor `INTERPRETER_PATCHES` via the same `patched()` helper.

A run can be migrated by writing a `RUNTIME_HANDOFF` event with the new `runtime` value; no historical events are rewritten. The decision to actually adopt Temporal is gated on the criteria in `_devel/130_native_vs_temporal.yaml` — until those gates trip, the native engine is the long-term default.

---

## Declared in the DSL, not executed

`timer` and `subworkflow` nodes parse and compile, and nothing in `runtime.py` or `scheduler.py` executes them. A run does not get past such a node: the nodes after it are never reached, and the run still ends `COMPLETED` once the tasks before it are done (`_devel/196_parked_backlog.yaml`, B14).

---

## What this library is NOT

- **Not a generic distributed scheduler.** Single-process, single-Postgres-cluster. Sharding is out of scope.
- **Not a sagas-as-code framework.** Compensation is a bounded per-node escape hatch (`compensation_task_key`), not a SAGA pattern engine.
- **Not a BPMN engine.** No XML, no graphical modeler, no BPMN execution semantics. The DSL is a small DAG with gateways and human/agent/system tasks.
- **Not a queue.** It uses Postgres rows as the queue (`biz_task_instance`). If you need millions of tasks/sec, promote to Temporal.

---

## Related docs

- `_devel/130_native_vs_temporal.yaml` — long-term engine strategy and promotion gates
- `docs/architecture/business_workflows.md` — high-level architecture
- `docs/agents/skills/workflow_engine_pattern.md` — agent-facing skill (what to do and what not to do)
- `examples/workflows/` — sample YAML workflows + how to validate them
- `libs/dibaso_workflows/AGENT_CHECKLIST.md` — pre-flight checklist for agent modifications
