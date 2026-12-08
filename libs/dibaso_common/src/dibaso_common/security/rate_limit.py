"""In-process sliding-window rate limiter keyed by string, e.g. per principal for Keycloak action e-mails.

Not durable across restarts; edge rate limiting is the real defence, this is defence in depth.
"""

import asyncio
import time
from collections import defaultdict, deque


class RateLimitExceeded(Exception):
    pass


class RateLimiter:
    """At most ``max_events`` per ``window_seconds`` per key."""

    def __init__(self, *, max_events: int, window_seconds: float) -> None:
        self._max = max_events
        self._window = window_seconds
        self._buckets: defaultdict[str, deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def check(self, key: str) -> None:
        async with self._lock:
            now = time.monotonic()
            timestamps = self._buckets[key]
            while timestamps and timestamps[0] < now - self._window:
                timestamps.popleft()
            if len(timestamps) >= self._max:
                raise RateLimitExceeded(f"Rate limit exceeded for key {key!r}")
            timestamps.append(now)

    def reset(self) -> None:
        self._buckets.clear()
