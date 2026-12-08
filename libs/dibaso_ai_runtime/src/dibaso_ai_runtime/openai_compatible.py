from __future__ import annotations

import hashlib
import json
from collections.abc import AsyncIterator

import httpx
from dibaso_common.observability import log_call

from .deadlines import deadline_from_request
from .errors import AIRuntimeError, ai_error
from .models import AIChatRequest, AIChatResponse, AIStreamChunk, AIToolCall, AIToolSpec, AIUsage
from .provider_base import AIProvider


def _serialise_tool(tool: AIToolSpec) -> dict:
    function: dict = {
        "name": tool.name,
        "description": tool.description,
        "parameters": tool.input_schema or {"type": "object", "properties": {}},
    }
    if tool.strict:
        function["strict"] = True
    return {"type": "function", "function": function}


def _serialise_tool_choice(choice: str | dict) -> object:
    if isinstance(choice, dict):
        name = choice.get("name")
        if name:
            return {"type": "function", "function": {"name": name}}
        return choice
    return choice


def _parse_tool_calls(message: dict) -> list[AIToolCall] | None:
    raw = message.get("tool_calls")
    if not raw:
        return None
    calls: list[AIToolCall] = []
    for entry in raw:
        fn = entry.get("function") or {}
        calls.append(
            AIToolCall(
                id=entry.get("id") or fn.get("name") or "",
                name=fn.get("name") or "",
                arguments_json=fn.get("arguments") or "{}",
            )
        )
    return calls or None


