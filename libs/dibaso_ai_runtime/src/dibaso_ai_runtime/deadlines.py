"""Per-call time budget from deadline_ms; spent budget raises AI_DEADLINE_EXCEEDED."""

import time

from .errors import ai_error


class Deadline:
    def __init__(self, *, total_ms: int) -> None:
        self._deadline_at = time.perf_counter() + total_ms / 1000.0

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
            raise ai_error("AI_DEADLINE_EXCEEDED", provider_alias, model_alias, operation)
