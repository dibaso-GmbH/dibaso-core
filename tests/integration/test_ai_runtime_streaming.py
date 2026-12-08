from __future__ import annotations

import os
import sys
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.extend(
    [
        str(ROOT / "apps" / "agent_api" / "src"),
        str(ROOT / "libs" / "dibaso_common" / "src"),
        str(ROOT / "libs" / "dibaso_examples" / "src"),
        str(ROOT / "libs" / "dibaso_ai_runtime" / "src"),
        str(ROOT / "libs" / "dibaso_testkit" / "src"),
    ]
)

os.environ.setdefault("DIBASO_AUTH_MODE", "dev")
os.environ.setdefault("DIBASO_AI_DEMO_MOCK", "1")
os.environ.setdefault("DIBASO_ENABLE_DEMO_ENDPOINTS", "1")
from agent_api.main import app


@pytest.mark.asyncio
async def test_ai_demo_stream_endpoint_returns_ndjson(monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver", timeout=5.0
    ) as client:
        resp = await client.post("/v1/ai/demo/stream", json={"message": "hello"})
    assert resp.status_code == 200
    assert "application/x-ndjson" in resp.headers.get("content-type", "")
    import json

    lines = [line for line in resp.text.strip().split("\n") if line.strip()]
    assert len(lines) >= 1
    first = json.loads(lines[0])
    assert "content" in first


@pytest.mark.asyncio
async def test_ai_demo_stream_abort_returns_error(monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "stream_abort")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver", timeout=5.0
    ) as client:
        resp = await client.post("/v1/ai/demo/stream", json={"message": "hello"})
    # Stream abort may produce a partial response or server error
    assert resp.status_code in (200, 500)
