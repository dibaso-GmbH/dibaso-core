# ui_shell

**Audience:** humans and AI agents  
**Last reviewed:** 2026-12-08

## Purpose
`ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, locale and label bootstrap in the browser, and dynamic routes for dibaso.

## Responsibilities
- render list and card routes from backend metadata
- host omnibar, chat shell, evidence and approval drawers
- persist role-profile and user-view preferences
- act as the browser-facing shell, not the source of business truth

## What this component does not own
- proprietary ERP business rules that belong in the private repository
- direct bypass of framework security, tenancy, or composition rules
- ad-hoc state that should instead be persisted through framework-owned tables or services

## Local usage
Run locally:
```bash
pnpm --filter ui_shell dev
```

Build image:
```bash
docker build -f apps/ui_shell/Dockerfile -t dibaso/ui-shell:local .
```

## Collaboration UI components
- `NotificationCenter` — live notification display with SSE subscription
- `ThreadPanel` — threaded discussions attached to any resource
- `AnnotationSidebar` — inline annotations for record-level collaboration

All three consume `/v1/collab/*` endpoints from `core_api`. Only `NotificationCenter` is mounted (in `AppShell.svelte`); `ThreadPanel` and `AnnotationSidebar` are not mounted on any route yet.

## Workflow UI pages
- `/workflows` — List all workflow definitions (slug, version, enabled, source)
- `/workflow-runs/[id]` — Run detail: status, tasks with approve/submit actions, timeline events

## Internationalisation (i18n)
- **No hardcoded user-facing strings.** Every label/message goes through the
  `t()` translator with a namespaced key (`owner.surface.element`).
  `scripts/check_no_hardcoded_strings.py` and
  `apps/ui_shell/tests/e2e/i18n-coverage.spec.ts` fail on raw text.
- **First-paint locale, no English flash.** The root `+layout.ts` (the app has no server render) reads the locale from the `dibaso_locale` cookie or `navigator.language`, sets `<html lang dir>` (including RTL) and loads the active label bundle before the first render.
- **Snapshot-scoped, owned bundles.** Labels are delivered from
  `/v1/ui/labels/{locale}?scope=active`; framework keys and extension keys are
  owned by their respective catalogs and never cross over.
- **Missing-key telemetry + pseudo-locale.** Cache misses are reported to
  `POST /v1/ui/telemetry/i18n-miss`; `en-XA` is a derived QA pseudo-locale for
  surfacing hardcoded strings and truncation.
- See `docs/development/localisation.md` (Frontend i18n section) and the skill
  `docs/agents/skills/frontend_i18n_pattern.md`.

## Key endpoints
- Browser-facing routes under `/`.
- `/api/backend/*` proxies to core-api (`DIBASO_API_BASE_URL`, default `http://core-api:8010`), query string included. Each base URL holds only scheme, host and port.
- `/api/backend/agent/*` proxies to agent-api (`DIBASO_AGENT_API_BASE_URL`, default `http://agent-api:8020`), used for the HITL approval queue.
- The image is static files and a Caddy proxy (`Caddyfile`): it sets the upstream host as the Host header, removes the Cookie and Accept-Language request headers and the CORS response headers, limits a request body to 512 KiB, refuses a write from another origin, and refuses `%2F` or `%5C` in the path of an API request with 400.
- Browser code calls the proxies through `src/lib/api/client.ts` (`apiGet`, `apiPost`, `apiDelete`).

## Depends on
- `packages/dibaso-grid`
- `packages/dibaso-ui-renderer`
- `packages/dibaso-chat`
- backend UI metadata APIs

## Related docs
- `README.md`
- `AGENT_CHECKLIST_INDEX.md`
- `apps/ui_shell/AGENT_CHECKLIST.md`
- `docs/architecture/ui_shell_spec.md`
- `docs/architecture/ui_flow_spec.md`

## Contributor notes
- Read the local `AGENT_CHECKLIST.md` before making non-trivial changes.
- Keep examples, tests, and docs aligned with behavior.
- Prefer extending shared libraries over duplicating cross-cutting logic here.

## Milestone status
Phase 1 (Headless deterministic core + MCP MVP) is **signed off**. `ui_shell` demonstrates the flagship workflow through the browser alongside API/MCP paths. See `ROADMAP.md` for current phase status.


## Public flagship workflow
This component participates in the **Customer Master Data Stewardship** workflow. See `docs/examples/customer_master_data_stewardship.md`.
