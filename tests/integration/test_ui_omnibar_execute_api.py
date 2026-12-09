"""Omnibar execute (report and HITL modes), report jobs and the HITL approve flow on core_api."""

import core_api.main as core_main
import httpx
import pytest
from dibaso_examples import ui_action_flows

HEADERS = {
    "x-dibaso-tenant-id": "00000000-0000-0000-0000-000000000001",
    "x-dibaso-principal-id": "00000000-0000-0000-0000-000000000010",
    "x-dibaso-roles": "tenant_user",
}


@pytest.fixture
async def client(pg_pool, monkeypatch):
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    monkeypatch.setattr(core_main, "_pool", pg_pool)
    monkeypatch.setattr(ui_action_flows, "_pool", pg_pool)
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(
        transport=transport, base_url="http://testserver", headers=HEADERS
    ) as c:
        yield c


@pytest.mark.integration
@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("query", "mode", "key", "value"),
    [
        (
            "generate overdue receivables report",
            "report",
            "reportKey",
            "overdue_receivables_by_customer_group",
        ),
        ("release this order", "hitl", "status", "awaiting_user_confirmation"),
    ],
    ids=["report", "hitl"],
)
async def test_omnibar_execute(client, query, mode, key, value):
    resp = await client.post("/v1/ui/omnibar/execute", json={"query": query})
    assert resp.status_code == 200
    body = resp.json()
    assert body["mode"] == mode
    assert body["payload"][key] == value


@pytest.mark.integration
@pytest.mark.asyncio
async def test_report_job_create_and_get(client):
    create = await client.post("/v1/report-jobs", json={"reportKey": "demo_report", "params": {}})
    assert create.status_code == 200
    job_id = create.json()["jobId"]
    status = await client.get(f"/v1/report-jobs/{job_id}")
    assert status.status_code == 200
    assert status.json()["jobId"] == job_id
    assert status.json()["status"] == "QUEUED"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_hitl_approve_reject_flow(client):
    create = await client.post("/v1/ui/omnibar/execute", json={"query": "approve this release"})
    assert create.status_code == 200
    approve = await client.post(
        "/v1/hitl/approve", json={"responseId": create.json()["payload"]["responseId"]}
    )
    assert approve.status_code == 200
    assert approve.json()["status"] == "APPROVED"
