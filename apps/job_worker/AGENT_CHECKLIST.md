# job_worker — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-25

## Purpose

Guard rails and mandatory checks for changes to the job_worker service — the background execution surface for scheduled jobs, long-running tasks, and maintenance work.

## Read before changing anything
- `README.md`
- `apps/job_worker/README.md`
- `ROADMAP.md`

## Required outputs for non-trivial changes
- update metrics/docs if worker surfaces change
- document any new job types or task loops
- add tests for any new async/background behavior

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- hide long-running side effects without metrics or docs
- couple worker-only state tightly to request-time services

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

- `apps/job_worker/README.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `ROADMAP.md`
