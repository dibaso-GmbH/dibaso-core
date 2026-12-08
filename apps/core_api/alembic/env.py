from __future__ import annotations

import os
from logging.config import fileConfig

from alembic import context
from dibaso_common.db.pool import load_database_dsn
from dibaso_common.db.sqlalchemy_core import metadata as framework_metadata
from dibaso_common.db.sqlalchemy_core import to_sync_sqlalchemy_url
from dibaso_examples.sqlalchemy_models import metadata as example_metadata
from sqlalchemy import create_engine, pool

target_metadata = [framework_metadata, example_metadata]

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)


def get_url() -> str:
    url = os.getenv("DIBASO_ALEMBIC_DATABASE_URL") or config.get_main_option("sqlalchemy.url")
    if not url:
        # Fall back to settings.toml / POSTGRES_* env vars
        url = load_database_dsn().to_url()
    return to_sync_sqlalchemy_url(url)


def run_migrations_offline() -> None:
    url = get_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        dialect_opts={"paramstyle": "named"},
        version_table="alembic_version_core",
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = create_engine(get_url(), poolclass=pool.NullPool)

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            version_table="alembic_version_core",
        )

        with context.begin_transaction():
            context.run_migrations()

    # Optional: recompile query catalog after migration
    if os.getenv("DIBASO_AUTO_COMPILE_CATALOG", "").lower() in ("1", "true", "yes"):
        import subprocess
        import sys

        subprocess.run(
            [sys.executable, "scripts/generate_query_catalog.py", "--database-url", get_url()],
            check=False,
        )


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
