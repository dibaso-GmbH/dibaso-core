"""OmnibarService against Postgres: a resolver that fails in SQL must not break the others."""

import uuid

import pytest
from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime import OmnibarService


@pytest.mark.integration
@pytest.mark.asyncio
async def test_failing_resolver_does_not_abort_the_transaction(pg_pool, tenant_seed) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    ctx = SecurityContext(
        subject="test-subject",
        tenant_id=tenant_id,
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset({"tenant_user"}),
        claims={},
    )

    async def broken(conn, *_args):
        await conn.fetch("SELECT 'not-a-uuid'::uuid")

    async def working(conn, *_args):
        return {"intent": "navigate_list", "n": await conn.fetchval("SELECT 1"), "alternatives": []}

    svc = OmnibarService(pg_pool)
    svc.register("broken", broken)
    svc.register("working", working)

    assert await svc.resolve(ctx, "list customers") == {
        "intent": "navigate_list",
        "n": 1,
        "alternatives": [],
    }
    assert (await svc.history(ctx, limit=10, offset=0))["total"] == 1
