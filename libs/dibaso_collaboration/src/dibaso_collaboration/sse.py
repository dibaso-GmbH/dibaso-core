"""Server-sent events for the caller's new inbox rows, polled every two seconds."""

import asyncio
import json
from collections.abc import AsyncIterator
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.eventing import EventCategory, EventEnvelope
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

from dibaso_collaboration.repository import notification_subject

_NEW_ROWS = """
SELECT i.created_at, e.*
FROM collab.notification_inbox i
JOIN collab.notification_event e ON e.event_id = i.event_id
WHERE i.tenant_id = $1 AND i.principal_id = $2 AND i.created_at > $3
ORDER BY i.created_at
LIMIT 20
"""


@log_call("collaboration_event_stream")
async def collaboration_event_stream(pool: Any, ctx: SecurityContext) -> AsyncIterator[str]:
    """One unnamed ``text/event-stream`` message per inbox row created after the stream opened."""
    async with rls_connection(pool, ctx) as conn:
        seen = await conn.fetchval("SELECT now()")
    while True:
        async with rls_connection(pool, ctx) as conn:
            rows = await conn.fetch(_NEW_ROWS, ctx.tenant_id, ctx.principal_id, seen)
        for row in rows:
            envelope = EventEnvelope(
                event_id=row["event_id"],
                type=row["type"],
                source=row["source"],
                category=EventCategory.COLLABORATION,
                subject=notification_subject(row, ctx.locale),
                resource_urn=row["resource_urn"],
                tenant_id=row["tenant_id"],
                actor_principal_id=row["actor_principal_id"],
                data=json.loads(row["data_json"]),
                occurred_at=row["time"],
            )
            yield f"id: {row['event_id']}\ndata: {envelope.model_dump_json()}\n\n"
            seen = row["created_at"]
        if not rows:
            yield ": keepalive\n\n"
        await asyncio.sleep(2)
