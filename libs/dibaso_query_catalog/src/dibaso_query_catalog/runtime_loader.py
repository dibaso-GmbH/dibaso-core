"""High-level API for resolving queries at runtime."""

from __future__ import annotations

from dibaso_common.observability import log_call

import hashlib
from uuid import UUID

import asyncpg

from dibaso_query_contracts.models import QueryContract

from .cache import QueryCache
from .repository import load_approved_queries, load_query


class IntegrityError(Exception):
    """Raised when a loaded query's SHA-256 does not match."""


class RuntimeLoader:
    """Resolve query contracts by key, with caching and integrity checks."""

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool
        self._cache = QueryCache()

    @log_call("resolve")
    async def resolve(
        self,
        query_key: str,
        snapshot_id: UUID,
    ) -> tuple[str, list[dict]]:
        """Resolve a query key to (sql_text, param_spec).

        Checks cache first, falls back to DB load.
        Verifies SHA-256 integrity on every load from DB.

        Raises:
            IntegrityError: If SHA-256 hash mismatch detected.
            KeyError: If query not found or not approved.
        """
        # 1. Check cache
        cached = await self._cache.get(snapshot_id, query_key)
        if cached:
            return cached.sql_text, cached.param_spec

        # 2. Load from DB
        contract = await load_query(self._pool, snapshot_id, query_key)
        if not contract:
            raise KeyError(
                f"No approved query contract found for "
                f"snapshot={snapshot_id}, key={query_key}"
            )

        # 3. Verify integrity
        computed = hashlib.sha256(contract.sql_text.encode()).hexdigest()
        if computed != contract.sha256:
            raise IntegrityError(
                f"SHA-256 mismatch for {query_key}: "
                f"expected {contract.sha256}, got {computed}"
            )

        # 4. Cache and return
        await self._cache.put(contract)
        return contract.sql_text, contract.param_spec

    @log_call("warmup")
    async def warmup(self, snapshot_id: UUID) -> int:
        """Preload all approved contracts for a snapshot into cache.

        Returns the number of contracts loaded.
        """
        contracts = await load_approved_queries(self._pool, snapshot_id)
        await self._cache.warmup(contracts)
        return len(contracts)

    @log_call("invalidate")
    async def invalidate(self, snapshot_id: UUID) -> None:
        """Invalidate all cached entries for a snapshot."""
        await self._cache.invalidate(snapshot_id)

    @property
    def cache_size(self) -> int:
        return self._cache.size
