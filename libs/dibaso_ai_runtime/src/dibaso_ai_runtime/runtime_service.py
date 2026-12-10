"""AIRuntimeService: the one entry for LLM calls (circuit, concurrency, retry, fallback, stream)."""

import asyncio
import logging
import time
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

from dibaso_common.observability import (
    log_call,
    record_ai_fallback,
    record_ai_first_token,
    record_ai_request,
    start_named_span,
    update_request_context,
)

from .circuit import CircuitBreakerRegistry
from .concurrency import ConcurrencyRegistry
from .config import AIRuntimeConfig, load_ai_runtime_config
from .deadlines import Deadline
from .errors import AIRuntimeError, ai_error
from .models import AIChatRequest, AIChatResponse, AIStreamChunk
from .openai_compatible import OpenAICompatibleProvider
from .policy import AIResiliencePolicy
from .retry import retry_async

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

    def _admit(self, request: AIChatRequest, operation: str) -> None:
        if not self._circuits.allow(
            request.provider_alias,
            request.model_alias,
            operation,
            half_open_max_trials=self.policy.circuit_policy.half_open_max_trials,
        ):
            raise ai_error(
                "AI_CIRCUIT_OPEN", request.provider_alias, request.model_alias, operation
            )

    def _record_failure(self, request: AIChatRequest, operation: str) -> None:
        self._circuits.record_failure(
            request.provider_alias,
            request.model_alias,
            operation,
            threshold=self.policy.circuit_policy.failure_threshold,
            open_seconds=self.policy.circuit_policy.open_seconds,
        )

    @asynccontextmanager
    async def _metered_slot(self, request: AIChatRequest, operation: str):
        labels = {
            "provider_alias": request.provider_alias,
            "model_alias": request.model_alias,
            "operation": operation,
        }
        async with self._concurrency.acquire(
            request.provider_alias,
            request.model_alias,
            operation,
            limit=self.policy.concurrency_policy.limit,
            mode=self.policy.concurrency_policy.mode,
        ):
            started = time.perf_counter()
            status = "ok"
            tokens: dict = {}
            update_request_context(
                ai_provider_alias=request.provider_alias,
                ai_model_alias=request.model_alias,
                ai_operation=operation,
            )
            with start_named_span(
                "ai.request", attributes={f"ai.{key}": value for key, value in labels.items()}
            ):
                try:
                    yield tokens
                except Exception:
                    status = "error"
                    raise
                finally:
                    record_ai_request(
                        service=self.service_name,
                        **labels,
                        status=status,
                        duration_seconds=time.perf_counter() - started,
                        **tokens,
                    )

    async def _call_chat_once(self, request: AIChatRequest, deadline: Deadline) -> AIChatResponse:
        deadline.ensure_remaining(
            provider_alias=request.provider_alias,
            model_alias=request.model_alias,
            operation=request.operation,
            minimum_seconds=0.05,
        )
        self._admit(request, request.operation)

        async def attempt() -> AIChatResponse:
            provider = self.provider_factory(request)
            async with self._metered_slot(request, request.operation) as tokens:
                response = await provider.chat(
                    request.model_copy(
                        update={"deadline_ms": int(deadline.remaining_seconds() * 1000)}
                    )
                )
                tokens.update(response.usage.model_dump(exclude={"total_tokens"}))
                return response

        try:
            result = await retry_async(
                attempt,
                policy=self.policy.retry_policy,
                service=self.service_name,
                provider_alias=request.provider_alias,
                model_alias=request.model_alias,
                operation=request.operation,
            )
        except AIRuntimeError:
            self._record_failure(request, request.operation)
            raise
        self._circuits.record_success(
            request.provider_alias, request.model_alias, request.operation
        )
        return result

    @log_call("chat")
    async def chat(self, request: AIChatRequest) -> AIChatResponse:
        deadline = Deadline(total_ms=request.deadline_ms)
        try:
            return await self._call_chat_once(request, deadline)
        except AIRuntimeError as exc:
            targets = self.policy.fallback_chain.targets
            for target in targets:
                if (target.provider_alias, target.model_alias) == (
                    request.provider_alias,
                    request.model_alias,
                ):
                    continue
                try:
                    result = await self._call_chat_once(
                        request.model_copy(
                            update={
                                "provider_alias": target.provider_alias,
                                "model_alias": target.model_alias,
                            }
                        ),
                        deadline,
                    )
                except AIRuntimeError:
                    continue
                fallback = {
                    "from_provider": request.provider_alias,
                    "from_model": request.model_alias,
                    "to_provider": target.provider_alias,
                    "to_model": target.model_alias,
                    "operation": request.operation,
                }
                log.info(
                    "ai_fallback_used", extra={"event": "ai_fallback_used", "payload": fallback}
                )
                record_ai_fallback(service=self.service_name, **fallback)
                return result
            if targets:
                raise ai_error(
                    "AI_NO_FALLBACK_AVAILABLE",
                    request.provider_alias,
                    request.model_alias,
                    request.operation,
                ) from exc
            raise

    async def stream_chat(self, request: AIChatRequest) -> AsyncIterator[AIStreamChunk]:
        operation = "chat.stream"
        self._admit(request, operation)
        provider = self.provider_factory(request)
        async with self._metered_slot(request, operation) as tokens:
            started = time.perf_counter()
            first_seen = False
            try:
                async for chunk in provider.stream_chat(request):
                    if chunk.usage:
                        tokens.update(chunk.usage.model_dump(exclude={"total_tokens"}))
                    if chunk.content and not first_seen:
                        first_seen = True
                        record_ai_first_token(
                            service=self.service_name,
                            provider_alias=request.provider_alias,
                            model_alias=request.model_alias,
                            operation=operation,
                            duration_seconds=max(0.0, time.perf_counter() - started),
                        )
                    yield chunk
                self._circuits.record_success(
                    request.provider_alias, request.model_alias, operation
                )
            except asyncio.CancelledError as exc:
                log.warning(
                    "ai_stream_cancelled",
                    extra={
                        "event": "ai_stream_cancelled",
                        "payload": {
                            "provider_alias": request.provider_alias,
                            "model_alias": request.model_alias,
                            "operation": operation,
                            "duration_s": round(time.perf_counter() - started, 3),
                        },
                    },
                )
                self._record_failure(request, operation)
                raise ai_error(
                    "AI_STREAM_ABORTED", request.provider_alias, request.model_alias, operation
                ) from exc
            except AIRuntimeError:
                self._record_failure(request, operation)
                raise


def build_default_runtime_service(
    *, service_name: str, config: AIRuntimeConfig | None = None
) -> AIRuntimeService:
    cfg = config or load_ai_runtime_config()
    return AIRuntimeService(
        service_name=service_name,
        provider_factory=lambda request: OpenAICompatibleProvider(
            base_url=cfg.base_url,
            api_key=cfg.api_key,
            model_name=request.model_alias or cfg.model_alias,
            max_connections=cfg.max_connections,
            max_keepalive_connections=cfg.max_keepalive_connections,
            timeout_seconds=cfg.timeout_seconds,
        ),
        policy=AIResiliencePolicy(
            retry_policy=cfg.retry_policy,
            concurrency_policy=cfg.concurrency_policy,
            circuit_policy=cfg.circuit_policy,
            fallback_chain=cfg.fallback_chain,
        ),
    )
