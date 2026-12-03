from __future__ import annotations

import os
import sys
from pathlib import Path

import httpx
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.extend(
    [
        str(ROOT / "apps" / "core_api" / "src"),
        str(ROOT / "libs" / "dibaso_common" / "src"),
        str(ROOT / "libs" / "dibaso_examples" / "src"),
        str(ROOT / "libs" / "dibaso_testkit" / "src"),
    ]
)

os.environ.setdefault("DIBASO_AUTH_MODE", "dev")
os.environ.setdefault("DIBASO_DEV_TENANT_ID", "00000000-0000-0000-0000-000000000001")
os.environ.setdefault("DIBASO_DEV_PRINCIPAL_ID", "00000000-0000-0000-0000-000000000010")

import core_api.main as core_main
from dibaso_examples.ui_action_flows import set_pool as set_ui_action_flows_pool


def _headers() -> dict[str, str]:
    return {
        "x-dibaso-tenant-id": "00000000-0000-0000-0000-000000000001",
        "x-dibaso-principal-id": "00000000-0000-0000-0000-000000000010",
        "x-dibaso-roles": "tenant_user",
    }


@pytest.mark.integration
@pytest.mark.asyncio
async def test_omnibar_execute_report(pg_pool):
    core_main._pool = pg_pool
    set_ui_action_flows_pool(pg_pool)

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/ui/omnibar/execute",
            headers=_headers(),
            json={"query": "generate overdue receivables report"},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["mode"] == "report"
    assert body["payload"]["reportKey"] == "overdue_receivables_by_customer_group"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_omnibar_execute_hitl(pg_pool):
    core_main._pool = pg_pool
    set_ui_action_flows_pool(pg_pool)

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/ui/omnibar/execute",
            headers=_headers(),
            json={"query": "release this order"},
        )
    assert resp.status_code == 200
    body = resp.json()
    assert body["mode"] == "hitl"
    assert body["payload"]["status"] == "awaiting_user_confirmation"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_report_job_create_and_get(pg_pool):
    core_main._pool = pg_pool
    set_ui_action_flows_pool(pg_pool)

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        create = await client.post(
            "/v1/report-jobs",
            headers=_headers(),
            json={"reportKey": "demo_report", "params": {}},
        )
        assert create.status_code == 200
        job = create.json()
        status = await client.get(f"/v1/report-jobs/{job['jobId']}", headers=_headers())
    assert status.status_code == 200
    body = status.json()
    assert body["jobId"] == job["jobId"]
    assert body["status"] == "QUEUED"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_hitl_approve_reject_flow(pg_pool):
    core_main._pool = pg_pool
    set_ui_action_flows_pool(pg_pool)

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        create = await client.post(
            "/v1/ui/omnibar/execute",
            headers=_headers(),
            json={"query": "approve this release"},
        )
        assert create.status_code == 200
        response_id = create.json()["payload"]["responseId"]

        approve = await client.post(
            "/v1/hitl/approve",
            headers=_headers(),
            json={"responseId": response_id},
        )
    assert approve.status_code == 200
    assert approve.json()["status"] == "APPROVED"
