# Phase 1 Load Thresholds

Thresholds for bounded load validation tests in `tests/load/phase1_runtime_load_validation.py`.

## Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Concurrent requests | 20 | Reasonable for single-service local testing |
| Max P95 latency (happy path) | 5s | Allows for mock overhead + retry budget |
| Max error rate (failure mode) | 15% | Circuit breaker should prevent cascade |
| Max wall time (failure mode) | 30s | Retry backoff + circuit open should bound total time |

## Scenarios

1. **Happy path**: 20 concurrent requests with `ok` mock — all should succeed within P95 latency budget.
2. **Rate limit**: 20 concurrent requests with `rate_limit_429` mock — retries exhaust, circuit opens, wall time stays bounded.
3. **Metrics after load**: Verify Prometheus metrics are present after concurrent load.

## Related

- [Load test source](../../tests/load/phase1_runtime_load_validation.py)
- [Existing AI load test](../../tests/load/test_ai_runtime_load.py) (narrow AI-runtime focused)
- [Observability docs](../architecture/observability_ai_runtime.md)
