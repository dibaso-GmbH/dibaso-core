# ui_shell

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`ui_shell` is the public SvelteKit application shell that demonstrates the metadata-driven list/card UI model, omnibar behavior, session bootstrap, and dynamic routes for dibaso.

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

These are integrated into `AppShell.svelte` and consume `/v1/collab/*` endpoints from `core_api`.

## Workflow UI pages
- `/workflows` — List all workflow definitions (slug, version, enabled, source)
- `/workflow-runs/[id]` — Run detail: status, tasks with approve/submit actions, timeline events

## Key endpoints
- `browser-facing routes under `/``
- `server-side backend bridge in `src/lib/server/backend.ts``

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
