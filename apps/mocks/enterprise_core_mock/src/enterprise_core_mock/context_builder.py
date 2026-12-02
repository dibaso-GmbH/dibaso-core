"""Context builder for the Enterprise Core RAG mock.

Pulls a small, query-relevant slice of the live database (tenant-scoped
via RLS) plus a fingerprint of the schema and active extensions, so the
LLM has enough grounding to answer questions like a real RAG system.
"""

from __future__ import annotations

import os
from dataclasses import asdict, dataclass, field
from typing import Any

from dibaso_common.observability import log_call

try:  # pragma: no cover - optional in unit tests
    import asyncpg
except Exception:  # pragma: no cover
    asyncpg = None  # type: ignore[assignment]


_pool: asyncpg.Pool | None = None


@log_call("get_pool")
async def get_pool() -> asyncpg.Pool | None:
    """Lazily create one shared asyncpg pool. Returns None if the DB is
    not configured or if asyncpg is unavailable."""
    global _pool
    if _pool is not None:
        return _pool
    if asyncpg is None:
        return None
    dsn = os.getenv("DATABASE_URL") or os.getenv("DIBASO_DATABASE_URL")
    if not dsn:
        return None
    _pool = await asyncpg.create_pool(dsn=dsn, min_size=1, max_size=4, command_timeout=10)
    return _pool


@log_call("close_pool")
async def close_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


@dataclass(slots=True)
class ContextBundle:
    """Everything the RAG prompt needs to ground its answer."""

    query: str
    tenant_id: str | None
    schema_summary: list[dict[str, Any]] = field(default_factory=list)
    extensions: list[dict[str, Any]] = field(default_factory=list)
    customer_records: list[dict[str, Any]] = field(default_factory=list)

    def to_prompt_text(self, max_records: int = 20) -> str:
        """Render the bundle as a deterministic, LLM-friendly text block."""
        parts: list[str] = []
        parts.append("=== DATABASE SCHEMA (mdm.* tables relevant to customer master data) ===")
        if self.schema_summary:
            for tbl in self.schema_summary:
                cols = ", ".join(
                    f"{c['column_name']}:{c['data_type']}" for c in tbl.get("columns", [])
                )
                parts.append(f"- {tbl['table_schema']}.{tbl['table_name']}({cols})")
        else:
            parts.append("(no schema available)")

        parts.append("\n=== ACTIVE EXTENSIONS ===")
        if self.extensions:
            for ext in self.extensions:
                parts.append(
                    f"- {ext.get('extension_id')}@{ext.get('version')} kind={ext.get('kind')} status={ext.get('status')}"
                )
        else:
            parts.append("(no extensions registered)")

        parts.append("\n=== CUSTOMER RECORDS (top matches for the user query) ===")
        if self.customer_records:
            for rec in self.customer_records[:max_records]:
                addr = ", ".join(
                    p
                    for p in (
                        rec.get("street_line"),
                        rec.get("postal_code"),
                        rec.get("city"),
                        rec.get("country_code"),
                    )
                    if p
                )
                parts.append(
                    f"- party_id={rec.get('party_id')} customer_no={rec.get('customer_no')} "
                    f"name='{rec.get('first_name', '')} {rec.get('last_name', '')}' "
                    f"address='{addr}' "
                    f"delivery_instructions='{rec.get('delivery_instructions') or ''}'"
                )
        else:
            parts.append("(no customer records matched)")

        return "\n".join(parts)


# ── Loaders ────────────────────────────────────────────────────────────


_SCHEMA_TABLES = (
    "party",
    "person",
    "customer_profile_ext",
    "location",
    "party_location",
    "party_role",
)


async def _load_schema_summary(conn: asyncpg.Connection) -> list[dict[str, Any]]:
    rows = await conn.fetch(
        """
        SELECT table_schema, table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'mdm' AND table_name = ANY($1::text[])
        ORDER BY table_name, ordinal_position
        """,
        list(_SCHEMA_TABLES),
    )
    grouped: dict[tuple[str, str], list[dict[str, str]]] = {}
    for r in rows:
        grouped.setdefault((r["table_schema"], r["table_name"]), []).append(
            {"column_name": r["column_name"], "data_type": r["data_type"]}
        )
    return [
        {"table_schema": s, "table_name": t, "columns": cols} for (s, t), cols in grouped.items()
    ]


