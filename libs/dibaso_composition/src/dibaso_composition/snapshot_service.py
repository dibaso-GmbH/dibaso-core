"""Per-tenant active-snapshot service (plan 165 G5 + D2).

Resolves the *active extension set* and its ``snapshot_id``/``effective_version``
for a given tenant from ``platform.extension_activation`` /
``platform.extension_snapshot``, with a tenant-scoped cache. This replaces the
process-global, content-hash ``snapshot_id`` placeholder previously used by the
UI runtime so that UI label / view / MCP / query / error responses are scoped
to the tenant's actually-active snapshot.

Consistency model for production workers:
  * Workers cache a tenant's :class:`TenantSnapshot` keyed by ``tenant_id``.
  * A request that carries a ``snapshot_id``/``effective_version`` different
    from the worker's cached value is *stale*: the worker must reload
    (``resolve(refresh=True)``) before serving, rather than mixing snapshots.
  * Cache invalidation is per-tenant and deterministic; one tenant's snapshot
    is never returned for another tenant.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .snapshot import stable_hash

if TYPE_CHECKING:  # pragma: no cover
    import asyncpg


@dataclass(frozen=True, slots=True)
class TenantSnapshot:
    """The active snapshot set for a single tenant."""

    tenant_id: str
    snapshot_ids: tuple[str, ...]
    effective_version: str
    bundle_versions: dict[str, str]

    @property
    def snapshot_id(self) -> str | None:
        """The lexically-first active snapshot id, or ``None`` if no extensions."""

        return self.snapshot_ids[0] if self.snapshot_ids else None


def _effective_version(tenant_id: str, snapshot_ids: tuple[str, ...]) -> str:
    return stable_hash({"tenant": tenant_id, "snapshots": sorted(snapshot_ids)})


class SnapshotService:
    """Resolves + caches per-tenant active snapshots."""

    def __init__(self) -> None:
        self._cache: dict[str, TenantSnapshot] = {}

    async def resolve(
        self,
        conn: "asyncpg.Connection",
        tenant_id: str,
        *,
        refresh: bool = False,
    ) -> TenantSnapshot:
        """Return the tenant's active snapshot, using the cache unless *refresh*."""

        if not refresh and tenant_id in self._cache:
            return self._cache[tenant_id]

        rows = await conn.fetch(
            """
            SELECT snapshot_id, bundle_id, bundle_version
              FROM platform.extension_activation
             WHERE tenant_id = $1::uuid
               AND status = 'ACTIVE'
             ORDER BY snapshot_id
            """,
            tenant_id,
        )
        snapshot_ids = tuple(str(r["snapshot_id"]) for r in rows)
        bundle_versions = {str(r["bundle_id"]): str(r["bundle_version"]) for r in rows}
        snap = TenantSnapshot(
            tenant_id=tenant_id,
            snapshot_ids=snapshot_ids,
            effective_version=_effective_version(tenant_id, snapshot_ids),
            bundle_versions=bundle_versions,
        )
        self._cache[tenant_id] = snap
        return snap

    def cached(self, tenant_id: str) -> TenantSnapshot | None:
        return self._cache.get(tenant_id)

    def invalidate(self, tenant_id: str) -> None:
        """Drop a single tenant's cached snapshot (e.g. on activation event)."""

        self._cache.pop(tenant_id, None)

    def invalidate_all(self) -> None:
        self._cache.clear()

    def is_stale(self, tenant_id: str, requested_version: str) -> bool:
        """Whether *requested_version* differs from the worker's cached version.

        A stale request must trigger a reload before serving so that a worker
        never mixes a newly-activated snapshot with a cached older one.
        """

        cached = self._cache.get(tenant_id)
        if cached is None:
            return False
        return requested_version != cached.effective_version
