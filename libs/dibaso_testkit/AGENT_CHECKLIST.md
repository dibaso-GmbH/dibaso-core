# dibaso_testkit — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-12-08

## Purpose

Guard rails and mandatory checks for changes to dibaso_testkit — testing helpers providing isolated, deterministic integration and system test fixtures.

## Read before changing anything
- `libs/dibaso_testkit/README.md`
- `docs/testing/README.md`

## Required outputs for non-trivial changes
- add tests for any new helper behavior
- keep mocks deterministic and documented
- ensure helpers remain usable without hidden environment assumptions

## Validation steps
- `.venv/bin/python -m pytest -m "not integration" -q` (the vLLM mock and suite runner are used by unit tests)
- `.venv/bin/python -m pytest tests/integration tests/security -m integration -q` (Docker; every `pg_env` test uses the factory)

## Stop conditions
- **Stop** if you cannot determine which test suites depend on the helper you are changing.
- **Stop** if a mock or fixture change would make existing tests non-deterministic.
- **Stop** if testkit helpers would introduce hidden environment assumptions.

## Required docs/artifacts to update
- `libs/dibaso_testkit/README.md` — if helper APIs change
- `docs/testing/README.md` — if testing conventions change
- `tests/README.md` — if test running instructions are affected

## Never do this
- turn testkit helpers into production code paths
- introduce flaky or timing-sensitive defaults

## Related docs

- `libs/dibaso_testkit/README.md`
- `docs/testing/README.md`
