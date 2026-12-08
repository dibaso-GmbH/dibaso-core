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
async def test_error_envelope_does_not_leak_api_key(monkeypatch):
    """Prove AppError responses do not contain sensitive values like API keys."""
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "upstream_5xx")
    monkeypatch.setenv("DIBASO_AI_API_KEY", "supersecret-key-12345")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 502
    body = resp.text
    assert "supersecret-key-12345" not in body
    assert "supersecret" not in body


@pytest.mark.asyncio
async def test_error_envelope_has_request_id(monkeypatch):
    """Prove error envelopes carry request_id for correlation."""
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK_MODE", "upstream_5xx")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post("/v1/ai/demo/chat", json={"message": "hello"})
    assert resp.status_code == 502
    body = resp.json()
    assert "error" in body
    # Error envelope should carry request_id for correlation
    error = body["error"]
    assert "request_id" in error or "request_id" in body
