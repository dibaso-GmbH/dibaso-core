from __future__ import annotations

import core_api.main as core_main
import httpx
import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_vendor_bank_accounts_spec_endpoint_returns_full_artifacts(
    dev_auth_headers,
) -> None:
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get("/v1/examples/extensions/customer-vendor-bank-accounts/spec")

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["change_request"]["logical_extension"] == "party-bank-accounts"
    assert payload["sql_migration"]["file"].endswith("create_party_bank_accounts_tables.sql")
    assert len(payload["ui_schema_diffs"]) == 3
    assert len(payload["mcp_tool_diffs"]) == 3
    assert payload["execution_plan"]["extension_order"] == [
        "customer-notes",
        "customer-linkedin-profile",
        "party-bank-accounts",
    ]
    assert payload["delivery_pipeline"]["migration"]["zero_downtime_eligible"] is True
    assert (
        payload["delivery_pipeline"]["promotion_policy"]["auto_promote_default_for_this_example"]
        is False
    )
