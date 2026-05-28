"""Thin helper for resolving catalog-backed SQL in service code.

Usage in endpoint handlers:

    sql, _ = await resolve_query("mdm.person/search_phonetic")
    rows = await conn.fetch(sql, tenant_id, ...)

When the catalog is not configured (e.g. dev without DB catalog tables),
falls back to the provided inline SQL.
"""

from __future__ import annotations

from dibaso_common.observability import log_call

import logging
from uuid import UUID

from dibaso_common.errors import AppError
from dibaso_query_catalog.runtime_loader import RuntimeLoader

logger = logging.getLogger(__name__)

_loader: RuntimeLoader | None = None
_default_snapshot_id: UUID | None = None


def configure_catalog(loader: RuntimeLoader, snapshot_id: UUID) -> None:
    """Configure the global catalog loader (called once at app startup)."""
    global _loader, _default_snapshot_id
    _loader = loader
    _default_snapshot_id = snapshot_id


@log_call("resolve_query")
async def resolve_query(
    query_key: str,
    *,
    fallback_sql: str | None = None,
    snapshot_id: UUID | None = None,
) -> tuple[str, list[dict]]:
    """Resolve a query from the catalog, or use fallback SQL.

    Returns (sql_text, param_spec).
    """
    sid = snapshot_id or _default_snapshot_id
    if _loader and sid:
        try:
            return await _loader.resolve(query_key, sid)
        except (KeyError, Exception) as exc:
            if fallback_sql:
                logger.debug("catalog_fallback query_key=%s reason=%s", query_key, exc)
                return fallback_sql, []
            raise

    if fallback_sql:
        return fallback_sql, []

    raise AppError(
        "QC_NO_FALLBACK",
        meta={"query_key": query_key},
    )
