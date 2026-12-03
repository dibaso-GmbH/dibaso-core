from __future__ import annotations

from types import SimpleNamespace

import pytest
from dibaso_common.errors import AppError
from dibaso_common.notifications import web_push as web_push_module
from dibaso_common.notifications.web_push import (
    WebPushConfig,
    build_web_push_payload,
    generate_vapid_keypair,
    normalize_push_subscription,
    send_web_push_message,
)


def test_generate_vapid_keypair_returns_browser_and_server_material() -> None:
    pair = generate_vapid_keypair()

    assert set(pair) == {"public_key", "private_key_der_base64", "private_key_pem"}
    assert len(pair["public_key"]) > 40
    assert "BEGIN PRIVATE KEY" in pair["private_key_pem"]
    assert pair["private_key_der_base64"]


def test_normalize_push_subscription_rejects_missing_keys() -> None:
    with pytest.raises(AppError) as exc_info:
        normalize_push_subscription(
            {"endpoint": "https://push.example.test/subscriptions/abc", "keys": {}}
        )

    assert exc_info.value.code == "WEB_PUSH_INVALID_SUBSCRIPTION"


def test_build_web_push_payload_uses_default_data_and_assets() -> None:
    payload = build_web_push_payload(title="Hello", body="World", url="/tasks/1", tag="demo")

    assert payload["title"] == "Hello"
    assert payload["body"] == "World"
    assert payload["icon"] == "/icons/pwa-192x192.png"
    assert payload["badge"] == "/icons/badge-72x72.png"
    assert payload["data"]["url"] == "/tasks/1"


@pytest.mark.asyncio
async def test_send_web_push_message_marks_410_as_expired(monkeypatch: pytest.MonkeyPatch) -> None:
    class ExpiredSubscription(Exception):
        def __init__(self) -> None:
            self.response = SimpleNamespace(status_code=410)
            super().__init__("subscription gone")

    def fake_webpush(**kwargs):
        raise ExpiredSubscription()

    monkeypatch.setattr(web_push_module.pywebpush, "webpush", fake_webpush)

    result = await send_web_push_message(
        {
            "endpoint": "https://push.example.test/subscriptions/abc",
            "keys": {"p256dh": "base64url-p256dh", "auth": "base64url-auth"},
            "expirationTime": None,
        },
        {"title": "demo", "body": "body"},
        config=WebPushConfig(
            public_key="public",
            private_key="private",
            subject="mailto:test@example.org",
        ),
    )

    assert result.expired is True
    assert result.status_code == 410


@pytest.mark.asyncio
async def test_send_web_push_message_raises_when_pywebpush_is_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def missing_webpush(**kwargs):
        raise ModuleNotFoundError("pywebpush missing")

    monkeypatch.setattr(web_push_module.pywebpush, "webpush", missing_webpush)

    with pytest.raises(AppError) as exc_info:
        await send_web_push_message(
            {
                "endpoint": "https://push.example.test/subscriptions/abc",
                "keys": {"p256dh": "base64url-p256dh", "auth": "base64url-auth"},
                "expirationTime": None,
            },
            {"title": "demo", "body": "body"},
            config=WebPushConfig(
                public_key="public",
                private_key="private",
                subject="mailto:test@example.org",
            ),
        )

    assert exc_info.value.code == "WEB_PUSH_UNAVAILABLE"
