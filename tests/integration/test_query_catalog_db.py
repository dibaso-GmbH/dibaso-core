"""Query catalog against Postgres, called the way its callers call it."""

import uuid

import pytest
from dibaso_common.db.sqlalchemy_core import metadata as framework_metadata
from dibaso_query_introspection.compile_catalog import compile_catalog
from sqlalchemy import MetaData

pytestmark = pytest.mark.integration


async def _snapshot(conn) -> str:
    snapshot_id = str(uuid.uuid4())
    await conn.execute(
        """INSERT INTO platform.extension_snapshot(snapshot_id, bundle_id, bundle_version,
               entity_snapshot_json, ui_snapshot_json, mcp_snapshot_json,
               security_snapshot_json, hash)
           VALUES($1::uuid, 'b', '1', '{}', '{}', '{}', '{}', $1)""",
        snapshot_id,
    )
    return snapshot_id


async def test_compile_catalog_writes_columns_and_relationships(pg_env):
    conn = await pg_env.connect()
    try:
        snapshot_id = await _snapshot(conn)
        await compile_catalog(
            conn,
            framework_metadata=framework_metadata,
            example_metadata=MetaData(),
            snapshot_id=snapshot_id,
        )
        columns = await conn.fetchval(
            "SELECT count(*) FROM platform.column_catalog WHERE effective_snapshot_id = $1::uuid",
            snapshot_id,
        )
        relationships = await conn.fetchval(
            "SELECT count(*) FROM platform.relationship_catalog"
            " WHERE effective_snapshot_id = $1::uuid",
            snapshot_id,
        )
    finally:
        await conn.close()
    assert columns == sum(len(t.columns) for t in framework_metadata.sorted_tables)
    assert relationships > 0
