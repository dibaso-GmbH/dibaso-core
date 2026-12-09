# Skill: dibaso_workflows

**Scope:** Any modification to `libs/dibaso_workflows/` or workflow callers, and any design that orders steps, waits, asks a person or a model, or records a decision.

## Use the engine, do not build beside it
- The engine is where "AI proposes; gates or humans decide" runs ([README](../../../libs/dibaso_workflows/README.md), "Why the platform has a workflow engine"). Gates, approvals, reviews, AI steps and tests of them are workflow definitions.
- Before you propose a runner, state machine, approval path, queue or test driver, write the process as a definition. A new gate is a `system_step` handler, a new decision is a `human_form` node, a decision without a person is the engine's own path (`auto_approve`), never a caller that answers tasks.
- If the DSL or the engine lacks something, name the gap and propose the engine change or the Temporal question (`_devel/130_native_vs_temporal.yaml`). Do not work around it.
- `timer` and `subworkflow` nodes are declared in the DSL and not executed.

## Core Rules

- **Use Enums:** Always import 'WorkflowRunStatus', 'TaskStatus', 'ActorKind', 'TriggerKind', etc. Never use raw strings like 'COMPLETED'.
- **SQL status sets:** Bind as parameters (`status = ANY($n::text[])`) with a set from `contracts/statuses.py`. Hardcoded IN-lists fail CI.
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

## Extension approval uses this engine
- Extension promotion approval is driven by this engine, **not** by the
  `dibaso_composition` lifecycle state machine. `POST /v1/extensions/activate`
  starts the CORE `extension-approval` run (`examples/workflows/extension_approval.yaml`).
- Deterministic gates (`static_admission`, `hermetic_preview`, `verify_artifact`,
  `stage`, `promote`, `quarantine`) are `system_step` handlers in
  `dibaso_composition.workflow_steps`; the human gate is a `human_form` approval.
- A human can never override a deterministic DENY (the approval node is
  unreachable unless all gates pass). Non-HITL activations seed `auto_approve`
  and the worker auto-satisfies the approval with a SYSTEM decision — one
  uniform path, no inline fast lane. See `docs/development/extension-authoring.md` §5a.

