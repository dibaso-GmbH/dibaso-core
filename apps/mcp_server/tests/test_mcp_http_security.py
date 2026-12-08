"""HTTP layer of the MCP server: operator-allowed hosts reach the MCP transport, shared HTTP security applies."""

import importlib

import httpx
import mcp_server.main as m
import pytest
from dibaso_common.http_security import HSTSMiddleware


@pytest.fixture
def allowed_host(monkeypatch):
    monkeypatch.setenv("DIBASO_ALLOWED_HOSTS", "mcp.example.test")
    yield importlib.reload(m)
    monkeypatch.undo()
    importlib.reload(m)


async def test_allowed_host_reaches_mcp_transport(allowed_host) -> None:
    async with (
        allowed_host.mcp.session_manager.run(),
        httpx.AsyncClient(
            transport=httpx.ASGITransport(app=allowed_host.asgi_app),
            base_url="http://mcp.example.test",
        ) as client,
    ):
        r = await client.post(
            "/mcp",
            json={"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
            headers={"accept": "application/json, text/event-stream"},
        )
    assert r.status_code == 200


def test_shared_http_security_installs_hsts() -> None:
    assert any(mw.cls is HSTSMiddleware for mw in m.asgi_app.user_middleware)
