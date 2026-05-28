from __future__ import annotations
from dibaso_common.observability import log_call

import json
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from pydantic import BaseModel, ConfigDict, Field

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.notifications import WebPushConfig, build_web_push_payload, normalize_push_subscription, send_web_push_message
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext

router = APIRouter(prefix="/v1/notifications/push", tags=["notifications"])

_pool: asyncpg.Pool | None = None


def set_pool(pool: asyncpg.Pool) -> None:
    global _pool
    _pool = pool


async def _require_pool() -> asyncpg.Pool:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    return _pool


def _require_identity(ctx: SecurityContext) -> tuple[str, str]:
    if ctx.tenant_id is None or ctx.principal_id is None:
        raise AppError(
            "AUTH_INVALID_CONTEXT",
            "Web push notifications require both tenant and principal identifiers in the security context.",
        )
    return str(ctx.tenant_id), str(ctx.principal_id)


class PushSubscriptionKeys(BaseModel):
    p256dh: str
    auth: str


class PushSubscriptionRegistration(BaseModel):
    model_config = ConfigDict(populate_by_name=True, extra="allow")

    endpoint: str
    expiration_time: int | None = Field(default=None, alias="expirationTime")
    keys: PushSubscriptionKeys
    device: dict[str, Any] = Field(default_factory=dict)
    scope: str | None = None


class PushTestNotificationRequest(BaseModel):
    title: str = "dibaso test notification"
    body: str = "Web push notifications are enabled for this device."
    url: str | None = "/search?q=notifications"
    tag: str | None = "dibaso-test"
    icon: str | None = None
    badge: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)
    require_interaction: bool = Field(default=False, alias="requireInteraction")


def _expiration_datetime(expiration_time_ms: int | None) -> datetime | None:
    if expiration_time_ms is None:
        return None
    return datetime.fromtimestamp(expiration_time_ms / 1000, tz=timezone.utc)


@router.get("/public-key")
@log_call("get_public_key")
async def get_public_key(ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    _ = ctx
    config = WebPushConfig.from_env()
    return {
        "enabled": config is not None,
        "publicKey": config.public_key if config else None,
        "subject": config.subject if config else None,
        "icon": config.icon_path if config else None,
        "badge": config.badge_path if config else None,
    }


@router.post("/subscriptions")
@log_call("register_push_subscription")
async def register_push_subscription(
    payload: PushSubscriptionRegistration,
    request: Request,
    pool: asyncpg.Pool = Depends(_require_pool),
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)
    normalized = normalize_push_subscription(payload.model_dump(by_alias=True, exclude_none=True))
    device_info = dict(payload.device)
    device_info.setdefault("scope", payload.scope)
    device_info.setdefault("userAgent", request.headers.get("user-agent"))

    # WRITE — not catalog-managed
    sql = """
    INSERT INTO platform.push_subscription (
      tenant_id,
      principal_id,
      principal_type,
      endpoint,
      subscription_json,
      p256dh,
      auth_secret,
      expiration_time,
      device_info_json,
      last_seen_at,
      updated_at
    ) VALUES (
      $1::uuid,
      $2::uuid,
      $3,
      $4,
      $5::jsonb,
      $6,
      $7,
      $8,
      $9::jsonb,
      now(),
      now()
    )
    ON CONFLICT (tenant_id, principal_id, endpoint)
    DO UPDATE SET
      principal_type = EXCLUDED.principal_type,
      subscription_json = EXCLUDED.subscription_json,
      p256dh = EXCLUDED.p256dh,
      auth_secret = EXCLUDED.auth_secret,
      expiration_time = EXCLUDED.expiration_time,
      device_info_json = EXCLUDED.device_info_json,
      last_seen_at = now(),
      updated_at = now()
    RETURNING subscription_id, created_at, updated_at;
    """

    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            sql,
            tenant_id,
            principal_id,
            ctx.principal_type,
            normalized["endpoint"],
            json.dumps(normalized),
            normalized["keys"]["p256dh"],
            normalized["keys"]["auth"],
            _expiration_datetime(normalized["expirationTime"]),
            json.dumps(device_info),
        )

    created_at = row["created_at"] if row is not None else None
    updated_at = row["updated_at"] if row is not None else None

    return {
        "status": "registered",
        "subscriptionId": str(row["subscription_id"]) if row else None,
        "endpoint": normalized["endpoint"],
        "createdAt": created_at.isoformat() if created_at else None,
        "updatedAt": updated_at.isoformat() if updated_at else None,
    }


