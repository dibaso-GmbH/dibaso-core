"""Integration tests for the Customer Master Data Stewardship flagship workflow — API paths.

Exercises the deterministic create → ambiguity detection → HITL review → commit
flow through core_api and agent_api REST endpoints.
"""

from __future__ import annotations

import uuid

import agent_api.main as agent_main
import core_api.main as core_main
import httpx
import pytest
from agent_api.master_data_chat import set_pool as set_chat_pool
from dibaso_examples.master_data import set_pool as set_master_data_pool
from dibaso_examples.rust_hooks import _cologne_phonetic as _cologne

# ── Helpers ──────────────────────────────────────────────────────────────────

CONTACT_CH = {
    "first_name": "Rainer",
    "last_name": "Meyer",
    "street_line": "Rhonestrasse 14",
    "postal_code": "1204",
    "city": "Genf",
    "country_code": "CH",
}

CONTACT_CH_VARIANT = {
    "first_name": "Reiner",
    "last_name": "Meier",
    "street_line": "Bahnhofstrasse 1",
    "postal_code": "8001",
    "city": "Zurich",
    "country_code": "CH",
}


def _core_client(pg_pool):
    """Return an ASGI test client bound to core_api with pool set."""
    core_main._pool = pg_pool
    set_master_data_pool(pg_pool)
    transport = httpx.ASGITransport(app=core_main.app)
    return httpx.AsyncClient(transport=transport, base_url="http://testserver")


def _agent_client(pg_pool):
    """Return an ASGI test client bound to agent_api with pool set."""
    agent_main._pool = pg_pool
    set_chat_pool(pg_pool)
    transport = httpx.ASGITransport(app=agent_main.app)
    return httpx.AsyncClient(transport=transport, base_url="http://testserver")


# ── Flagship workflow: clean create via REST ─────────────────────────────────


@pytest.mark.integration
@pytest.mark.asyncio
async def test_stewardship_clean_create_via_rest(pg_pool, tenant_seed, dev_auth_headers):
    """Clean create path produces a new party + location and includes request correlation."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    async with _core_client(pg_pool) as client:
        resp = await client.post(
            "/v1/examples/master-data/contacts",
            headers=dev_auth_headers(tenant_id),
            json=CONTACT_CH,
        )

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["outcome"] == "CREATED_NEW_PARTY_NEW_LOCATION"
    assert body["party_id"] is not None
    assert body["location_id"] is not None
    assert body["normalizer_backend"] in {"python-fallback", "rust"}
    assert "x-request-id" in resp.headers


# ── Flagship workflow: duplicate detection via REST ──────────────────────────


@pytest.mark.xfail(strict=True, reason="_devel/192_address_identity.yaml P1")
@pytest.mark.integration
@pytest.mark.asyncio
async def test_stewardship_duplicate_detection_via_rest(pg_pool, tenant_seed, dev_auth_headers):
    """Same fuzzy name + different address triggers POSSIBLE_DUPLICATE_REVIEW_REQUIRED."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    async with _core_client(pg_pool) as client:
        headers = dev_auth_headers(tenant_id)
        first = await client.post(
            "/v1/examples/master-data/contacts",
            headers=headers,
            json=CONTACT_CH_VARIANT,
        )
        assert first.status_code == 200
        assert first.json()["outcome"] == "CREATED_NEW_PARTY_NEW_LOCATION"

        second = await client.post(
            "/v1/examples/master-data/contacts",
            headers=headers,
            json=CONTACT_CH,
        )

    assert second.status_code == 200
    assert second.json()["outcome"] == "POSSIBLE_DUPLICATE_REVIEW_REQUIRED"


# ── Flagship workflow: existing match via REST ───────────────────────────────


