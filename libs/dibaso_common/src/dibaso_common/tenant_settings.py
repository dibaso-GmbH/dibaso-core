"""Tenant settings (plan 200 P4): one JSON value per tenant and key in platform.tenant_setting; every change is audited."""

import json
from typing import Any

from dibaso_common.observability.audit import write_audit_event
from dibaso_common.security.security_context import SecurityContext


async def read_tenant_setting(conn: Any, tenant_id: Any, key: str, default: Any) -> Any:
    value = await conn.fetchval(
        "SELECT value::text FROM platform.tenant_setting WHERE tenant_id = $1 AND key = $2",
        tenant_id,
        key,
    )
    return default if value is None else json.loads(value)


async def write_tenant_setting(conn: Any, ctx: SecurityContext, key: str, value: Any) -> None:
    """Store the value and write a TENANT_SETTING_CHANGED audit event with the old and new value, in the caller's transaction."""
    old = await conn.fetchval(
        "SELECT value::text FROM platform.tenant_setting"
        " WHERE tenant_id = $1 AND key = $2 FOR UPDATE",
        ctx.tenant_id,
        key,
    )
    await conn.execute(
        """
        INSERT INTO platform.tenant_setting (tenant_id, key, value, updated_by)
        VALUES ($1, $2, $3::jsonb, $4)
        ON CONFLICT (tenant_id, key)
        DO UPDATE SET value = EXCLUDED.value, updated_by = EXCLUDED.updated_by, updated_at = now()
        """,
        ctx.tenant_id,
        key,
        json.dumps(value),
        str(ctx.principal_id or ctx.subject),
    )
    await write_audit_event(
        conn,
        tenant_id=ctx.tenant_id,
        principal_id=ctx.principal_id,
        actor_type="HUMAN",
        event_type="TENANT_SETTING_CHANGED",
        object_type="tenant_setting",
        object_id=key,
        payload={"old": None if old is None else json.loads(old), "new": value},
    )
