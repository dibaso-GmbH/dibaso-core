"""/v1/ai/clearance (plan 199 C2): the levels of each field, the release request, and what models received, summed per purpose, recipient, zone and field."""

import uuid
from datetime import date

import httpx
import pytest
from core_api import ai_clearance_api
from core_api.main import app
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.clearance import RELEASES, record_clearance
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import write_tenant_setting

pytestmark = pytest.mark.integration
_LAST_NAME = {"classification": "PERSONAL", "level": "PLACEHOLDER"}
_PARTY_ID = {"classification": "INTERNAL", "level": "CLEAR"}


async def _call(
    monkeypatch, tenant_id: uuid.UUID, roles: str, method: str, path: str, **kwargs
) -> httpx.Response:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setenv("DIBASO_DEV_TENANT_ID", str(tenant_id))
    monkeypatch.setenv("DIBASO_DEV_PRINCIPAL_ID", str(uuid.uuid4()))
    monkeypatch.setenv("DIBASO_DEV_ROLES", roles)
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    ) as client:
        return await client.request(method, f"/v1/ai/clearance/{path}", **kwargs)


async def _get(monkeypatch, tenant_id: uuid.UUID, roles: str) -> httpx.Response:
    return await _call(
        monkeypatch, tenant_id, roles, "GET", "disclosures", params={"since": "2026-01-01"}
    )


def _ctx() -> SecurityContext:
    return SecurityContext(
        subject="assistant",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset(),
        claims={},
    )


async def test_fields_show_each_level_and_the_release_in_force(pg_pool, monkeypatch):
    monkeypatch.setattr(ai_clearance_api, "_pool", pg_pool)
    ctx = _ctx()
    today = date.today().isoformat()
    async with rls_connection(pg_pool, ctx) as conn:
        await write_tenant_setting(
            conn,
            ctx,
            RELEASES,
            {"mdm.person.last_name": today, "mdm.person.first_name": "2026-01-01"},
        )

    response = await _call(monkeypatch, ctx.tenant_id, "tenant_user", "GET", "fields")
    fields = {f["column"]: f for f in response.json()["fields"]}

    assert fields["mdm.person.first_name"] == {
        "column": "mdm.person.first_name",
        "classification": "PERSONAL",
        "local": "CLEAR",
        "external": "PLACEHOLDER",
        "released_until": None,
    }
    assert (
        fields["mdm.person.last_name"]["external"],
        fields["mdm.person.last_name"]["released_until"],
    ) == ("CLEAR", today)
    assert fields["mdm.bank_account.iban_normalized"]["local"] == "NONE"
    assert len(fields) == 439


async def test_a_release_request_starts_the_approval_or_is_refused(migrated_pool, monkeypatch):
    monkeypatch.setattr(ai_clearance_api, "_pool", migrated_pool)
    tenant_id = uuid.uuid4()
    body = {"column": "mdm.person.last_name", "until": date.today().isoformat(), "reason": "demo"}

    started = await _call(monkeypatch, tenant_id, "tenant_user", "POST", "releases", json=body)
    refused = await _call(
        monkeypatch,
        tenant_id,
        "tenant_user",
        "POST",
        "releases",
        json=body | {"column": "mdm.party.party_id"},
    )

    assert started.status_code == 201
    assert await migrated_pool.fetchval(
        "SELECT status FROM workflow.biz_workflow_run WHERE run_id = $1",
        uuid.UUID(started.json()["run_id"]),
    )
    assert (refused.status_code, refused.json()["error"]["code"]) == (
        400,
        "AI_RELEASE_NOT_POSSIBLE",
    )


async def test_disclosures_sum_the_record_per_field(pg_pool, monkeypatch):
    monkeypatch.setattr(ai_clearance_api, "_pool", pg_pool)
    ctx = _ctx()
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
