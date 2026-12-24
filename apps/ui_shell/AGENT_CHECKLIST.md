# ui_shell — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to ui_shell — the SvelteKit app shell demonstrating metadata-driven list/card views, omnibar behaviour, and locale and label bootstrap in the browser.

## Read before changing anything
- `README.md`
- `apps/ui_shell/README.md`
- `docs/architecture/ui_shell_spec.md`
- `docs/architecture/ui_flow_spec.md`

## Required outputs for non-trivial changes
- update frontend package docs when shell contracts change
- add/adjust Playwright or component tests for visible behavior changes
- keep omnibar/list/card behavior aligned with backend metadata contracts

## Validation steps
- `cd apps/ui_shell && pnpm check` (Svelte type checking)
- `cd apps/ui_shell && pnpm test` (if vitest/playwright tests exist)
- `cd apps/ui_shell && pnpm build` (verify the production build succeeds)
- A change of `Caddyfile` or `Dockerfile`: `.venv/bin/python -m pytest -m integration tests/integration/test_ui_shell_image.py` (the image with its proxy)
- `npx playwright test apps/ui_shell/tests/e2e/` (E2E tests if available)
- `docker compose -f compose/docker-compose.yml config --quiet`
- `docker compose -f compose/docker-compose.yml --profile full config --quiet`

## Stop conditions
- **Stop** if you cannot determine the current metadata contract shape between backend and shell.
- **Stop** if a change would hardcode entity-specific business logic into the shell.
- **Stop** if auth/same-origin assumptions change without updating compose and Caddy docs.
- **Stop** if visible behavior changes have no corresponding Playwright or component test.

## Required docs/artifacts to update
- `apps/ui_shell/README.md` — if shell contracts or routing change
- `packages/` README files — if frontend package APIs consumed by the shell change
- `docs/architecture/ui_shell_spec.md` / `ui_flow_spec.md` — if UI architecture changes

## Never do this
- hardcode entity-specific business truth into the shell
- assume hidden fields are secure if the backend still returns them
- bypass same-origin or auth assumptions without updating docs

## Observability requirements
- This service must use `RequestContextMiddleware` for request correlation.
- All endpoints must be reachable via \`/metrics\` and \`/health\`.
- Use \`start_named_span\` for domain-level operations (DB queries, tool calls).
- Never add high-cardinality labels (tenant_id, principal_id) to metrics.
- Apply \`redact_value\`/\`redact_mapping\` before logging or tracing sensitive fields.
- See \`docs/architecture/observability_ai_runtime.md\` for full contract.

## Cross-cutting rules
- **CI:** All PRs must pass required checks including frontend typecheck, lint, and test. See `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md` for the check mapping.
- **Formatting:** Use `dibaso-formatting` package for locale-aware date, number, and currency display — never raw `toLocaleDateString()` or manual formatting.

## Related docs

- `apps/ui_shell/README.md`
- `docs/architecture/ui_shell_spec.md`
- `docs/architecture/ui_flow_spec.md`
- `docs/development/GITHUB_ACTIONS_DEVOPS_HOWTO.md`
