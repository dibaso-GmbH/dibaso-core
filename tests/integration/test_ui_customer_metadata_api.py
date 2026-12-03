from __future__ import annotations

import uuid

import core_api.main as core_main
import httpx
import pytest
from dibaso_examples.master_data import set_pool as set_master_data_pool


@pytest.mark.integration
@pytest.mark.asyncio
async def test_ui_customer_schema_endpoint_reflects_extension_columns(
    pg_pool, tenant_seed, dev_auth_headers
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

    core_main._pool = pg_pool
    set_master_data_pool(pg_pool)
    if not getattr(core_main, "_test_ui_runtime_mounted", False):
        from dibaso_examples import register_ui_entities
        from dibaso_ui_runtime import bootstrap_ui_runtime

        router, registry, overlay = bootstrap_ui_runtime(pool=pg_pool)
        register_ui_entities(registry, pool=pg_pool)
        core_main.app.include_router(router)
        core_main._test_ui_runtime_mounted = True  # type: ignore[attr-defined]

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get(
            "/v1/ui/entities/customer/schema", headers=dev_auth_headers(tenant_id)
        )

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    keys = {f["key"] for f in payload["fields"]}
    assert "notes" in keys
    assert "linkedin_profile_url" in keys