@pytest.mark.xfail(strict=True, reason="_devel/192_address_identity.yaml P2")
@pytest.mark.integration
@pytest.mark.asyncio
async def test_stewardship_existing_match_via_rest(pg_pool, tenant_seed, dev_auth_headers):
    """Same name + same address returns EXISTING_MATCH_FOUND."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    async with _core_client(pg_pool) as client:
        headers = dev_auth_headers(tenant_id)
        await client.post(
            "/v1/examples/master-data/contacts",
            headers=headers,
            json=CONTACT_CH,
        )
        second = await client.post(
            "/v1/examples/master-data/contacts",
            headers=headers,
            json={
                "first_name": "Rainer",
                "last_name": "Meier",
                "street_line": "Rue du Rhône 14",
                "postal_code": "1204",
                "city": "Genève",
                "country_code": "CH",
            },
        )

    assert second.status_code == 200
    assert second.json()["outcome"] == "EXISTING_MATCH_FOUND"


# ── Flagship workflow: HITL chat flow (create → ambiguity → resolve) ────────


@pytest.mark.integration
@pytest.mark.asyncio
async def test_stewardship_hitl_chat_flow(pg_pool, tenant_seed, dev_auth_headers):
    """Full chat-based HITL flow: create duplicate → awaiting confirmation → resolve.

    This exercises the primary HITL path documented in the stewardship workflow contract.
    """
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)

    # Pre-seed an existing person to trigger a duplicate review.
    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO mdm.party (tenant_id, party_id, party_type, dedupe_status) "
            "VALUES ($1, $2, 'PERSON', 'CREATED')",
            tenant_id,
            uuid.UUID("11111111-1111-1111-1111-111111111111"),
        )
        await conn.execute(
            """
            INSERT INTO mdm.person (tenant_id, party_id, first_name, last_name, full_name_key, phonetic_tokens,
                surname_norm, given_names_norm, given_name_tokens, surname_cologne)
            VALUES ($1, $2, $3, $4, $5, $6::text[], $7, $8, $9::jsonb, $10)
            """,
            tenant_id,
            uuid.UUID("11111111-1111-1111-1111-111111111111"),
            "Jean-Luc",
            "Meyer",
            "JEANLUC|MEYER",
            ["JEANLUC|MEYER", "LN:MEYER", "FN:JEANLUC", "CLN:" + _cologne("MEYER")],
            "MEYER",
            "JEAN LUC",
            '[{"token": "JEAN", "is_initial": false}, {"token": "LUC", "is_initial": false}]',
            _cologne("MEYER"),
        )
    finally:
        await pg_pool.release(conn)

    async with _agent_client(pg_pool) as client:
        # Step 1: trigger duplicate review via chat endpoint
        resp = await client.post(
            "/v1/examples/master-data/chat",
            headers=headers,
            json={
                "message": "Create new contact Jean-Luc Meyer, Rue de Lausanne 15, 1201 Geneve, CH"
            },
        )
        assert resp.status_code == 200, resp.text
        payload = resp.json()
        assert payload["status"] == "awaiting_user_confirmation"
        response_id = payload["response_id"]

        # Step 2: verify hitl_request is PENDING
        async with pg_pool.acquire() as verify_conn:
            await verify_conn.execute(
                "SELECT set_config('app.tenant_id', $1, true)", str(tenant_id)
            )
            hitl_row = await verify_conn.fetchrow(
                "SELECT status FROM workflow.hitl_request "
                "WHERE tenant_id = $1 AND response_id = $2::uuid",
                tenant_id,
                response_id,
            )
        assert hitl_row is not None
        assert hitl_row["status"] == "PENDING"

        # Step 3: resolve the review
        resolve_resp = await client.post(
            "/v1/examples/master-data/chat/resolve",
            headers=headers,
            json={
                "response_id": response_id,
                "decision": "create_new_at_new_location",
            },
        )

    assert resolve_resp.status_code == 200, resolve_resp.text
    resolved = resolve_resp.json()
    assert resolved["status"] == "completed"

    # Verify hitl_request is APPROVED
    async with pg_pool.acquire() as verify_conn:
        await verify_conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        hitl_row = await verify_conn.fetchrow(
            "SELECT status FROM workflow.hitl_request "
            "WHERE tenant_id = $1 AND response_id = $2::uuid",
            tenant_id,
            response_id,
        )
    assert hitl_row["status"] == "APPROVED"


# ── Flagship workflow: address collision (linked existing location) ──────────


@pytest.mark.xfail(strict=True, reason="_devel/192_address_identity.yaml P2")
@pytest.mark.integration
@pytest.mark.asyncio
async def test_stewardship_address_collision_links_existing_location(
    pg_pool, tenant_seed, dev_auth_headers
):
    """Different person at the same normalized address links to the existing location."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    async with _core_client(pg_pool) as client:
        headers = dev_auth_headers(tenant_id)
        first = await client.post(
            "/v1/examples/master-data/contacts",
            headers=headers,
            json={
                "first_name": "Acme",
                "last_name": "Corp",
                "street_line": "Rhonestrasse 14",
                "postal_code": "1204",
                "city": "Genf",
                "country_code": "CH",
            },
        )
        assert first.status_code == 200
        first_body = first.json()

        second = await client.post(
            "/v1/examples/master-data/contacts",
            headers=headers,
            json={
                "first_name": "Maria",
                "last_name": "Schmidt",
                "street_line": "Rue du Rhône 14",
                "postal_code": "1204",
                "city": "Genève",
                "country_code": "CH",
            },
        )

    assert second.status_code == 200
    second_body = second.json()
    assert second_body["outcome"] == "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION"
    assert second_body["location_id"] == first_body["location_id"]
