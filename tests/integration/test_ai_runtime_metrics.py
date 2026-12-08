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
async def test_ai_metrics_surface(monkeypatch):
    monkeypatch.setenv("DIBASO_AI_DEMO_MOCK", "1")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        await client.post("/v1/ai/demo/chat", json={"message": "hello"})
        r = await client.get("/metrics")
    assert r.status_code == 200
    body = r.text
    # Verify core metric families exist
    assert "dibaso_ai_requests_total" in body
    assert "dibaso_http_requests_total" in body
    assert "dibaso_http_request_duration_seconds" in body
    # Verify AI-specific labels are present
    assert "provider_alias=" in body
    assert "model_alias=" in body
