from __future__ import annotations

import contextlib
import os
import re
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import AsyncIterator, Iterable
from urllib.parse import urlparse, urlunparse

import asyncpg
import orjson
from dibaso_common.observability import log_call
from tenacity import retry, stop_after_attempt, wait_exponential
from testcontainers.postgres import PostgresContainer


def _normalize_pg_url(url: str) -> str:
    """Normalize different driver schemes to a plain postgresql:// URL.

    Testcontainers may return driver-qualified URLs (e.g. postgresql+psycopg2://).
    asyncpg expects postgresql://.
    """

    url = re.sub(r"^postgresql\+[^:]+://", "postgresql://", url)
    url = re.sub(r"^postgres://", "postgresql://", url)
    return url


def _replace_db(url: str, dbname: str) -> str:
    parsed = urlparse(url)
    # Path is like '/dbname'
    return urlunparse(parsed._replace(path=f"/{dbname}"))


@contextlib.asynccontextmanager
async def _connect(dsn: str) -> AsyncIterator[asyncpg.Connection]:
    conn = await asyncpg.connect(dsn)
    try:
        yield conn
    finally:
        await conn.close()


@retry(stop=stop_after_attempt(6), wait=wait_exponential(multiplier=0.2, min=0.2, max=3.0))
async def _wait_ready(dsn: str) -> None:
    async with _connect(dsn) as conn:
        await conn.execute("SELECT 1")


@dataclass(frozen=True)
class PostgresTestEnv:
    """Handle to an isolated Postgres test database."""

    dsn: str
    dbname: str
    app_dsn: str
    """The non-superuser ``dibaso_app`` role from initdb ``01_base.sql``: RLS applies to it."""

    @log_call("connect")
    async def connect(self) -> asyncpg.Connection:
        return await asyncpg.connect(self.dsn)


class PostgresTestEnvFactory:
    """Creates isolated Postgres environments for integration tests.

    Strategy:
      - Start one Postgres container per test session.
      - For each test: create a fresh database, apply init SQL, run test.
      - Drop the database afterwards.

    This avoids shared state and allows safe parallel test execution.
    """

    def __init__(
        self,
        *,
        image: str = "postgres:17-alpine",
        username: str = "dibaso",
        password: str = "dibaso",
        base_db: str = "postgres",
        initdb_dir: Path | None = None,
        include_seed_sql: bool = False,
    ) -> None:
        self._image = image
        self._username = username
        self._password = password
        self._base_db = base_db
        self._initdb_dir = initdb_dir
        self._include_seed_sql = include_seed_sql

        self._container: PostgresContainer | None = None
        self._base_dsn: str | None = None

    def _iter_sql_files(self) -> Iterable[Path]:
        if self._initdb_dir is None:
            return []

        # Apply in lexical order: 00_..., 01_..., ...
        files = sorted(p for p in self._initdb_dir.glob("*.sql") if p.is_file())
        if self._include_seed_sql:
            return files

        # Exclude demo seed scripts by default (often named 90_*.sql)
        return [p for p in files if not p.name.startswith("90_")]

    def start(self) -> None:
        if self._container is not None:
            return

        # Allow overriding image via env for air-gapped CI.
        image = os.getenv("DIBASO_TEST_POSTGRES_IMAGE", self._image)

        container = PostgresContainer(
            image,
            username=self._username,
            password=self._password,
            dbname=self._base_db,
        )
        container.start()

        raw_url = container.get_connection_url()
        base_dsn = _normalize_pg_url(raw_url)

        self._container = container
        self._base_dsn = base_dsn

    @log_call("astart")
    async def astart(self) -> None:
        self.start()
        assert self._base_dsn is not None
        await _wait_ready(self._base_dsn)

    def stop(self) -> None:
        if self._container is None:
            return
        self._container.stop()
        self._container = None
        self._base_dsn = None

    async def _create_db(self, dbname: str) -> None:
        assert self._base_dsn is not None
        admin_dsn = _replace_db(self._base_dsn, "postgres")
        async with _connect(admin_dsn) as conn:
            # Ensure nobody is connected.
            await conn.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = $1",
                dbname,
            )
            await conn.execute(f'CREATE DATABASE "{dbname}"')

    async def _drop_db(self, dbname: str) -> None:
        assert self._base_dsn is not None
        admin_dsn = _replace_db(self._base_dsn, "postgres")
        async with _connect(admin_dsn) as conn:
            await conn.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = $1",
                dbname,
            )
            await conn.execute(f'DROP DATABASE IF EXISTS "{dbname}"')

    async def _apply_sql_files(self, db_dsn: str) -> None:
        files = list(self._iter_sql_files())
        if not files:
            return

        async with _connect(db_dsn) as conn:
            for path in files:
                sql = path.read_text(encoding="utf-8")
                # Skip empty / comment-only scripts.
                if not sql.strip():
                    continue
                await conn.execute(sql)

    @contextlib.asynccontextmanager
    @log_call("isolated_db")
    async def isolated_db(self) -> AsyncIterator[PostgresTestEnv]:
        """Async context manager returning a fresh, isolated database."""

        assert self._container is not None and self._base_dsn is not None, "call astart() first"

        dbname = f"t_{uuid.uuid4().hex[:12]}"
        db_dsn = _replace_db(self._base_dsn, dbname)

        await self._create_db(dbname)
        try:
            await self._apply_sql_files(db_dsn)
            app = urlparse(db_dsn)
            app_dsn = urlunparse(
                app._replace(netloc=f"dibaso_app:dibaso_app@{app.hostname}:{app.port}")
            )
            yield PostgresTestEnv(dsn=db_dsn, dbname=dbname, app_dsn=app_dsn)
        finally:
            await self._drop_db(dbname)

    # --- Convenience helpers

    @log_call("dump_debug_info")
    async def dump_debug_info(self, env: PostgresTestEnv, *, out_path: Path) -> None:
        """Dump basic debug info to help diagnose flaky CI issues."""

        async with _connect(env.dsn) as conn:
            rows = await conn.fetch(
                "SELECT current_database() AS db, version() AS version, now() AS now"
            )
            payload = {"rows": [dict(r) for r in rows]}
            out_path.write_bytes(orjson.dumps(payload, option=orjson.OPT_INDENT_2))
