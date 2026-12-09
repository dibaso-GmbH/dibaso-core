"""Alembic head has one catalog on fresh and pre-0018 initdb volumes, after a downgrade round trip, and in SQLAlchemy."""

import asyncpg
import pytest
from alembic import command
from dibaso_common.db.sqlalchemy_collab import collab_notification_event, collab_notification_inbox

pytestmark = pytest.mark.integration

_SCHEMAS = ["auth", "workflow", "platform", "audit", "collab", "core", "mdm", "ui"]

_INITDB_BEFORE_0018 = """
DROP POLICY extension_activation_tenant_isolation ON platform.extension_activation;
ALTER TABLE platform.extension_activation DISABLE ROW LEVEL SECURITY;
DO $$
DECLARE s text;
BEGIN
  FOR s IN SELECT nspname FROM pg_namespace WHERE nspname = ANY(ARRAY['auth','workflow','platform','audit','collab','core','mdm','ui'])
  LOOP
    EXECUTE format('REVOKE ALL ON ALL TABLES IN SCHEMA %I FROM dibaso_worker', s);
    EXECUTE format('REVOKE ALL ON ALL SEQUENCES IN SCHEMA %I FROM dibaso_worker', s);
    EXECUTE format('REVOKE ALL ON ALL FUNCTIONS IN SCHEMA %I FROM dibaso_worker', s);
    EXECUTE format('REVOKE ALL ON SCHEMA %I FROM dibaso_worker', s);
    EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I REVOKE ALL ON TABLES FROM dibaso_worker', s);
    EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I REVOKE ALL ON SEQUENCES FROM dibaso_worker', s);
    EXECUTE format('ALTER DEFAULT PRIVILEGES IN SCHEMA %I REVOKE ALL ON FUNCTIONS FROM dibaso_worker', s);
  END LOOP;
END $$;
"""

_CATALOG = {
    "columns": """
        SELECT format('%s.%s.%s %s notnull=%s default=%s', n.nspname, c.relname, a.attname,
                      format_type(a.atttypid, a.atttypmod), a.attnotnull, pg_get_expr(d.adbin, d.adrelid))
        FROM pg_attribute a JOIN pg_class c ON c.oid = a.attrelid
        JOIN pg_namespace n ON n.oid = c.relnamespace
        LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum
        WHERE a.attnum > 0 AND NOT a.attisdropped AND c.relkind IN ('r', 'p', 'v')
          AND n.nspname = ANY($1)""",
    "constraints": """
        SELECT format('%s %s %s', co.conrelid::regclass, co.conname, pg_get_constraintdef(co.oid))
        FROM pg_constraint co JOIN pg_namespace n ON n.oid = co.connamespace
        WHERE n.nspname = ANY($1)""",
    "indexes": "SELECT indexdef FROM pg_indexes WHERE schemaname = ANY($1)",
    "rls": """
        SELECT format('%s enabled=%s forced=%s', c.oid::regclass, c.relrowsecurity, c.relforcerowsecurity)
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE c.relkind IN ('r', 'p') AND n.nspname = ANY($1)""",
    "policies": """
        SELECT format('%s.%s %s %s %s %s using=%s check=%s', schemaname, tablename, policyname,
                      permissive, roles, cmd, qual, with_check)
        FROM pg_policies WHERE schemaname = ANY($1)""",
    "functions": """
        SELECT format('%s definer=%s config=%s', p.oid::regprocedure, p.prosecdef, p.proconfig)
        FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace WHERE n.nspname = ANY($1)""",
    "grants": """
        SELECT format('%s %s %s', o.obj, a.grantee::regrole, a.privilege_type)
        FROM (
            SELECT c.oid::regclass::text AS obj,
                   coalesce(c.relacl, acldefault(CASE c.relkind WHEN 'S' THEN 's' ELSE 'r' END::"char", c.relowner)) AS acl
            FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
            WHERE c.relkind IN ('r', 'p', 'v', 'S') AND n.nspname = ANY($1)
            UNION ALL
            SELECT p.oid::regprocedure::text, coalesce(p.proacl, acldefault('f', p.proowner))
            FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace WHERE n.nspname = ANY($1)
            UNION ALL
            SELECT 'schema ' || n.nspname, coalesce(n.nspacl, acldefault('n', n.nspowner))
            FROM pg_namespace n WHERE n.nspname = ANY($1)
            UNION ALL
            SELECT format('default %s %s', n.nspname, d.defaclobjtype), d.defaclacl
            FROM pg_default_acl d JOIN pg_namespace n ON n.oid = d.defaclnamespace
            WHERE n.nspname = ANY($1)
        ) o, aclexplode(o.acl) a""",
}


async def _catalog(dsn: str) -> dict[str, set[str]]:
    conn = await asyncpg.connect(dsn)
    try:
        return {
            kind: {r[0] for r in await conn.fetch(sql, _SCHEMAS)} for kind, sql in _CATALOG.items()
        }
    finally:
        await conn.close()


async def test_head_matches_on_fresh_and_pre_0018_volumes(
    pg_env, pg_factory, alembic_cfg, monkeypatch
):
    command.upgrade(alembic_cfg, "head")
    head = await _catalog(pg_env.dsn)
    async with pg_factory.isolated_db() as volume:
        conn = await volume.connect()
        try:
            await conn.execute(_INITDB_BEFORE_0018)
        finally:
            await conn.close()
        monkeypatch.setenv("DIBASO_ALEMBIC_DATABASE_URL", volume.dsn)
        command.upgrade(alembic_cfg, "head")
        assert await _catalog(volume.dsn) == head


async def test_downgrade_to_0014_and_back_restores_head(pg_env, alembic_cfg):
    command.upgrade(alembic_cfg, "head")
    head = await _catalog(pg_env.dsn)
    command.downgrade(alembic_cfg, "0014")
    command.upgrade(alembic_cfg, "head")
    assert await _catalog(pg_env.dsn) == head


async def test_sqlalchemy_collab_tables_match_head(migrated_pool):
    for table in (collab_notification_event, collab_notification_inbox):
        columns = await migrated_pool.fetch(
            "SELECT column_name FROM information_schema.columns WHERE table_schema = $1 AND table_name = $2",
            table.schema,
            table.name,
        )
        assert {r[0] for r in columns} == {c.name for c in table.columns}
    assert (
        await migrated_pool.fetchval(
            "SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conname = 'notification_inbox_recipient_event_key'"
        )
        == "UNIQUE (tenant_id, principal_id, event_id)"
    )
