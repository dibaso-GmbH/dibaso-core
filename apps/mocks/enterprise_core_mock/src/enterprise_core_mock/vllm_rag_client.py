"""Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

The Enterprise Core mock is itself an emulator of an external SaaS, so
it is exempt from the "all LLM calls go through AIRuntimeService" rule
that applies to caller code (workflows, agent_api, mcp_server). Here we
talk to vLLM directly to keep the mock self-contained.
"""

import json
import logging
import os
from contextlib import suppress
from dataclasses import dataclass

import httpx
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call

log = logging.getLogger("enterprise_core_mock.vllm_rag_client")


@dataclass(slots=True)
class RagResult:
    raw_text: str
    parsed: dict | None
    model: str


@log_call("complete")
async def complete(*, system: str, user: str, max_tokens: int, temperature: float) -> RagResult:
    """Chat completion; the outermost `{...}` of the reply is parsed as JSON when it is valid."""
    base_url = os.getenv("DIBASO_AI_BASE_URL", "http://10.2.12.21:8000/v1").rstrip("/")
    model = os.getenv("DIBASO_AI_MODEL_ALIAS", "default")
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                f"{base_url}/chat/completions",
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "max_tokens": max_tokens,
                    "temperature": temperature,
                },
                headers={"Authorization": f"Bearer {os.getenv('DIBASO_AI_API_KEY', 'EMPTY')}"},
            )
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"]["content"]
    except (httpx.HTTPError, KeyError, IndexError) as exc:
        log.warning(
            "rag_vllm_failed", extra={"event": "rag_vllm_failed", "payload": {"error": str(exc)}}
        )
        raise AppError(
            "EC_SERVICE_UNAVAILABLE",
            meta={"detail": "vllm_unreachable", "provider_error": str(exc)[:200]},
        ) from exc
    parsed = None
    with suppress(json.JSONDecodeError):
        parsed = json.loads(text[text.find("{") : text.rfind("}") + 1])
    return RagResult(raw_text=text, parsed=parsed, model=model)
