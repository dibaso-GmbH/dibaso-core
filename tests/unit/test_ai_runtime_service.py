"""AIRuntimeService resilience: retry, circuit breaker, fallback exhaustion, cancelled streams."""

import asyncio

import pytest
from dibaso_ai_runtime import (
    AIChatMessage,
    AIChatRequest,
    AIRuntimeError,
    AIRuntimeService,
    CircuitPolicy,
    FallbackChain,
    FallbackTarget,
    RetryPolicy,
)
from dibaso_ai_runtime.policy import AIResiliencePolicy

REQUEST = AIChatRequest(
    provider_alias="p", model_alias="m", messages=[AIChatMessage(role="user", content="hi")]
)


class FailingProvider:
    def __init__(self, error: BaseException) -> None:
        self.error = error
        self.calls = 0

    async def chat(self, request):
        self.calls += 1
        raise self.error

    async def stream_chat(self, request):
        raise self.error
        yield


def _service(provider, *, threshold: int = 3, targets=()) -> AIRuntimeService:
    return AIRuntimeService(
        service_name="svc",
        provider_factory=lambda request: provider,
        policy=AIResiliencePolicy(
            retry_policy=RetryPolicy(max_attempts=3, base_delay_seconds=0, jitter=False),
            circuit_policy=CircuitPolicy(failure_threshold=threshold, open_seconds=60),
            fallback_chain=FallbackChain(targets=list(targets)),
        ),
    )


@pytest.mark.parametrize(
    ("error", "calls"),
    [
        (AIRuntimeError("AI_TIMEOUT", "t", retryable=True), 3),
        (AIRuntimeError("AI_BAD_REQUEST", "b"), 1),
        (ValueError("raw"), 3),
    ],
)
async def test_retry_then_circuit(error, calls) -> None:
    provider = FailingProvider(error)
    service = _service(provider, threshold=1)
    with pytest.raises(type(error)):
        await service.chat(REQUEST)
    assert provider.calls == calls
    with pytest.raises((AIRuntimeError, ValueError)) as second:
        await service.chat(REQUEST)
    expected = "AI_CIRCUIT_OPEN" if isinstance(error, AIRuntimeError) else None
    assert getattr(second.value, "code", None) == expected


async def test_fallback_exhausted() -> None:
    primary = AIRuntimeError("AI_UPSTREAM_5XX", "u")
    service = _service(
        FailingProvider(primary),
        targets=[
            FallbackTarget(provider_alias="p", model_alias="m"),
            FallbackTarget(provider_alias="q", model_alias="n"),
        ],
    )
    with pytest.raises(AIRuntimeError) as caught:
        await service.chat(REQUEST)
    assert (caught.value.code, caught.value.__cause__) == ("AI_NO_FALLBACK_AVAILABLE", primary)


async def test_one_deadline_covers_retries_and_fallbacks() -> None:
    seen = []

    class SlowProvider:
        async def chat(self, request):
            seen.append((request.model_alias, request.deadline_ms))
            await asyncio.sleep(0.15)
            raise AIRuntimeError("AI_TIMEOUT", "t", retryable=True)

    service = _service(
        SlowProvider(), targets=[FallbackTarget(provider_alias="q", model_alias="n")]
    )
    with pytest.raises(AIRuntimeError):
        await service.chat(REQUEST.model_copy(update={"deadline_ms": 400}))
    assert [model for model, _ in seen] == ["m", "m", "m"]
    assert seen[-1][1] <= 100


async def test_cancelled_stream_aborts_and_opens_circuit() -> None:
    service = _service(FailingProvider(asyncio.CancelledError()), threshold=1)
    with pytest.raises(AIRuntimeError) as caught:
        [chunk async for chunk in service.stream_chat(REQUEST)]
    assert (caught.value.code, caught.value.operation) == ("AI_STREAM_ABORTED", "chat.stream")
    with pytest.raises(AIRuntimeError) as again:
        [chunk async for chunk in service.stream_chat(REQUEST)]
    assert again.value.code == "AI_CIRCUIT_OPEN"
