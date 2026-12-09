"""agent_api AI demo chat answers through the OpenAI-compatible offline mock."""

import pytest


@pytest.mark.asyncio
async def test_ai_runtime_demo_chat_uses_openai_compatible_mock(ai_demo) -> None:
    resp = await ai_demo.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["content"] == "mock:hello"
    assert body["provider_alias"] == "openai_compat"
