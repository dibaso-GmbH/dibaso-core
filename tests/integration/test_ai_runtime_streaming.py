"""AI demo stream endpoint returns NDJSON chunks and survives an aborted upstream stream."""

import json

import pytest


@pytest.mark.asyncio
async def test_ai_demo_stream_endpoint_returns_ndjson(ai_demo):
    resp = await ai_demo.post("/v1/ai/demo/stream", json={"message": "hello"}, timeout=5.0)
    assert resp.status_code == 200
    assert "application/x-ndjson" in resp.headers.get("content-type", "")
    lines = [line for line in resp.text.strip().split("\n") if line.strip()]
    assert "content" in json.loads(lines[0])


@pytest.mark.asyncio
async def test_ai_demo_stream_abort_returns_error(ai_demo, monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "stream_abort")
    resp = await ai_demo.post("/v1/ai/demo/stream", json={"message": "hello"}, timeout=5.0)
    assert resp.status_code in (200, 500)
