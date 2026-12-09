# Phase 1 Load Thresholds

Thresholds for bounded load validation tests in `tests/load/test_ai_runtime_load.py`.

## Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Concurrent requests | 20 | Reasonable for single-service local testing |
| Max P95 latency (happy path) | 5s | Allows for mock overhead + retry budget |
| Failure-mode outcome | every request 429 | The rate limit surfaces as `AI_RATE_LIMITED`, never a hang or 5xx |
| Max wall time (failure mode) | 30s | Retry backoff + circuit open should bound total time |

## Scenarios

1. **Happy path**: 20 concurrent requests with `ok` mock — all should succeed within P95 latency budget.
2. **Rate limit**: 20 concurrent requests with `rate_limit_429` mock — every request returns 429 and wall time stays bounded.
3. **Metrics after load**: Verify Prometheus metrics are present after concurrent load.

## Related

- [Load test source](../../tests/load/test_ai_runtime_load.py)
- [Observability docs](../architecture/observability_ai_runtime.md)
