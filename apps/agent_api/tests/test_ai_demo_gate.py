"""Demo routes: off unless DIBASO_ENABLE_DEMO_ENDPOINTS, authenticated when on."""

import httpx
import pytest
from agent_api.main import app


@pytest.mark.parametrize(
    ("enabled", "auth_mode", "status"), [("0", "dev", 404), ("1", "keycloak", 401)]
)
async def test_demo_chat_gate(monkeypatch, enabled, auth_mode, status) -> None:
    monkeypatch.setenv("DIBASO_ENABLE_DEMO_ENDPOINTS", enabled)
    monkeypatch.setenv("DIBASO_AUTH_MODE", auth_mode)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        response = await client.post("/v1/ai/demo/chat", json={"message": "hi"})
    assert response.status_code == status