def build_http_client(
    *,
    base_url: str,
    timeout_seconds: float,
    max_connections: int,
    max_keepalive_connections: int,
    transport: httpx.AsyncBaseTransport | None = None,
) -> httpx.AsyncClient:
    limits = httpx.Limits(
        max_connections=max_connections, max_keepalive_connections=max_keepalive_connections
    )
    timeout = httpx.Timeout(timeout_seconds)
    return httpx.AsyncClient(base_url=base_url, timeout=timeout, limits=limits, transport=transport)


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
        self._api_key = api_key
        self._model_name = model_name
        self._client = client
        self._max_connections = max_connections
        self._max_keepalive_connections = max_keepalive_connections
        self._timeout_seconds = timeout_seconds

    @log_call("chat")
    async def chat(self, request: AIChatRequest) -> AIChatResponse:
        deadline = deadline_from_request(request.deadline_ms)
        payload = {
            "model": self._model_name,
            "messages": [m.model_dump(exclude_none=True) for m in request.messages],
        }
        if request.max_tokens is not None:
            payload["max_tokens"] = request.max_tokens
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.tools is not None:
            payload["tools"] = [_serialise_tool(t) for t in request.tools]
            if request.tool_choice is not None:
                payload["tool_choice"] = _serialise_tool_choice(request.tool_choice)
        deadline.ensure_remaining(
            provider_alias=request.provider_alias,
            model_alias=request.model_alias,
            operation=request.operation,
            minimum_seconds=0.05,
        )
        close_client = False
        client = self._client
        if client is None:
            client = build_http_client(
                base_url=self._base_url,
                timeout_seconds=min(self._timeout_seconds, max(0.1, deadline.remaining_seconds())),
                max_connections=self._max_connections,
                max_keepalive_connections=self._max_keepalive_connections,
            )
            close_client = True
        try:
            response = await client.post(
                "chat/completions",
                headers={"Authorization": f"Bearer {self._api_key}"},
                json=payload,
                timeout=max(0.1, deadline.remaining_seconds()),
            )
            upstream_request_id = response.headers.get("x-request-id") or response.headers.get(
                "openai-request-id"
            )
            if response.status_code >= 500:
                raise ai_error(
                    "AI_UPSTREAM_5XX",
                    request.provider_alias,
                    request.model_alias,
                    request.operation,
                )
            if response.status_code == 429:
                raise ai_error(
                    "AI_RATE_LIMITED",
                    request.provider_alias,
                    request.model_alias,
                    request.operation,
                )
            if response.status_code in (401, 403):
                raise ai_error(
                    "AI_AUTH_FAILED", request.provider_alias, request.model_alias, request.operation
                )
            if response.status_code >= 400:
                raise ai_error(
                    "AI_BAD_REQUEST",
                    request.provider_alias,
                    request.model_alias,
                    request.operation,
                    f"AI provider client error ({response.status_code}).",
                )
            body = response.json()
            try:
                message = body["choices"][0]["message"]
                content = message.get("content") or ""
            except Exception as exc:
                raise ai_error(
                    "AI_RESPONSE_VALIDATION_FAILED",
                    request.provider_alias,
                    request.model_alias,
                    request.operation,
                ) from exc
            tool_calls = _parse_tool_calls(message)
            finish_reason = body["choices"][0].get("finish_reason")
            usage_raw = body.get("usage") or {}
            raw_hash = hashlib.sha256(response.content).hexdigest()
            return AIChatResponse(
                provider_alias=request.provider_alias,
                model_alias=request.model_alias,
                operation=request.operation,
                content=content,
                usage=AIUsage(
                    prompt_tokens=usage_raw.get("prompt_tokens"),
                    completion_tokens=usage_raw.get("completion_tokens"),
                    total_tokens=usage_raw.get("total_tokens"),
                ),
                raw_response_hash=raw_hash,
                upstream_request_id=upstream_request_id,
                tool_calls=tool_calls,
                finish_reason=finish_reason,
            )
        except httpx.TimeoutException as exc:
            raise ai_error(
                "AI_TIMEOUT", request.provider_alias, request.model_alias, request.operation
            ) from exc
        except httpx.TransportError as exc:
            raise AIRuntimeError(
                "AI_UPSTREAM_TRANSPORT",
                "AI provider transport error.",
                retryable=True,
                provider_alias=request.provider_alias,
                model_alias=request.model_alias,
                operation=request.operation,
            ) from exc
        finally:
            if close_client:
                await client.aclose()

    @log_call("stream_chat")
    async def stream_chat(self, request: AIChatRequest) -> AsyncIterator[AIStreamChunk]:
        deadline = deadline_from_request(request.deadline_ms)
        payload = {
            "model": self._model_name,
            "messages": [m.model_dump() for m in request.messages],
            "stream": True,
        }
        close_client = False
        client = self._client
        if client is None:
            client = build_http_client(
                base_url=self._base_url,
                timeout_seconds=min(self._timeout_seconds, max(0.1, deadline.remaining_seconds())),
                max_connections=self._max_connections,
                max_keepalive_connections=self._max_keepalive_connections,
            )
            close_client = True
        first = True
        try:
            async with client.stream(
                "POST",
                "chat/completions",
                headers={"Authorization": f"Bearer {self._api_key}"},
                json=payload,
                timeout=max(0.1, deadline.remaining_seconds()),
            ) as response:
                if response.status_code >= 500:
                    raise ai_error(
                        "AI_UPSTREAM_5XX",
                        request.provider_alias,
                        request.model_alias,
                        request.operation,
                    )
                if response.status_code == 429:
                    raise ai_error(
                        "AI_RATE_LIMITED",
                        request.provider_alias,
                        request.model_alias,
                        request.operation,
                    )
                if response.status_code in (401, 403):
                    raise ai_error(
                        "AI_AUTH_FAILED",
                        request.provider_alias,
                        request.model_alias,
                        request.operation,
                    )
                if response.status_code >= 400:
                    raise ai_error(
                        "AI_BAD_REQUEST",
                        request.provider_alias,
                        request.model_alias,
                        request.operation,
                        f"AI provider client error ({response.status_code}).",
                    )
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    if line.startswith("data: "):
                        line = line[6:]
                    if line.strip() == "[DONE]":
                        yield AIStreamChunk(content="", done=True, first_token=False)
                        break
                    try:
                        body = json.loads(line)
                        delta = body["choices"][0]["delta"].get("content", "")
                    except Exception as exc:
                        raise ai_error(
                            "AI_STREAM_ABORTED",
                            request.provider_alias,
                            request.model_alias,
                            request.operation,
                        ) from exc
                    yield AIStreamChunk(
                        content=delta, done=False, first_token=first and bool(delta)
                    )
                    first = False
        except httpx.TimeoutException as exc:
            raise ai_error(
                "AI_TIMEOUT", request.provider_alias, request.model_alias, request.operation
            ) from exc
        except httpx.TransportError as exc:
            raise AIRuntimeError(
                "AI_UPSTREAM_TRANSPORT",
                "AI provider transport error.",
                retryable=True,
                provider_alias=request.provider_alias,
                model_alias=request.model_alias,
                operation=request.operation,
            ) from exc
        except AIRuntimeError:
            raise
        except Exception as exc:
            raise ai_error(
                "AI_STREAM_ABORTED", request.provider_alias, request.model_alias, request.operation
            ) from exc
        finally:
            if close_client:
                await client.aclose()
