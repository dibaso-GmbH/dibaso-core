from __future__ import annotations

import hashlib
import time
from contextlib import asynccontextmanager

from dibaso_common.observability import (
    log_call,
    record_ai_fallback,
    record_ai_first_token,
    record_ai_request,
    start_named_span,
    update_request_context,
)


def payload_hash(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@asynccontextmanager
@log_call("measure_ai_request")
async def measure_ai_request(
    *, service: str, provider_alias: str, model_alias: str, operation: str
):
    started = time.perf_counter()
    status = "ok"
    prompt_tokens = None
    completion_tokens = None
    update_request_context(
        ai_provider_alias=provider_alias, ai_model_alias=model_alias, ai_operation=operation
    )
    with start_named_span(
        "ai.request",
        attributes={
            "ai.provider_alias": provider_alias,
            "ai.model_alias": model_alias,
            "ai.operation": operation,
        },
    ):
        try:
            yield {"started_at": started}
        except Exception:
            status = "error"
            raise
        finally:
            duration = time.perf_counter() - started
            record_ai_request(
                service=service,
                provider_alias=provider_alias,
                model_alias=model_alias,
                operation=operation,
                status=status,
                duration_seconds=duration,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
            )


def record_first_token(
    *, service: str, provider_alias: str, model_alias: str, operation: str, started_at: float
) -> None:
    record_ai_first_token(
        service=service,
        provider_alias=provider_alias,
        model_alias=model_alias,
        operation=operation,
        duration_seconds=max(0.0, time.perf_counter() - started_at),
    )


def record_fallback(
    *,
    service: str,
    from_provider: str,
    from_model: str,
    to_provider: str,
    to_model: str,
    operation: str,
) -> None:
    record_ai_fallback(
        service=service,
        from_provider=from_provider,
        from_model=from_model,
        to_provider=to_provider,
        to_model=to_model,
        operation=operation,
    )
