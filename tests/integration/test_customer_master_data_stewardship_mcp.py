"""Integration tests for the Customer Master Data Stewardship flagship workflow — MCP paths.

Exercises customer_search, customer_preview_create, customer_commit_create,
and customer_resolve_duplicate MCP tools.
"""
from __future__ import annotations

import json
import uuid

from dibaso_examples.rust_hooks import _cologne_phonetic as _cologne

import httpx
import pytest

import mcp_server.main as mcp_main
from dibaso_examples.master_data import set_pool as set_master_data_pool


# ── Helpers ──────────────────────────────────────────────────────────────────


def _mcp_client(pg_pool):
    """Return an ASGI test client bound to the MCP server with pool set."""
    mcp_main._pool = pg_pool
    set_master_data_pool(pg_pool)
    transport = httpx.ASGITransport(app=mcp_main.asgi_app)
    return httpx.AsyncClient(transport=transport, base_url="http://testserver")


async def _call_tool(client, tool_name: str, arguments: dict, headers: dict) -> dict:
    """Send a JSON-RPC call_tool request to the MCP streamable-HTTP endpoint."""
    resp = await client.post(
        "/mcp",
        headers={**headers, "Content-Type": "application/json"},
        json={
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {"name": tool_name, "arguments": arguments},
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    # FastMCP returns result.content as a list of content blocks
    if "result" in body:
        content = body["result"].get("content", [])
        if content and content[0].get("type") == "text":
            return json.loads(content[0]["text"])
    return body


# ── MCP: customer_search ─────────────────────────────────────────────────────


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_customer_search(pg_pool, tenant_seed, dev_auth_headers):
    """customer_search returns matches after a contact is created."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)

    # Pre-seed a contact via the library.
    from dibaso_examples.master_data import create_or_merge_contact
    from dibaso_common.db.rls import rls_connection
    from dibaso_common.security.security_context import SecurityContext

    sec = SecurityContext(
        tenant_id=tenant_id,
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=["tenant_user"],
    )
    async with rls_connection(pg_pool, sec) as conn:
        await create_or_merge_contact(
            conn,
            tenant_id=tenant_id,
            first_name="Rainer",
            last_name="Meyer",
            street_line="Rhonestrasse 14",
            postal_code="1204",
            city="Genf",
            country_code="CH",
        )

    async with _mcp_client(pg_pool) as client:
        result = await _call_tool(client, "customer_search", {"query": "Meyer"}, headers)

    assert "matches" in result
    assert len(result["matches"]) >= 1
    assert any(m["last_name"] == "Meyer" for m in result["matches"])


# ── MCP: customer_preview_create ─────────────────────────────────────────────


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_customer_preview_create_clean(pg_pool, tenant_seed, dev_auth_headers):
    """Previewing a create on an empty tenant yields outcome 'created'."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)

    async with _mcp_client(pg_pool) as client:
        result = await _call_tool(
            client,
            "customer_preview_create",
            {
                "first_name": "Maria",
                "last_name": "Schmidt",
                "street_line": "Bahnhofstrasse 1",
                "postal_code": "8001",
                "city": "Zurich",
                "country_code": "CH",
            },
            headers,
        )

    assert result["outcome"] == "created"
    assert result["normalized_address"]["country_code"] == "CH"


# ── MCP: customer_commit_create ──────────────────────────────────────────────


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_customer_commit_create(pg_pool, tenant_seed, dev_auth_headers):
    """Committing a contact create produces a party_id."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)

    async with _mcp_client(pg_pool) as client:
        result = await _call_tool(
            client,
            "customer_commit_create",
            {
                "first_name": "Maria",
                "last_name": "Schmidt",
                "street_line": "Bahnhofstrasse 1",
                "postal_code": "8001",
                "city": "Zurich",
                "country_code": "CH",
            },
            headers,
        )

    assert result["status"] == "created"
    assert result["party_id"] is not None


# ── MCP: customer_resolve_duplicate ──────────────────────────────────────────


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_customer_resolve_duplicate(pg_pool, tenant_seed, dev_auth_headers):
    """Commit a duplicate → receive response_id → resolve via customer_resolve_duplicate."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)

    # Pre-seed an existing person to trigger duplicate review.
    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO mdm.party (tenant_id, party_id, party_type, dedupe_status) "
            "VALUES ($1, $2, 'PERSON', 'CREATED')",
            tenant_id,
            uuid.UUID("22222222-2222-2222-2222-222222222222"),
        )
        await conn.execute(
            """
            INSERT INTO mdm.person (tenant_id, party_id, first_name, last_name, full_name_key, phonetic_tokens,
                surname_norm, given_names_norm, surname_cologne)
            VALUES ($1, $2, $3, $4, $5, $6::text[], $7, $8, $9)
            """,
            tenant_id,
            uuid.UUID("22222222-2222-2222-2222-222222222222"),
            "Reiner",
            "Meier",
            "REINER|MEIER",
            ["REINER|MEIER", "LN:MEIER", "FN:REINER", "CLN:" + _cologne("MEIER")],
            "MEIER",
            "REINER",
            _cologne("MEIER"),
        )
    finally:
        await pg_pool.release(conn)

    async with _mcp_client(pg_pool) as client:
        # Step 1: commit create triggers duplicate
        commit_result = await _call_tool(
            client,
            "customer_commit_create",
            {
                "first_name": "Rainer",
                "last_name": "Meyer",
                "street_line": "Rhonestrasse 14",
                "postal_code": "1204",
                "city": "Genf",
                "country_code": "CH",
            },
            headers,
        )
        assert commit_result["status"] == "awaiting_user_confirmation"
        response_id = commit_result["response_id"]

        # Step 2: resolve the duplicate
        resolve_result = await _call_tool(
            client,
            "customer_resolve_duplicate",
            {"response_id": response_id, "decision": "create_new_at_new_location"},
            headers,
        )

    assert resolve_result["status"] == "created"
    assert resolve_result["party_id"] is not None


# ── MCP: customer_resolve_duplicate cancel ───────────────────────────────────


@pytest.mark.integration
@pytest.mark.asyncio
async def test_mcp_customer_resolve_duplicate_cancel(pg_pool, tenant_seed, dev_auth_headers):
    """Cancelling a duplicate review does not create a party."""
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)

    # Pre-seed.
    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        await conn.execute(
            "INSERT INTO mdm.party (tenant_id, party_id, party_type, dedupe_status) "
            "VALUES ($1, $2, 'PERSON', 'CREATED')",
            tenant_id,
            uuid.UUID("33333333-3333-3333-3333-333333333333"),
        )
        await conn.execute(
            """
            INSERT INTO mdm.person (tenant_id, party_id, first_name, last_name, full_name_key, phonetic_tokens,
                surname_norm, given_names_norm, surname_cologne)
            VALUES ($1, $2, $3, $4, $5, $6::text[], $7, $8, $9)
            """,
            tenant_id,
            uuid.UUID("33333333-3333-3333-3333-333333333333"),
            "Reiner",
            "Meier",
            "REINER|MEIER",
            ["REINER|MEIER", "LN:MEIER", "FN:REINER", "CLN:" + _cologne("MEIER")],
            "MEIER",
            "REINER",
            _cologne("MEIER"),
        )
    finally:
        await pg_pool.release(conn)

    async with _mcp_client(pg_pool) as client:
        commit_result = await _call_tool(
            client,
            "customer_commit_create",
            {
                "first_name": "Rainer",
                "last_name": "Meyer",
                "street_line": "Rhonestrasse 14",
                "postal_code": "1204",
                "city": "Genf",
                "country_code": "CH",
            },
            headers,
        )
        assert commit_result["status"] == "awaiting_user_confirmation"
        response_id = commit_result["response_id"]

        resolve_result = await _call_tool(
            client,
            "customer_resolve_duplicate",
            {"response_id": response_id, "decision": "cancel"},
            headers,
        )

    assert resolve_result["status"] == "cancelled"
    assert resolve_result["party_id"] is None
