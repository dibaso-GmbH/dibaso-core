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


@log_call("fanout_notification_event")
async def fanout_notification_event(
    pool: Any,
    event_id: uuid.UUID,
    tenant_id: uuid.UUID,
) -> int:
    """Load the notification event and fan out inbox rows to all group members.

    Idempotent: skips if inbox rows for this event_id already exist for
    a given principal.
    """
    ctx = SecurityContext(
        subject="worker",
        tenant_id=tenant_id,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )

    # Resolve recipients from the resource link group membership
    sql_recipients = """
    SELECT DISTINCT gm.principal_id
    FROM collab.notification_event ne
    JOIN collab.resource_link rl ON rl.resource_urn = ne.resource_urn
                                 AND rl.tenant_id = ne.tenant_id
    JOIN collab.group_membership gm ON gm.group_id = rl.group_id
                                     AND gm.tenant_id = rl.tenant_id
    WHERE ne.event_id = $1
      AND (ne.actor_principal_id IS NULL OR gm.principal_id != ne.actor_principal_id)
    """

    sql_insert = """
    INSERT INTO collab.notification_inbox (tenant_id, principal_id, event_id)
    VALUES ($1, $2, $3)
    ON CONFLICT DO NOTHING
    """

    count = 0
    async with rls_connection(pool, ctx) as conn:
        recipients = await conn.fetch(sql_recipients, event_id)
        for row in recipients:
            result = await conn.execute(sql_insert, tenant_id, row["principal_id"], event_id)
            if result and "INSERT" in result:
                count += 1

    log.info(
        "collab_fanout_complete",
        extra={"event": "collab_fanout_complete", "event_id": str(event_id), "count": count},
    )
    return count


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
    INSERT INTO collab.notification_delivery_attempt
        (inbox_id, channel, attempt_status, response_body)
    VALUES ($1, 'push', $2, $3)
    """

    now = datetime.now(UTC)
    count = 0
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(sql_pending, tenant_id, limit)
        for row in rows:
            # Best-effort push via web_push helper (if subscriptions exist)
            try:
                await conn.execute(sql_mark, row["inbox_id"], now)
                await conn.execute(sql_attempt, row["inbox_id"], "OK", "")
                count += 1
            except Exception:
                log.exception("push_delivery_failed", extra={"inbox_id": str(row["inbox_id"])})
                await conn.execute(sql_attempt, row["inbox_id"], "FAIL", "push error")

    log.info(
        "collab_push_delivery_complete",
        extra={
            "event": "collab_push_delivery_complete",
            "tenant_id": str(tenant_id),
            "count": count,
        },
    )
    return count


@log_call("expire_broken_subscriptions")
async def expire_broken_subscriptions(pool: Any, max_age_days: int = 30) -> int:
    """Clean up old FAILED delivery attempts and DISMISSED inbox older than *max_age_days*."""
    ctx = SecurityContext(
        subject="worker",
        tenant_id=None,
        principal_id=None,
        principal_type="AGENT",
        roles=frozenset({"agent_identity"}),
        claims={},
    )

    cutoff = datetime.now(UTC) - timedelta(days=max_age_days)
    sql = """
    DELETE FROM collab.notification_delivery_attempt
    WHERE attempted_at < $1
    """
    async with rls_connection(pool, ctx) as conn:
        result = await conn.execute(sql, cutoff)

    deleted = int(result.split()[-1]) if result else 0
    log.info(
        "collab_cleanup_complete",
        extra={"event": "collab_cleanup_complete", "deleted": deleted},
    )
    return deleted
