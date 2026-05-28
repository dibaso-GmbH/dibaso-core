"""Deterministic clock and jitter abstractions for the native runtime.

The pure runtime helpers in :mod:`dibaso_workflows.runtime` MUST NOT call
``datetime.now()``, ``time.time()``, or ``random``. Instead they receive a
:class:`Clock` and :class:`JitterSource` from the scheduler. The scheduler is
the only place allowed to read wall-clock or random sources, and it persists
the chosen retry/timeout timestamps before they are consumed elsewhere.

This is the "deterministic clock and jitter" Temporal-philosophy import
described in ``_devel/130_native_vs_temporal.yaml`` (idea
``deterministic_clock_and_jitter``, implemented_in
``N3_deterministic_retry_timer_and_clock``).
"""

from __future__ import annotations

import random
from datetime import datetime, timezone
from typing import Protocol, runtime_checkable


@runtime_checkable
class Clock(Protocol):
    """Pluggable time source. The only legal way for pure helpers to know the time."""

    def now(self) -> datetime:  # pragma: no cover - protocol
        ...


@runtime_checkable
class JitterSource(Protocol):
    """Pluggable jitter source. Returns a non-negative jitter fraction."""

    def jitter(self, interval_seconds: float) -> float:  # pragma: no cover - protocol
        ...


class SystemClock:
    """Wall-clock implementation. May only be used in scheduler / job code,
    never inside pure runtime helpers."""

    __slots__ = ()

    def now(self) -> datetime:
        return datetime.now(timezone.utc)


class FrozenClock:
    """Test clock that returns a fixed timestamp until :meth:`advance` is called."""

    __slots__ = ("_now",)

    def __init__(self, now: datetime) -> None:
        if now.tzinfo is None:
            raise ValueError("FrozenClock requires a tz-aware datetime")
        self._now = now

    def now(self) -> datetime:
        return self._now

    def advance(self, seconds: float) -> None:
        from datetime import timedelta

        self._now = self._now + timedelta(seconds=seconds)


class RandomJitter:
    """Non-deterministic jitter. Only legal in scheduler code."""

    __slots__ = ("_rng",)

    def __init__(self, seed: int | None = None) -> None:
        self._rng = random.Random(seed)

    def jitter(self, interval_seconds: float) -> float:
        # Non-security jitter — bounded to 10% of the interval.
        return self._rng.uniform(0.0, interval_seconds * 0.1)


class FixedJitter:
    """Deterministic jitter — always returns the same value. For tests / replay."""

    __slots__ = ("_value",)

    def __init__(self, value: float = 0.0) -> None:
        if value < 0:
            raise ValueError("FixedJitter value must be >= 0")
        self._value = value

    def jitter(self, interval_seconds: float) -> float:  # noqa: ARG002 - signature
        return self._value


__all__ = [
    "Clock",
    "FixedJitter",
    "FrozenClock",
    "JitterSource",
    "RandomJitter",
    "SystemClock",
]
