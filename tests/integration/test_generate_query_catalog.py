"""generate_query_catalog write path against Postgres."""

import uuid

import pytest

from scripts import generate_query_catalog as gqc

pytestmark = pytest.mark.integration


async def test_write_fills_the_active_snapshot_once(pg_env):
    snapshot_id = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute(
            """INSERT INTO platform.extension_snapshot(snapshot_id, bundle_id, bundle_version,
                   entity_snapshot_json, ui_snapshot_json, mcp_snapshot_json,
                   security_snapshot_json, hash, is_active)
               VALUES($1, 'b', '1', '{}', '{}', '{}', '{}', 'h', true)""",
            snapshot_id,
        )
        for _ in range(2):
            assert await gqc.run(pg_env.dsn) == 0
        rows = await conn.fetch(
            "SELECT query_version_ordinal, approval_status FROM platform.query_catalog"
            " WHERE effective_snapshot_id = $1",
            snapshot_id,
        )
        columns = await conn.fetchval(
            "SELECT count(*) FROM platform.column_catalog WHERE effective_snapshot_id = $1",
            snapshot_id,
        )
    finally:
        await conn.close()
    assert len(rows) == len(gqc.load_specs_from_directory(gqc.SPEC_DIR))
    assert {tuple(r) for r in rows} == {(1, "PENDING")}
    assert columns > 0


@pytest.mark.parametrize("snapshot_id", [None, uuid.uuid4()])
async def test_write_refuses_without_existing_snapshot(pg_env, snapshot_id):
    assert await gqc.run(pg_env.dsn, snapshot_id=snapshot_id) == 1
