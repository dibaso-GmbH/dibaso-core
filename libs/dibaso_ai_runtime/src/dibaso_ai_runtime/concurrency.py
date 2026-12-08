"""Concurrency limit per (provider, model, operation): queue for a slot or reject when full."""

import asyncio
from contextlib import asynccontextmanager

from dibaso_common.observability import record_ai_concurrency_rejection

from .errors import ai_error


class ConcurrencyRegistry:
    def __init__(self, *, service_name: str) -> None:
        self._limits: dict[tuple[str, str, str], asyncio.Semaphore] = {}
        self._service_name = service_name

    def get(
        self, provider_alias: str, model_alias: str, operation: str, limit: int
    ) -> asyncio.Semaphore:
        return self._limits.setdefault(
            (provider_alias, model_alias, operation), asyncio.Semaphore(limit)
        )

    @asynccontextmanager
    async def acquire(
        self, provider_alias: str, model_alias: str, operation: str, *, limit: int, mode: str
    ):
        sem = self.get(provider_alias, model_alias, operation, limit)
        if mode == "reject" and sem._value <= 0:
            record_ai_concurrency_rejection(
                service=self._service_name,
                provider_alias=provider_alias,
                model_alias=model_alias,
                operation=operation,
            )
            raise ai_error("AI_CONCURRENCY_REJECTED", provider_alias, model_alias, operation)
        async with sem:
            yield
