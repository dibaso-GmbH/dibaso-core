# dibaso_ai_runtime — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso_ai_runtime — the shared AI-provider runtime layer with provider abstraction, retry/deadline/circuit primitives, and offline mock support.

## Read before changing anything
- `libs/dibaso_ai_runtime/README.md`
- `docs/architecture/observability_ai_runtime.md`

## Required outputs for non-trivial changes
- add unit and integration tests for any policy/runtime change
- keep provider abstraction intact
- document new config knobs or failure modes

## Validation steps
- `pytest tests/unit tests/integration -k ai_runtime -v`
- `pytest tests/unit tests/integration -k "model or provider or prompt" -v`
- Verify provider abstraction: `.venv/bin/python -c "from dibaso_ai_runtime.provider_base import AIProvider"`

## Stop conditions
- **Stop** if you cannot determine which provider backends are currently configured.
- **Stop** if a change would hardcode a single provider into all callers.
- **Stop** if retry/timeout behavior changes without documenting the new failure modes.
- **Stop** if raw prompts or provider secrets would be logged by default.

## Required docs/artifacts to update
- `libs/dibaso_ai_runtime/README.md` — if provider abstraction or config changes
- `docs/architecture/observability_ai_runtime.md` — if runtime architecture changes
- `infra/ai/model-registry.yaml` — if model registry shape changes

## Never do this
- hardcode one provider path into all callers
- retry unsafe operations indiscriminately
- log raw prompts or provider secrets by default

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
- **Security:** Never use `eval()` or `exec()`. Never log raw prompts, bearer tokens, or document content.
- **CI:** All PRs must pass required checks. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.

## Related docs

- `libs/dibaso_ai_runtime/README.md`
- `docs/architecture/observability_ai_runtime.md`
- `docs/development/error-handling-rules.md`
- `docs/development/localisation.md`
