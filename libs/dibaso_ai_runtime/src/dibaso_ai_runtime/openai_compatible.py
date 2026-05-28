from __future__ import annotations
from dibaso_common.observability import log_call

import hashlib
import json
from collections.abc import AsyncIterator

import httpx

from .deadlines import deadline_from_request
from .errors import (
    AIRuntimeError,
    ai_auth_failed,
    ai_bad_request,
    ai_rate_limited,
    ai_response_validation_failed,
    ai_stream_aborted,
    ai_timeout,
    ai_upstream_5xx,
)
from .models import AIChatRequest, AIChatResponse, AIStreamChunk, AIUsage
from .provider_base import AIProvider


def build_http_client(*, base_url: str, timeout_seconds: float, max_connections: int, max_keepalive_connections: int, transport: httpx.AsyncBaseTransport | None = None) -> httpx.AsyncClient:
    limits = httpx.Limits(max_connections=max_connections, max_keepalive_connections=max_keepalive_connections)
    timeout = httpx.Timeout(timeout_seconds)
    return httpx.AsyncClient(base_url=base_url, timeout=timeout, limits=limits, transport=transport)


class OpenAICompatibleProvider(AIProvider):
    def __init__(self, *, base_url: str, api_key: str, model_name: str, client: httpx.AsyncClient | None = None, max_connections: int = 20, max_keepalive_connections: int = 10, timeout_seconds: float = 10.0) -> None:
        self._base_url = base_url.rstrip('/')
        self._api_key = api_key
        self._model_name = model_name
        self._client = client
        self._max_connections = max_connections
        self._max_keepalive_connections = max_keepalive_connections
        self._timeout_seconds = timeout_seconds

    @log_call("chat")
    async def chat(self, request: AIChatRequest) -> AIChatResponse:
        deadline = deadline_from_request(request.deadline_ms)
        payload = {'model': self._model_name, 'messages': [m.model_dump() for m in request.messages]}
        if request.max_tokens is not None:
            payload['max_tokens'] = request.max_tokens
        if request.temperature is not None:
            payload['temperature'] = request.temperature
        deadline.ensure_remaining(provider_alias=request.provider_alias, model_alias=request.model_alias, operation=request.operation, minimum_seconds=0.05)
        close_client = False
        client = self._client
        if client is None:
            client = build_http_client(base_url=self._base_url, timeout_seconds=min(self._timeout_seconds, max(0.1, deadline.remaining_seconds())), max_connections=self._max_connections, max_keepalive_connections=self._max_keepalive_connections)
            close_client = True
        try:
            response = await client.post('chat/completions', headers={'Authorization': f'Bearer {self._api_key}'}, json=payload, timeout=max(0.1, deadline.remaining_seconds()))
            upstream_request_id = response.headers.get('x-request-id') or response.headers.get('openai-request-id')
            if response.status_code >= 500:
                raise ai_upstream_5xx(request.provider_alias, request.model_alias, request.operation)
            if response.status_code == 429:
                raise ai_rate_limited(request.provider_alias, request.model_alias, request.operation)
            if response.status_code in (401, 403):
                raise ai_auth_failed(request.provider_alias, request.model_alias, request.operation)
            if response.status_code >= 400:
                raise ai_bad_request(request.provider_alias, request.model_alias, request.operation, f'AI provider client error ({response.status_code}).')
            body = response.json()
            try:
                content = body['choices'][0]['message']['content']
            except Exception as exc:
                raise ai_response_validation_failed(request.provider_alias, request.model_alias, request.operation) from exc
            usage_raw = body.get('usage') or {}
            raw_hash = hashlib.sha256(response.content).hexdigest()
            return AIChatResponse(
                provider_alias=request.provider_alias,
                model_alias=request.model_alias,
                operation=request.operation,
                content=content,
                usage=AIUsage(
                    prompt_tokens=usage_raw.get('prompt_tokens'),
                    completion_tokens=usage_raw.get('completion_tokens'),
                    total_tokens=usage_raw.get('total_tokens'),
                ),
                raw_response_hash=raw_hash,
                upstream_request_id=upstream_request_id,
            )
        except httpx.TimeoutException as exc:
            raise ai_timeout(request.provider_alias, request.model_alias, request.operation) from exc
        except httpx.TransportError as exc:
            raise AIRuntimeError('AI_UPSTREAM_TRANSPORT', 'AI provider transport error.', retryable=True, provider_alias=request.provider_alias, model_alias=request.model_alias, operation=request.operation) from exc
        finally:
            if close_client:
                await client.aclose()

    @log_call("stream_chat")
    async def stream_chat(self, request: AIChatRequest) -> AsyncIterator[AIStreamChunk]:
        deadline = deadline_from_request(request.deadline_ms)
        payload = {'model': self._model_name, 'messages': [m.model_dump() for m in request.messages], 'stream': True}
        close_client = False
        client = self._client
        if client is None:
            client = build_http_client(base_url=self._base_url, timeout_seconds=min(self._timeout_seconds, max(0.1, deadline.remaining_seconds())), max_connections=self._max_connections, max_keepalive_connections=self._max_keepalive_connections)
            close_client = True
        first = True
        try:
            async with client.stream('POST', 'chat/completions', headers={'Authorization': f'Bearer {self._api_key}'}, json=payload, timeout=max(0.1, deadline.remaining_seconds())) as response:
                if response.status_code >= 500:
                    raise ai_upstream_5xx(request.provider_alias, request.model_alias, request.operation)
                if response.status_code == 429:
                    raise ai_rate_limited(request.provider_alias, request.model_alias, request.operation)
                if response.status_code in (401, 403):
                    raise ai_auth_failed(request.provider_alias, request.model_alias, request.operation)
                if response.status_code >= 400:
                    raise ai_bad_request(request.provider_alias, request.model_alias, request.operation, f'AI provider client error ({response.status_code}).')
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    if line.startswith('data: '):
                        line = line[6:]
                    if line.strip() == '[DONE]':
                        yield AIStreamChunk(content='', done=True, first_token=False)
                        break
                    try:
                        body = json.loads(line)
                        delta = body['choices'][0]['delta'].get('content', '')
                    except Exception as exc:
                        raise ai_stream_aborted(request.provider_alias, request.model_alias, request.operation) from exc
                    yield AIStreamChunk(content=delta, done=False, first_token=first and bool(delta))
                    first = False
        except httpx.TimeoutException as exc:
            raise ai_timeout(request.provider_alias, request.model_alias, request.operation) from exc
        except httpx.TransportError as exc:
            raise AIRuntimeError('AI_UPSTREAM_TRANSPORT', 'AI provider transport error.', retryable=True, provider_alias=request.provider_alias, model_alias=request.model_alias, operation=request.operation) from exc
        except AIRuntimeError:
            raise
        except Exception as exc:
            raise ai_stream_aborted(request.provider_alias, request.model_alias, request.operation) from exc
        finally:
            if close_client:
                await client.aclose()
