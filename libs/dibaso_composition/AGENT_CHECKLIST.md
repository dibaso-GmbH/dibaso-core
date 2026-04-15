# dibaso_composition — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso_composition — the Core Composition Framework (CCF) handling extension discovery, conflict detection, ordering, and activation planning.

## Read before changing anything
- `libs/dibaso_composition/README.md`
- `docs/architecture/core_composition_framework.md`

## Required outputs for non-trivial changes
- update example bundle docs/tests if composition semantics change
- keep activation/planning state and docs aligned
- add tests for planner or conflict changes

## Validation steps
- `pytest tests/unit tests/integration -k "composition or planner or conflict or bundle" -v`
- `pytest tests/unit -k "merge or ordering" -v`
- `pytest tests/integration/test_extension_activation_runner.py -v`
- `pytest tests/unit/test_composition_observability.py -v`

## Stop conditions
- **Stop** if you cannot determine the current activation/planning state model.
- **Stop** if extension ordering would become non-deterministic.
- **Stop** if conflict detection semantics change without updating example bundle tests.
- **Stop** if activation power is widened without corresponding tests and documentation.

## Required docs/artifacts to update
- `libs/dibaso_composition/README.md` — if composition API changes
- `docs/architecture/core_composition_framework.md` — if composition architecture changes
- `docs/architecture/extension_activation_runtime.md` — if activation lifecycle changes
- `examples/` bundle/extension READMEs — if example composition behavior is affected
- `apps/core_api/README.md` — if composition endpoints change

## Never do this
- merge proprietary ERP rules into the public framework
- make extension ordering non-deterministic
- silently widen activation power without docs/tests

## Cross-cutting rules (apply to all Python components)
- **Error handling:** Use `AppError("ERROR_CODE")` — never `HTTPException`. Codes must exist in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
- **Localisation:** Use `dibaso_common.locale.formatters` for user-facing dates, numbers, currency — never raw `.isoformat()` or `str()`. See `docs/development/localisation.md`.
- **Security:** Never use `eval()` or `exec()`.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs

- `libs/dibaso_composition/README.md`
- `docs/architecture/core_composition_framework.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
