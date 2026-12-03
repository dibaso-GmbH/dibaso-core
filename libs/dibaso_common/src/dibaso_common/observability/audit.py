from __future__ import annotations

import json
from typing import Any
from uuid import UUID

from .context import current_request_context


def make_audit_payload(*, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    ctx = current_request_context()
    data = dict(payload or {})
    if ctx:
        data.setdefault("request_id", ctx.request_id)
        data.setdefault("trace_id", ctx.trace_id)
        data.setdefault("route", ctx.route)
        data.setdefault("method", ctx.method)
    return data


async def write_audit_event(
    conn: Any,
    *,
    tenant_id: UUID,
    actor_type: str,
    event_type: str,
    object_type: str | None = None,
    object_id: str | None = None,
    principal_id: UUID | None = None,
    payload: dict[str, Any] | None = None,
) -> None:
    data = make_audit_payload(payload=payload)
    # WRITE — not catalog-managed (append-only audit)
    await conn.execute(
        """
        INSERT INTO audit.event_log (tenant_id, principal_id, actor_type, event_type, object_type, object_id, payload, trace_id)
        VALUES ($1, $2, $3, $4, $5, $6, $7::jsonb, $8)
        """,
        tenant_id,
        principal_id,
        actor_type,
        event_type,
        object_type,
        object_id,
        json.dumps(data),
        data.get("trace_id"),
    )
