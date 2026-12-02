"""Thin async client for the on-prem vLLM OpenAI-compatible endpoint.

The Enterprise Core mock is itself an emulator of an external SaaS, so
it is exempt from the "all LLM calls go through AIRuntimeService" rule
that applies to caller code (workflows, agent_api, mcp_server). Here we
talk to vLLM directly to keep the mock self-contained.
"""

from __future__ import annotations

import json
import logging
import os
from dataclasses import dataclass

import httpx
from dibaso_common.observability import log_call

log = logging.getLogger("enterprise_core_mock.vllm_rag_client")


@dataclass(slots=True)
class RagResult:
    raw_text: str
    parsed: dict | None
    model: str


class VllmRagClient:
    def __init__(
        self,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
        timeout_seconds: float = 60.0,
    ) -> None:
        self.base_url = (
            base_url or os.getenv("DIBASO_AI_BASE_URL", "http://10.2.12.21:8000/v1")
        ).rstrip("/")
        self.api_key = api_key or os.getenv("DIBASO_AI_API_KEY", "EMPTY")
        self.model = model or os.getenv("DIBASO_AI_MODEL_ALIAS", "default")
        self._timeout = timeout_seconds

    @log_call("complete")
    async def complete(
        self,
        *,
        system: str,
        user: str,
        max_tokens: int = 512,
        temperature: float = 0.0,
    ) -> RagResult:
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError) as exc:
            raise RuntimeError(f"vLLM returned unexpected payload: {data!r}") from exc

        parsed: dict | None = None
        # Try to recover a JSON object even if the model wrapped it in fences.
        snippet = text.strip()
        if snippet.startswith("```"):
            snippet = snippet.strip("`")
            if snippet.lower().startswith("json"):
                snippet = snippet[4:].lstrip()
        # Find the first '{' .. last '}'
        if "{" in snippet and "}" in snippet:
            inner = snippet[snippet.index("{") : snippet.rindex("}") + 1]
            try:
                parsed = json.loads(inner)
            except json.JSONDecodeError:
                parsed = None
        return RagResult(raw_text=text, parsed=parsed, model=self.model)
