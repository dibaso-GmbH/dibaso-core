# dibaso_testkit — AGENT CHECKLIST

**Audience:** AI agents first, humans second  
**Last reviewed:** 2026-03-19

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
- `pytest tests/unit -k testkit -v`
- `pytest tests/unit tests/integration -v` (testkit helpers are used broadly; verify nothing breaks)
- Verify import: `python -c "from dibaso_testkit import helpers"`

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
