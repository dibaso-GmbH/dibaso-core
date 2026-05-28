# @dibaso/ui-contracts

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
Shared frontend TypeScript/Zod contracts for entity schemas, list/card view metadata, omnibar results, formatting rules, and personalization state.

## Responsibilities
- provide a stable typed contract between backend UI metadata APIs and Svelte packages
- centralize shared schema definitions
- keep frontend packages aligned on one contract surface

## Public surface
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
- `docs/architecture/ui_shell_spec.md`
- `docs/architecture/ui_flow_spec.md`
