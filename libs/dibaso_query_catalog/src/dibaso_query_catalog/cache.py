"""In-process snapshot-aware cache for query contracts."""

from __future__ import annotations

from dibaso_common.observability import log_call

import asyncio
from uuid import UUID

from dibaso_query_contracts.models import QueryContract


class QueryCache:
    """Thread-safe in-process cache keyed by (snapshot_id, query_key).

    No TTL — snapshots are immutable, replacement is the invalidation boundary.
    """

    def __init__(self) -> None:
        self._store: dict[tuple[UUID, str], QueryContract] = {}
        self._lock = asyncio.Lock()

    @log_call("get")
    async def get(self, snapshot_id: UUID, query_key: str) -> QueryContract | None:
        return self._store.get((snapshot_id, query_key))

    @log_call("put")
    async def put(self, contract: QueryContract) -> None:
        key = (contract.effective_snapshot_id, contract.query_key)
        self._store[key] = contract

    @log_call("warmup")
    async def warmup(self, contracts: list[QueryContract]) -> None:
        """Bulk-load all contracts for a snapshot into cache."""
        async with self._lock:
            for c in contracts:
                self._store[(c.effective_snapshot_id, c.query_key)] = c

    @log_call("invalidate")
    async def invalidate(self, snapshot_id: UUID) -> None:
        """Drop all entries for a given snapshot."""
        async with self._lock:
            keys_to_remove = [k for k in self._store if k[0] == snapshot_id]
            for k in keys_to_remove:
                del self._store[k]

    @log_call("flush")
    async def flush(self) -> None:
        """Clear entire cache."""
        async with self._lock:
            self._store.clear()

    @property
    def size(self) -> int:
        return len(self._store)
