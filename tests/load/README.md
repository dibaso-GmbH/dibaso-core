# Load tests

**Audience:** humans and AI agents
**Last reviewed:** 2026-12-08

## Purpose

Load, stress, and resilience validation for the framework. This area is currently scaffolding-heavy — it should grow as Phase 1 sign-off approaches.

## What belongs here

- Worker heartbeat load tests
- AI runtime stress scenarios (concurrent model calls, timeout behavior)
- Queue/circuit/retry behavior under load
- Flagship workflow throughput and latency benchmarks

## Current maturity

`test_ai_runtime_load.py` runs bounded concurrent load against the agent_api AI demo endpoints with the offline mock (happy path, rate-limit failure mode, metrics after load). It runs in the default unit suite. Thresholds: `docs/testing/phase1_load_thresholds.md`.

## Running

```bash
.venv/bin/python -m pytest tests/load -q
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
