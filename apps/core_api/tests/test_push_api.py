from __future__ import annotations

import json
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime

import httpx
import pytest
from core_api import push_api
from core_api.main import app
from dibaso_common.notifications.web_push import WebPushSendResult


class FakeConn:
    def __init__(self) -> None:
        self.fetchrow_calls: list[tuple[str, tuple[object, ...]]] = []
        self.fetch_calls: list[tuple[str, tuple[object, ...]]] = []
        self.execute_calls: list[tuple[str, tuple[object, ...]]] = []
        self.fetchrow_result: dict[str, object] | None = None
        self.fetch_result: list[dict[str, object]] = []

    async def fetchrow(self, sql: str, *args: object) -> dict[str, object] | None:
        self.fetchrow_calls.append((sql, args))
        return self.fetchrow_result

    async def fetch(self, sql: str, *args: object) -> list[dict[str, object]]:
        self.fetch_calls.append((sql, args))
        return self.fetch_result

    async def execute(self, sql: str, *args: object) -> str:
        self.execute_calls.append((sql, args))
        return "DELETE 1"


@pytest.fixture(autouse=True)
def _dev_auth(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", "00000000-0000-0000-0000-000000000001")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", "00000000-0000-0000-0000-000000000010")
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_TYPE", "HUMAN")
    monkeypatch.setenv("DIBASO_DEV_ROLES", "tenant_user")
    monkeypatch.setenv("DIBASO_DEV_SCOPES", "openid profile")


@pytest.mark.asyncio
async def test_public_key_endpoint_reports_disabled_without_vapid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("DIBASO_WEB_PUSH_VAPID_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("DIBASO_WEB_PUSH_VAPID_PRIVATE_KEY", raising=False)

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/v1/notifications/push/public-key")

    assert response.status_code == 200
    assert response.json() == {
        "enabled": False,
        "publicKey": None,
        "subject": None,
        "icon": None,
        "badge": None,
    }


@pytest.mark.asyncio
async def test_register_push_subscription_persists_current_principal_subscription(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_conn = FakeConn()
    fake_conn.fetchrow_result = {
        "subscription_id": uuid.uuid4(),
        "created_at": datetime(2026, 3, 17, 10, 0, tzinfo=UTC),
        "updated_at": datetime(2026, 3, 17, 10, 0, tzinfo=UTC),
    }

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        assert pool is push_api._pool
        yield fake_conn

    monkeypatch.setattr(push_api, "_pool", object())
    monkeypatch.setattr(push_api, "rls_connection", fake_rls_connection)

    payload = {
        "endpoint": "https://push.example.test/subscriptions/abc",
        "expirationTime": None,
        "keys": {
            "p256dh": "base64url-p256dh",
            "auth": "base64url-auth",
        },
        "device": {"platform": "Android", "mobile": True},
        "scope": "/",
    }

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/v1/notifications/push/subscriptions", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "registered"
    assert body["endpoint"] == payload["endpoint"]

    assert len(fake_conn.fetchrow_calls) == 1
    _, args = fake_conn.fetchrow_calls[0]
    assert args[0] == "00000000-0000-0000-0000-000000000001"
    assert args[1] == "00000000-0000-0000-0000-000000000010"
    assert args[2] == "HUMAN"
    assert args[3] == payload["endpoint"]
    stored_subscription = json.loads(args[4])
    stored_device = json.loads(args[8])
    assert stored_subscription["keys"]["p256dh"] == "base64url-p256dh"
    assert stored_device["platform"] == "Android"
    assert stored_device["scope"] == "/"


@pytest.mark.asyncio
async def test_send_test_push_notification_deletes_expired_subscriptions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_conn = FakeConn()
    fake_conn.fetch_result = [
        {
            "subscription_id": uuid.uuid4(),
            "endpoint": "https://push.example.test/subscriptions/live",
            "subscription_json": {
                "endpoint": "https://push.example.test/subscriptions/live",
                "keys": {"p256dh": "live-key", "auth": "live-auth"},
                "expirationTime": None,
            },
        },
        {
            "subscription_id": uuid.uuid4(),
            "endpoint": "https://push.example.test/subscriptions/expired",
            "subscription_json": {
                "endpoint": "https://push.example.test/subscriptions/expired",
                "keys": {"p256dh": "dead-key", "auth": "dead-auth"},
                "expirationTime": None,
            },
        },
    ]

    @asynccontextmanager
    async def fake_rls_connection(pool: object, ctx: object):
        yield fake_conn

    async def fake_send(
        subscription: dict[str, object], payload: dict[str, object], *, config: object = None
    ) -> WebPushSendResult:
        if subscription["endpoint"].endswith("/expired"):
            return WebPushSendResult(ok=False, expired=True, status_code=410)
        return WebPushSendResult(ok=True, status_code=201)

    monkeypatch.setattr(push_api, "_pool", object())
    monkeypatch.setattr(push_api, "rls_connection", fake_rls_connection)
    monkeypatch.setattr(push_api, "send_web_push_message", fake_send)
    monkeypatch.setenv("DIBASO_WEB_PUSH_VAPID_PUBLIC_KEY", "public-key")
    monkeypatch.setenv("DIBASO_WEB_PUSH_VAPID_PRIVATE_KEY", "private-key")
    monkeypatch.setenv("DIBASO_WEB_PUSH_SUBJECT", "mailto:test@example.org")

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.post("/v1/notifications/push/test", json={})

    assert response.status_code == 200
    body = response.json()
    assert body["requested"] == 2
    assert body["delivered"] == 1
    assert body["expired"] == 1
    assert body["failed"] == 0
    assert len(fake_conn.execute_calls) == 1
    delete_sql, delete_args = fake_conn.execute_calls[0]
    assert "DELETE FROM platform.push_subscription" in delete_sql
    assert str(delete_args[0]) == str(fake_conn.fetch_result[1]["subscription_id"])
