from __future__ import annotations

import agent_api.main as agent_main
import httpx
import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_notes_from_prompt_returns_preview(dev_auth_headers) -> None:
    transport = httpx.ASGITransport(app=agent_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/examples/extensions/customer-notes/from-prompt",
            json={
                "message": (
                    "Add a new internal field called Notes to Customers. It should be a free-text field "
                    "for operational comments like remember to ask them about the shipping ramp before delivery."
                )
            },
        )

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["status"] == "preview_ready"
    preview = payload["preview"]
    assert preview["change_request"]["target_entity"] == "customer"
    assert preview["change_request"]["physical_target"] == "mdm.customer_profile_ext"

    assert (
        preview["delivery_pipeline"]["promotion_policy"]["auto_promote_default_for_this_example"]
        is True
    )
