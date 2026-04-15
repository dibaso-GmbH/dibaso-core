# dibaso-ui-renderer — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso-ui-renderer — metadata-driven card/detail rendering primitives for the UI shell.

## Read before changing anything
- `packages/dibaso-ui-renderer/README.md`
- `docs/architecture/ui_shell_spec.md`

## Required outputs for non-trivial changes
- update renderer tests when schema interpretation changes
- keep card/list metadata handling in sync with contracts
- document new component/section semantics

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- turn the renderer into entity-specific page code
- duplicate metadata contracts locally

## Related docs

- `packages/dibaso-ui-renderer/README.md`
- `docs/architecture/ui_shell_spec.md`
