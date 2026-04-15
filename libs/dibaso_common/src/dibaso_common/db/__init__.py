from __future__ import annotations

from .pool import PostgresDsn, create_pool, load_database_dsn

try:  # pragma: no cover - depends on optional migration dependency set
    from .sqlalchemy_core import AlembicUrlPair, metadata, to_sync_sqlalchemy_url
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments
    AlembicUrlPair = None  # type: ignore[assignment]
    metadata = None  # type: ignore[assignment]

    def to_sync_sqlalchemy_url(url: str) -> str:
        raise ModuleNotFoundError(
            "sqlalchemy is required for Alembic and schema metadata features. Install the migration dependencies to use dibaso_common.db.sqlalchemy_core."
        )


__all__ = [
    "PostgresDsn",
    "create_pool",
    "load_database_dsn",
    "AlembicUrlPair",
    "metadata",
    "to_sync_sqlalchemy_url",
]
