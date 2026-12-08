from __future__ import annotations

import agent_api.main as agent_main
import httpx
import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_linkedin_from_prompt_returns_preview(dev_auth_headers) -> None:
    transport = httpx.ASGITransport(app=agent_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/examples/extensions/customer-linkedin/from-prompt",
            json={
                "message": "Add a LinkedIn Profile URL field to customers so internal users can store the profile link of the main contact."
            },
        )

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["status"] == "preview_ready"
    preview = payload["preview"]
    assert preview["change_request"]["target_entity"] == "customer"
    assert preview["change_request"]["field"]["type"] == "url"
    assert preview["delivery_pipeline"]["migration"]["classification"] == "ADDITIVE"
