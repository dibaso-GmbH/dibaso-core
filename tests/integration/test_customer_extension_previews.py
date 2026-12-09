"""Extension preview routes: specs on core_api, prompt previews on agent_api, each returning the package artifacts."""

from functools import reduce

import agent_api.main as agent_main
import core_api.main as core_main
import httpx
import pytest

NOTES_PROMPT = (
    "Add a new internal field called Notes to Customers for operational comments before delivery."
)
LINKEDIN_PROMPT = (
    "Add a LinkedIn Profile URL field to customers for the profile link of the main contact."
)
BANK_PROMPT = "Add a bank account extension for customers and vendors with IBAN, BIC and direct debit mandates."
AUTO_PROMOTE = "delivery_pipeline.promotion_policy.auto_promote_default_for_this_example"


@pytest.mark.integration
@pytest.mark.parametrize(
    "app, path, body, expected",
    [
        (
            core_main.app,
            "/customer-notes/spec",
            None,
            {
                "change_request.field.name": "notes",
                "sql_migration.file": "sql/20260226_0001_add_notes_to_customer_profile_ext.sql",
                "metadata_patches.0.file": "metadata/0001_entity_field.customer.notes.json",
                "ui_schema_diff.content.patch.field.key": "notes",
                "mcp_tool_diffs.1.content.tool": "update_customer",
                "delivery_pipeline.migration.zero_downtime_eligible": True,
            },
        ),
        (
            core_main.app,
            "/customer-linkedin/spec",
            None,
            {
                "change_request.field.name": "linkedin_profile_url",
                "sql_migration.file": "sql/20260226_0002_add_linkedin_profile_url_to_customer_profile_ext.sql",
                "ui_schema_diff.content.patch.field.key": "linkedin_profile_url",
                "delivery_pipeline.migration.zero_downtime_eligible": True,
                AUTO_PROMOTE: True,
            },
        ),
        (
            core_main.app,
            "/customer-vendor-bank-accounts/spec",
            None,
            {
                "change_request.logical_extension": "party-bank-accounts",
                "sql_migration.file": "sql/20260226_0003_create_party_bank_accounts_tables.sql",
                "execution_plan.extension_order": [
                    "customer-notes",
                    "customer-linkedin-profile",
                    "party-bank-accounts",
                ],
                "delivery_pipeline.migration.zero_downtime_eligible": True,
                AUTO_PROMOTE: False,
            },
        ),
        (
            core_main.app,
            "/customer-bundle/spec",
            None,
            {"summary.zero_downtime_eligible": True, AUTO_PROMOTE: True},
        ),
        (
            agent_main.app,
            "/customer-notes/from-prompt",
            {"message": NOTES_PROMPT},
            {
                "status": "preview_ready",
                "preview.change_request.target_entity": "customer",
                "preview.change_request.physical_target": "mdm.customer_profile_ext",
                f"preview.{AUTO_PROMOTE}": True,
            },
        ),
        (
            agent_main.app,
            "/customer-linkedin/from-prompt",
            {"message": LINKEDIN_PROMPT},
            {
                "status": "preview_ready",
                "preview.change_request.field.type": "url",
                "preview.delivery_pipeline.migration.classification": "ADDITIVE",
            },
        ),
        (
            agent_main.app,
            "/customer-vendor-bank-accounts/from-prompt",
            {"message": BANK_PROMPT},
            {
                "status": "preview_ready",
                "preview.change_request.scope": "master_data_only",
                f"preview.{AUTO_PROMOTE}": False,
            },
        ),
    ],
    ids=lambda v: v if isinstance(v, str) else None,
)
async def test_preview_route_returns_package_artifacts(
    dev_auth_headers, app, path, body, expected
) -> None:
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://testserver"
    ) as client:
        url = f"/v1/examples/extensions{path}"
        resp = await (client.get(url) if body is None else client.post(url, json=body))
    assert resp.status_code == 200, resp.text
    payload = resp.json()
    actual = {
        key: reduce(
            lambda node, part: node[int(part)] if isinstance(node, list) else node[part],
            key.split("."),
            payload,
        )
        for key in expected
    }
    assert actual == expected
