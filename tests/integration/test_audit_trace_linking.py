import json
import uuid

import pytest
from dibaso_common.observability import (
    bind_request_context,
    clear_request_context,
    write_audit_event,
)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_write_audit_event_persists_trace(pg_env, tenant_seed):
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    bind_request_context(
        request_id="req-test", trace_id="trace-test", span_id="span-test", service_name="test"
    )
    conn = await pg_env.connect()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await write_audit_event(
            conn,
            tenant_id=tenant_id,
            actor_type="SYSTEM",
            event_type="test.event",
            payload={"x": 1},
        )
        row = await conn.fetchrow(
            "SELECT payload, trace_id FROM audit.event_log WHERE tenant_id = $1 ORDER BY id DESC LIMIT 1",
            tenant_id,
        )
        assert row["trace_id"] == "trace-test"
        assert json.loads(row["payload"])["request_id"] == "req-test"
    finally:
        clear_request_context()
        await conn.close()
