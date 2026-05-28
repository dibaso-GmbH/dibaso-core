"""Tiny in-process rate limiter — asyncio leaky-bucket keyed by an arbitrary
string. Used to throttle expensive backend operations (e.g. Keycloak
execute-actions-email) per principal.

Not durable across restarts. For multi-instance deployments, edge-level
rate limiting is the canonical defence; this in-process layer is a
defence-in-depth measure.
"""

from __future__ import annotations

import asyncio
import time
from collections import deque
from dataclasses import dataclass

__all__ = ["RateLimiter", "RateLimitExceeded"]


class RateLimitExceeded(Exception):
    """Raised when a rate-limited operation is denied."""


@dataclass(slots=True)
class _Bucket:
    timestamps: deque[float]


class RateLimiter:
    """Allow at most ``max_events`` per ``window_seconds`` per key."""

    def __init__(self, *, max_events: int, window_seconds: float) -> None:
        self._max = max_events
        self._window = window_seconds
        self._buckets: dict[str, _Bucket] = {}
        self._lock = asyncio.Lock()

    async def check(self, key: str) -> None:
        async with self._lock:
            now = time.monotonic()
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = _Bucket(timestamps=deque())
                self._buckets[key] = bucket
            # Drop entries outside the window.
            cutoff = now - self._window
            while bucket.timestamps and bucket.timestamps[0] < cutoff:
                bucket.timestamps.popleft()
            if len(bucket.timestamps) >= self._max:
                raise RateLimitExceeded(f"Rate limit exceeded for key {key!r}")
            bucket.timestamps.append(now)

    def reset(self, key: str | None = None) -> None:
        """Clear state. Mainly for tests."""
        if key is None:
            self._buckets.clear()
        else:
            self._buckets.pop(key, None)
