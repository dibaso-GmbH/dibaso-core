# Skill — Working with `dibaso_workflows`

**Audience:** AI agents and contributors modifying `libs/dibaso_workflows/` or any caller that touches workflow runs, tasks, or events.
**Last reviewed:** 2026-05-28
**Read first:** [libs/dibaso_workflows/README.md](../../../libs/dibaso_workflows/README.md)

## What you MUST do

1. **Use enums for every status.** Import from `dibaso_workflows.contracts.statuses`:
   - `WorkflowRunStatus`, `TaskStatus`, `ActorKind`, `TriggerKind`, `AssigneeKind`, `SourceKind`.
   - Never write the literal strings `'COMPLETED'` / `'FAILED'` / etc. in Python or SQL.
2. **Generate SQL `IN`-lists via `sql_status_list(...)`**. Example:
   ```python
   from dibaso_workflows.contracts.statuses import sql_status_list, TERMINAL_TASK_STATUSES
   sql = f"... AND status NOT IN {sql_status_list(TERMINAL_TASK_STATUSES)}"
   ```
   A repo-wide guard (`tests/unit/test_workflow_statuses.py::test_no_call_site_uses_hardcoded_status_in_lists`) WILL fail your PR if you regress.
3. **Compute outcomes via `derive_task_outcome(status, error_code)`** — never re-derive `SUCCESS`/`FAILURE` from status alone. A non-null `error_code` always wins over a terminal status.
4. **Format event keys via `format_event_key(run_id, node_key, attempt_no, event_type)`** and persist them. The partial unique index on `(tenant_id, run_id, event_key)` is what makes retries safe.
5. **Inject `Clock` and `JitterSource`** into any interpreter-zone helper that needs time or jitter. Production code passes `SystemClock()` / `RandomJitter(...)`; tests pass `FrozenClock` / `FixedJitter` (use the `native_time_skipping` fixture).
6. **Use the engine-neutral contracts** in `contracts/engine.py` (`TaskInput`, `TaskResult`, `EventProjection`, `CompiledSnapshot`, `SignalEnvelope`, `SubmitEnvelope`, `RunStateEnvelope`) at the scheduler / executor boundary. These are the same shapes a future Temporal adapter will see.
7. **Validate payloads** with `assert_no_secrets(payload)` and `assert_payload_size(payload)` before they leave the scheduler boundary.

## What you MUST NOT do

- **Do not** import `random`, `httpx`, `requests`, `socket`, `urllib*`, `asyncpg`, or `psycopg*` from any file in `_sandbox_check.DETERMINISTIC_ZONE_FILES` (`runtime.py`, `compiler.py`, `replayer.py`, `contracts/engine.py`). The AST scanner enforces this in CI.
- **Do not** call `datetime.now()`, `datetime.utcnow()`, `time.time()`, `time.monotonic()`, `uuid.uuid4()`, `os.urandom()`, `open()`, or `input()` from any file in the deterministic zone. Use the injected `Clock` / `JitterSource` instead.
- **Do not** add a new `task_kind` without updating `NATIVE_SUPPORTED_TASK_KINDS` *and* providing an executor in `executors/`. The compiler will reject unsupported kinds with `WF_TASK_KIND_UNSUPPORTED`.
- **Do not** mutate or rewrite past rows in `biz_run_event`. The event log is append-only — versioning is done via `patched()` + `INTERPRETER_PATCHES`, never by overwriting history.
- **Do not** use `raise HTTPException(...)`. Use `raise AppError("WF_...")` with codes defined in both `en.json` and `de.json`.
- **Do not** bypass `materialize_next_tasks()` to create task instances. It is the only legal source of new `biz_task_instance` rows for downstream nodes (and it honors cancellation).

## When to bump `CURRENT_INTERPRETER_VERSION`

Whenever a change in `runtime.py` / `compiler.py` / `replayer.py` would make a replay of an old event log diverge. Then:

1. Bump the constant in `replayer.py`.
2. Add a `change_id` entry to `INTERPRETER_PATCHES` mapping to `frozenset({"<new_version>"})`.
3. Inside the interpreter, gate the new path with `if patched(run.interpreter_version, "<change_id>"): ... else: ...`.
4. Add a replay regression test using a captured event fixture from a pre-bump run.

## When in doubt

- Check `_devel/130_native_vs_temporal.yaml` — every N-item lists the constraint it codifies.
- Read [libs/dibaso_workflows/README.md](../../../libs/dibaso_workflows/README.md) — it is the portable spec.
- Run `.venv/bin/python -m pytest tests/unit/test_workflow_native_hardening.py tests/unit/test_workflow_statuses.py -q` before you push.
