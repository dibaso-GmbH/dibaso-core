from __future__ import annotations

import core_api.main as core_main
import httpx
import pytest
from dibaso_examples.customer_extension_bundle import build_customer_bundle_example


def test_customer_bundle_execution_plan_is_deterministic_and_non_conflicting() -> None:
    preview = build_customer_bundle_example()
    assert preview["extension_order"] == ["customer-notes", "customer-linkedin-profile"]
    conflicts = [c for c in preview["execution_plan"]["conflicts"] if c["severity"] == "ERROR"]
    assert conflicts == []
    assert preview["delivery_pipeline"]["migration"]["zero_downtime_eligible"] is True


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_bundle_spec_endpoint_exposes_zero_downtime_plan(dev_auth_headers) -> None:
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.get("/v1/examples/extensions/customer-bundle/spec")

    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["summary"]["zero_downtime_eligible"] is True
    assert (
        payload["delivery_pipeline"]["promotion_policy"]["auto_promote_default_for_this_example"]
        is True
    )
