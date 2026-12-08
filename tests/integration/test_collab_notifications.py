"""Notification fan-out and push delivery in the job worker against a migrated Postgres."""

import uuid
from dataclasses import replace
from datetime import timedelta

import pytest
from alembic import command
from dibaso_collaboration.contracts import ThreadCreateRequest
from dibaso_collaboration.repository import get_inbox
from dibaso_collaboration.services import create_thread_with_event
from dibaso_common.security.security_context import SecurityContext
from job_worker.collaboration_jobs import (
    deliver_push_notifications,
    expire_delivery_attempts,
    fan_out_pending_events,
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

    assert await fan_out_pending_events(migrated_pool) == 1

    async with migrated_pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT principal_id FROM collab.notification_inbox WHERE event_id = $1", event_id
        )
    assert [r["principal_id"] for r in rows] == [member]


async def test_events_without_recipients_do_not_block_and_retries_add_no_duplicates(migrated_pool):
    tenant, member = uuid.uuid4(), uuid.uuid4()
    async with migrated_pool.acquire() as conn:
        await _linked_group(conn, tenant, member)
        orphans = [await _event(conn, tenant, None, "urn:dibaso:test:unlinked") for _ in range(101)]
        event_id = await _event(conn, tenant, None)

    assert await fan_out_pending_events(migrated_pool) == 0
    assert await fan_out_pending_events(migrated_pool) == 1
    async with migrated_pool.acquire() as conn:
        await conn.execute(
            "UPDATE collab.notification_event SET fanned_out_at = NULL WHERE event_id = $1",
            event_id,
        )
    assert await fan_out_pending_events(migrated_pool) == 0

    async with migrated_pool.acquire() as conn:
        pending = await conn.fetchval(
            "SELECT count(*) FROM collab.notification_event WHERE fanned_out_at IS NULL"
        )
        inbox = await conn.fetchval(
            "SELECT count(*) FROM collab.notification_inbox WHERE event_id = $1", event_id
        )
    assert (len(orphans), pending, inbox) == (101, 0, 1)


async def test_migration_merges_duplicate_inbox_rows(pg_env, alembic_cfg):
    command.upgrade(alembic_cfg, "0014")
    conn = await pg_env.connect()
    try:
        tenant = uuid.uuid4()
        event_id = await _event(conn, tenant, None)
        first, second = [
            await conn.fetchval(
                "INSERT INTO collab.notification_inbox (tenant_id, principal_id, event_id, created_at)"
                " VALUES ($1, $2, $3, now() + make_interval(secs => $4)) RETURNING inbox_id",
                tenant,
                tenant,
                event_id,
                offset,
            )
            for offset in (0, 1)
        ]
        await conn.execute(
            "INSERT INTO collab.notification_delivery_attempt (inbox_id, channel, status) VALUES ($1, 'push', 'OK')",
            second,
        )

        command.upgrade(alembic_cfg, "head")
        assert await conn.fetch("SELECT inbox_id FROM collab.notification_inbox") == [(first,)]
        assert (
            await conn.fetchval("SELECT inbox_id FROM collab.notification_delivery_attempt")
            == first
        )
        assert await conn.fetchval(
            "SELECT fanned_out_at IS NOT NULL FROM collab.notification_event"
        )

        command.downgrade(alembic_cfg, "0014")
        assert not await conn.fetchval(
            "SELECT count(*) FROM information_schema.columns WHERE column_name = 'fanned_out_at'"
        )
    finally:
        await conn.close()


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


async def test_inbox_subject_is_resolved_in_the_reader_locale(migrated_pool):
    tenant, member = uuid.uuid4(), uuid.uuid4()
    async with migrated_pool.acquire() as conn:
        await _linked_group(conn, tenant, member)
    actor = SecurityContext(
        subject="a",
        tenant_id=tenant,
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset(),
        claims={},
    )
    await create_thread_with_event(
        migrated_pool, actor, ThreadCreateRequest(resource_urn=URN, visibility_scope="GROUP_SHARED")
    )
    await fan_out_pending_events(migrated_pool)

    reader = replace(actor, principal_id=member, locale="de-DE")
    assert [i.event_subject for i in await get_inbox(migrated_pool, reader)] == [
        f"Neuer Thread zu {URN}"
    ]
