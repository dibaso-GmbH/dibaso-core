# dibaso_common — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-04-15

## Purpose

Guard rails and mandatory checks for changes to dibaso_common — the shared Python infrastructure library providing security context, error envelopes, and cross-cutting utilities.

## Read before changing anything
- `README.md`
- `libs/dibaso_common/README.md`
- `AGENT_CHECKLIST_INDEX.md`

## Required outputs for non-trivial changes
- update downstream docs if shared helpers or contracts change
- add tests for any new shared runtime/security/db helper
- keep imports and package boundaries stable where possible

## Validation steps
- `pytest tests/unit -k dibaso_common -v`
- `pytest tests/unit tests/integration -v` (shared helpers are used broadly; run full suite)
- Verify import compatibility: `python -c "from dibaso_common import security, db, observability"`

## Stop conditions
- **Stop** if you cannot determine which downstream services depend on the helper you are changing.
- **Stop** if backwards compatibility of a public helper would break without a documented migration.
- **Stop** if security context or RLS helpers change without verifying all consumer services.

## Required docs/artifacts to update
- `libs/dibaso_common/README.md` — if public helper APIs change
- `libs/dibaso_common/src/dibaso_common/observability/README.md` — if observability helpers change
- Downstream service READMEs — if shared contract shapes change

## Never do this
- bury business-specific logic in shared infrastructure
- break backwards compatibility casually in common helpers

## Cross-cutting rules (apply to all Python components)
- **Error handling:** Use `AppError("ERROR_CODE")` — never `HTTPException`. Codes must exist in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
- **Localisation:** Use `dibaso_common.locale.formatters` for user-facing dates, numbers, currency — never raw `.isoformat()` or `str()`. See `docs/development/localisation.md`.
- **Security:** Never use `eval()` or `exec()`. Notifications flow through `collab.notification_event` → inbox → job_worker.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs

- `libs/dibaso_common/README.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `AGENT_CHECKLIST_INDEX.md`
