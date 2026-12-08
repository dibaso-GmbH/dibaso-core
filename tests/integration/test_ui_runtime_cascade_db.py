"""discover_cascade against the initdb schema, which has no collab.notification_event, inside an RLS transaction."""

import uuid

import pytest
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime.cascade_discovery import discover_cascade


@pytest.mark.integration
@pytest.mark.asyncio
async def test_missing_history_table_leaves_the_transaction_usable(pg_pool, tenant_seed) -> None:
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
    async with rls_connection(pg_pool, ctx) as conn:
        roots, totals = await discover_cascade(
            conn=conn,
            principal_table="mdm.party",
            pk_values=[str(uuid.uuid4())],
            pk_column="party_id",
        )
        assert await conn.fetchval("SELECT 1") == 1
    assert roots
    assert totals == {"autoDelete": 0, "detach": 0, "blockers": 0, "historyPreserved": 0}
