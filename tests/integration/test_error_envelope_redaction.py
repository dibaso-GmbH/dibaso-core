"""AI error envelopes carry a request id and never echo the provider API key."""

import pytest


@pytest.mark.asyncio
async def test_error_envelope_does_not_leak_api_key(ai_demo, monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "upstream_5xx")
    monkeypatch.setenv("DIBASO_AI_API_KEY", "supersecret-key-12345")
    resp = await ai_demo.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 502
    assert "supersecret" not in resp.text


@pytest.mark.asyncio
async def test_error_envelope_has_request_id(ai_demo, monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "upstream_5xx")
    resp = await ai_demo.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 502
    body = resp.json()
    assert "request_id" in body["error"] or "request_id" in body
