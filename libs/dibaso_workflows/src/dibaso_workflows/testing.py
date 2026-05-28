"""``native_time_skipping`` pytest fixture \u2014 Temporal-style time-skipping
brought into the native engine without any new service dependency.

See ``_devel/130_native_vs_temporal.yaml`` ->
``N10_native_sandbox_visibility_and_time_skipping`` and the idea
``time_skipping_test_environment``.

Usage in tests:

    @log_call("test_thing")
    async def test_thing(native_time_skipping):
        clock, jitter = native_time_skipping
        ts = compute_retry_at(policy, 1, now=clock.now(), jitter=jitter)
        clock.advance(60.0)
        ...
"""

from __future__ import annotations
from dibaso_common.observability import log_call

from datetime import datetime, timezone

import pytest

from dibaso_workflows.clock import FixedJitter, FrozenClock


@pytest.fixture
def native_time_skipping() -> tuple[FrozenClock, FixedJitter]:
    """Return a (clock, jitter) pair pre-set to a fixed epoch.

    Equivalent in spirit to Temporal's
    ``WorkflowEnvironment.start_time_skipping()``: timer/retry tests advance
    the clock instantly instead of sleeping wall-clock time.
    """
    clock = FrozenClock(datetime(2026, 1, 1, 0, 0, 0, tzinfo=timezone.utc))
    jitter = FixedJitter(0.0)
    return clock, jitter
