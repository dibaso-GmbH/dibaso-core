from __future__ import annotations
from dibaso_common.observability import log_call

import asyncio
import base64
import json
import os
import time
from dataclasses import dataclass
from typing import Any, Mapping

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

from ..errors import AppError
from ..observability.metrics import record_notification_delivery
from ..optional_deps import pywebpush
from ..settings import get_setting

DEFAULT_WEB_PUSH_ICON_PATH = "/icons/pwa-192x192.png"
DEFAULT_WEB_PUSH_BADGE_PATH = "/icons/badge-72x72.png"


def _b64url_no_padding(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


@dataclass(frozen=True, slots=True)
class WebPushConfig:
    public_key: str
    private_key: str
    subject: str
    ttl_seconds: int = 300
    icon_path: str = DEFAULT_WEB_PUSH_ICON_PATH
    badge_path: str = DEFAULT_WEB_PUSH_BADGE_PATH

    @classmethod
    def from_env(cls) -> WebPushConfig | None:
        public_key = get_setting("DIBASO_WEB_PUSH_VAPID_PUBLIC_KEY").strip()
        private_key = get_setting("DIBASO_WEB_PUSH_VAPID_PRIVATE_KEY").strip()
        if not public_key or not private_key:
            return None

        subject = get_setting("DIBASO_WEB_PUSH_SUBJECT", "mailto:ops@example.invalid").strip() or "mailto:ops@example.invalid"
        try:
            ttl_seconds = int(get_setting("DIBASO_WEB_PUSH_TTL_SECONDS", "300"))
        except ValueError:
            ttl_seconds = 300
        icon_path = get_setting("DIBASO_WEB_PUSH_ICON_PATH", DEFAULT_WEB_PUSH_ICON_PATH).strip() or DEFAULT_WEB_PUSH_ICON_PATH
        badge_path = get_setting("DIBASO_WEB_PUSH_BADGE_PATH", DEFAULT_WEB_PUSH_BADGE_PATH).strip() or DEFAULT_WEB_PUSH_BADGE_PATH
        return cls(
            public_key=public_key,
            private_key=private_key,
            subject=subject,
            ttl_seconds=ttl_seconds,
            icon_path=icon_path,
            badge_path=badge_path,
        )


def generate_vapid_keypair() -> dict[str, str]:
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.X962,
        format=serialization.PublicFormat.UncompressedPoint,
    )
    private_der = private_key.private_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("ascii")

    return {
        "public_key": _b64url_no_padding(public_bytes),
        "private_key_der_base64": base64.b64encode(private_der).decode("ascii"),
        "private_key_pem": private_pem,
    }


def normalize_push_subscription(subscription: Mapping[str, Any]) -> dict[str, Any]:
    endpoint = str(subscription.get("endpoint") or "").strip()
    keys = subscription.get("keys")
    if not endpoint:
        raise AppError("WEB_PUSH_INVALID_SUBSCRIPTION", "Push subscription is missing an endpoint.")
    if not isinstance(keys, Mapping):
        raise AppError("WEB_PUSH_INVALID_SUBSCRIPTION", "Push subscription is missing encryption keys.")

    p256dh = str(keys.get("p256dh") or "").strip()
    auth = str(keys.get("auth") or "").strip()
    if not p256dh or not auth:
        raise AppError("WEB_PUSH_INVALID_SUBSCRIPTION", "Push subscription is missing encryption keys.")

    expiration_time = subscription.get("expirationTime")
    if expiration_time is not None:
        try:
            expiration_time = int(expiration_time)
        except (TypeError, ValueError):
            expiration_time = None

    return {
        "endpoint": endpoint,
        "expirationTime": expiration_time,
        "keys": {
            "p256dh": p256dh,
            "auth": auth,
        },
    }


def build_web_push_payload(
    *,
    title: str,
    body: str,
    url: str | None = None,
    tag: str | None = None,
    data: Mapping[str, Any] | None = None,
    icon: str | None = None,
    badge: str | None = None,
    config: WebPushConfig | None = None,
    require_interaction: bool = False,
) -> dict[str, Any]:
    resolved_icon = icon or (config.icon_path if config else DEFAULT_WEB_PUSH_ICON_PATH)
    resolved_badge = badge or (config.badge_path if config else DEFAULT_WEB_PUSH_BADGE_PATH)
    resolved_url = url or "/"
    payload_data = dict(data or {})
    payload_data.setdefault("url", resolved_url)

    return {
        "title": title,
        "body": body,
        "tag": tag,
        "icon": resolved_icon,
        "badge": resolved_badge,
        "url": resolved_url,
        "data": payload_data,
        "requireInteraction": require_interaction,
    }


@dataclass(frozen=True, slots=True)
class WebPushSendResult:
    ok: bool
    expired: bool = False
    status_code: int | None = None
    detail: str | None = None


@log_call("send_web_push_message")
async def send_web_push_message(
    subscription: Mapping[str, Any],
    payload: Mapping[str, Any],
    *,
    config: WebPushConfig | None = None,
) -> WebPushSendResult:
    config = config or WebPushConfig.from_env()
    if config is None:
        raise AppError(
            "WEB_PUSH_NOT_CONFIGURED",
            "Web push notifications are not configured. Set the VAPID public/private key environment variables first.",
        )

    normalized = normalize_push_subscription(subscription)
    payload_json = json.dumps(payload)

    started = time.perf_counter()
    try:
        response = await asyncio.to_thread(
            pywebpush.webpush,
            subscription_info=normalized,
            data=payload_json,
            vapid_private_key=config.private_key,
            vapid_claims={"sub": config.subject},
            ttl=config.ttl_seconds,
        )
    except ModuleNotFoundError as exc:
        raise AppError(
            "WEB_PUSH_UNAVAILABLE",
            "pywebpush is not installed in this runtime, so push delivery is unavailable.",
        ) from exc
    except Exception as exc:  # pragma: no cover - exercised via tests with synthetic exceptions
        response = getattr(exc, "response", None)
        status_code = getattr(response, "status_code", None)
        if status_code in (404, 410):
            record_notification_delivery(service='core-api', channel='web_push', status='expired', duration_seconds=time.perf_counter() - started)
            return WebPushSendResult(ok=False, expired=True, status_code=status_code, detail=str(exc))
        record_notification_delivery(service='core-api', channel='web_push', status='failed', duration_seconds=time.perf_counter() - started)
        raise AppError(
            "WEB_PUSH_DELIVERY_FAILED",
            "The push service rejected the notification delivery request.",
            {"status_code": status_code, "detail": str(exc)},
        ) from exc

    record_notification_delivery(service='core-api', channel='web_push', status='ok', duration_seconds=time.perf_counter() - started)
    return WebPushSendResult(
        ok=True,
        status_code=getattr(response, "status_code", None),
    )
