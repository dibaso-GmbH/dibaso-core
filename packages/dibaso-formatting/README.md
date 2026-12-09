# @dibaso/formatting

**Audience:** humans and AI agents  
**Last reviewed:** 2026-12-08

## Purpose
Safe formatting and presentation-rule helpers for list/card rendering.

## Responsibilities
- compile or evaluate safe formatting metadata
- support consistent UI formatting behavior across grid and card renderers
- avoid arbitrary script execution in the browser layer

## Public surface
- `buildCellClassRules(rules)`: AG Grid `cellClassRules` from `FormattingRule[]`.
- `matchingInlineStyle(rules, row)`: merged inline style of the rules that match a row.
- Rule expressions are `field op value` comparisons (`== != > < >= <=`) with no eval.
- `formatDate(iso, locale)` and `formatDateTime(iso, locale)`: `Intl.DateTimeFormat` with the active locale. Use them instead of `toLocaleString()`.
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
- `packages/dibaso-grid/README.md`
- `packages/dibaso-ui-renderer/README.md`
- `docs/architecture/ui_shell_spec.md`
