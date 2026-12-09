from __future__ import annotations

import json
import uuid

import agent_api.main as agent_main
import httpx
import pytest
from dibaso_examples.master_data_chat import set_pool as set_chat_pool
from dibaso_examples.rust_hooks import _cologne_phonetic as _cologne


@pytest.mark.integration
@pytest.mark.asyncio
async def test_master_data_chat_hitl_duplicate_review_flow(pg_pool, tenant_seed, dev_auth_headers):
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    # Seed an existing person with same normalized name, different address -> duplicate review path.
    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO mdm.party (tenant_id, party_id, party_type, dedupe_status) VALUES ($1, $2, 'PERSON', 'CREATED')",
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

    agent_main._pool = pg_pool
    set_chat_pool(pg_pool)

    transport = httpx.ASGITransport(app=agent_main.app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        first = await client.post(
            "/v1/examples/master-data/chat",
            headers=dev_auth_headers(tenant_id),
            json={
                "message": "Create new contact Jean-Luc Meyer, Rue de Lausanne 15, 1201 Geneve, CH"
            },
        )

        assert first.status_code == 200, first.text
        payload = first.json()
        assert payload["status"] == "awaiting_user_confirmation"
        response_id = payload["response_id"]
        assert payload["confirmation_required"]["options"] == [
            "create_new_at_new_location",
            "cancel",
        ]

        # R4-T3: verify match scoring evidence is present in HITL response
        evidence_types = {e["type"] for e in payload.get("evidence", [])}
        assert "match_scoring" in evidence_types, (
            "HITL response must include match_scoring evidence"
        )
        scoring_evidence = next(e for e in payload["evidence"] if e["type"] == "match_scoring")
        assert "match_score" in scoring_evidence
        assert "match_routing" in scoring_evidence
        assert scoring_evidence["match_routing"] == "HITL_REVIEW"
        assert "name_score" in scoring_evidence
        assert "address_score" in scoring_evidence

        async with pg_pool.acquire() as verify_conn:
            await verify_conn.execute(
                "SELECT set_config('app.tenant_id', $1, true)", str(tenant_id)
            )
            hitl_row = await verify_conn.fetchrow(
                "SELECT status, payload FROM workflow.hitl_request WHERE tenant_id = $1 AND response_id = $2::uuid",
                tenant_id,
                response_id,
            )
        assert hitl_row is not None
        assert hitl_row["status"] == "PENDING"
        assert json.loads(hitl_row["payload"])["kind"] == "master_data_contact_review"

        second = await client.post(
            "/v1/examples/master-data/chat/resolve",
            headers=dev_auth_headers(tenant_id),
            json={
                "response_id": response_id,
                "decision": "create_new_at_new_location",
            },
        )

    assert second.status_code == 200, second.text
    resolved = second.json()
    assert resolved["status"] == "completed"
    assert "Created a new contact" in resolved["answer"]

    async with pg_pool.acquire() as verify_conn:
        await verify_conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        hitl_row = await verify_conn.fetchrow(
            "SELECT status, payload FROM workflow.hitl_request WHERE tenant_id = $1 AND response_id = $2::uuid",
            tenant_id,
            response_id,
        )
    assert hitl_row is not None
    assert hitl_row["status"] == "APPROVED"
    assert json.loads(hitl_row["payload"])["decision"] == "create_new_at_new_location"
