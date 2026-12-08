from __future__ import annotations

import agent_api.main as agent_main
import httpx
import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_vendor_bank_accounts_from_prompt_returns_preview(dev_auth_headers) -> None:
    transport = httpx.ASGITransport(app=agent_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/examples/extensions/customer-vendor-bank-accounts/from-prompt",
            json={
                "message": "Add a bank account extension for customers and vendors with IBAN, BIC, optional external validation, direct debit mandates, PSP links and reconciliation metadata."
            },
        )

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["status"] == "preview_ready"
    preview = payload["preview"]
    assert preview["change_request"]["scope"] == "master_data_only"
    assert (
        preview["delivery_pipeline"]["promotion_policy"]["auto_promote_default_for_this_example"]
        is False
    )
