# enterprise_core_gateway — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-23

## Purpose

Guard rails and mandatory checks for changes to enterprise_core_gateway — the framework-side gateway to the external ORPRA.AI Enterprise Core RAG module. This component handles auth, tenancy, observability, and protocol translation for RAG requests.

## Read before changing anything
- `README.md`
- `apps/enterprise_core_gateway/README.md`
- `docs/architecture/observability_ai_runtime.md`

## Required outputs for non-trivial changes
- update gateway integration tests if request routing or protocol translation changes
- keep docs honest: this is a gateway, not a RAG engine
- update health/metrics docs if the operational surface changes

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- implement RAG algorithms, embedding logic, or corpus storage in this gateway
- implement retrieval logic directly — gateway must delegate to `EnterpriseCoreClient`
- hardcode tenant-insensitive behavior into retrieval paths
- treat example indexes/corpora as proprietary product assets
- bypass the external Enterprise Core service with local fallback RAG behavior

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

- `apps/enterprise_core_gateway/README.md`
- `docs/architecture/observability_ai_runtime.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
