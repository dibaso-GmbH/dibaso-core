"""GET /v1/ai/clearance/disclosures (plan 199 C2): a tenant admin reads what models received, summed per purpose, recipient, zone and field."""

import uuid

import httpx
import pytest
from core_api import ai_clearance_api
from core_api.main import app
from dibaso_common.security.clearance import record_clearance
from dibaso_common.security.security_context import SecurityContext

pytestmark = pytest.mark.integration
_LAST_NAME = {"classification": "PERSONAL", "level": "PLACEHOLDER"}
_PARTY_ID = {"classification": "INTERNAL", "level": "CLEAR"}


async def _get(monkeypatch, tenant_id: uuid.UUID, roles: str) -> httpx.Response:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", str(tenant_id))
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", str(uuid.uuid4()))
    monkeypatch.setenv("DIBASO_DEV_ROLES", roles)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        return await client.get("/v1/ai/clearance/disclosures", params={"since": "2026-01-01"})


async def test_disclosures_sum_the_record_per_field(pg_pool, monkeypatch):
    monkeypatch.setattr(ai_clearance_api, "_pool", pg_pool)
    ctx = SecurityContext(
        subject="assistant",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset(),
        claims={},
    )
    for count, withheld in ((2, ["mdm.person.last_name"]), (3, [])):
        await record_clearance(
            pg_pool,
            ctx,
            purpose="mcp_tool",
            name="customer_search",
            zone="EXTERNAL",
            mode="enforce" if withheld else "observe",
            client="erp-assistant",
            columns={
                "mdm.party.party_id": _PARTY_ID | {"count": count},
                "mdm.person.last_name": _LAST_NAME | {"count": count},
            },
            withheld=withheld,
        )
    await record_clearance(
        pg_pool,
        ctx,
        purpose="workflow_node",
        name="detect_duplicates",
        zone="EXTERNAL",
        mode="enforce",
        provider="openai_compat",
        model="small",
        columns={
            "run.input_json.candidate_json": {
                "classification": "CONFIDENTIAL",
                "level": "AGGREGATE",
                "count": 1,
            }
        },
        withheld=["run.input_json.candidate_json"],
    )

    rows = (await _get(monkeypatch, ctx.tenant_id, "tenant_admin")).json()["rows"]

    assert [
        (
            r["purpose"],
            r["name"],
            r["recipient"],
            r["field"],
            r["calls"],
            r["calls_sent"],
            r["values_sent"],
        )
        for r in rows
    ] == [
        ("mcp_tool", "customer_search", "erp-assistant", "mdm.party.party_id", 2, 2, 5),
        ("mcp_tool", "customer_search", "erp-assistant", "mdm.person.last_name", 2, 1, 3),
        (
            "workflow_node",
            "detect_duplicates",
            "openai_compat/small",
            "run.input_json.candidate_json",
            1,
            0,
            0,
        ),
    ]
    assert rows[1] | _LAST_NAME == rows[1]
    assert (await _get(monkeypatch, uuid.uuid4(), "tenant_admin")).json()["rows"] == []
    refused = await _get(monkeypatch, ctx.tenant_id, "tenant_user")
    assert (refused.status_code, refused.json()["error"]["code"]) == (403, "AUTH_FORBIDDEN")
