# Load tests

**Audience:** humans and AI agents
**Last reviewed:** 2026-05-28

## Purpose

Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.

## What belongs here

- Worker heartbeat load tests
- AI runtime stress scenarios (concurrent model calls, timeout behavior)
- Queue/circuit/retry behavior under load
- Flagship workflow throughput and latency benchmarks

## Current maturity

Two load test files exist:

- `test_ai_runtime_load.py` — Narrow AI-runtime focused placeholder (skipped by default).
- `phase1_runtime_load_validation.py` — Broader Phase 1 bounded load scenarios covering the flagship workflow and AI demo endpoints under concurrent load with offline mocks.

Load thresholds are documented in `docs/testing/phase1_load_thresholds.md`.

## Running

```bash
# Run all Phase 1 load validation
pytest tests/load/phase1_runtime_load_validation.py -v -m phase1

# Run all load tests
pytest tests/load -v
```

## Phase 1 sign-off relevance

Load validation was required for Phase 1 sign-off (now **complete**). This directory contains bounded, documented scenarios that validate:
1. The public flagship workflow under concurrent load
2. AI-runtime/observability behavior under stress
3. Worker queue resilience

See `ROADMAP.md` for current testing requirements.

## Rules

- Tests must be deterministic (bounded, documented thresholds).
- Prefer isolated data/setup over shared mutable state.
- Update tests when contracts, examples, migrations, or extension behavior change.

## See also

- [tests/README.md](../README.md)
- [libs/dibaso_testkit/README.md](../../libs/dibaso_testkit/README.md)
- [docs/testing/README.md](../../docs/testing/README.md)
- [ROADMAP.md](../../ROADMAP.md)
