"""One Postgres container per test session; each test gets a fresh database built from the initdb SQL."""

import contextlib
import uuid
from collections.abc import AsyncIterator
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import asyncpg
from tenacity import retry, stop_after_attempt, wait_exponential
from testcontainers.postgres import PostgresContainer

_OWNER = "dibaso"


@dataclass(frozen=True)
class PostgresTestEnv:
    dsn: str
    app_dsn: str
    """The non-superuser ``dibaso_app`` role from initdb ``01_base.sql``: RLS applies to it."""

    async def connect(self) -> asyncpg.Connection:
        return await asyncpg.connect(self.dsn)


class PostgresTestEnvFactory:
    def __init__(self, initdb_dir: Path) -> None:
        self._sql = [p for p in sorted(initdb_dir.glob("*.sql")) if not p.name.startswith("90_")]

    async def astart(self) -> None:
        self._container = PostgresContainer(
            "postgres:17-alpine", username=_OWNER, password=_OWNER, dbname="postgres"
        ).start()
        url = urlparse(self._container.get_connection_url())
        self._address = f"{url.hostname}:{url.port}"
        wait = wait_exponential(multiplier=0.2, max=3.0)
        await retry(stop=stop_after_attempt(6), wait=wait)(self._admin)("SELECT 1")

    def stop(self) -> None:
        self._container.stop()

    def _dsn(self, role: str, dbname: str) -> str:
        return f"postgresql://{role}:{role}@{self._address}/{dbname}"

    async def _admin(self, sql: str) -> None:
        conn = await asyncpg.connect(self._dsn(_OWNER, "postgres"))
        try:
            await conn.execute(sql)
        finally:
            await conn.close()

    @contextlib.asynccontextmanager
    async def isolated_db(self) -> AsyncIterator[PostgresTestEnv]:
        dbname = f"t_{uuid.uuid4().hex[:12]}"
        env = PostgresTestEnv(self._dsn(_OWNER, dbname), self._dsn("dibaso_app", dbname))
        await self._admin(f'CREATE DATABASE "{dbname}"')
        try:
            conn = await env.connect()
            try:
                for path in self._sql:
                    await conn.execute(path.read_text(encoding="utf-8"))
            finally:
                await conn.close()
            yield env
        finally:
            await self._admin(f'DROP DATABASE IF EXISTS "{dbname}" WITH (FORCE)')