@router.delete("/subscriptions")
@log_call("remove_push_subscription")
async def remove_push_subscription(
    endpoint: str = Query(..., min_length=1),
    pool: asyncpg.Pool = Depends(_require_pool),
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)
    # WRITE — not catalog-managed
    sql = """
    DELETE FROM platform.push_subscription
    WHERE tenant_id = $1::uuid
      AND principal_id = $2::uuid
      AND endpoint = $3;
    """
    async with rls_connection(pool, ctx) as conn:
        result = await conn.execute(sql, tenant_id, principal_id, endpoint)

    deleted = int(str(result).split()[-1]) if result else 0
    return {"status": "removed", "deleted": deleted}


@router.post("/test")
@log_call("send_test_push_notification")
async def send_test_push_notification(
    body: PushTestNotificationRequest,
    pool: asyncpg.Pool = Depends(_require_pool),
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)
    config = WebPushConfig.from_env()
    if config is None:
        raise AppError(
            "WEB_PUSH_NOT_CONFIGURED",
            "Web push notifications are not configured. Run scripts/generate_vapid_keys.py and set the VAPID environment variables first.",
        )

    # catalog: platform.push_subscription/list
    sql = """
    SELECT subscription_id, endpoint, subscription_json
    FROM platform.push_subscription
    WHERE tenant_id = $1::uuid
      AND principal_id = $2::uuid
    ORDER BY updated_at DESC;
    """

    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql, tenant_id, principal_id)
        if not rows:
            raise AppError(
                "WEB_PUSH_SUBSCRIPTION_NOT_FOUND",
                "No registered push subscriptions were found for the current user.",
            )

        payload = build_web_push_payload(
            title=body.title,
            body=body.body,
            url=body.url,
            tag=body.tag,
            icon=body.icon,
            badge=body.badge,
            data=body.data,
            config=config,
            require_interaction=body.require_interaction,
        )

        delivered = 0
        expired = 0
        failed = 0
        results: list[dict[str, Any]] = []

        for row in rows:
            subscription_json = row["subscription_json"]
            if isinstance(subscription_json, str):
                subscription_json = json.loads(subscription_json)
            try:
                send_result = await send_web_push_message(subscription_json, payload, config=config)
            except AppError as exc:
                failed += 1
                results.append(
                    {
                        "subscriptionId": str(row["subscription_id"]),
                        "endpoint": row["endpoint"],
                        "status": "failed",
                        "error": {"code": exc.code, "message": exc.message, "meta": dict(exc.meta or {})},
                    }
                )
                continue

            if send_result.expired:
                expired += 1
                # WRITE — not catalog-managed
                await conn.execute(
                    "DELETE FROM platform.push_subscription WHERE subscription_id = $1::uuid;",
                    str(row["subscription_id"]),
                )
                results.append(
                    {
                        "subscriptionId": str(row["subscription_id"]),
                        "endpoint": row["endpoint"],
                        "status": "expired",
                        "statusCode": send_result.status_code,
                    }
                )
                continue

            delivered += 1
            results.append(
                {
                    "subscriptionId": str(row["subscription_id"]),
                    "endpoint": row["endpoint"],
                    "status": "delivered",
                    "statusCode": send_result.status_code,
                }
            )

    return {
        "status": "completed",
        "requested": len(rows),
        "delivered": delivered,
        "expired": expired,
        "failed": failed,
        "payload": payload,
        "results": results,
    }
