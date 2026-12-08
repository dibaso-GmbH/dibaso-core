import httpx
import pytest
from dibaso_ai_runtime import AIChatMessage, AIChatRequest, AIRuntimeError, AIRuntimeService
from dibaso_ai_runtime.openai_compatible import OpenAICompatibleProvider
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


REQUEST = AIChatRequest(
    provider_alias="p", model_alias="m", messages=[AIChatMessage(role="user", content="hi")]
)


def _provider(outcome: Exception | tuple[int, str]) -> OpenAICompatibleProvider:
    def handler(request: httpx.Request) -> httpx.Response:
        if isinstance(outcome, Exception):
            raise outcome
        return httpx.Response(outcome[0], text=outcome[1])

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), base_url="http://t")
    return OpenAICompatibleProvider(base_url="http://t", api_key="k", model_name="m", client=client)


async def _call(provider: OpenAICompatibleProvider, stream: bool) -> None:
    if stream:
        [chunk async for chunk in provider.stream_chat(REQUEST)]
    else:
        await provider.chat(REQUEST)


@pytest.mark.parametrize("stream", [False, True])
@pytest.mark.parametrize(
    ("outcome", "code", "retryable", "message"),
    [
        ((500, ""), "AI_UPSTREAM_5XX", True, "AI provider upstream server error."),
        ((429, ""), "AI_RATE_LIMITED", True, "AI provider rate limited."),
        ((403, ""), "AI_AUTH_FAILED", False, "AI provider authentication failed."),
        ((404, ""), "AI_BAD_REQUEST", False, "AI provider client error (404)."),
        (httpx.ConnectTimeout("t"), "AI_TIMEOUT", True, "AI provider deadline exceeded."),
        (httpx.ConnectError("c"), "AI_UPSTREAM_TRANSPORT", True, "AI provider transport error."),
    ],
)
async def test_upstream_failure_codes(outcome, code, retryable, message, stream) -> None:
    with pytest.raises(AIRuntimeError) as caught:
        await _call(_provider(outcome), stream)
    error = caught.value
    assert (error.code, error.retryable, error.message) == (code, retryable, message)
    assert (error.provider_alias, error.model_alias, error.operation) == (
        "p",
        "m",
        "chat.completions",
    )


@pytest.mark.parametrize(
    ("stream", "code"), [(False, "AI_RESPONSE_VALIDATION_FAILED"), (True, "AI_STREAM_ABORTED")]
)
async def test_malformed_body(stream, code) -> None:
    with pytest.raises(AIRuntimeError) as caught:
        await _call(_provider((200, '{"choices": []}')), stream)
    assert caught.value.code == code
