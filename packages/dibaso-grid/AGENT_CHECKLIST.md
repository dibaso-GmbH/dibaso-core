# dibaso-grid — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso-grid — the thin AG Grid Svelte wrapper for list-heavy business views.

## Read before changing anything
- `packages/dibaso-grid/README.md`
- `docs/architecture/ui_shell_spec.md`
- `docs/architecture/ui_flow_spec.md`

## Required outputs for non-trivial changes
- update package tests when grid state or metadata handling changes
- update contracts if column/view metadata changes
- keep docs/examples aligned

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- embed business truth in the grid package
- hardcode entity-specific assumptions

## Related docs

- `packages/dibaso-grid/README.md`
- `docs/architecture/ui_shell_spec.md`
- `docs/architecture/ui_flow_spec.md`
