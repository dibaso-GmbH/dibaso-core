"""Every service app serves Prometheus metrics at /metrics."""

import httpx
import pytest
from agent_api.main import app as agent_app
from core_api.main import app as core_app
from edge_gateway.main import app as edge_app
from enterprise_core_gateway.main import app as knowledge_app
from job_worker.main import app as worker_app
from mcp_server.main import asgi_app as mcp_app


@pytest.mark.asyncio
@pytest.mark.parametrize("app", [core_app, agent_app, knowledge_app, edge_app, worker_app, mcp_app])
async def test_metrics_endpoint_available(app, monkeypatch):
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        r = await client.get("/metrics")
    assert r.status_code == 200
