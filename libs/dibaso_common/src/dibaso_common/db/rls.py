from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from dibaso_common.observability import log_call

from ..observability.tracing import start_named_span
from ..optional_deps import asyncpg
from ..security.security_context import SecurityContext


@asynccontextmanager
@log_call("rls_connection")
async def rls_connection(
    pool: asyncpg.Pool, ctx: SecurityContext
) -> AsyncIterator[asyncpg.Connection]:
    """Acquire a Postgres connection and bind RLS session variables for the transaction.

    This uses SET LOCAL so values are scoped to the current transaction.
    """
    async with pool.acquire() as conn:
        async with conn.transaction():
            with start_named_span(
                "db.rls.bind",
                attributes={
                    "db.tenant_hash": str(ctx.tenant_id)[:8] + "…" if ctx.tenant_id else None
                },
            ):
                await conn.execute(
                    "SELECT set_config('app.tenant_id', $1, true)", str(ctx.tenant_id or "")
                )
            await conn.execute(
                "SELECT set_config('app.principal_id', $1, true)", str(ctx.principal_id or "")
            )
            await conn.execute(
                "SELECT set_config('app.principal_type', $1, true)", ctx.principal_type
            )
            await conn.execute(
                "SELECT set_config('app.tenant_group_id', $1, true)",
                str(ctx.tenant_group_id or ""),
            )
            await conn.execute(
                "SELECT set_config('app.tenant_ids', $1, true)",
                ",".join(str(tid) for tid in ctx.tenant_ids),
            )
            await conn.execute(
                "SELECT set_config('app.roles', $1, true)",
                ",".join(sorted(ctx.roles)),
            )
            await conn.execute(
                "SELECT set_config('app.scopes', $1, true)",
                ",".join(sorted(ctx.scopes)),
            )
            yield conn