async def _load_extensions(conn: asyncpg.Connection) -> list[dict[str, Any]]:
    try:
        rows = await conn.fetch(
            """
            SELECT extension_id, version, kind, status
            FROM platform.extension_package
            ORDER BY extension_id, version
            """
        )
    except Exception:
        return []
    return [dict(r) for r in rows]


async def _load_customer_records(
    conn: asyncpg.Connection, query: str, max_records: int
) -> list[dict[str, Any]]:
    """Pull customer rows that match a substring of the query.
    Falls back to the most-recent N customers if the query has no
    obvious noun token."""
    # Extract the strongest token (longest word > 2 chars, drop common verbs)
    stop = {
        "show",
        "list",
        "all",
        "the",
        "and",
        "for",
        "with",
        "give",
        "tell",
        "find",
        "search",
        "edit",
        "create",
        "new",
        "customer",
        "customers",
        "please",
        "me",
        "of",
        "an",
        "a",
    }
    tokens = [t.strip(".,!?;:'\"") for t in query.lower().split() if len(t) > 2]
    keywords = [t for t in tokens if t not in stop]
    pattern = f"%{keywords[0]}%" if keywords else "%"

    sql = """
    SELECT p.party_id::text     AS party_id,
           cp.customer_no,
           per.first_name,
           per.last_name,
           cp.delivery_instructions,
           loc.street_line,
           loc.postal_code,
           loc.city,
           loc.country_code
    FROM mdm.party p
    JOIN mdm.party_role pr
      ON pr.tenant_id = p.tenant_id AND pr.party_id = p.party_id
     AND pr.role_code = 'CUSTOMER' AND pr.valid_to IS NULL
    JOIN mdm.person per
      ON per.tenant_id = p.tenant_id AND per.party_id = p.party_id
    JOIN mdm.customer_profile_ext cp
      ON cp.tenant_id = p.tenant_id AND cp.party_id = p.party_id
    LEFT JOIN LATERAL (
        SELECT l.street_line, l.postal_code, l.city, l.country_code
        FROM mdm.party_location pl
        JOIN mdm.location l
          ON l.tenant_id = pl.tenant_id AND l.location_id = pl.location_id
        WHERE pl.tenant_id = p.tenant_id AND pl.party_id = p.party_id
          AND pl.valid_to IS NULL
        ORDER BY pl.valid_from DESC
        LIMIT 1
    ) loc ON TRUE
    WHERE p.tenant_id = auth.current_tenant_id()
      AND ( $1 = '%'
         OR per.first_name ILIKE $1
         OR per.last_name  ILIKE $1
         OR cp.customer_no ILIKE $1
         OR coalesce(loc.city, '') ILIKE $1
         OR coalesce(loc.country_code, '') ILIKE $1)
    ORDER BY per.last_name, per.first_name
    LIMIT $2
    """
    rows = await conn.fetch(sql, pattern, max_records)
    return [dict(r) for r in rows]


@log_call("build_context")
async def build_context(
    *, query: str, tenant_id: str | None, max_records: int = 20
) -> ContextBundle:
    """Build a context bundle for the given (tenant, query) pair."""
    bundle = ContextBundle(query=query, tenant_id=tenant_id)
    pool = await get_pool()
    if pool is None:
        return bundle

    async with pool.acquire() as conn, conn.transaction():
        # Bind RLS variables for this transaction
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id or ""))
        await conn.execute("SELECT set_config('app.principal_id', '', true)")
        await conn.execute("SELECT set_config('app.principal_type', 'SYSTEM', true)")

        bundle.schema_summary = await _load_schema_summary(conn)
        bundle.extensions = await _load_extensions(conn)
        if tenant_id:
            bundle.customer_records = await _load_customer_records(conn, query, max_records)

    return bundle


def bundle_as_dict(bundle: ContextBundle) -> dict[str, Any]:
    return asdict(bundle)
