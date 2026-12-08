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
async def test_ai_demo_chat_returns_error_or_success_under_mock_failure_modes(monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "rate_limit_429")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post("/v1/ai/demo/chat", json={"message": "hello"})
    # 429 is retryable — after retries exhaust, expect 500 error envelope
    assert resp.status_code == 500
    body = resp.json()
    assert "error" in body
    assert body["error"]["code"] == "AI_RATE_LIMITED"


@pytest.mark.asyncio
async def test_ai_demo_chat_succeeds_with_ok_mock(monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "ok")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["content"].startswith("mock:")
    assert body["provider_alias"] is not None


@pytest.mark.asyncio
async def test_ai_demo_chat_upstream_5xx_returns_error(monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "upstream_5xx")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 500
    body = resp.json()
    assert "error" in body
    assert body["error"]["code"] == "AI_UPSTREAM_5XX"
