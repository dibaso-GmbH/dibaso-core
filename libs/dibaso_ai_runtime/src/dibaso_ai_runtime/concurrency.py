from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager

from dibaso_common.observability import log_call, record_ai_concurrency_rejection

from .errors import AIRuntimeError


class ConcurrencyRegistry:
    def __init__(self, *, service_name: str = "unknown") -> None:
        self._limits: dict[tuple[str, str, str], asyncio.Semaphore] = {}
        self._service_name = service_name

    def get(
        self, provider_alias: str, model_alias: str, operation: str, limit: int
    ) -> asyncio.Semaphore:
        key = (provider_alias, model_alias, operation)
        if key not in self._limits:
            self._limits[key] = asyncio.Semaphore(limit)
        return self._limits[key]

    @asynccontextmanager
    @log_call("acquire")
    async def acquire(
        self,
        provider_alias: str,
        model_alias: str,
        operation: str,
        *,
        limit: int,
        mode: str = "queue",
    ):
        sem = self.get(provider_alias, model_alias, operation, limit)
        if mode == "reject" and sem.locked() and sem._value <= 0:  # type: ignore[attr-defined]
            record_ai_concurrency_rejection(
                service=self._service_name,
                provider_alias=provider_alias,
                model_alias=model_alias,
                operation=operation,
            )
            raise AIRuntimeError(
                "AI_CONCURRENCY_REJECTED",
                "AI concurrency limit exceeded.",
                retryable=False,
                provider_alias=provider_alias,
                model_alias=model_alias,
                operation=operation,
            )
        await sem.acquire()
        try:
            yield
        finally:
            sem.release()
