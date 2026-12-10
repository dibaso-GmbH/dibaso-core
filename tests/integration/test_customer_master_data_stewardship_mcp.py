"""Customer master-data stewardship through the MCP tools, called as the MCP server runs them."""

import asyncio
import contextlib
import dataclasses
import json
import uuid
from datetime import date

import mcp_server.main as mcp_main
import pytest
from dibaso_common.db.rls import rls_connection
from dibaso_common.security.clearance import RELEASES
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.tenant_settings import write_tenant_setting
from dibaso_examples.master_data import create_or_merge_contact
from dibaso_examples.master_data import set_pool as set_master_data_pool
from dibaso_party.text import cologne_phonetic as _cologne

_SCHMIDT = {
    "first_name": "Maria",
    "last_name": "Schmidt",
    "street_line": "Bahnhofstrasse 1",
    "postal_code": "8001",
    "city": "Zurich",
    "country_code": "CH",
}
_MEYER = {
    "first_name": "Rainer",
    "last_name": "Meyer",
    "street_line": "Rhonestrasse 14",
    "postal_code": "1204",
    "city": "Genf",
    "country_code": "CH",
}


class _McpCtx:
    request_context = None


@pytest.fixture
async def mcp_tenant(monkeypatch, pg_pool, tenant_seed) -> SecurityContext:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    sec = SecurityContext(
        subject="mcp-test",
        tenant_id=tenant_id,
        principal_id=uuid.uuid4(),
        principal_type="HUMAN",
        roles=frozenset({"tenant_user"}),
        claims={},
    )

    async def _fixed(*_a, **_k):
        return sec

    monkeypatch.setattr(mcp_main, "_pool", pg_pool)
    monkeypatch.setattr(mcp_main, "_ctx_security", _fixed)
    set_master_data_pool(pg_pool)
    return sec


async def _seed_meier(pool, tenant_id: uuid.UUID) -> None:
    party_id = uuid.uuid4()
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO mdm.party (tenant_id, party_id, party_type, dedupe_status) "
            "VALUES ($1, $2, 'PERSON', 'CREATED')",
            tenant_id,
            party_id,
        )
        await conn.execute(
            """
            INSERT INTO mdm.person (tenant_id, party_id, first_name, last_name, full_name_key,
                phonetic_tokens, surname_norm, given_names_norm, given_name_tokens, surname_cologne)
            VALUES ($1, $2, $3, $4, $5, $6::text[], $7, $8, $9::jsonb, $10)
            """,
            tenant_id,
            party_id,
            "Rainer",
            "Meier",
            "RAINER|MEIER",
            ["RAINER|MEIER", "LN:MEIER", "FN:RAINER", "CLN:" + _cologne("MEIER")],
            "MEIER",
            "RAINER",
            '[{"token": "RAINER", "is_initial": false}]',
            _cologne("MEIER"),
        )


@pytest.mark.integration
async def test_mcp_customer_search(pg_pool, mcp_tenant):
    async with rls_connection(pg_pool, mcp_tenant) as conn:
        await create_or_merge_contact(conn, tenant_id=mcp_tenant.tenant_id, **_MEYER)

    result = await mcp_main.customer_search(_McpCtx(), query="Meyer")

    assert any(m["last_name"] == "Meyer" for m in result["matches"])


@pytest.mark.integration
async def test_mcp_customer_search_sends_a_released_column(pg_pool, mcp_tenant, monkeypatch):
    monkeypatch.setenv("DIBASO_AI_CLEARANCE_MODE", "enforce")
    async with rls_connection(pg_pool, mcp_tenant) as conn:
        await create_or_merge_contact(conn, tenant_id=mcp_tenant.tenant_id, **_MEYER)
        await write_tenant_setting(
            conn, mcp_tenant, RELEASES, {"mdm.person.last_name": date.today().isoformat()}
        )

    result = await mcp_main.customer_search(_McpCtx(), query="Meyer")

    assert result["matches"][0].keys() == {"party_id", "last_name", "score"}
    assert result["withheld"] == ["mdm.location.city", "mdm.person.first_name"]


