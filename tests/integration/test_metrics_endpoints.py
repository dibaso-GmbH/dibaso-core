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
        str(ROOT / "apps" / "agent_api" / "src"),
        str(ROOT / "apps" / "enterprise_core_gateway" / "src"),
        str(ROOT / "apps" / "edge_gateway" / "src"),
        str(ROOT / "apps" / "job_worker" / "src"),
        str(ROOT / "libs" / "dibaso_common" / "src"),
        str(ROOT / "libs" / "dibaso_examples" / "src"),
        str(ROOT / "libs" / "dibaso_ai_runtime" / "src"),
        str(ROOT / "libs" / "dibaso_testkit" / "src"),
        str(ROOT / "libs" / "dibaso_composition" / "src"),
    ]
)

os.environ.setdefault("DIBASO_AUTH_MODE", "dev")

from agent_api.main import app as agent_app
from core_api.main import app as core_app
from edge_gateway.main import app as edge_app
from enterprise_core_gateway.main import app as knowledge_app
from job_worker.main import app as worker_app

try:
    sys.path.append(str(ROOT / "apps" / "mcp_server" / "src"))
    from mcp_server.main import asgi_app as mcp_app
except Exception:
    mcp_app = None


@pytest.mark.asyncio
@pytest.mark.parametrize("app", [core_app, agent_app, knowledge_app, edge_app, worker_app])
async def test_metrics_endpoint_available(app):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        r = await client.get("/metrics")
    assert r.status_code == 200


def test_mcp_metrics_route_declared_if_dependency_missing():
    if mcp_app is None:
        text = Path("apps/mcp_server/src/mcp_server/main.py").read_text(encoding="utf-8")
        assert "/metrics" in text
