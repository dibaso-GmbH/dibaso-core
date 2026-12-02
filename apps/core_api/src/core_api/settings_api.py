from __future__ import annotations

import logging
from collections.abc import Mapping
from typing import Any
from uuid import UUID

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.locale import SUPPORTED_LOCALES
from dibaso_common.observability import log_call
from dibaso_common.observability.audit import write_audit_event
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.keycloak_account import keycloak_account_links
from dibaso_common.security.keycloak_admin import (
    KeycloakAdminClient,
    KeycloakAdminClientProtocol,
    load_admin_config,
    mask_email,
)
from dibaso_common.security.rate_limit import RateLimiter, RateLimitExceeded
from dibaso_common.security.security_context import SecurityContext
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

log = logging.getLogger("dibaso.settings_api")

router = APIRouter(prefix="/v1/me/settings", tags=["settings"])

_pool: Any = None
_admin_client: KeycloakAdminClientProtocol | None = None
_password_reset_limiter = RateLimiter(max_events=3, window_seconds=15 * 60)
_email_change_limiter = RateLimiter(max_events=3, window_seconds=15 * 60)

_ALLOWED_UI_DENSITY = {"comfortable", "compact"}


def set_pool(pool: Any) -> None:
    global _pool
    _pool = pool


def set_admin_client(client: KeycloakAdminClientProtocol | None) -> None:
    """Inject a Keycloak admin client (process-wide singleton).

    Tests pass an in-memory fake here. Production wires the real
    :class:`KeycloakAdminClient` from app startup.
    """
    global _admin_client
    _admin_client = client


def _reset_rate_limiters_for_tests() -> None:
    _password_reset_limiter.reset()
    _email_change_limiter.reset()


def _get_admin_client() -> KeycloakAdminClientProtocol:
    global _admin_client
    if _admin_client is None:
        _admin_client = KeycloakAdminClient(config=load_admin_config())
    return _admin_client


async def _require_pool() -> Any:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    return _pool


class SettingsPreferencesPatch(BaseModel):
    locale_code: str = Field(default="en-US")
    timezone: str = Field(default="UTC", min_length=1, max_length=64)
    ui_density: str = Field(default="comfortable")
    notification_prefs: dict[str, Any] = Field(default_factory=dict)


class EmailChangeRequest(BaseModel):
    new_email: str = Field(min_length=3, max_length=320)


def _require_identity(ctx: SecurityContext) -> tuple[str, str]:
    if ctx.tenant_id is None or ctx.principal_id is None:
        raise AppError("AUTH_MISSING_TENANT")
    return str(ctx.tenant_id), str(ctx.principal_id)


def _email_claims(ctx: SecurityContext) -> tuple[str | None, bool]:
    claims: Mapping[str, Any] = ctx.claims
    email_raw = claims.get("email")
    verified_raw = claims.get("email_verified")
    email = str(email_raw).strip() if email_raw else None
    verified = (
        bool(verified_raw)
        if isinstance(verified_raw, bool)
        else str(verified_raw).lower() == "true"
    )
    return (email or None), verified


def _require_keycloak_sub(ctx: SecurityContext) -> str:
    sub = ctx.claims.get("sub") if ctx.claims else None
    if not sub:
        # Dev mode populates ctx.subject ("dev") but not claims["sub"]. Fall back
        # to the security-context subject so dev/test flows can exercise the
        # admin path against a fake KeycloakAdminClient.
        sub = getattr(ctx, "subject", None) or None
    if not sub:
        raise AppError("SETTINGS_SUBJECT_NOT_FOUND")
    return str(sub)


async def _emit_audit_safe(
    conn: Any,
    *,
    tenant_id: str,
    principal_id: str,
    event_type: str,
    payload: dict[str, Any] | None = None,
) -> None:
    """Best-effort audit emission. Failures are logged, never raised.

    Implements plan §Risk-R3 (audit emit must not fail the operation).
    """
    try:
        await write_audit_event(
            conn,
            tenant_id=UUID(tenant_id),
            principal_id=UUID(principal_id),
            actor_type="HUMAN",
            event_type=event_type,
            object_type="user_settings",
            object_id=principal_id,
            payload=payload or {},
        )
    except Exception as exc:  # noqa: BLE001 — explicit best-effort
        log.warning(
            "settings_audit_emit_failed",
            extra={
                "event": "SETTINGS_AUDIT_EMIT_FAILED",
                "event_type": event_type,
                "principal_id": principal_id,
                "tenant_id": tenant_id,
                "error": str(exc),
            },
        )


