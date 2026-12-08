# @dibaso/chat

**Audience:** humans and AI agents  
**Last reviewed:** 2026-12-08

## Purpose
Omnibar, chat-shell, and related UI primitives for dibaso.

## Responsibilities
- host omnibar and command/chat entry components
- keep chat-shell concerns reusable across pages
- stay separate from backend orchestration logic

## Public surface
- `Omnibar`: the host must pass the localized labels (`placeholder`, `goLabel`, `historyTitle`, `recentLabel`, `clearLabel`, `emptyLabel`) and `locale`. The package has no English defaults.
- `Omnibar` events: `submit`, `toggleHistory`, `clearHistory` and `selectHistory`.
- this package should expose a small, stable API for the rest of the repo
- if a change is user-visible or contract-visible, update this README and the relevant tests

## What not to do here
- do not embed business truth or tenant-specific policy logic in frontend/helper packages
- do not duplicate contracts that belong in `packages/dibaso-ui-contracts` or shared backend schemas
- do not bypass backend security assumptions in the UI layer

## Development notes
- update tests when exported behavior changes
- keep examples aligned with the current route/metadata contracts
- prefer metadata-driven behavior over hardcoded entity-specific logic

## Related docs
- `apps/ui_shell/README.md`
- `docs/architecture/ui_flow_spec.md`
- `docs/agents/README.md`
