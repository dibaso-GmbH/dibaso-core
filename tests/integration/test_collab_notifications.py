"""Notification fan-out and push delivery in the job worker against a migrated Postgres."""

import uuid
from datetime import timedelta

import pytest
from job_worker.collaboration_jobs import (
    deliver_push_notifications,
    expire_delivery_attempts,
    fanout_notification_event,
)

pytestmark = pytest.mark.integration

URN = "urn:dibaso:test:record:1"


async def _linked_group(conn, tenant: uuid.UUID, *members: uuid.UUID) -> None:
    group_id = await conn.fetchval(
        "INSERT INTO collab.\"group\" (tenant_id, group_type, name) VALUES ($1, 'team', 'T') RETURNING group_id",
        tenant,
    )
    await conn.executemany(
        "INSERT INTO collab.group_membership (group_id, principal_id) VALUES ($1, $2)",
        [(group_id, m) for m in members],
    )
    await conn.execute(
        "INSERT INTO collab.resource_link (resource_urn, group_id, tenant_id, resource_kind, visibility_scope)"
        " VALUES ($1, $2, $3, 'record', 'GROUP_SHARED')",
        URN,
        group_id,
        tenant,
    )


async def _event(conn, tenant: uuid.UUID, actor: uuid.UUID | None, urn: str = URN) -> uuid.UUID:
    return await conn.fetchval(
        "INSERT INTO collab.notification_event (tenant_id, type, source, resource_urn, actor_principal_id)"
        " VALUES ($1, 'collab.thread.created', 'core_api', $2, $3) RETURNING event_id",
        tenant,
        urn,
        actor,
    )


async def test_linked_group_member_gets_inbox_row(migrated_pool):
    tenant, actor, member = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    async with migrated_pool.acquire() as conn:
        await _linked_group(conn, tenant, actor, member)
        event_id = await _event(conn, tenant, actor)

    assert await fanout_notification_event(migrated_pool, event_id, tenant) == 1

    async with migrated_pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT principal_id FROM collab.notification_inbox WHERE event_id = $1", event_id
        )
    assert [r["principal_id"] for r in rows] == [member]


async def _inbox(conn, tenant: uuid.UUID) -> uuid.UUID:
    event_id = await _event(conn, tenant, None)
    return await conn.fetchval(
        "INSERT INTO collab.notification_inbox (tenant_id, principal_id, event_id) VALUES ($1, $2, $3) RETURNING inbox_id",
        tenant,
        uuid.uuid4(),
        event_id,
    )


async def test_push_delivery_marks_delivered_and_records_attempt(migrated_pool):
    tenant = uuid.uuid4()
    async with migrated_pool.acquire() as conn:
        inbox_id = await _inbox(conn, tenant)

    assert await deliver_push_notifications(migrated_pool, tenant) == 1

    async with migrated_pool.acquire() as conn:
        state = await conn.fetchval(
            "SELECT delivery_state FROM collab.notification_inbox WHERE inbox_id = $1", inbox_id
        )
        attempts = await conn.fetch(
            "SELECT channel, status FROM collab.notification_delivery_attempt WHERE inbox_id = $1",
            inbox_id,
        )
    assert state == "DELIVERED"
    assert [tuple(a) for a in attempts] == [("push", "OK")]


async def test_expire_delivery_attempts_keeps_recent_ones(migrated_pool):
    async with migrated_pool.acquire() as conn:
        inbox_id = await _inbox(conn, uuid.uuid4())
        await conn.executemany(
            "INSERT INTO collab.notification_delivery_attempt (inbox_id, channel, status, created_at)"
            " VALUES ($1, 'push', 'OK', now() - make_interval(days => $2))",
            [(inbox_id, 31), (inbox_id, 1)],
        )

    assert await expire_delivery_attempts(migrated_pool, timedelta(days=30)) == 1

    async with migrated_pool.acquire() as conn:
        assert await conn.fetchval("SELECT count(*) FROM collab.notification_delivery_attempt") == 1