@router.get("")
@log_call("get_settings")
async def get_settings(
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)
    email, email_verified = _email_claims(ctx)

    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            """
            INSERT INTO platform.user_settings (
              tenant_id, principal_id, locale_code, timezone, ui_density, notification_prefs_json, updated_by
            ) VALUES ($1::uuid, $2::uuid, $3, 'UTC', 'comfortable', '{}'::jsonb, $2::uuid)
            ON CONFLICT (tenant_id, principal_id) DO NOTHING;
            """,
            tenant_id,
            principal_id,
            ctx.locale,
        )
        row = await conn.fetchrow(
            """
            SELECT tenant_id, principal_id, locale_code, timezone, ui_density,
                   notification_prefs_json, pending_email,
                   email_change_requested_at, password_reset_requested_at,
                   created_at, updated_at
            FROM platform.user_settings
            WHERE tenant_id = $1::uuid AND principal_id = $2::uuid;
            """,
            tenant_id,
            principal_id,
        )

    if row is None:
        raise AppError("SETTINGS_NOT_FOUND")

    links = keycloak_account_links()
    return {
        "tenant_id": tenant_id,
        "principal_id": principal_id,
        "identity": {
            "email": email,
            "email_verified": email_verified,
            "keycloak_account_url": links.account_console_url,
            "password_reset_url": links.password_reset_url,
            "email_update_url": links.email_update_url,
        },
        "preferences": {
            "locale_code": row["locale_code"],
            "timezone": row["timezone"],
            "ui_density": row["ui_density"],
            "notification_prefs": row["notification_prefs_json"] or {},
        },
        "email_change": {
            "pending_email": row["pending_email"],
            "requested_at": row["email_change_requested_at"].isoformat()
            if row["email_change_requested_at"]
            else None,
            "status": "pending" if row["pending_email"] else "none",
        },
        "password_reset": {
            "requested_at": row["password_reset_requested_at"].isoformat()
            if row["password_reset_requested_at"]
            else None,
        },
        "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
    }


