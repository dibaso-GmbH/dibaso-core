from __future__ import annotations

from pathlib import Path
import uuid

import pytest

alembic = pytest.importorskip("alembic")
from alembic import command
from alembic.config import Config


@pytest.mark.integration
@pytest.mark.asyncio
async def test_alembic_revision_adds_notes_column(pg_env, tenant_seed, monkeypatch):
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    # Before migration: column does not exist
    conn = await pg_env.connect()
    try:
        row = await conn.fetchrow(
            """
            SELECT data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'mdm' AND table_name = 'customer_profile_ext' AND column_name = 'notes'
            """
        )
        assert row is None
    finally:
        await conn.close()

    repo_root = Path(__file__).resolve().parents[2]
    alembic_ini = repo_root / 'apps' / 'core_api' / 'alembic.ini'
    cfg = Config(str(alembic_ini))
    cfg.set_main_option('script_location', str(repo_root / 'apps' / 'core_api' / 'alembic'))

    monkeypatch.setenv('DIBASO_ALEMBIC_DATABASE_URL', pg_env.dsn)
    command.upgrade(cfg, 'head')

    conn = await pg_env.connect()
    try:
        row = await conn.fetchrow(
            """
            SELECT data_type, is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'mdm' AND table_name = 'customer_profile_ext' AND column_name = 'notes'
            """
        )
    finally:
        await conn.close()

    assert row is not None
    assert row['data_type'] == 'text'
    assert row['is_nullable'] == 'YES'
