"""Context builder for the Enterprise Core RAG mock.

Pulls a small, query-relevant slice of the live database (tenant-scoped
via RLS) plus a fingerprint of the schema and active extensions, so the
LLM has enough grounding to answer questions like a real RAG system.
"""

import os
from contextlib import suppress
from dataclasses import dataclass, field
from typing import Any

import asyncpg
from dibaso_common.observability import log_call

_pool: asyncpg.Pool | None = None


@log_call("get_pool")
async def get_pool() -> asyncpg.Pool | None:
    """Shared pool, created on first use; None when no database URL is configured."""
    global _pool
    dsn = os.getenv("DATABASE_URL") or os.getenv("DIBASO_DATABASE_URL")
    if _pool is None and dsn:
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
    schema_summary: list[dict[str, Any]] = field(default_factory=list)
    extensions: list[dict[str, Any]] = field(default_factory=list)
    customer_records: list[dict[str, Any]] = field(default_factory=list)

    def to_prompt_text(self) -> str:
        sections = (
            (
                "DATABASE SCHEMA (mdm.* tables relevant to customer master data)",
                [
                    f"- {t['table_schema']}.{t['table_name']}("
                    + ", ".join(f"{c['column_name']}:{c['data_type']}" for c in t["columns"])
                    + ")"
                    for t in self.schema_summary
                ],
                "(no schema available)",
            ),
            (
                "ACTIVE EXTENSIONS",
                [
                    f"- {e['extension_id']}@{e['version']} kind={e['kind']} status={e['status']}"
                    for e in self.extensions
                ],
                "(no extensions registered)",
            ),
            (
                "CUSTOMER RECORDS (top matches for the user query)",
                [
                    f"- party_id={r['party_id']} customer_no={r['customer_no']} "
                    f"name='{r['first_name']} {r['last_name']}' "
                    f"address='{', '.join(filter(None, (r['street_line'], r['postal_code'], r['city'], r['country_code'])))}' "
                    f"delivery_instructions='{r['delivery_instructions'] or ''}'"
                    for r in self.customer_records
                ],
                "(no customer records matched)",
            ),
        )
        return "\n\n".join(
            f"=== {title} ===\n" + ("\n".join(lines) or empty) for title, lines, empty in sections
        )


_STOP_WORDS = {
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


@log_call("build_context")
async def build_context(*, query: str, tenant_id: str | None, max_records: int) -> ContextBundle:
    """Schema, extensions and, with a tenant, the customers matching the query's first keyword."""
    bundle = ContextBundle()
    pool = await get_pool()
    if pool is None:
        return bundle

    async with pool.acquire() as conn, conn.transaction():
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", tenant_id or "")
        await conn.execute("SELECT set_config('app.principal_id', '', true)")
        await conn.execute("SELECT set_config('app.principal_type', 'SYSTEM', true)")

        columns: dict[tuple[str, str], list[dict[str, str]]] = {}
        for r in await conn.fetch(
            """
            SELECT table_schema, table_name, column_name, data_type
            FROM information_schema.columns
            WHERE table_schema = 'mdm' AND table_name = ANY($1::text[])
            ORDER BY table_name, ordinal_position
            """,
            ["party", "person", "customer_profile_ext", "location", "party_location", "party_role"],
        ):
            columns.setdefault((r["table_schema"], r["table_name"]), []).append(
                {"column_name": r["column_name"], "data_type": r["data_type"]}
            )
        bundle.schema_summary = [
            {"table_schema": s, "table_name": t, "columns": cols}
            for (s, t), cols in columns.items()
        ]

        with suppress(Exception):
            bundle.extensions = [
                dict(r)
                for r in await conn.fetch(
                    """
                    SELECT extension_id, version, kind, status
                    FROM platform.extension_package
                    ORDER BY extension_id, version
                    """
                )
            ]

        if tenant_id:
            tokens = (t.strip(".,!?;:'\"") for t in query.lower().split() if len(t) > 2)
            keyword = next((t for t in tokens if t not in _STOP_WORDS), None)
            rows = await conn.fetch(
                """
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
                """,
                f"%{keyword}%" if keyword else "%",
                max_records,
            )
            bundle.customer_records = [dict(r) for r in rows]

    return bundle
