from __future__ import annotations

import uuid

import core_api.main as core_main
import httpx
import pytest
from dibaso_examples.master_data import set_pool as set_master_data_pool


@pytest.mark.integration
@pytest.mark.asyncio
async def test_master_data_fastapi_endpoint_creates_contact(
    pg_pool, tenant_seed, dev_auth_headers, seed_place_aliases
):
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    core_main._pool = pg_pool
    set_master_data_pool(pg_pool)

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/examples/master-data/contacts",
            headers=dev_auth_headers(tenant_id),
            json={
                "first_name": "Rainer",
                "last_name": "Meyer",
                "street_line": "Rhonestrasse 14",
                "postal_code": "1204",
                "city": "Genf",
                "country_code": "CH",
            },
        )

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["outcome"] == "CREATED_NEW_PARTY_NEW_LOCATION"
    assert payload["normalizer_backend"] in {"python-fallback", "rust"}
    assert payload["normalized_address"]["city"] == "GENEVE"
    # R5: verify normalization fields are exposed in response
    assert payload["surname_norm"], "surname_norm must be non-empty"
    assert payload["given_names_norm"], "given_names_norm must be non-empty"
    assert payload["surname_cologne"], "surname_cologne must be non-empty"
