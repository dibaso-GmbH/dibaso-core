from __future__ import annotations

import core_api.main as core_main
import httpx
import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_linkedin_spec_endpoint_returns_generated_artifacts(
    dev_auth_headers,
) -> None:
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get("/v1/examples/extensions/customer-linkedin/spec")

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["change_request"]["field"]["name"] == "linkedin_profile_url"
    assert payload["sql_migration"]["file"].endswith(
        "add_linkedin_profile_url_to_customer_profile_ext.sql"
    )
    assert payload["ui_schema_diff"]["content"]["patch"]["field"]["key"] == "linkedin_profile_url"
    assert payload["delivery_pipeline"]["migration"]["zero_downtime_eligible"] is True
    assert (
        payload["delivery_pipeline"]["promotion_policy"]["auto_promote_default_for_this_example"]
        is True
    )
