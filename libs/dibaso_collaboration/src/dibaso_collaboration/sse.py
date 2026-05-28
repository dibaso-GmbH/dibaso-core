"""SSE helper for streaming collaboration events."""

from __future__ import annotations
from dibaso_common.observability import log_call

import asyncio
import json
import uuid
from collections.abc import AsyncIterator
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.eventing import serialize_envelope
from dibaso_common.security.security_context import SecurityContext

from dibaso_collaboration.events import build_collab_event


@log_call("collaboration_event_stream")
async def collaboration_event_stream(
    pool: Any,
    ctx: SecurityContext,
    *,
    poll_interval: float = 2.0,
) -> AsyncIterator[str]:
    """Yield ``text/event-stream`` formatted lines for collaboration events.

    Uses polling against ``collab.notification_inbox`` for new rows
    addressed to the current principal.  A LISTEN/NOTIFY upgrade is a
    future improvement.
    """
    last_seen_at = None

    while True:
        sql = """
        SELECT i.inbox_id, i.event_id, i.created_at,
               e.type, e.subject, e.resource_urn, e.data_json, e.time,
               e.actor_principal_id, e.tenant_id
        FROM collab.notification_inbox i
        JOIN collab.notification_event e ON e.event_id = i.event_id
        WHERE i.delivery_state = 'PENDING'
        """
        params: list = []
        if last_seen_at is not None:
            sql += " AND i.created_at > $1"
            params.append(last_seen_at)
        sql += " ORDER BY i.created_at ASC LIMIT 20"

        async with rls_connection(pool, ctx) as conn:
            rows = await conn.fetch(sql, *params)

        for row in rows:
            envelope = build_collab_event(
                type=row["type"],
                tenant_id=row["tenant_id"],
                resource_urn=row["resource_urn"],
                actor_principal_id=row["actor_principal_id"],
                data=row["data_json"] if isinstance(row["data_json"], dict) else {},
                subject=row["subject"],
            )
            yield f"event: {envelope.type}\ndata: {serialize_envelope(envelope)}\nid: {envelope.event_id}\n\n"
            last_seen_at = row["created_at"]

        if not rows:
            # Send a keep-alive comment to prevent connection timeout
            yield ": keepalive\n\n"

        await asyncio.sleep(poll_interval)
