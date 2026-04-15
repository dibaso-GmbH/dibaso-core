# dibaso-ui-contracts — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso-ui-contracts — shared TypeScript/Zod contracts for entity schemas, list/card metadata, omnibar results, and personalization state.

## Read before changing anything
- `packages/dibaso-ui-contracts/README.md`
- `docs/architecture/ui_shell_spec.md`

## Required outputs for non-trivial changes
- update all dependent package docs/tests when contract shape changes
- keep runtime schemas and TS types aligned
- version or document breaking changes clearly

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- silently change contract semantics
- fork duplicate contract definitions in other packages

## Related docs

- `packages/dibaso-ui-contracts/README.md`
- `docs/architecture/ui_shell_spec.md`
