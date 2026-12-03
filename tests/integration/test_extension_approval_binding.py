"""B1 integration — extension_activation ↔ workflow_run binding and the
append-only approval ledger round-trip under RLS.

Uses the initdb baseline (which mirrors migration 0011) and the non-superuser
``dibaso_app`` role so tenant isolation is actually enforced (the bootstrap
owner bypasses ENABLE-but-not-FORCE RLS). Require Docker.
"""

from __future__ import annotations

import json
import uuid

import pytest


@pytest.mark.integration
@pytest.mark.asyncio
async def test_activation_workflow_run_binding_round_trips(pg_env):
    tenant_id = uuid.uuid4()
    run_id = uuid.uuid4()
    activation_id = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute("SET ROLE dibaso_app")
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_id))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_id,
            uuid.uuid4(),
            "Tenant",
        )
        await conn.execute(
            "INSERT INTO platform.extension_activation "
            "(activation_id, tenant_id, bundle_id, bundle_version, status, plan_id, workflow_run_id) "
            "VALUES ($1, $2, 'party-bank-accounts', '1.0.0', 'IN_APPROVAL', $3, $4)",
            activation_id,
            tenant_id,
            uuid.uuid4(),
            run_id,
        )
        row = await conn.fetchrow(
            "SELECT status, workflow_run_id FROM platform.extension_activation "
            "WHERE activation_id=$1",
            activation_id,
        )
        assert row["status"] == "IN_APPROVAL"
        assert row["workflow_run_id"] == run_id
    finally:
        await conn.execute("RESET ROLE")
        await conn.close()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_approval_event_round_trips_and_is_tenant_isolated(pg_env):
    tenant_a = uuid.uuid4()
    tenant_b = uuid.uuid4()
    run_id = uuid.uuid4()
    activation_id = uuid.uuid4()
    conn = await pg_env.connect()
    try:
        await conn.execute("SET ROLE dibaso_app")

        # Seed tenant A + an approval event under tenant A's context.
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_a))
        await conn.execute(
            "INSERT INTO platform.tenant(tenant_id, tenant_group_id, name) VALUES($1, $2, $3)",
            tenant_a,
            uuid.uuid4(),
            "Tenant A",
        )
        await conn.execute(
            "INSERT INTO platform.extension_approval_event "
            "(activation_id, workflow_run_id, tenant_id, capsule_digest, decision, "
            " gate, reason, evidence_ref, data_json) "
            "VALUES ($1, $2, $3, 'sha256:abc', 'approved', 'human_approval', "
            " 'looks good', 'ev-1', $4)",
            activation_id,
            run_id,
            tenant_a,
            json.dumps({"k": "v"}),
        )

        # Owning tenant sees the event.
        rows_a = await conn.fetch(
            "SELECT decision, gate FROM platform.extension_approval_event WHERE activation_id=$1",
            activation_id,
        )
        assert len(rows_a) == 1
        assert rows_a[0]["decision"] == "approved"
        assert rows_a[0]["gate"] == "human_approval"

        # Another tenant cannot see it (RLS isolation).
        await conn.execute("SELECT set_config('app.tenant_id', $1, false)", str(tenant_b))
        rows_b = await conn.fetch(
            "SELECT event_id FROM platform.extension_approval_event WHERE activation_id=$1",
            activation_id,
        )
        assert rows_b == []
    finally:
        await conn.execute("RESET ROLE")
        await conn.close()
