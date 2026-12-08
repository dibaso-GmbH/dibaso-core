"""Query catalog against Postgres, called the way its callers call it."""

import uuid

import pytest
from dibaso_common.db.sqlalchemy_core import metadata as framework_metadata
from dibaso_common.errors import AppError
from dibaso_query_catalog.compiler import compile_spec
from dibaso_query_catalog.repository import insert_compiled, update_status
from dibaso_query_catalog.runtime_loader import RuntimeLoader
from dibaso_query_contracts.models import QuerySpec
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


async def test_approved_contract_resolves_and_tampering_is_rejected(pg_pool):
    async with pg_pool.acquire() as conn:
        snapshot_id = uuid.UUID(await _snapshot(conn))
    spec = QuerySpec(
        query_key="test.widget/lookup",
        table_fqn="test.widget",
        sql_template="SELECT 1 WHERE $1::int = 1",
        param_spec=[{"name": "x", "type": "integer"}],
        required_capabilities=["widget_read"],
    )
    await insert_compiled(pg_pool, [compile_spec(spec, snapshot_id)])
    catalog_id = await pg_pool.fetchval("SELECT catalog_id FROM platform.query_catalog")
    await update_status(pg_pool, catalog_id, "APPROVED", reason="test")

    assert await RuntimeLoader(pg_pool).resolve(spec.query_key, snapshot_id) == (
        "SELECT 1 WHERE $1::int = 1",
        [{"name": "x", "type": "integer"}],
    )

    await pg_pool.execute("UPDATE platform.query_catalog SET sql_text = 'SELECT 2'")
    for load in (
        RuntimeLoader(pg_pool).resolve(spec.query_key, snapshot_id),
        RuntimeLoader(pg_pool).warmup(snapshot_id),
    ):
        with pytest.raises(AppError) as exc:
            await load
        assert exc.value.code == "QC_INTEGRITY_ERROR"
