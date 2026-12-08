"""The CPU debug route needs a principal and bounds its input."""

import httpx
import pytest
from core_api.main import app


@pytest.mark.parametrize(("auth_mode", "n", "status"), [("keycloak", 10, 401), ("dev", 10**9, 422)])
async def test_cpu_demo_guard(monkeypatch, auth_mode, n, status) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", auth_mode)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        response = await client.get("/v1/_debug/cpu-demo", params={"n": n})
    assert response.status_code == status
