"""Integration tests for the per-tenant snapshot service (plan 165 G5 + D2)."""

from __future__ import annotations

import uuid

import pytest

from dibaso_composition.snapshot_service import SnapshotService

pytestmark = pytest.mark.integration


async def _insert_active_snapshot(conn, tenant_id: str, *, bundle_id: str, version: str) -> str:
    snapshot_id = str(uuid.uuid4())
    await conn.execute(
        """
        INSERT INTO platform.extension_snapshot(
            snapshot_id, bundle_id, bundle_version,
            entity_snapshot_json, ui_snapshot_json, mcp_snapshot_json,
            security_snapshot_json, hash)
        VALUES($1::uuid,$2,$3,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb,'{}'::jsonb,$4)
        """,
        snapshot_id,
        bundle_id,
        version,
        f"hash-{snapshot_id}",
    )
    await conn.execute(
        """
        INSERT INTO platform.extension_activation(
            activation_id, tenant_id, bundle_id, bundle_version,
            status, plan_id, snapshot_id)
        VALUES($1::uuid,$2::uuid,$3,$4,'ACTIVE',$5::uuid,$6::uuid)
        """,
        str(uuid.uuid4()),
        tenant_id,
        bundle_id,
        version,
        str(uuid.uuid4()),
        snapshot_id,
    )
    return snapshot_id


async def test_tenant_snapshot_isolation(pg_env):
    conn = await pg_env.connect()
    try:
        tenant_a = str(uuid.uuid4())
        tenant_b = str(uuid.uuid4())
        snap_a = await _insert_active_snapshot(conn, tenant_a, bundle_id="b1", version="1.0.0")
        snap_b = await _insert_active_snapshot(conn, tenant_b, bundle_id="b1", version="1.0.0")

        svc = SnapshotService()
        ta = await svc.resolve(conn, tenant_a)
        tb = await svc.resolve(conn, tenant_b)

        assert snap_a in ta.snapshot_ids
        assert snap_b in tb.snapshot_ids
        # No cross-tenant leakage.
        assert snap_b not in ta.snapshot_ids
        assert snap_a not in tb.snapshot_ids
        assert ta.effective_version != tb.effective_version
    finally:
        await conn.close()


async def test_activation_propagation_across_workers(pg_env):
    conn = await pg_env.connect()
    try:
        tenant = str(uuid.uuid4())
        await _insert_active_snapshot(conn, tenant, bundle_id="b1", version="1.0.0")

        worker1 = SnapshotService()
        worker2 = SnapshotService()
        v0 = (await worker1.resolve(conn, tenant)).effective_version
        assert (await worker2.resolve(conn, tenant)).effective_version == v0

        # A new extension is activated for the tenant.
        await _insert_active_snapshot(conn, tenant, bundle_id="b2", version="1.0.0")

        # A freshly-resolving worker sees the new version immediately.
        v1_fresh = (await SnapshotService().resolve(conn, tenant)).effective_version
        assert v1_fresh != v0

        # worker1 still serves the cached version until it reloads.
        assert worker1.cached(tenant).effective_version == v0
        v1 = (await worker1.resolve(conn, tenant, refresh=True)).effective_version
        assert v1 == v1_fresh
    finally:
        await conn.close()


async def test_stale_worker_refuses_until_reload(pg_env):
    conn = await pg_env.connect()
    try:
        tenant = str(uuid.uuid4())
        await _insert_active_snapshot(conn, tenant, bundle_id="b1", version="1.0.0")

        worker = SnapshotService()
        await worker.resolve(conn, tenant)  # cache v0

        # Tenant's active set advances (new activation) → new version v1.
        await _insert_active_snapshot(conn, tenant, bundle_id="b2", version="1.0.0")
        v1 = (await SnapshotService().resolve(conn, tenant)).effective_version

        # The stale worker recognises the request's snapshot as newer/different.
        assert worker.is_stale(tenant, v1) is True
        # After reloading, it is no longer stale.
        await worker.resolve(conn, tenant, refresh=True)
        assert worker.is_stale(tenant, v1) is False
    finally:
        await conn.close()
