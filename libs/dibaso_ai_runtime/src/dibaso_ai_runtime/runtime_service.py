from __future__ import annotations

import asyncio
import logging
from collections.abc import AsyncIterator, Callable

from dibaso_common.observability import log_call

from .circuit import CircuitBreakerRegistry
from .concurrency import ConcurrencyRegistry
from .config import AIRuntimeConfig, load_ai_runtime_config
from .errors import AIRuntimeError, ai_error
from .models import AIChatRequest, AIChatResponse
from .openai_compatible import OpenAICompatibleProvider
from .policy import AIResiliencePolicy
from .retry import retry_async
from .streaming import monitored_stream
from .telemetry import measure_ai_request, record_fallback

log = logging.getLogger("dibaso.ai.service")


class AIRuntimeService:
    def __init__(
        self,
        *,
        service_name: str,
        provider_factory: Callable[[AIChatRequest], object],
        policy: AIResiliencePolicy | None = None,
    ) -> None:
        self.service_name = service_name
        self.provider_factory = provider_factory
        self.policy = policy or AIResiliencePolicy()
        self._circuits = CircuitBreakerRegistry(service_name=service_name)
        self._concurrency = ConcurrencyRegistry(service_name=service_name)

    async def _call_chat_once(self, request: AIChatRequest) -> AIChatResponse:
        if not self._circuits.allow(
            request.provider_alias,
            request.model_alias,
            request.operation,
            half_open_max_trials=self.policy.circuit_policy.half_open_max_trials,
        ):
            raise ai_error(
                "AI_CIRCUIT_OPEN", request.provider_alias, request.model_alias, request.operation
            )

        async def _inner() -> AIChatResponse:
            provider = self.provider_factory(request)
            async with (
                self._concurrency.acquire(
                    request.provider_alias,
                    request.model_alias,
                    request.operation,
                    limit=self.policy.concurrency_policy.limit,
                    mode=self.policy.concurrency_policy.mode,
                ),
                measure_ai_request(
                    service=self.service_name,
                    provider_alias=request.provider_alias,
                    model_alias=request.model_alias,
                    operation=request.operation,
                ),
            ):
                return await provider.chat(request)

        try:
            result = await retry_async(
                _inner,
                policy=self.policy.retry_policy,
                service=self.service_name,
                provider_alias=request.provider_alias,
                model_alias=request.model_alias,
                operation=request.operation,
            )
            assert isinstance(result, AIChatResponse)
            self._circuits.record_success(
                request.provider_alias, request.model_alias, request.operation
            )
            return result
        except AIRuntimeError:
            self._circuits.record_failure(
                request.provider_alias,
                request.model_alias,
                request.operation,
                threshold=self.policy.circuit_policy.failure_threshold,
                open_seconds=self.policy.circuit_policy.open_seconds,
            )
            raise

    @log_call("chat")
    async def chat(self, request: AIChatRequest) -> AIChatResponse:
        try:
            return await self._call_chat_once(request)
        except AIRuntimeError as exc:
            for target in self.policy.fallback_chain.targets:
                if (
                    target.provider_alias == request.provider_alias
                    and target.model_alias == request.model_alias
                ):
                    continue
                fallback_req = request.model_copy(
                    update={
                        "provider_alias": target.provider_alias,
                        "model_alias": target.model_alias,
                    }
                )
                try:
                    result = await self._call_chat_once(fallback_req)
                    log.info(
                        "ai_fallback_used",
                        extra={
                            "event": "ai_fallback_used",
                            "payload": {
                                "from_provider": request.provider_alias,
                                "from_model": request.model_alias,
                                "to_provider": target.provider_alias,
                                "to_model": target.model_alias,
                                "operation": request.operation,
                            },
                        },
                    )
                    record_fallback(
                        service=self.service_name,
                        from_provider=request.provider_alias,
                        from_model=request.model_alias,
                        to_provider=target.provider_alias,
                        to_model=target.model_alias,
                        operation=request.operation,
                    )
                    return result
                except AIRuntimeError:
                    continue
            if self.policy.fallback_chain.targets:
                raise ai_error(
                    "AI_NO_FALLBACK_AVAILABLE",
                    request.provider_alias,
                    request.model_alias,
                    request.operation,
                ) from exc
            raise

    @log_call("stream_chat")
    async def stream_chat(self, request: AIChatRequest) -> AsyncIterator:
        if not self._circuits.allow(
            request.provider_alias,
            request.model_alias,
            "chat.stream",
            half_open_max_trials=self.policy.circuit_policy.half_open_max_trials,
        ):
            raise ai_error(
                "AI_CIRCUIT_OPEN", request.provider_alias, request.model_alias, "chat.stream"
            )
        provider = self.provider_factory(request)
        async with (
            self._concurrency.acquire(
                request.provider_alias,
                request.model_alias,
                "chat.stream",
                limit=self.policy.concurrency_policy.limit,
                mode=self.policy.concurrency_policy.mode,
            ),
            measure_ai_request(
                service=self.service_name,
                provider_alias=request.provider_alias,
                model_alias=request.model_alias,
                operation="chat.stream",
            ),
        ):
            try:
                stream = provider.stream_chat(request)
                async for chunk in monitored_stream(
                    service=self.service_name,
                    provider_alias=request.provider_alias,
                    model_alias=request.model_alias,
                    operation="chat.stream",
                    chunks=stream,
                ):
                    yield chunk
                self._circuits.record_success(
                    request.provider_alias, request.model_alias, "chat.stream"
                )
            except asyncio.CancelledError as exc:
                self._circuits.record_failure(
                    request.provider_alias,
                    request.model_alias,
                    "chat.stream",
                    threshold=self.policy.circuit_policy.failure_threshold,
                    open_seconds=self.policy.circuit_policy.open_seconds,
                )
                raise ai_error(
                    "AI_STREAM_ABORTED", request.provider_alias, request.model_alias, "chat.stream"
                ) from exc
            except AIRuntimeError:
                self._circuits.record_failure(
                    request.provider_alias,
                    request.model_alias,
                    "chat.stream",
                    threshold=self.policy.circuit_policy.failure_threshold,
                    open_seconds=self.policy.circuit_policy.open_seconds,
                )
                raise


def build_default_runtime_service(
    *, service_name: str, config: AIRuntimeConfig | None = None
) -> AIRuntimeService:
    cfg = config or load_ai_runtime_config()

    def _provider_factory(request: AIChatRequest):
        model_name = request.model_alias or cfg.model_alias
        return OpenAICompatibleProvider(
            base_url=cfg.base_url,
            api_key=cfg.api_key,
            model_name=model_name,
            max_connections=cfg.max_connections,
            max_keepalive_connections=cfg.max_keepalive_connections,
            timeout_seconds=cfg.timeout_seconds,
        )

    return AIRuntimeService(
        service_name=service_name,
        provider_factory=_provider_factory,
        policy=AIResiliencePolicy(
            retry_policy=cfg.retry_policy,
            concurrency_policy=cfg.concurrency_policy,
            circuit_policy=cfg.circuit_policy,
            fallback_chain=cfg.fallback_chain,
        ),
    )
