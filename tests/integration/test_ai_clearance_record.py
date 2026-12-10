"""The AI clearance record (plan 199 C2): written by the application role, readable by its tenant only, never rewritten."""

import json
import uuid

import asyncpg
import pytest
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.clearance import record_clearance
from dibaso_common.security.security_context import SecurityContext

pytestmark = pytest.mark.integration


def _ctx() -> SecurityContext:
    return SecurityContext(
        subject="assistant",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset({"tenant_user"}),
        claims={},
    )


async def test_the_record_is_insert_only_and_tenant_scoped(migrated_pool, pg_env):
    ctx = _ctx()
    record = {
        "zone": "EXTERNAL",
        "mode": "enforce",
        "columns": {
            "mdm.person.last_name": {
                "classification": "PERSONAL",
                "level": "PLACEHOLDER",
                "count": 3,
            }
        },
        "withheld": ["mdm.person.last_name"],
    }
    async with asyncpg.create_pool(
        pg_env.dsn, min_size=1, max_size=1, setup=lambda c: c.execute("SET ROLE dibaso_app")
    ) as app_pool:
        await record_clearance(app_pool, ctx, purpose="mcp_tool", name="customer_search", **record)

        async with rls_connection(app_pool, ctx) as conn:
            row = await conn.fetchrow(
                "SELECT actor_type, object_type, object_id, payload::text AS payload"
                " FROM audit.event_log WHERE event_type = 'AI_DATA_CLEARANCE'"
            )
            for statement in (
                "UPDATE audit.event_log SET payload = '{}'",
                "DELETE FROM audit.event_log",
            ):
                with pytest.raises(asyncpg.InsufficientPrivilegeError):
                    async with conn.transaction():
                        await conn.execute(statement)
        async with rls_connection(app_pool, _ctx()) as conn:
            assert await conn.fetchval("SELECT count(*) FROM audit.event_log") == 0

    assert (row["actor_type"], row["object_type"], row["object_id"]) == (
        "AGENT",
        "mcp_tool",
        "customer_search",
    )
    assert json.loads(row["payload"]) == record
