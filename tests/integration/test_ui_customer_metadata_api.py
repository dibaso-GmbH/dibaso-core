from __future__ import annotations

import uuid

import httpx
import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_ui_customer_schema_endpoint_reflects_extension_columns(
    ui_app, pg_pool, tenant_seed, dev_auth_headers
):
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute("ALTER TABLE mdm.customer_profile_ext ADD COLUMN notes text NULL")
        await conn.execute(
            "ALTER TABLE mdm.customer_profile_ext ADD COLUMN linkedin_profile_url text NULL"
        )
    finally:
        await pg_pool.release(conn)

    transport = httpx.ASGITransport(app=ui_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get(
            "/v1/ui/entities/customer/schema", headers=dev_auth_headers(tenant_id)
        )

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    keys = {f["key"] for f in payload["fields"]}
    assert "notes" in keys
    assert "linkedin_profile_url" in keys
