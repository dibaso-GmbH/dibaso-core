# Top-level tests

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-19

## Purpose

Top-level test layout for the public framework. Tests are organized into a three-tier pyramid.

## Testing pyramid

| Level | Directory | Scope | Speed |
|-------|-----------|-------|-------|
| Unit | `tests/unit/` | Pure functions, metadata merging, formatting, planning logic | Fast (seconds) |
| Integration | `tests/integration/` | API endpoints, DB flows, composition, observability | Medium (minutes) |
| Load | `tests/load/` | Stress, resilience, bounded performance scenarios | Slow (varies) |

## Running tests

```bash
# All unit + integration tests
pytest tests/unit tests/integration

# Unit tests only
pytest tests/unit

# Integration tests only
pytest tests/integration

# Specific test file
pytest tests/unit/test_example.py

# With coverage
pytest tests/unit tests/integration --cov
```

## Phase sign-off relevance

- **Phase 0:** ✅ Signed off — unit and integration tests covering core API contracts, Alembic migrations, and packaging verification.
- **Phase 1:** ✅ Signed off — integration tests for the flagship workflow, AI-runtime behavior, observability, and load validation scenarios.

## Rules

- Tests must be deterministic.
- Prefer isolated data/setup over shared mutable state.
- Update tests when contracts, examples, migrations, or extension behavior change.

## Related docs

- [libs/dibaso_testkit/README.md](../libs/dibaso_testkit/README.md)
- [docs/testing/README.md](../docs/testing/README.md)
- [ROADMAP.md](../ROADMAP.md)

## See also
- `tests/README.md`
- `libs/dibaso_testkit/README.md`
- `docs/testing/README.md`

## Current milestone
Phase 1 is **signed off**. See `ROADMAP.md` for the current active phase and testing requirements.
