from __future__ import annotations

import httpx
import pytest
from core_api.main import app


@pytest.mark.asyncio
async def test_plan_requires_auth_when_keycloak_mode_enabled(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "keycloak")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/v1/extensions/plan", json={"bundle_id": "customer-master-data-pack"}
        )

    assert response.status_code == 401
    body = response.json()["error"]
    assert body["code"] == "AUTH_MISSING_HEADER"


@pytest.mark.asyncio
async def test_activate_requires_admin_role_even_in_dev_mode(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/v1/extensions/activate",
            headers={
                "x-dibaso-tenant-id": "00000000-0000-0000-0000-000000000001",
                "x-dibaso-principal-id": "00000000-0000-0000-0000-000000000010",
                "x-dibaso-roles": "tenant_user",
            },
            json={"bundle_id": "customer-master-data-pack"},
        )

    assert response.status_code == 403
    body = response.json()["error"]
    assert body["code"] == "AUTH_FORBIDDEN"
    assert "extension_admin" in body["meta"]["required_any"]


@pytest.mark.asyncio
async def test_plan_returns_versioned_extension_refs_in_dev_mode(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/v1/extensions/plan",
            headers={
                "x-dibaso-tenant-id": "00000000-0000-0000-0000-000000000001",
                "x-dibaso-principal-id": "00000000-0000-0000-0000-000000000010",
                "x-dibaso-roles": "tenant_user,extension_admin",
            },
            json={"bundle_id": "customer-master-data-pack"},
        )

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["bundle_version"] == "1.0.0"
    assert payload["selected_extension_refs"] == [
        {"extension_id": "customer-notes", "version": "1.0.0"},
        {"extension_id": "customer-linkedin-profile", "version": "1.0.0"},
        {"extension_id": "party-bank-accounts", "version": "1.0.0"},
    ]
