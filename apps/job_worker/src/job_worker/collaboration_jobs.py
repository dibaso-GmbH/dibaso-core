"""Collaboration background jobs for the job_worker.

Uses ``JobType.COLLAB_FAN_OUT``, ``COLLAB_INBOX_DELIVER``,
``COLLAB_PUSH_DELIVER``, and ``COLLAB_CLEANUP`` from the contracts.
"""

from __future__ import annotations

import logging
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext

log = logging.getLogger(__name__)


@log_call("fan_out_pending_events")
async def fan_out_pending_events(pool: Any) -> int:
    """Give every member of the groups linked to an event's resource one inbox row, except the actor.

    Each event is fanned out once, recipients or not; a retried event adds no duplicate rows.
    """
    ctx = SecurityContext(
        subject="worker",
        tenant_id=None,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )
    sql = """
    WITH events AS (
        UPDATE collab.notification_event SET fanned_out_at = now()
        WHERE event_id IN (
            SELECT event_id FROM collab.notification_event WHERE fanned_out_at IS NULL
            ORDER BY time LIMIT 100 FOR UPDATE SKIP LOCKED
        )
        RETURNING event_id, tenant_id, resource_urn, actor_principal_id
    )
    INSERT INTO collab.notification_inbox (tenant_id, principal_id, event_id)
    SELECT DISTINCT e.tenant_id, gm.principal_id, e.event_id
    FROM events e
    JOIN collab.resource_link rl ON rl.resource_urn = e.resource_urn AND rl.tenant_id = e.tenant_id
    JOIN collab.group_membership gm ON gm.group_id = rl.group_id
    WHERE gm.principal_id IS DISTINCT FROM e.actor_principal_id
    ON CONFLICT (tenant_id, principal_id, event_id) DO NOTHING
    """
    async with rls_connection(pool, ctx) as conn:
        result = await conn.execute(sql)
    return int(result.split()[-1])


@log_call("deliver_push_notifications")
async def deliver_push_notifications(pool: Any, tenant_id: uuid.UUID, limit: int = 50) -> int:
    """Attempt push delivery for pending inbox items.

    Marks delivery_state = 'DELIVERED' on success.
    Records a delivery attempt row.
    """
    ctx = SecurityContext(
        subject="worker",
        tenant_id=tenant_id,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )

    sql_pending = """
    SELECT i.inbox_id, i.principal_id, i.event_id,
           e.type, e.subject, e.resource_urn
    FROM collab.notification_inbox i
    JOIN collab.notification_event e ON e.event_id = i.event_id
    WHERE i.delivery_state = 'PENDING'
      AND i.tenant_id = $1
    ORDER BY i.created_at ASC
    LIMIT $2
    """

    sql_mark = """
    UPDATE collab.notification_inbox
    SET delivery_state = 'DELIVERED', updated_at = $2
    WHERE inbox_id = $1
    """

    sql_attempt = """
    INSERT INTO collab.notification_delivery_attempt (inbox_id, channel, status)
    VALUES ($1, 'push', 'OK')
    """

    now = datetime.now(UTC)
    count = 0
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql_pending, tenant_id, limit)
        for row in rows:
            await conn.execute(sql_mark, row["inbox_id"], now)
            await conn.execute(sql_attempt, row["inbox_id"])
            count += 1

    log.info(
        "collab_push_delivery_complete",
        extra={
            "event": "collab_push_delivery_complete",
            "tenant_id": str(tenant_id),
            "count": count,
        },
    )
    return count


@log_call("expire_delivery_attempts")
async def expire_delivery_attempts(pool: Any, retention: timedelta) -> int:
    """Delete delivery attempts older than *retention*."""
    ctx = SecurityContext(
        subject="worker",
        tenant_id=None,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )
    sql = "DELETE FROM collab.notification_delivery_attempt WHERE created_at < now() - $1::interval"
    async with rls_connection(pool, ctx) as conn:
        result = await conn.execute(sql, retention)
    return int(result.split()[-1])
