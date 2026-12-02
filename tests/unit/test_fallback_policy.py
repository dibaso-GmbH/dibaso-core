import pytest
from dibaso_ai_runtime import AIChatMessage, AIChatRequest, AIRuntimeService
from dibaso_ai_runtime.errors import AIRuntimeError
from dibaso_ai_runtime.models import (
    CircuitPolicy,
    ConcurrencyPolicy,
    FallbackChain,
    FallbackTarget,
    RetryPolicy,
)
from dibaso_ai_runtime.policy import AIResiliencePolicy


class Provider:
    def __init__(self, ok: bool, alias: str, model: str):
        self.ok = ok
        self.alias = alias
        self.model = model

    async def chat(self, request):
        if not self.ok:
            raise AIRuntimeError(
                "AI_UPSTREAM_5XX",
                "boom",
                retryable=False,
                provider_alias=self.alias,
                model_alias=self.model,
                operation=request.operation,
            )
        from dibaso_ai_runtime.models import AIChatResponse, AIUsage

        return AIChatResponse(
            provider_alias=request.provider_alias,
            model_alias=request.model_alias,
            content="ok",
            usage=AIUsage(),
        )


def factory(req):
    if req.model_alias == "primary":
        return Provider(False, req.provider_alias, req.model_alias)
    return Provider(True, req.provider_alias, req.model_alias)


@pytest.mark.asyncio
async def test_fallback_chain_used():
    svc = AIRuntimeService(
        service_name="svc",
        provider_factory=factory,
        policy=AIResiliencePolicy(
            retry_policy=RetryPolicy(
                max_attempts=1, base_delay_seconds=0, max_delay_seconds=0, jitter=False
            ),
            concurrency_policy=ConcurrencyPolicy(limit=1),
            circuit_policy=CircuitPolicy(
                failure_threshold=3, open_seconds=1, half_open_max_trials=1
            ),
            fallback_chain=FallbackChain(
                targets=[FallbackTarget(provider_alias="openai_compat", model_alias="fallback")]
            ),
        ),
    )
    out = await svc.chat(
        AIChatRequest(
            provider_alias="openai_compat",
            model_alias="primary",
            messages=[AIChatMessage(role="user", content="hi")],
        )
    )
    assert out.model_alias == "fallback"
