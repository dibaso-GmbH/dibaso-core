"""Tenant settings routes (plan 200 P4): tenant admins read and change the settings the domain packages declare."""

from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.deps import require_any_role
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import read_tenant_setting, write_tenant_setting
from dibaso_einvoice.inbound import SETTINGS as EINVOICE_SETTINGS
from fastapi import APIRouter, Depends
from pydantic import BaseModel

router = APIRouter(prefix="/v1/tenant/settings", tags=["tenant-settings"])
_admin = require_any_role("tenant_admin")
_DEFAULTS: dict[str, Any] = {**EINVOICE_SETTINGS}
_pool: Any = None


def set_pool(pool: Any) -> None:
    global _pool
    _pool = pool


class TenantSettingValue(BaseModel):
    value: Any


def _default(key: str) -> Any:
    if key not in _DEFAULTS:
        raise AppError("TENANT_SETTING_NOT_FOUND", meta={"key": key})
    return _DEFAULTS[key]


@router.get("/{key}")
async def get_tenant_setting(key: str, ctx: SecurityContext = Depends(_admin)) -> dict[str, Any]:
    default = _default(key)
    async with rls_connection(_pool, ctx) as conn:
        return {"key": key, "value": await read_tenant_setting(conn, ctx.tenant_id, key, default)}


@router.put("/{key}")
async def put_tenant_setting(
    key: str, body: TenantSettingValue, ctx: SecurityContext = Depends(_admin)
) -> dict[str, Any]:
    if type(body.value) is not type(_default(key)):
        raise AppError("TENANT_SETTING_INVALID", meta={"key": key})
    async with rls_connection(_pool, ctx) as conn:
        await write_tenant_setting(conn, ctx, key, body.value)
    return {"key": key, "value": body.value}
