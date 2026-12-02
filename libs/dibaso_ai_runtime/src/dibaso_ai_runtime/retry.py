from __future__ import annotations

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable

from dibaso_common.observability import log_call, record_ai_retry, start_named_span

from .errors import AIRuntimeError
from .models import RetryPolicy

log = logging.getLogger("dibaso.ai.retry")


@log_call("retry_async")
async def retry_async(
    fn: Callable[[], Awaitable[object]],
    *,
    policy: RetryPolicy,
    service: str,
    provider_alias: str,
    model_alias: str,
    operation: str,
    deadline_remaining: Callable[[], float] | None = None,
) -> object:
    last_exc: Exception | None = None
    for idx in range(policy.max_attempts):
        try:
            return await fn()
        except AIRuntimeError as exc:
            last_exc = exc
            if not exc.retryable or idx + 1 >= policy.max_attempts:
                raise
            record_ai_retry(
                service=service,
                provider_alias=provider_alias,
                model_alias=model_alias,
                operation=operation,
            )
            delay = min(policy.max_delay_seconds, policy.base_delay_seconds * (2**idx))
            if policy.jitter:
                delay = delay * (0.5 + random.random())
            if deadline_remaining is not None and deadline_remaining() <= delay:
                raise
            log.info(
                "ai_retry_attempt",
                extra={
                    "event": "ai_retry_attempt",
                    "payload": {
                        "attempt": idx + 1,
                        "max_attempts": policy.max_attempts,
                        "delay_s": round(delay, 3),
                        "provider_alias": provider_alias,
                        "model_alias": model_alias,
                        "error_code": exc.code,
                    },
                },
            )
            with start_named_span(
                "ai.retry_wait",
                attributes={"ai.retry.attempt": idx + 1, "ai.retry.delay_s": round(delay, 3)},
            ):
                await asyncio.sleep(delay)
        except Exception as exc:  # pragma: no cover
            last_exc = exc
            if idx + 1 >= policy.max_attempts:
                raise
            delay = min(policy.max_delay_seconds, policy.base_delay_seconds * (2**idx))
            if policy.jitter:
                delay = delay * (0.5 + random.random())
            if deadline_remaining is not None and deadline_remaining() <= delay:
                raise
            await asyncio.sleep(delay)
    if last_exc:
        raise last_exc
    raise RuntimeError("retry_async exhausted without result")
