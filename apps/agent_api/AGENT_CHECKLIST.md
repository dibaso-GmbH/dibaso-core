# agent_api — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-04-15

## Purpose

Guard rails and mandatory checks for changes to the agent_api service — the orchestration surface for prompts, plans, HITL states, and AI-facing flows.

## Read before changing anything
- `README.md`
- `apps/agent_api/README.md`
- `docs/architecture/observability_ai_runtime.md`
- `AGENT_CHECKLIST_INDEX.md`

## Required outputs for non-trivial changes
- update tests for workflow, AI runtime, or preview behavior
- update example prompts/docs when changing public example routes
- keep evidence/HITL semantics documented when behavior changes

## Validation steps
- `cd apps/agent_api && python -m pytest tests/ -v`
- `pytest tests/unit tests/integration -k "ai_runtime or agent_api" -v`
- `docker compose -f compose/docker-compose.yml config --quiet`
- `docker compose -f compose/docker-compose.yml --profile full config --quiet`

## Stop conditions
- **Stop** if you cannot determine the current AI runtime provider configuration.
- **Stop** if changes would expose raw prompts, bearer tokens, or document content in logs.
- **Stop** if HITL/evidence semantics change without updated documentation.
- **Stop** if workflow behavior changes would break the flagship demo without updating `docs/examples/`.

## Required docs/artifacts to update
- `apps/agent_api/README.md` — if public API surface changes
- `docs/architecture/observability_ai_runtime.md` — if runtime behavior changes
- `docs/examples/` — if demo workflow behavior is affected
- Evidence/HITL documentation — if decision-recording semantics change

## Never do this
- make `agent_api` the source of business truth
- log raw prompts, bearer tokens, or document content by default
- introduce hidden network dependencies into demo flows

## Observability requirements
- This service must use `RequestContextMiddleware` for request correlation.
- All endpoints must be reachable via \`/metrics\` and \`/health\`.
- Use \`start_named_span\` for domain-level operations (DB queries, tool calls).
- Never add high-cardinality labels (tenant_id, principal_id) to metrics.
- Apply \`redact_value\`/\`redact_mapping\` before logging or tracing sensitive fields.
- See \`docs/architecture/observability_ai_runtime.md\` for full contract.

## Cross-cutting rules (apply to all Python components)
- **Error handling:** Use `AppError("ERROR_CODE")` — never `HTTPException`. Codes must exist in both `en.json` and `de.json`. See `docs/development/error-handling-rules.md`.
- **Localisation:** Use `dibaso_common.locale.formatters` for user-facing dates, numbers, currency — never raw `.isoformat()` or `str()`. See `docs/development/localisation.md`.
- **Security:** Never use `eval()` or `exec()`. Notifications flow through `collab.notification_event` → inbox → job_worker.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs

- `apps/agent_api/README.md`
- `docs/architecture/observability_ai_runtime.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
- `AGENT_CHECKLIST_INDEX.md`
