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
  live in `libs/dibaso_examples`. Do not mix the two — see the
  "Generic entity UI runtime" section of
  [.github/copilot-instructions.md](.github/copilot-instructions.md).
## Error handling

All user-facing errors **must** use `AppError` with a registered error
code.  See [docs/development/error-handling-rules.md](docs/development/error-handling-rules.md) for the full specification.

Quick summary:

- `raise AppError("ERROR_CODE")` — never `raise HTTPException(...)`.
- Every code must exist in `libs/dibaso_common/src/dibaso_common/error_messages/en.json`.
- Use `meta` dict for dynamic values, not f-string messages.
## Development setup

- Python 3.14
- Docker (for integration tests)

```bash
cp .env.example .env
pip install -U uv
uv sync --all-packages --no-install-package dibaso-rust-bindings
```

This installs all workspace members (libs + apps) plus dev dependencies
(pytest, pytest-cov, ruff, etc.) in a single step. The Rust bindings
package is excluded because it requires a working Rust toolchain.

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
