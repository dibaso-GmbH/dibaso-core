"""Extension plan and activate endpoints of core_api: bundle plan, persisted snapshot and activation."""

import core_api.main as core_main
import httpx
import pytest
from dibaso_composition.api import set_pool as set_composition_pool

_PLAN_HEADERS = {
    "x-dibaso-tenant-id": "00000000-0000-0000-0000-000000000001",
    "x-dibaso-principal-id": "00000000-0000-0000-0000-000000000010",
    "x-dibaso-roles": "tenant_user,extension_admin",
}


@pytest.mark.asyncio
async def test_extensions_plan_endpoint_returns_bundle_plan(monkeypatch) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")

    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/extensions/plan",
            headers=_PLAN_HEADERS,
            json={"bundle_id": "customer-master-data-pack"},
        )
    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["bundle_id"] == "customer-master-data-pack"
    assert payload["bundle_version"] == "1.0.0"
    assert payload["selected_extension_refs"] == [
        {"extension_id": "customer-notes", "version": "1.0.0"},
        {"extension_id": "customer-linkedin-profile", "version": "1.0.0"},
        {"extension_id": "party-bank-accounts", "version": "1.0.0"},
    ]
    assert payload["resolved_order"] == [
        "customer-notes",
        "customer-linkedin-profile",
        "party-bank-accounts",
    ]
    assert payload["requires_hitl"] is True
    assert payload["migration_plan"]["zero_downtime_eligible"] is True


@pytest.mark.integration
@pytest.mark.asyncio
async def test_extensions_activate_endpoint_persists_plan_snapshot_and_activation(
    migrated_pool, monkeypatch
) -> None:
    monkeypatch.setenv("DIBASO_AUTH_MODE", "dev")
    set_composition_pool(migrated_pool)
    transport = httpx.ASGITransport(app=core_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        resp = await client.post(
            "/v1/extensions/activate",
            headers=_PLAN_HEADERS,
            json={
                "bundle_id": "customer-master-data-pack",
                "tenant_id": "00000000-0000-0000-0000-000000000002",
                "activated_by": "00000000-0000-0000-0000-000000000099",
            },
        )
    assert resp.status_code == 200, resp.text
    payload = resp.json()
    assert payload["activation"]["requires_hitl"] is True
    assert payload["activation"]["status"] == "IN_APPROVAL"
    assert payload["activation"]["activation_recorded"] is True
    assert payload["activation"]["applied_to_runtime"] is False
    assert payload["activation"]["migrations_executed"] is False
    assert payload["activation"]["tests_enqueued"] >= 4

    async with migrated_pool.acquire() as conn:
        counts = await conn.fetchrow(
            "SELECT (SELECT count(*) FROM platform.extension_plan),"
            " (SELECT count(*) FROM platform.extension_snapshot),"
            " (SELECT count(*) FROM platform.extension_activation)"
        )
        test_run_count = await conn.fetchval("SELECT count(*) FROM platform.extension_test_run")
        activation = await conn.fetchrow(
            "SELECT status, tenant_id::text, activated_by::text"
            " FROM platform.extension_activation LIMIT 1"
        )
    assert tuple(counts) == (1, 1, 1)
    assert test_run_count >= 4
    assert tuple(activation) == (
        "IN_APPROVAL",
        _PLAN_HEADERS["x-dibaso-tenant-id"],
        _PLAN_HEADERS["x-dibaso-principal-id"],
    )
