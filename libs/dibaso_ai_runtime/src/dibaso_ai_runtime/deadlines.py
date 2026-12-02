from __future__ import annotations

import time

from .errors import ai_deadline_exceeded
from .models import DeadlineBudget


class Deadline:
    def __init__(self, *, total_ms: int) -> None:
        self.total_ms = total_ms
        self._deadline_at = time.perf_counter() + (total_ms / 1000.0)

    @property
    def deadline_at(self) -> float:
        return self._deadline_at

    def remaining_seconds(self) -> float:
        return max(0.0, self._deadline_at - time.perf_counter())

    def ensure_remaining(
        self,
        *,
        provider_alias: str | None = None,
        model_alias: str | None = None,
        operation: str | None = None,
        minimum_seconds: float = 0.0,
    ) -> None:
        if self.remaining_seconds() <= minimum_seconds:
            raise ai_deadline_exceeded(provider_alias, model_alias, operation)


def deadline_from_request(deadline_ms: int | DeadlineBudget) -> Deadline:
    if isinstance(deadline_ms, DeadlineBudget):
        return Deadline(total_ms=deadline_ms.total_ms)
    return Deadline(total_ms=deadline_ms)
