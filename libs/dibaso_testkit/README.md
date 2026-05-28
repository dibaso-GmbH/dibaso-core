# dibaso_testkit

**Audience:** humans and AI agents  
**Last reviewed:** 2026-05-28

## Purpose
`dibaso_testkit` provides testing helpers for isolated, deterministic integration and system tests.

## Responsibilities
- disposable Postgres-based test environments
- SQL bootstrap application
- fixtures for tenant-scoped/RLS-aware testing
- helpers for API, DB, and mock-provider assertions

## Example uses
- create a fresh database per integration test
- mount the OpenAI-compatible mock for offline AI-runtime tests
- simplify API/DB assertions in integration scenarios

## Related docs
- `tests/README.md`
- `docs/testing/README.md`
- `libs/dibaso_testkit/AGENT_CHECKLIST.md`

## Milestone status
Phase 1 is **signed off**. `dibaso_testkit` supports offline and isolated validation of the flagship workflow and runtime contracts. See `ROADMAP.md` for current phase status.
