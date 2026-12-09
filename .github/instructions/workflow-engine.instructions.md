---
applyTo: "libs/dibaso_workflows/**,apps/core_api/src/core_api/workflow_api.py,apps/job_worker/**,apps/mcp_server/**,examples/workflows/**"
---
# Workflow engine (`libs/dibaso_workflows`)

- Statuses are **enums** (`WorkflowRunStatus`, `TaskStatus`). Status sets in SQL are bind parameters (`status = ANY($n::text[])`, `status <> ALL($n::text[])`) with a set from `contracts/statuses.py`, never inlined lists; `tests/unit/test_workflow_statuses.py::test_no_call_site_uses_hardcoded_status_in_lists` fails on regressions.
- Outcomes via `derive_task_outcome(status, error_code)`: a non-null `error_code` always wins over a terminal status.
- Event keys via `format_event_key(run_id, node_key, attempt_no, event_type)`. `biz_run_event` is append-only; never rewrite history.
- *Deterministic zone* (`runtime.py`, `compiler.py`, `replayer.py`, `contracts/engine.py`; scanned by `_sandbox_check.py`): no imports of `random`/`httpx`/`requests`/`socket`/`urllib*`/`asyncpg`/`psycopg*`, no `datetime.now()`/`uuid.uuid4()`/`time.time()`/`os.urandom()`, no `open()`/`input()`. Take a `Clock` / `JitterSource` (`dibaso_workflows.clock`) for time and jitter.
- Interpreter semantics changes: bump `CURRENT_INTERPRETER_VERSION` AND add a `change_id` to `INTERPRETER_PATCHES`, then gate with `if patched(run.interpreter_version, change_id): ...`.
- Engine-neutral types live in `contracts/engine.py` (`CompiledSnapshot`, `TaskInput`, `TaskResult`, `EventProjection`, `SignalEnvelope`, `SubmitEnvelope`, `RunStateEnvelope`); use them at the scheduler / executor / HTTP boundary so a future Temporal adapter is a drop-in.
- A new `task_kind` needs an entry in `NATIVE_SUPPORTED_TASK_KINDS` and an executor in `executors/`.
- Start, approve, reject, rewind and resume live in `dibaso_workflows.control` and the launcher, shared by core_api REST and the MCP server. Never re-implement run/approval SQL in a caller.
- `PLATFORM` definitions (`extension-approval`) are seeded by `dibaso_composition` and started only with `start_workflow_run(..., platform=True)`; the generic start (REST, MCP) never sees them. `platform_only` system steps and `auto_approve` act only in `PLATFORM` runs; clients cannot create `PLATFORM` definitions.
- Timer/retry tests (when written per `AGENT_TEST_MODE`) MUST use the `native_time_skipping` fixture from `dibaso_workflows.testing` (FrozenClock + FixedJitter).
- Spec: [libs/dibaso_workflows/README.md](../../libs/dibaso_workflows/README.md). Skill: [docs/agents/skills/workflow_engine_pattern.md](../../docs/agents/skills/workflow_engine_pattern.md).
