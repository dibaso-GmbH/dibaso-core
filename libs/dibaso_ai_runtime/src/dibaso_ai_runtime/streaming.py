from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import AsyncIterator

from dibaso_common.observability import log_call

from .models import AIStreamChunk
from .telemetry import record_first_token

log = logging.getLogger("dibaso.ai.streaming")


@log_call("monitored_stream")
async def monitored_stream(
    *,
    service: str,
    provider_alias: str,
    model_alias: str,
    operation: str,
    chunks: AsyncIterator[AIStreamChunk],
) -> AsyncIterator[AIStreamChunk]:
    started_at = time.perf_counter()
    first_seen = False
    try:
        async for chunk in chunks:
            if chunk.content and not first_seen:
                first_seen = True
                record_first_token(
                    service=service,
                    provider_alias=provider_alias,
                    model_alias=model_alias,
                    operation=operation,
                    started_at=started_at,
                )
            yield chunk
    except asyncio.CancelledError:
        log.warning(
            "ai_stream_cancelled",
            extra={
                "event": "ai_stream_cancelled",
                "payload": {
                    "provider_alias": provider_alias,
                    "model_alias": model_alias,
                    "operation": operation,
                    "duration_s": round(time.perf_counter() - started_at, 3),
                },
            },
        )
        raise
