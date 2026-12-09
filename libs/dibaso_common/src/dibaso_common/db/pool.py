"""Postgres DSN from ``DATABASE_*`` env vars over the ``[database]`` table of settings.toml, and the asyncpg pool."""

import os
from dataclasses import dataclass

from ..observability import log_call
from ..optional_deps import asyncpg
from ..settings import load_toml


@dataclass(frozen=True, slots=True)
class PostgresDsn:
    host: str
    port: int
    db: str
    user: str
    password: str

    def to_url(self) -> str:
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}"


def load_database_dsn() -> PostgresDsn:
    toml = load_toml().get("database", {})
    return PostgresDsn(
        host=os.getenv("DATABASE_HOST", str(toml.get("host", "localhost"))),
        port=int(os.getenv("DATABASE_PORT", str(toml.get("port", 5432)))),
        db=os.getenv("DATABASE_DB", str(toml.get("db", "dibaso"))),
        user=os.getenv("DATABASE_USER", str(toml.get("user", "dibaso"))),
        password=os.getenv("DATABASE_PASSWORD", str(toml.get("password", "dibaso"))),
    )


@log_call("create_pool")
async def create_pool(dsn: PostgresDsn, *, min_size: int = 1, max_size: int = 10) -> asyncpg.Pool:
    return await asyncpg.create_pool(
        dsn=dsn.to_url(), min_size=min_size, max_size=max_size, command_timeout=30
    )
