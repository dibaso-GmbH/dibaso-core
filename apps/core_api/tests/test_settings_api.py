from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import UTC, datetime

import httpx
import pytest
from core_api import settings_api
from core_api.main import app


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


class FakeAdmin:
    """In-memory KeycloakAdminClient stand-in for unit tests."""

    def __init__(self, *, fail_with: Exception | None = None) -> None:
        self.execute_calls: list[dict[str, object]] = []
        self.update_email_calls: list[dict[str, str]] = []
        self.lookup_calls: list[str] = []
        self.fail_with = fail_with

    async def find_user_id_by_email(self, email: str) -> str | None:
        self.lookup_calls.append(email)
        return "00000000-0000-0000-0000-000000000010"

    async def execute_actions_email(
        self, *, user_id, actions, lifespan_seconds=None, redirect_uri=None
    ):  # type: ignore[no-untyped-def]
        self.execute_calls.append(
            {
                "user_id": user_id,
                "actions": actions,
                "lifespan_seconds": lifespan_seconds,
                "redirect_uri": redirect_uri,
            }
        )
        if self.fail_with is not None:
            raise self.fail_with

    async def update_user_email(self, *, user_id, new_email):  # type: ignore[no-untyped-def]
        self.update_email_calls.append({"user_id": user_id, "new_email": new_email})
        if self.fail_with is not None:
            raise self.fail_with


@pytest.fixture(autouse=True)
def _dev_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", "00000000-0000-0000-0000-000000000001")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", "00000000-0000-0000-0000-000000000010")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_TYPE", "HUMAN")
    monkeypatch.setenv("DIBASO_DEV_ROLES", "tenant_user")


@pytest.fixture(autouse=True)
def _reset_settings_state() -> None:
    settings_api._reset_rate_limiters_for_tests()
    settings_api.set_admin_client(None)
    yield
    settings_api.set_admin_client(None)
    settings_api._reset_rate_limiters_for_tests()


@pytest.mark.asyncio
async def test_get_settings_returns_profile_and_preferences(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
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
        "created_at": datetime(2026, 3, 26, 12, 0, tzinfo=UTC),
        "updated_at": datetime(2026, 3, 26, 12, 0, tzinfo=UTC),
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
        "updated_at": datetime(2026, 3, 26, 12, 0, tzinfo=UTC),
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
    admin = FakeAdmin()
    settings_api.set_admin_client(admin)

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
    assert body["delivery"] == "email"
    assert body["action"] == "check_inbox"
    assert body["password_reset_url"] is None
    assert len(admin.execute_calls) == 1
    assert admin.execute_calls[0]["actions"] == ["UPDATE_PASSWORD"]


@pytest.mark.asyncio
async def test_email_change_and_verify_status(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_conn = FakeConn()
    fake_conn.fetchrow_result = {
        "pending_email": "new@example.com",
        "email_change_requested_at": datetime(2026, 3, 26, 12, 0, tzinfo=UTC),
    }
    admin = FakeAdmin()
    settings_api.set_admin_client(admin)

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post(
            "/v1/me/settings/email-change", json={"new_email": "new@example.com"}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["delivery"] == "email"
        assert body["email_update_url"] is None
        verify_response = await client.post("/v1/me/settings/email-change/verify-status", json={})

    assert verify_response.status_code == 200
    verify = verify_response.json()
    assert verify["status"] in {"pending", "none", "verified"}
    assert len(admin.update_email_calls) == 1
    assert admin.update_email_calls[0]["new_email"] == "new@example.com"
    assert len(admin.execute_calls) == 1
    assert admin.execute_calls[0]["actions"] == ["VERIFY_EMAIL"]


@pytest.mark.asyncio
async def test_password_reset_keycloak_unavailable_maps_to_503(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from dibaso_common.errors import AppError

    fake_conn = FakeConn()
    admin = FakeAdmin(fail_with=AppError("SETTINGS_KEYCLOAK_UNAVAILABLE"))
    settings_api.set_admin_client(admin)

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/v1/me/settings/password-reset", json={})

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "SETTINGS_KEYCLOAK_UNAVAILABLE"


@pytest.mark.asyncio
async def test_password_reset_rate_limited(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_conn = FakeConn()
    admin = FakeAdmin()
    settings_api.set_admin_client(admin)

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        for _ in range(3):
            ok = await client.post("/v1/me/settings/password-reset", json={})
            assert ok.status_code == 200
        blocked = await client.post("/v1/me/settings/password-reset", json={})

    assert blocked.status_code == 429
    assert blocked.json()["error"]["code"] == "SETTINGS_RATE_LIMITED"


@pytest.mark.asyncio
async def test_email_change_invalid_email_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    admin = FakeAdmin()
    settings_api.set_admin_client(admin)

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        raise AssertionError("should not reach DB for invalid email")
        yield

    monkeypatch.setattr(settings_api, "_pool", object())
    monkeypatch.setattr(settings_api, "rls_connection", fake_rls_connection)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/v1/me/settings/email-change", json={"new_email": "@bad"})

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "SETTINGS_INVALID_EMAIL"
    assert admin.execute_calls == []
    assert admin.update_email_calls == []


def test_mask_email_helper() -> None:
    from dibaso_common.security.keycloak_admin import mask_email

    assert mask_email("jane.doe@example.com") == "j***e@example.com"
    assert mask_email("ab@x.io") == "a*@x.io"
    assert mask_email("a@x.io") == "*@x.io"
    assert mask_email(None) is None
    assert mask_email("") == ""
