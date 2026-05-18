"""DDL sanity tests for ui.entity_identifier_alias.

Verifies the new table from plan 010 ships with the expected structure:
PK, CHECK constraint on alias_kind, RLS enabled, isolation policy.
"""

from __future__ import annotations

import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_entity_identifier_alias_table_exists(pg_pool) -> None:
    conn = await pg_pool.acquire()
    try:
        row = await conn.fetchrow(
            """
            SELECT relrowsecurity, relforcerowsecurity
            FROM pg_class c
            JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE n.nspname = 'ui' AND c.relname = 'entity_identifier_alias'
            """
        )
        cols = await conn.fetch(
            """
            SELECT column_name, data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'ui' AND table_name = 'entity_identifier_alias'
            ORDER BY ordinal_position
            """
        )
        pk = await conn.fetch(
            """
            SELECT a.attname
            FROM pg_constraint c
            JOIN pg_class cl ON cl.oid = c.conrelid
            JOIN pg_namespace n ON n.oid = cl.relnamespace
            JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = ANY(c.conkey)
            WHERE n.nspname='ui' AND cl.relname='entity_identifier_alias' AND c.contype='p'
            ORDER BY array_position(c.conkey, a.attnum)
            """
        )
        policies = await conn.fetch(
            """
            SELECT polname
            FROM pg_policy p
            JOIN pg_class cl ON cl.oid = p.polrelid
            JOIN pg_namespace n ON n.oid = cl.relnamespace
            WHERE n.nspname='ui' AND cl.relname='entity_identifier_alias'
            """
        )
    finally:
        await pg_pool.release(conn)
    assert row is not None, "ui.entity_identifier_alias must exist"
    assert row["relrowsecurity"] is True, "RLS must be enabled"
    col_names = {c["column_name"] for c in cols}
    assert {
        "tenant_id",
        "entity_key",
        "alias_kind",
        "old_value",
        "new_value",
        "created_at",
        "created_by",
    } <= col_names
    assert [c["attname"] for c in pk] == [
        "tenant_id",
        "entity_key",
        "alias_kind",
        "old_value",
    ]
    assert any(p["polname"] == "ui_entity_identifier_alias_isolation" for p in policies)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_alias_kind_check_constraint_rejects_garbage(pg_pool) -> None:
    import asyncpg

    conn = await pg_pool.acquire()
    try:
        await conn.execute(
            "SELECT set_config('app.tenant_id', $1, true)", "00000000-0000-0000-0000-000000000000"
        )
        with pytest.raises(asyncpg.PostgresError):
            await conn.execute(
                """
                INSERT INTO ui.entity_identifier_alias
                  (tenant_id, entity_key, alias_kind, old_value, new_value, created_by)
                VALUES ('00000000-0000-0000-0000-000000000000', 'demo',
                        'GARBAGE', 'old', 'new', '00000000-0000-0000-0000-000000000000')
                """
            )
    finally:
        await pg_pool.release(conn)
