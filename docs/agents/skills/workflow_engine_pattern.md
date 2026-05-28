# Skill: dibaso_workflows

**Scope:** Any modification to `libs/dibaso_workflows/` or workflow callers.

## Core Rules

- **Use Enums:** Always import 'WorkflowRunStatus', 'TaskStatus', 'ActorKind', 'TriggerKind', etc. Never use raw strings like 'COMPLETED'.
- **SQL IN-lists:** Must stringify via `sql_status_list(...)`. Hardcoded strings fail CI.
- **Outcomes:** Always use `derive_task_outcome(status, error_code)`. Non-null `error_code` ALWAYS means failure.
- **Idempotency:** Map event_key with `format_event_key(run_id, node_key, attempt_no, event_type)`.
- **Determinism:** `runtime.py`, `compiler.py`, `replayer.py`, `contracts/engine.py` are strictly deterministic. NO `random`, `httpx`, `asyncpg`, `time.time()`, or `datetime.now()`. Inject `Clock` and `JitterSource`.
- **Engine-Neutral Contracts:** Use `contracts/engine.py` structs at the scheduler/executor boundary.
- **Payloads:** Enforce `assert_no_secrets(payload)` and `assert_payload_size(payload)`.
- **Task Kinds:** `NATIVE_SUPPORTED_TASK_KINDS` enforces available kinds. Executors live in `executors/`.
- **History:** `biz_run_event` is append-only. Never rewrite rows.
- **Versioning:** Bump `CURRENT_INTERPRETER_VERSION` + update `INTERPRETER_PATCHES` + gate changes with `patched()` for backwards compatibility.
- **Errors:** Raise `AppError`, never `HTTPException`.

## Testing
- Use `native_time_skipping` pytest fixture.
- Run tests: `.venv/bin/python -m pytest tests/unit/test_workflow_native_hardening.py tests/unit/test_workflow_statuses.py -q`
