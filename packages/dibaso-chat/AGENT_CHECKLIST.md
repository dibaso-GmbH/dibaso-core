# dibaso-chat — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

## Purpose

Guard rails and mandatory checks for changes to dibaso-chat — the omnibar, chat-shell, and related UI primitives for the chat-first UX.

## Read before changing anything
- `packages/dibaso-chat/README.md`
- `docs/architecture/ui_flow_spec.md`

## Required outputs for non-trivial changes
- update shell/docs/tests when omnibar or chat behavior changes
- keep command/chat resolution aligned with backend contracts
- document any new user-visible states

## Validation steps
- Run the relevant unit/integration tests for the component you changed.

## Never do this
- hide business logic in chat primitives
- log or expose sensitive context in UI state by default

## Related docs

- `packages/dibaso-chat/README.md`
- `docs/architecture/ui_flow_spec.md`
