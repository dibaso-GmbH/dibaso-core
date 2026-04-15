# dibaso-formatting — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso-formatting — safe formatting and presentation-rule helpers for list/card rendering.

## Read before changing anything
- `packages/dibaso-formatting/README.md`
- `docs/architecture/ui_shell_spec.md`

## Required outputs for non-trivial changes
- add tests for any new formatting rule semantics
- keep rule evaluation safe and documented
- update grid/renderer docs if formatting contracts change

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- introduce arbitrary script execution
- let formatting rules become a hidden policy layer

## Related docs

- `packages/dibaso-formatting/README.md`
- `docs/architecture/ui_shell_spec.md`
