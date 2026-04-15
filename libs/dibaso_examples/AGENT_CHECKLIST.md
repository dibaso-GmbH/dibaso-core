# dibaso_examples — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso_examples — the runtime home for public reference extensions and bundles demonstrating framework extensibility.

## Read before changing anything
- `libs/dibaso_examples/README.md`
- `docs/agents/extension_playbook.md`

## Required outputs for non-trivial changes
- keep examples realistic but clearly public-safe
- update README/example prompts when example behavior changes
- ensure example endpoints are covered by tests

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- hide business truth in example-only code and pretend it is framework behavior
- let examples drift away from the documented extension model

## Related docs

- `libs/dibaso_examples/README.md`
- `docs/agents/extension_playbook.md`
