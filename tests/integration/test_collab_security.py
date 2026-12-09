"""COLLAB-SEC-001..003 on the production read and write paths, as the RLS-bound ``dibaso_app`` role."""

import uuid

import asyncpg
import pytest
from dibaso_collaboration.contracts import CommentCreateRequest, ThreadCreateRequest
from dibaso_collaboration.repository import get_comments, get_threads
from dibaso_collaboration.services import add_comment_with_event, create_thread_with_event
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

pytestmark = pytest.mark.integration

URN = "urn:dibaso:test:record:1"
TENANT = uuid.uuid4()


def _ctx(principal_type: str) -> SecurityContext:
    return SecurityContext(
        subject="s",
        tenant_id=TENANT,
        principal_id=uuid.uuid4(),
        principal_type=principal_type,
        roles=frozenset(),
        claims={},
    )


@pytest.fixture
async def app_pool(migrated_pool, pg_env):
    async with asyncpg.create_pool(
        pg_env.dsn, min_size=1, max_size=2, setup=lambda c: c.execute("SET ROLE dibaso_app")
    ) as pool:
        yield pool


async def _thread(pool, scope: str):
    return await create_thread_with_event(
        pool, _ctx("HUMAN"), ThreadCreateRequest(resource_urn=URN, visibility_scope=scope)
    )


async def test_external_principal_cannot_read_or_comment_on_internal_thread(app_pool):
    internal = await _thread(app_pool, "TENANT_INTERNAL")
    shared = await _thread(app_pool, "GROUP_SHARED")
    vendor = _ctx("VENDOR")

    assert [t.thread_id for t in await get_threads(app_pool, vendor, URN)] == [shared.thread_id]
    with pytest.raises(AppError) as read:
        await get_comments(app_pool, vendor, internal.thread_id)
    with pytest.raises(AppError) as write:
        await add_comment_with_event(
            app_pool, vendor, CommentCreateRequest(thread_id=internal.thread_id, body_markdown="x")
        )
    assert (read.value.code, write.value.code) == ("COLLAB_SCOPE_DENIED", "COLLAB_SCOPE_DENIED")


async def test_external_principal_cannot_be_mentioned_in_internal_thread(app_pool, migrated_pool):
    vendor_id = uuid.uuid4()
    async with migrated_pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO platform.principal_party_link (principal_id, party_id, link_type) VALUES ($1, $2, 'VENDOR')",
            vendor_id,
            uuid.uuid4(),
        )
    internal = await _thread(app_pool, "TENANT_INTERNAL")
    shared = await _thread(app_pool, "GROUP_SHARED")

    def mention(thread):
        return CommentCreateRequest(
            thread_id=thread.thread_id, body_markdown="@v", mentions=[vendor_id]
        )

    with pytest.raises(AppError) as denied:
        await add_comment_with_event(app_pool, _ctx("HUMAN"), mention(internal))
    assert denied.value.code == "COLLAB_MENTION_DENIED"
    assert (await add_comment_with_event(app_pool, _ctx("HUMAN"), mention(shared))).mentions_json


async def test_principal_link_types_is_not_executable_without_a_grant(migrated_pool):
    role = f"collab_probe_{uuid.uuid4().hex[:8]}"
    async with migrated_pool.acquire() as conn:
        await conn.execute(f"CREATE ROLE {role} NOLOGIN")
        try:
            await conn.execute(f"GRANT USAGE ON SCHEMA collab TO {role}")
            async with conn.transaction():
                await conn.execute(f"SET LOCAL ROLE {role}")
                with pytest.raises(asyncpg.InsufficientPrivilegeError):
                    await conn.fetch("SELECT * FROM collab.principal_link_types($1)", [TENANT])
        finally:
            await conn.execute(f"DROP OWNED BY {role}")
            await conn.execute(f"DROP ROLE {role}")


async def test_thread_cannot_be_wider_than_its_resource(app_pool, migrated_pool):
    async with migrated_pool.acquire() as conn:
        group_id = await conn.fetchval(
            "INSERT INTO collab.\"group\" (tenant_id, group_type, name) VALUES ($1, 'team', 'T') RETURNING group_id",
            TENANT,
        )
        await conn.execute(
            "INSERT INTO collab.resource_link (resource_urn, group_id, tenant_id, resource_kind, visibility_scope)"
            " VALUES ($1, $2, $3, 'record', 'EXPLICIT_ACL')",
            URN,
            group_id,
            TENANT,
        )

    with pytest.raises(AppError) as wider:
        await _thread(app_pool, "TENANT_INTERNAL")
    assert wider.value.code == "COLLAB_SCOPE_WIDER_THAN_RESOURCE"
    assert (await _thread(app_pool, "OWNER_CONFIDENTIAL")).visibility_scope == "OWNER_CONFIDENTIAL"
