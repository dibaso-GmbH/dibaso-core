# Unit tests

**Audience:** humans and AI agents
**Last reviewed:** 2026-03-19

## Purpose

Fast, isolated tests for pure functions, metadata merging, formatting, planning logic, and other deterministic behavior. Unit tests form the base of the testing pyramid and should run in seconds with no external dependencies.

## What belongs here

- Small pure-Python or frontend-package tests
- No external services required unless explicitly mocked
- Tests for: composition planning, conflict detection, metadata merging, formatting helpers, security context utilities

## Running

```bash
pytest tests/unit
pytest tests/unit -v  # verbose
pytest tests/unit -k "test_metadata"  # filter by name
```

## Rules

- Tests must be deterministic.
- Prefer isolated data/setup over shared mutable state.
- Update tests when contracts, examples, migrations, or extension behavior change.

## See also

- [tests/README.md](../README.md)
- [libs/dibaso_testkit/README.md](../../libs/dibaso_testkit/README.md)
- [docs/testing/README.md](../../docs/testing/README.md)
