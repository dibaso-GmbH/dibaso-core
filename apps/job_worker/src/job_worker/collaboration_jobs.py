"""Collaboration jobs: fan notification events out to inboxes, mark inbox rows pushed, expire old delivery attempts.

``collab_poll_loop`` runs fan-out and push every ``DIBASO_COLLAB_POLL_SECONDS`` (default 5) and, once an
hour, deletes delivery attempts older than ``DIBASO_COLLAB_ATTEMPT_RETENTION_DAYS`` (default 30). The
worker role bypasses RLS, so every statement spans all tenants and binds them explicitly.
"""

import asyncio
import logging
from datetime import timedelta
from typing import Any

from dibaso_collaboration.authorization import EXTERNAL_TYPES, INTERNAL_ONLY
from dibaso_common.db.rls import rls_connection
from dibaso_common.observability import log_call, start_named_span
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.settings import get_int, get_setting

log = logging.getLogger("job-worker")

_WORKER = SecurityContext(
    subject="worker",
    tenant_id=None,
    principal_id=None,
    principal_type="AGENT",
    roles=frozenset({"agent_identity"}),
    claims={},
)


async def _run(pool: Any, sql: str, *args: Any) -> int:
    async with rls_connection(pool, _WORKER) as conn:
        result = await conn.execute(sql, *args)
    return int(result.split()[-1])


@log_call("fan_out_pending_events")
async def fan_out_pending_events(pool: Any) -> int:
    """Give every current member of the groups linked to an event's resource, except the actor, one inbox row.

    Vendor and customer principals get no row when the event's thread, or the resource link if the
    event names no thread, is internal-only. Each event is fanned out once, recipients or not; a
    retried event adds no duplicate rows.
    """
    return await _run(
        pool,
        """
        WITH events AS (
            UPDATE collab.notification_event SET fanned_out_at = now()
            WHERE event_id IN (
                SELECT event_id FROM collab.notification_event WHERE fanned_out_at IS NULL
                ORDER BY time LIMIT 100 FOR UPDATE SKIP LOCKED
            )
            RETURNING event_id, tenant_id, resource_urn, actor_principal_id, data_json
        )
        INSERT INTO collab.notification_inbox (tenant_id, principal_id, event_id)
        SELECT DISTINCT e.tenant_id, gm.principal_id, e.event_id
        FROM events e
        JOIN collab.resource_link rl ON rl.resource_urn = e.resource_urn AND rl.tenant_id = e.tenant_id
        JOIN collab.group_membership gm ON gm.group_id = rl.group_id
            AND (gm.active_from IS NULL OR gm.active_from <= now())
            AND (gm.active_to IS NULL OR gm.active_to > now())
        LEFT JOIN collab.thread t
            ON t.tenant_id = e.tenant_id AND t.thread_id::text = e.data_json->>'thread_id'
        LEFT JOIN platform.principal_party_link pl ON pl.principal_id = gm.principal_id
        WHERE gm.principal_id IS DISTINCT FROM e.actor_principal_id
          AND NOT (coalesce(t.visibility_scope, rl.visibility_scope) = ANY($1::text[])
                   AND coalesce(pl.link_type, '') = ANY($2::text[]))
        ON CONFLICT (tenant_id, principal_id, event_id) DO NOTHING
        """,
        sorted(INTERNAL_ONLY),
        sorted(EXTERNAL_TYPES),
    )


@log_call("deliver_push_notifications")
async def deliver_push_notifications(pool: Any) -> int:
    """Mark up to 100 pending inbox rows DELIVERED and record a push attempt for each."""
    return await _run(
        pool,
        """
        WITH delivered AS (
            UPDATE collab.notification_inbox SET delivery_state = 'DELIVERED', updated_at = now()
            WHERE inbox_id IN (
                SELECT inbox_id FROM collab.notification_inbox WHERE delivery_state = 'PENDING'
                ORDER BY created_at LIMIT 100 FOR UPDATE SKIP LOCKED
            )
            RETURNING inbox_id
        )
        INSERT INTO collab.notification_delivery_attempt (inbox_id, channel, status)
        SELECT inbox_id, 'push', 'OK' FROM delivered
        """,
    )


@log_call("expire_delivery_attempts")
async def expire_delivery_attempts(pool: Any, retention: timedelta) -> int:
    return await _run(
        pool,
        "DELETE FROM collab.notification_delivery_attempt WHERE created_at < now() - $1::interval",
        retention,
    )


async def collab_poll_loop(pool: Any) -> None:
    interval = float(get_setting("DIBASO_COLLAB_POLL_SECONDS", "5"))
    retention = timedelta(days=get_int("DIBASO_COLLAB_ATTEMPT_RETENTION_DAYS", 30))
    next_cleanup = 0.0
    while True:
        try:
            with start_named_span("worker.collab_poll", attributes={"service.name": "job-worker"}):
                await fan_out_pending_events(pool)
                await deliver_push_notifications(pool)
                if (now := asyncio.get_running_loop().time()) >= next_cleanup:
                    await expire_delivery_attempts(pool, retention)
                    next_cleanup = now + 3600
        except Exception:
            log.exception("collab_poll_failed", extra={"event": "collab_poll_failed"})
        await asyncio.sleep(interval)
