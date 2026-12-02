from __future__ import annotations

import pytest
from dibaso_ai_runtime import AIChatMessage, AIChatRequest, AIRuntimeService
from dibaso_ai_runtime.testing import provider_from_asgi_app
from dibaso_testkit.vllm_openai_mock import create_vllm_openai_mock_app


@pytest.mark.asyncio
async def test_openai_compatible_provider_from_mock_app() -> None:
    app = create_vllm_openai_mock_app()
    service = AIRuntimeService(
        service_name="test-service",
        provider_factory=lambda req: provider_from_asgi_app(
            app=app, api_key="test-key", model_name=req.model_alias
        ),
    )
    response = await service.chat(
        AIChatRequest(
            provider_alias="openai_compat",
            model_alias="mock-model",
            messages=[AIChatMessage(role="user", content="hello")],
            deadline_ms=1000,
        )
    )
    assert response.content == "mock:hello"
    assert response.usage.total_tokens == 15
