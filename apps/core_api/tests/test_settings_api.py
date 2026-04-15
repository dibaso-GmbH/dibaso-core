from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timezone

import httpx
import pytest

from core_api.main import app
from core_api import settings_api


class FakeConn:
    def __init__(self) -> None:
        self.execute_calls: list[tuple[str, tuple[object, ...]]] = []
        self.fetchrow_calls: list[tuple[str, tuple[object, ...]]] = []
        self.fetchrow_result: dict[str, object] | None = None

    async def execute(self, sql: str, *args: object) -> str:
        self.execute_calls.append((sql, args))
        return "OK"

    async def fetchrow(self, sql: str, *args: object) -> dict[str, object] | None:
        self.fetchrow_calls.append((sql, args))
        return self.fetchrow_result


@pytest.fixture(autouse=True)
def _dev_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", "00000000-0000-0000-0000-000000000001")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", "00000000-0000-0000-0000-000000000010")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_TYPE", "HUMAN")
    monkeypatch.setenv("DIBASO_DEV_ROLES", "tenant_user")


@pytest.mark.asyncio
async def test_get_settings_returns_profile_and_preferences(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_conn = FakeConn()
    fake_conn.fetchrow_result = {
        "tenant_id": "00000000-0000-0000-0000-000000000001",
        "principal_id": "00000000-0000-0000-0000-000000000010",
        "locale_code": "en-US",
        "timezone": "UTC",
        "ui_density": "comfortable",
        "notification_prefs_json": {"email": True},
        "pending_email": None,
        "email_change_requested_at": None,
        "password_reset_requested_at": None,
        "created_at": datetime(2026, 3, 26, 12, 0, tzinfo=timezone.utc),
        "updated_at": datetime(2026, 3, 26, 12, 0, tzinfo=timezone.utc),
    }

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/v1/me/settings")

    assert response.status_code == 200
    body = response.json()
    assert body["preferences"]["locale_code"] == "en-US"
    assert body["preferences"]["notification_prefs"] == {"email": True}
    assert "keycloak_account_url" in body["identity"]


@pytest.mark.asyncio
async def test_patch_preferences_updates_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_conn = FakeConn()
    fake_conn.fetchrow_result = {
        "locale_code": "de-DE",
        "timezone": "Europe/Berlin",
        "ui_density": "compact",
        "notification_prefs_json": {"push": True},
        "updated_at": datetime(2026, 3, 26, 12, 0, tzinfo=timezone.utc),
    }

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    payload = {
        "locale_code": "de-DE",
        "timezone": "Europe/Berlin",
        "ui_density": "compact",
        "notification_prefs": {"push": True},
    }

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.patch("/v1/me/settings/preferences", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "updated"
    assert body["preferences"]["locale_code"] == "de-DE"


@pytest.mark.asyncio
async def test_patch_preferences_rejects_invalid_locale(monkeypatch: pytest.MonkeyPatch) -> None:
    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        raise AssertionError("should not reach database for invalid payload")
        yield

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    payload = {
        "locale_code": "fr-FR",
        "timezone": "Europe/Paris",
        "ui_density": "compact",
        "notification_prefs": {},
    }

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.patch("/v1/me/settings/preferences", json=payload)

    assert response.status_code == 400
    body = response.json()["error"]
    assert body["code"] == "SETTINGS_INVALID_LOCALE"


@pytest.mark.asyncio
async def test_password_reset_returns_keycloak_link(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_conn = FakeConn()

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/v1/me/settings/password-reset", json={})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "password_reset_requested"
    assert "password_reset_url" in body


@pytest.mark.asyncio
async def test_email_change_and_verify_status(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_conn = FakeConn()
    fake_conn.fetchrow_result = {
        "pending_email": "new@example.com",
        "email_change_requested_at": datetime(2026, 3, 26, 12, 0, tzinfo=timezone.utc),
    }

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/v1/me/settings/email-change", json={"new_email": "new@example.com"})
        assert response.status_code == 200
        verify_response = await client.post("/v1/me/settings/email-change/verify-status", json={})

    assert verify_response.status_code == 200
    verify = verify_response.json()
    assert verify["status"] in {"pending", "none", "verified"}
