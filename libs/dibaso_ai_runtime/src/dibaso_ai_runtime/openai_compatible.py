"""OpenAI-compatible chat and streaming over httpx; upstream failures become AI error codes."""

import hashlib
import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from dibaso_common.observability import log_call

from .deadlines import Deadline
from .errors import AIRuntimeError, ai_error
from .models import AIChatRequest, AIChatResponse, AIStreamChunk, AIToolCall, AIUsage
from .provider_base import AIProvider

_CLIENT_ERRORS = {401: "AI_AUTH_FAILED", 403: "AI_AUTH_FAILED", 429: "AI_RATE_LIMITED"}


def _error(code: str, request: AIChatRequest, message: str = "") -> AIRuntimeError:
    return ai_error(code, request.provider_alias, request.model_alias, request.operation, message)


def _raise_for_status(status: int, request: AIChatRequest) -> None:
    if status >= 500:
        raise _error("AI_UPSTREAM_5XX", request)
    if status in _CLIENT_ERRORS:
        raise _error(_CLIENT_ERRORS[status], request)
    if status >= 400:
        raise _error("AI_BAD_REQUEST", request, f"AI provider client error ({status}).")


class OpenAICompatibleProvider(AIProvider):
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model_name: str,
        client: httpx.AsyncClient | None = None,
        max_connections: int = 20,
        max_keepalive_connections: int = 10,
        timeout_seconds: float = 10.0,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._headers = {"Authorization": f"Bearer {api_key}"}
        self._model_name = model_name
        self._client = client
        self._limits = httpx.Limits(
            max_connections=max_connections, max_keepalive_connections=max_keepalive_connections
        )
        self._timeout_seconds = timeout_seconds

    @asynccontextmanager
    async def _session(self, request: AIChatRequest, deadline: Deadline):
        client = self._client or httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(
                min(self._timeout_seconds, max(0.1, deadline.remaining_seconds()))
            ),
            limits=self._limits,
        )
        try:
            yield client
        except httpx.TimeoutException as exc:
            raise _error("AI_TIMEOUT", request) from exc
        except httpx.TransportError as exc:
            raise _error("AI_UPSTREAM_TRANSPORT", request) from exc
        finally:
            if client is not self._client:
                await client.aclose()

    @log_call("chat")
    async def chat(self, request: AIChatRequest) -> AIChatResponse:
        deadline = Deadline(total_ms=request.deadline_ms)
        payload = {
            "model": self._model_name,
            "messages": [m.model_dump(exclude_none=True) for m in request.messages],
        }
        if request.max_tokens is not None:
            payload["max_tokens"] = request.max_tokens
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.tools is not None:
            payload["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.input_schema or {"type": "object", "properties": {}},
                        **({"strict": True} if tool.strict else {}),
                    },
                }
                for tool in request.tools
            ]
            choice = request.tool_choice
            if isinstance(choice, dict) and choice.get("name"):
                choice = {"type": "function", "function": {"name": choice["name"]}}
            if choice is not None:
                payload["tool_choice"] = choice
        deadline.ensure_remaining(
            provider_alias=request.provider_alias,
            model_alias=request.model_alias,
            operation=request.operation,
            minimum_seconds=0.05,
        )
        async with self._session(request, deadline) as client:
            response = await client.post(
                "chat/completions",
                headers=self._headers,
                json=payload,
                timeout=max(0.1, deadline.remaining_seconds()),
            )
            _raise_for_status(response.status_code, request)
            body = response.json()
        try:
            message = body["choices"][0]["message"]
            content = message.get("content") or ""
        except Exception as exc:
            raise _error("AI_RESPONSE_VALIDATION_FAILED", request) from exc
        usage = body.get("usage") or {}
        return AIChatResponse(
            provider_alias=request.provider_alias,
            model_alias=request.model_alias,
            operation=request.operation,
            content=content,
            usage=AIUsage(
                prompt_tokens=usage.get("prompt_tokens"),
                completion_tokens=usage.get("completion_tokens"),
                total_tokens=usage.get("total_tokens"),
            ),
            raw_response_hash=hashlib.sha256(response.content).hexdigest(),
            upstream_request_id=response.headers.get("x-request-id")
            or response.headers.get("openai-request-id"),
            tool_calls=[
                AIToolCall(
                    id=call.get("id") or fn.get("name") or "",
                    name=fn.get("name") or "",
                    arguments_json=fn.get("arguments") or "{}",
                )
                for call in message.get("tool_calls") or []
                for fn in [call.get("function") or {}]
            ]
            or None,
            finish_reason=body["choices"][0].get("finish_reason"),
        )

    async def stream_chat(self, request: AIChatRequest) -> AsyncIterator[AIStreamChunk]:
        deadline = Deadline(total_ms=request.deadline_ms)
        payload = {
            "model": self._model_name,
            "messages": [m.model_dump() for m in request.messages],
            "stream": True,
        }
        first = True
        async with self._session(request, deadline) as client:
            try:
                async with client.stream(
                    "POST",
                    "chat/completions",
                    headers=self._headers,
                    json=payload,
                    timeout=max(0.1, deadline.remaining_seconds()),
                ) as response:
                    _raise_for_status(response.status_code, request)
                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        line = line.removeprefix("data: ")
                        if line.strip() == "[DONE]":
                            yield AIStreamChunk(done=True)
                            break
                        delta = json.loads(line)["choices"][0]["delta"].get("content", "")
                        yield AIStreamChunk(content=delta, first_token=first and bool(delta))
                        first = False
            except AIRuntimeError, httpx.TransportError:
                raise
            except Exception as exc:
                raise _error("AI_STREAM_ABORTED", request) from exc
