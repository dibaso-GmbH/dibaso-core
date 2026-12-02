from __future__ import annotations

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dibaso_common.observability import log_call

from ..optional_deps import asyncpg


@dataclass(frozen=True, slots=True)
class PostgresDsn:
    host: str
    port: int
    db: str
    user: str
    password: str

    def to_url(self) -> str:
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}"


def _load_database_section(settings_path: str | None = None) -> dict[str, Any]:
    """Load [database] section from settings.toml."""
    path_str = settings_path or os.getenv("DIBASO_SETTINGS", "settings.toml")
    path = Path(path_str)
    if not path.exists():
        return {}
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
        return data.get("database", {}) if isinstance(data, dict) else {}
    except Exception:
        return {}


def load_database_dsn(*, settings_path: str | None = None) -> PostgresDsn:
    """Build PostgresDsn from settings.toml with env-var overrides.

    Resolution order (highest wins):
      1. DATABASE_* environment variables
      2. [database] section in settings.toml
      3. Built-in defaults
    """
    toml = _load_database_section(settings_path)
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
        dsn=dsn.to_url(),
        min_size=min_size,
        max_size=max_size,
        command_timeout=30,
    )


@log_call("fetch_one")
async def fetch_one(pool: asyncpg.Pool, sql: str, *args: Any) -> asyncpg.Record | None:
    async with pool.acquire() as conn:
        return await conn.fetchrow(sql, *args)


@log_call("fetch_all")
async def fetch_all(pool: asyncpg.Pool, sql: str, *args: Any) -> list[asyncpg.Record]:
    async with pool.acquire() as conn:
        return await conn.fetch(sql, *args)
