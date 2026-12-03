from __future__ import annotations

import uuid

import core_api.main as core_main
import httpx
import pytest
from dibaso_examples.master_data import set_pool as set_master_data_pool


@pytest.mark.integration
@pytest.mark.asyncio
async def test_ui_customer_data_endpoints_return_list_and_card(
    pg_pool, tenant_seed, dev_auth_headers
):
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    party_id = uuid.uuid4()
    location_id = uuid.uuid4()

    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO mdm.party(tenant_id, party_id, party_type) VALUES($1, $2, 'PERSON')",
            tenant_id,
            party_id,
        )
        await conn.execute(
            "INSERT INTO mdm.person(tenant_id, party_id, first_name, last_name, full_name_key, phonetic_tokens) VALUES($1, $2, $3, $4, $5, ARRAY['RNR'])",
            tenant_id,
            party_id,
            "Rainer",
            "Meyer",
            "RAINER|MEYER",
        )
        await conn.execute(
            "INSERT INTO mdm.party_role(tenant_id, party_id, role_code) VALUES($1, $2, 'CUSTOMER')",
            tenant_id,
            party_id,
        )
        await conn.execute(
            "INSERT INTO mdm.location(tenant_id, location_id, country_code, postal_code, city, street_line, normalized_json, address_hash) VALUES($1, $2, 'CH', '1204', 'GENEVE', 'RHONESTRASSE 14', '{}'::jsonb, 'addr_hash_test_ui')",
            tenant_id,
            location_id,
        )
        await conn.execute(
            "INSERT INTO mdm.party_location(tenant_id, party_id, location_id) VALUES($1, $2, $3)",
            tenant_id,
            party_id,
            location_id,
        )
        await conn.execute(
            "INSERT INTO mdm.customer_profile_ext(tenant_id, party_id, customer_no, delivery_instructions) VALUES($1, $2, 'CUST-UI-1', 'Use shipping ramp')",
            tenant_id,
            party_id,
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
        list_resp = await client.post(
            "/v1/ui/data/customer/list",
            headers=dev_auth_headers(tenant_id),
            json={
                "viewKey": "default",
                "pagination": {"offset": 0, "limit": 50},
                "sort": [],
                "filters": {"logic": "and", "conditions": []},
                "quickFilter": "rainer",
            },
        )
        assert list_resp.status_code == 200, list_resp.text
        rows = list_resp.json()["rows"]
        assert len(rows) == 1
        assert rows[0]["customer_no"] == "CUST-UI-1"

        card_resp = await client.get(
            f"/v1/ui/data/customer/{party_id}", headers=dev_auth_headers(tenant_id)
        )
        assert card_resp.status_code == 200, card_resp.text
        record = card_resp.json()["record"]
        assert record["full_name"] == "Rainer Meyer"
        assert record["city"] == "GENEVE"

        omni_resp = await client.post(
            "/v1/ui/omnibar/resolve",
            headers=dev_auth_headers(tenant_id),
            json={"query": "show me customer data for customer meyer genf"},
        )
        assert omni_resp.status_code == 200, omni_resp.text
        resolved = omni_resp.json()
        assert resolved["intent"] in {"navigate_card", "search"}
