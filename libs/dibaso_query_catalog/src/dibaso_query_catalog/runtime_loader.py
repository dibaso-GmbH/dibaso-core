"""Resolve approved query contracts at runtime, cached, with a SHA-256 check on every DB load."""

import hashlib
from uuid import UUID

import asyncpg
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call

from .cache import QueryCache
from .repository import load_approved_queries, load_query


class RuntimeLoader:
    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool
        self._cache = QueryCache()

    @log_call("resolve")
    async def resolve(self, query_key: str, snapshot_id: UUID) -> tuple[str, list[dict]]:
        """Return (sql_text, param_spec); KeyError if no approved contract exists."""
        contract = self._cache.get(snapshot_id, query_key)
        if not contract:
            contract = await load_query(self._pool, snapshot_id, query_key)
            if not contract:
                raise KeyError(f"No approved query contract {query_key} in snapshot {snapshot_id}")
            if hashlib.sha256(contract.sql_text.encode()).hexdigest() != contract.sha256:
                raise AppError(
                    "QC_INTEGRITY_ERROR",
                    meta={"detail": f"SHA-256 mismatch for {query_key}"},
                )
            self._cache.put(contract)
        return contract.sql_text, contract.param_spec

    @log_call("warmup")
    async def warmup(self, snapshot_id: UUID) -> int:
        contracts = await load_approved_queries(self._pool, snapshot_id)
        self._cache.put(*contracts)
        return len(contracts)

    def invalidate(self, snapshot_id: UUID) -> None:
        self._cache.invalidate(snapshot_id)
