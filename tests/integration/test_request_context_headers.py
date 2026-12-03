from __future__ import annotations

import os
import sys
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.extend(
    [
        str(ROOT / "apps" / "core_api" / "src"),
        str(ROOT / "libs" / "dibaso_common" / "src"),
        str(ROOT / "libs" / "dibaso_examples" / "src"),
        str(ROOT / "libs" / "dibaso_composition" / "src"),
    ]
)

os.environ.setdefault("DIBASO_AUTH_MODE", "dev")
from core_api.main import app


@pytest.mark.asyncio
async def test_health_returns_request_headers_and_metrics_endpoint_available() -> None:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        health = await client.get("/health")
        metrics = await client.get("/metrics")
    assert health.status_code == 200
    assert "x-request-id" in health.headers
    assert "traceparent" in health.headers
    assert metrics.status_code == 200
    assert "x-request-id" in metrics.headers
