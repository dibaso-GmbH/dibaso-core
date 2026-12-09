"""Query contract cache keyed by (snapshot_id, query_key); snapshots are immutable, so no TTL."""

from uuid import UUID

from dibaso_query_contracts.models import QueryContract


class QueryCache:
    def __init__(self) -> None:
        self._store: dict[tuple[UUID, str], QueryContract] = {}

    def get(self, snapshot_id: UUID, query_key: str) -> QueryContract | None:
        return self._store.get((snapshot_id, query_key))

    def put(self, *contracts: QueryContract) -> None:
        self._store.update({(c.effective_snapshot_id, c.query_key): c for c in contracts})

    def invalidate(self, snapshot_id: UUID) -> None:
        self._store = {k: v for k, v in self._store.items() if k[0] != snapshot_id}

    @property
    def size(self) -> int:
        return len(self._store)
