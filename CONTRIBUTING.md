# Contributing to dibaso-core

Thanks for considering a contribution.

## Ground rules

- Keep changes **small and reviewable**.
- Prefer **deterministic behavior** over “clever” behavior.
- Changes that impact **security context**, **RLS**, **auth**, or **auditability** require extra scrutiny.
- If you (or an AI assistant) discover a non-trivial design or
  schema mistake during your work, add an entry to
  [LESSONS_LEARNED.md](LESSONS_LEARNED.md) per
  [docs/agents/skills/lessons_learned_discipline.md](docs/agents/skills/lessons_learned_discipline.md).
  The file is append-only.
- Framework-level entity UI runtime code lives in
  `libs/dibaso_ui_runtime`. Example domain plugins (e.g. customer)
  live in `libs/dibaso_examples`. Do not mix the two — see
  [.github/instructions/entity-ui-runtime.instructions.md](.github/instructions/entity-ui-runtime.instructions.md).
  All AI-agent rules: [AGENTS.md](AGENTS.md).

## `_devel/` planning taxonomy

Execution plans live under [`_devel/`](_devel/) and follow strict rules
enforced by [`scripts/check_devel_plans.py`](scripts/check_devel_plans.py)
(wired into CI as the `devel-taxonomy` job):

- YAML only at the top of `_devel/` (an optional `README.md` is allowed).
  Long-form prose belongs in [`docs/`](docs/), not `_devel/`.
- Filenames are zero-padded three-digit (or four-digit) prefixed:
  `NNN_short_slug.yaml`.
- Prefixes are unique inside active `_devel/` and MUST NOT reuse a
  prefix already owned by `_devel/archive/`.
- `parent_plan:` and `supersedes:` (when present) MUST point at files
  that still exist on disk.
- `status:` (when present) MUST be one of
  `PROPOSED | OPEN | IN_PROGRESS | DONE | SUPERSEDED`.
- When a plan is finished or replaced, move it to `_devel/archive/`
  keeping its number; never delete history.
## Error handling

All user-facing errors **must** use `AppError` with a registered error
code.  See [docs/development/error-handling-rules.md](docs/development/error-handling-rules.md) for the full specification.

Quick summary:

- `raise AppError("ERROR_CODE")` — never `raise HTTPException(...)`.
- Every code must exist in `libs/dibaso_common/src/dibaso_common/error_messages/en.json`.
- Use `meta` dict for dynamic values, not f-string messages.

## Workflow engine (`libs/dibaso_workflows`)

Modifying the workflow library or any caller that touches workflow runs,
tasks, or events: **read
[docs/agents/skills/workflow_engine_pattern.md](docs/agents/skills/workflow_engine_pattern.md)
first.** Hard rules:

- Status values are enums (`WorkflowRunStatus`, `TaskStatus`); SQL binds
  status sets as parameters (`status = ANY($n::text[])`). A repo-wide guard
  test will reject hardcoded status string lists.
- Outcomes (success / failure / pending / running) come from
  `derive_task_outcome(status, error_code)`. `error_code` always wins
  over a terminal status.
- Event keys use `format_event_key(run_id, node_key, attempt_no, event_type)`.
- The *deterministic zone* (`runtime.py`, `compiler.py`, `replayer.py`,
  `contracts/engine.py`) is statically scanned. No `random`, no
  `datetime.now()`, no I/O. Inject a `Clock` / `JitterSource` instead.
- Interpreter semantics changes require a bump of
  `CURRENT_INTERPRETER_VERSION` and a `patched(...)` gate.
- Append-only: never rewrite `biz_run_event` rows.

The portable design spec is [libs/dibaso_workflows/README.md](libs/dibaso_workflows/README.md).
## Development setup

- Python 3.14
- Rust toolchain (`dibaso-common` requires the PyO3 `dibaso-rust-bindings`)
- Docker (for integration tests)

```bash
cp .env.example .env
pip install -U uv
uv sync --all-packages
```

This installs all workspace members (libs + apps), the Rust bindings, and
dev dependencies (pytest, pytest-cov, ruff, etc.) in a single step.

## Running tests

Unit tests:

```bash
uv run pytest -m "not integration"
```

Integration tests (requires Docker):

```bash
uv run pytest -m integration --timeout=120
```

## CI pipeline

Every pull request runs GitHub Actions CI automatically. Required checks
must pass before merge:

- Python lint + unit/contract/integration tests
- Frontend typecheck, lint, test
- Release build verification
- Dependency vulnerability review

See [docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md](docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md)
for the full required-check mapping and manual GitHub setup.

## Pull request checklist

- [ ] Added/updated tests where appropriate
- [ ] Updated documentation if behavior changed
- [ ] Ensured RLS/auth invariants are preserved
- [ ] Avoided Python→Rust massive rowset transfers
- [ ] No `raise HTTPException(...)` — uses `AppError` with error codes
- [ ] New error codes registered in **both** `error_messages/en.json` and `de.json`
- [ ] If a non-trivial AI error or design defect surfaced during the work, an entry was appended to `LESSONS_LEARNED.md`
- [ ] All CI checks pass (see [CI pipeline](#ci-pipeline) above)
