# Integration tests

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

Integration tests that exercise APIs, DB flows, migrations, and service interactions in a controlled environment. These tests validate that components work correctly together and are critical for Phase 1 sign-off.

## What belongs here

- API + DB tests (core_api, agent_api, mcp_server endpoints)
- Extension example lifecycle tests (install → activate → validate)
- Migration / composition tests (Alembic revisions, metadata merging)
- Observability and AI-runtime integration tests
- HITL (human-in-the-loop) workflow tests

## Running

```bash
pytest tests/integration
pytest tests/integration -v  # verbose
pytest tests/integration -k "test_core_api"  # filter by name
```

## Milestone status

Phase 1 is **signed off**. Integration tests provide authoritative evidence including end-to-end coverage of the flagship workflow (Customer Master Data Stewardship). See `ROADMAP.md` for current phase status.

## Rules

- Tests must be deterministic.
- Prefer isolated data/setup over shared mutable state.
- Update tests when contracts, examples, migrations, or extension behavior change.

## See also

- [tests/README.md](../README.md)
- [libs/dibaso_testkit/README.md](../../libs/dibaso_testkit/README.md)
- [docs/testing/README.md](../../docs/testing/README.md)