@pytest.mark.integration
@pytest.mark.parametrize("local_clients", ["", "erp-assistant"])
async def test_mcp_customer_search_enforces_the_ai_clearance(
    pg_pool, mcp_tenant, monkeypatch, local_clients
):
    async def _caller(*_a, **_k):
        return dataclasses.replace(mcp_tenant, claims={"azp": "erp-assistant"})

    monkeypatch.setattr(mcp_main, "_ctx_security", _caller)
    monkeypatch.setenv("DIBASO_AI_CLEARANCE_MODE", "enforce")
    monkeypatch.setenv("DIBASO_AI_LOCAL_MCP_CLIENTS", local_clients)
    async with rls_connection(pg_pool, mcp_tenant) as conn:
        await create_or_merge_contact(conn, tenant_id=mcp_tenant.tenant_id, **_MEYER)

    result = await mcp_main.customer_search(_McpCtx(), query="Meyer")

    if local_clients:
        assert result["matches"][0]["last_name"] == "Meyer"
        assert "withheld" not in result
    else:
        assert result["matches"][0].keys() == {"party_id", "score"}
        assert result["withheld"] == [
            "mdm.location.city",
            "mdm.person.first_name",
            "mdm.person.last_name",
        ]
    async with rls_connection(pg_pool, mcp_tenant) as conn:
        record = json.loads(
            await conn.fetchval(
                "SELECT payload::text FROM audit.event_log"
                " WHERE event_type = 'AI_DATA_CLEARANCE' AND object_id = 'customer_search'"
            )
        )
    assert (record["zone"], record["client"]) == (
        "LOCAL" if local_clients else "EXTERNAL",
        "erp-assistant",
    )
    assert record["columns"]["mdm.person.last_name"] == {
        "classification": "PERSONAL",
        "level": "CLEAR" if local_clients else "PLACEHOLDER",
        "count": 1,
    }
    assert record["withheld"] == result.get("withheld", [])
    assert "Meyer" not in json.dumps(record)


@pytest.mark.integration
@pytest.mark.parametrize("query", ["Müller-Lüdenscheid", "Prof. Anna Mueller Luedenscheidt"])
async def test_mcp_customer_search_finds_a_double_surname(pg_pool, mcp_tenant, query):
    async with rls_connection(pg_pool, mcp_tenant) as conn:
        await create_or_merge_contact(
            conn,
            tenant_id=mcp_tenant.tenant_id,
            **_MEYER | {"first_name": "Anna", "last_name": "Mueller-Luedenscheid"},
        )

    result = await mcp_main.customer_search(_McpCtx(), query=query)

    assert [m["last_name"] for m in result["matches"]] == ["Mueller-Luedenscheid"]


@pytest.mark.integration
@pytest.mark.parametrize(
    ("address_known", "outcome"), [(False, "created"), (True, "existing_address")]
)
async def test_mcp_customer_preview_create(pg_pool, mcp_tenant, address_known, outcome):
    if address_known:
        async with rls_connection(pg_pool, mcp_tenant) as conn:
            await create_or_merge_contact(conn, tenant_id=mcp_tenant.tenant_id, **_SCHMIDT)

    result = await mcp_main.customer_preview_create(
        _McpCtx(), **{**_SCHMIDT, "first_name": "Anna", "last_name": "Keller"}
    )

    assert result["outcome"] == outcome
    assert result["party_id"] is None
    assert result["normalized_address"]["country_code"] == "CH"


@pytest.mark.integration
async def test_mcp_customer_commit_create(mcp_tenant):
    result = await mcp_main.customer_commit_create(_McpCtx(), **_SCHMIDT)

    assert result["status"] == "created"
    assert result["party_id"] is not None


@pytest.mark.integration
@pytest.mark.parametrize(
    ("decision", "status", "creates_party"),
    [("create_new_at_new_location", "created", True), ("cancel", "cancelled", False)],
)
async def test_mcp_customer_resolve_duplicate(pg_pool, mcp_tenant, decision, status, creates_party):
    await _seed_meier(pg_pool, mcp_tenant.tenant_id)

    commit_result = await mcp_main.customer_commit_create(_McpCtx(), **_MEYER)
    assert commit_result["status"] == "awaiting_user_confirmation"

    resolve_result = await mcp_main.customer_resolve_duplicate(
        _McpCtx(), response_id=commit_result["response_id"], decision=decision
    )

    assert resolve_result["status"] == status
    assert (resolve_result["party_id"] is not None) is creates_party


@pytest.mark.integration
async def test_mcp_customer_resolve_duplicate_resolves_once(pg_pool, mcp_tenant, monkeypatch):
    await _seed_meier(pg_pool, mcp_tenant.tenant_id)
    commit_result = await mcp_main.customer_commit_create(_McpCtx(), **_MEYER)
    arrived: list[None] = []
    both_arrived = asyncio.Event()
    force_create = mcp_main.force_create_contact

    async def _rendezvous(*args, **kwargs):
        arrived.append(None)
        if len(arrived) == 2:
            both_arrived.set()
        with contextlib.suppress(TimeoutError):
            await asyncio.wait_for(both_arrived.wait(), 1)
        return await force_create(*args, **kwargs)

    monkeypatch.setattr(mcp_main, "force_create_contact", _rendezvous)

    results = await asyncio.gather(
        *(
            mcp_main.customer_resolve_duplicate(
                _McpCtx(),
                response_id=commit_result["response_id"],
                decision="create_new_at_new_location",
            )
            for _ in range(2)
        )
    )

    assert sorted(r.get("status") or r["error_code"] for r in results) == [
        "MCP_HITL_ALREADY_RESOLVED",
        "created",
    ]
