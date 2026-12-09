"""AI demo chat maps each mock failure mode to its AppError and succeeds in ``ok`` mode."""

import pytest


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("mode", "status", "code"),
    [("rate_limit_429", 429, "AI_RATE_LIMITED"), ("upstream_5xx", 502, "AI_UPSTREAM_5XX")],
)
async def test_ai_demo_chat_maps_mock_failure_mode(ai_demo, monkeypatch, mode, status, code):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", mode)
    resp = await ai_demo.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == status
    assert resp.json()["error"]["code"] == code


@pytest.mark.asyncio
async def test_ai_demo_chat_succeeds_with_ok_mock(ai_demo, monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "ok")
    resp = await ai_demo.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["content"].startswith("mock:")
    assert body["provider_alias"] is not None
