# core_api — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-04-15

## Purpose

Guard rails and mandatory checks for changes to core_api — the deterministic backend surface owning framework-level APIs, service migrations, UI metadata endpoints, and composition endpoints.

## Read before changing anything
- `README.md`
- `apps/core_api/README.md`
- `SECURITY.md`
- `AGENT_CHECKLIST_INDEX.md`
- `docs/architecture/core_composition_framework.md`

## Required outputs for non-trivial changes
- update tests when changing endpoints, migrations, or composition behavior
- update component docs/examples if public API behavior changes
- update Alembic revisions and migration docs if schema changes

## Validation steps
- `cd apps/core_api && python -m pytest tests/ -v`
- `pytest tests/unit tests/integration -k core_api -v`
- `alembic -c apps/core_api/alembic.ini check` (verify no pending migrations)
- `alembic -c apps/core_api/alembic.ini upgrade head --sql` (review migration SQL if schema changed)
- `docker compose -f compose/docker-compose.yml config --quiet` (verify compose still valid after config changes)
- `docker compose -f compose/docker-compose.yml --profile full config --quiet`

## Stop conditions
- **Stop** if you cannot determine the current Alembic head revision.
- **Stop** if a migration change would break existing data without a documented rollback path.
- **Stop** if endpoint changes would break the MCP server or UI shell contract without updating those consumers.
- **Stop** if tenant isolation / RLS assumptions are unclear for the change you are making.

## Required docs/artifacts to update
- `apps/core_api/README.md` — if public API surface changes
- `docs/architecture/core_composition_framework.md` — if composition endpoints change
- `examples/` extension READMEs — if example behavior is affected
- `AGENT_CHECKLIST_INDEX.md` — if new checklist files are created
- Alembic migration revisions — if schema changes

## Never do this
- bypass tenant context / RLS assumptions
- move proprietary ERP business logic into the public framework
- hide breaking API changes behind undocumented behavior

## Observability requirements
- This service must use `RequestContextMiddleware` for request correlation.
- All endpoints must be reachable via `/metrics` and `/health`.
- Use `start_named_span` for domain-level operations (DB queries, tool calls).
- Never add high-cardinality labels (tenant_id, principal_id) to metrics.
- Apply `redact_value`/`redact_mapping` before logging or tracing sensitive fields.
- See `docs/architecture/observability_ai_runtime.md` for full contract.

## Cross-cutting rules (apply to all Python components)
- **Error handling:** Use `AppError("ERROR_CODE")` — never `HTTPException`. Codes must exist in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
- **Localisation:** Use `dibaso_common.locale.formatters` for user-facing dates, numbers, currency — never raw `.isoformat()` or `str()`. See `docs/development/localisation.md`.
- **Security:** Never use `eval()` or `exec()`. Notifications flow through `collab.notification_event` → inbox → job_worker.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs

- `apps/core_api/README.md`
- `SECURITY.md`
- `docs/architecture/core_composition_framework.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `AGENT_CHECKLIST_INDEX.md`
