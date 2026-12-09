"""core_api stamps x-request-id and traceparent on /health and /metrics responses."""

import httpx
import pytest
from core_api.main import app


@pytest.mark.asyncio
async def test_health_returns_request_headers_and_metrics_endpoint_available(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        health = await client.get("/health")
        metrics = await client.get("/metrics")
    assert health.status_code == 200
    assert "x-request-id" in health.headers
    assert "traceparent" in health.headers
    assert metrics.status_code == 200
    assert "x-request-id" in metrics.headers
