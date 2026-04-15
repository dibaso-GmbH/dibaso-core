# @dibaso/ui-renderer

**Audience:** humans and AI agents  
**Last reviewed:** 2026-03-19

## Purpose
Metadata-driven card/detail rendering primitives for the dibaso UI shell.

## Responsibilities
- render tabs, sections, accordions, and field groups from backend schemas
- keep card/detail presentation generic and data-driven
- avoid embedding business truth in the UI package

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
- `packages/dibaso-ui-contracts/README.md`
- `apps/ui_shell/README.md`
- `docs/architecture/ui_shell_spec.md`
