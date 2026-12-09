"""Jittered exponential backoff; an AIRuntimeError is retried only when it is retryable."""

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable

from dibaso_common.observability import log_call, record_ai_retry, start_named_span

from .errors import AIRuntimeError
from .models import RetryPolicy

log = logging.getLogger("dibaso.ai.retry")
_jitter = random.SystemRandom()


def _backoff(policy: RetryPolicy, idx: int) -> float:
    delay = min(policy.max_delay_seconds, policy.base_delay_seconds * (2**idx))
    return delay * (0.5 + _jitter.random()) if policy.jitter else delay


@log_call("retry_async")
async def retry_async[T](
    fn: Callable[[], Awaitable[T]],
    *,
    policy: RetryPolicy,
    service: str,
    provider_alias: str,
    model_alias: str,
    operation: str,
) -> T:
    for idx in range(policy.max_attempts):
        try:
            return await fn()
        except AIRuntimeError as exc:
            if not exc.retryable or idx + 1 >= policy.max_attempts:
                raise
            record_ai_retry(
                service=service,
                provider_alias=provider_alias,
                model_alias=model_alias,
                operation=operation,
            )
            delay = _backoff(policy, idx)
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
        except Exception:
            if idx + 1 >= policy.max_attempts:
                raise
            await asyncio.sleep(_backoff(policy, idx))
