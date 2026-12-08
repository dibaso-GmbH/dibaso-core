from __future__ import annotations

import core_api.main as core_main
import httpx
import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_notes_spec_endpoint_returns_generated_artifacts(dev_auth_headers) -> None:
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get("/v1/examples/extensions/customer-notes/spec")

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["change_request"]["field"]["name"] == "notes"
    assert payload["sql_migration"]["file"].endswith("add_notes_to_customer_profile_ext.sql")
    assert any(p["file"].endswith("customer.notes.json") for p in payload["metadata_patches"])
    assert payload["ui_schema_diff"]["content"]["patch"]["field"]["key"] == "notes"
    assert any(d["content"]["tool"] == "update_customer" for d in payload["mcp_tool_diffs"])
    assert payload["delivery_pipeline"]["migration"]["zero_downtime_eligible"] is True