@router.patch("/preferences")
@log_call("update_preferences")
async def update_preferences(
    payload: SettingsPreferencesPatch,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)

    if payload.locale_code not in SUPPORTED_LOCALES:
        raise AppError("SETTINGS_INVALID_LOCALE", meta={"locale_code": payload.locale_code})
    if payload.ui_density not in _ALLOWED_UI_DENSITY:
        raise AppError("SETTINGS_INVALID_UI_DENSITY", meta={"ui_density": payload.ui_density})

    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO platform.user_settings (
                tenant_id, principal_id, locale_code, timezone, ui_density, notification_prefs_json, updated_by
            ) VALUES (
                $1::uuid, $2::uuid, $3, $4, $5, $6::jsonb, $2::uuid
            )
            ON CONFLICT (tenant_id, principal_id)
            DO UPDATE SET
                locale_code = EXCLUDED.locale_code,
                timezone = EXCLUDED.timezone,
                ui_density = EXCLUDED.ui_density,
                notification_prefs_json = EXCLUDED.notification_prefs_json,
                updated_by = EXCLUDED.updated_by,
                updated_at = now()
            RETURNING locale_code, timezone, ui_density, notification_prefs_json, updated_at;
            """,
            tenant_id,
            principal_id,
            payload.locale_code,
            payload.timezone,
            payload.ui_density,
            payload.notification_prefs,
        )

    if row is None:
        raise AppError("SETTINGS_UPDATE_FAILED")

    return {
        "status": "updated",
        "preferences": {
            "locale_code": row["locale_code"],
            "timezone": row["timezone"],
            "ui_density": row["ui_density"],
            "notification_prefs": row["notification_prefs_json"] or {},
        },
        "updated_at": row["updated_at"].isoformat() if row["updated_at"] else None,
    }


@router.post("/password-reset")
@log_call("request_password_reset")
async def request_password_reset(
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)
    sub = _require_keycloak_sub(ctx)

    try:
        await _password_reset_limiter.check(f"{tenant_id}:{principal_id}")
    except RateLimitExceeded as exc:
        raise AppError("SETTINGS_RATE_LIMITED") from exc

    admin = _get_admin_client()

    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            """
            INSERT INTO platform.user_settings (
                tenant_id, principal_id, password_reset_requested_at, updated_by
            ) VALUES ($1::uuid, $2::uuid, now(), $2::uuid)
            ON CONFLICT (tenant_id, principal_id)
            DO UPDATE SET
                password_reset_requested_at = now(),
                updated_by = EXCLUDED.updated_by,
                updated_at = now();
            """,
            tenant_id,
            principal_id,
        )

        try:
            await admin.execute_actions_email(user_id=sub, actions=["UPDATE_PASSWORD"])
        except AppError as exc:
            await _emit_audit_safe(
                conn,
                tenant_id=tenant_id,
                principal_id=principal_id,
                event_type="user_password_reset_failed",
                payload={"error_code": exc.code},
            )
            raise

        await _emit_audit_safe(
            conn,
            tenant_id=tenant_id,
            principal_id=principal_id,
            event_type="user_password_reset_requested",
            payload={"delivery": "email"},
        )

    return {
        "status": "password_reset_requested",
        "delivery": "email",
        "action": "check_inbox",
        "password_reset_url": None,
    }


@router.post("/email-change")
@log_call("request_email_change")
async def request_email_change(
    payload: EmailChangeRequest,
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)
    sub = _require_keycloak_sub(ctx)
    new_email = payload.new_email.strip().lower()

    if "@" not in new_email or new_email.startswith("@") or new_email.endswith("@"):
        raise AppError("SETTINGS_INVALID_EMAIL", meta={"email": payload.new_email})

    try:
        await _email_change_limiter.check(f"{tenant_id}:{principal_id}")
    except RateLimitExceeded as exc:
        raise AppError("SETTINGS_RATE_LIMITED") from exc

    admin = _get_admin_client()

    async with rls_connection(pool, ctx) as conn:
        await conn.execute(
            """
            INSERT INTO platform.user_settings (
                tenant_id, principal_id, pending_email, email_change_requested_at, updated_by
            ) VALUES ($1::uuid, $2::uuid, $3, now(), $2::uuid)
            ON CONFLICT (tenant_id, principal_id)
            DO UPDATE SET
                pending_email = EXCLUDED.pending_email,
                email_change_requested_at = now(),
                updated_by = EXCLUDED.updated_by,
                updated_at = now();
            """,
            tenant_id,
            principal_id,
            new_email,
        )

        try:
            await admin.update_user_email(user_id=sub, new_email=new_email)
            await admin.execute_actions_email(user_id=sub, actions=["VERIFY_EMAIL"])
        except AppError as exc:
            await _emit_audit_safe(
                conn,
                tenant_id=tenant_id,
                principal_id=principal_id,
                event_type="user_email_change_failed",
                payload={
                    "error_code": exc.code,
                    "pending_email_masked": mask_email(new_email),
                },
            )
            raise

        await _emit_audit_safe(
            conn,
            tenant_id=tenant_id,
            principal_id=principal_id,
            event_type="user_email_change_requested",
            payload={
                "delivery": "email",
                "pending_email_masked": mask_email(new_email),
            },
        )

    return {
        "status": "email_change_requested",
        "pending_email": new_email,
        "delivery": "email",
        "action": "check_inbox",
        "email_update_url": None,
    }


@router.post("/email-change/verify-status")
@log_call("email_change_verify_status")
async def email_change_verify_status(
    ctx: SecurityContext = Depends(get_security_context),
    pool: Any = Depends(_require_pool),
) -> dict[str, Any]:
    tenant_id, principal_id = _require_identity(ctx)
    claim_email, claim_verified = _email_claims(ctx)

    async with rls_connection(pool, ctx) as conn:
        row = await conn.fetchrow(
            """
            SELECT pending_email, email_change_requested_at
            FROM platform.user_settings
            WHERE tenant_id = $1::uuid AND principal_id = $2::uuid;
            """,
            tenant_id,
            principal_id,
        )

        pending_email = str(row["pending_email"]).lower() if row and row["pending_email"] else None
        status = "none"
        if pending_email:
            if claim_email and claim_email.lower() == pending_email and claim_verified:
                status = "verified"
                await conn.execute(
                    """
                    UPDATE platform.user_settings
                    SET pending_email = NULL,
                        updated_by = $2::uuid,
                        updated_at = now()
                    WHERE tenant_id = $1::uuid AND principal_id = $2::uuid;
                    """,
                    tenant_id,
                    principal_id,
                )
                await _emit_audit_safe(
                    conn,
                    tenant_id=tenant_id,
                    principal_id=principal_id,
                    event_type="user_email_change_verified",
                    payload={"verified_email_masked": mask_email(claim_email)},
                )
            else:
                status = "pending"

    return {
        "status": status,
        "current_email": claim_email,
        "email_verified": claim_verified,
        "pending_email": None if status == "verified" else pending_email,
    }
