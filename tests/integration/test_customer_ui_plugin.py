"""Integration tests for the customer_ui_plugin against a live DB.

Verifies that registering the plugin yields the expected EntitySchema
and list/card shapes, and that EntityReader.read_record / list_records
work over RLS-bound connections.

These tests require Docker (skipped otherwise via the pg_env fixture).
"""

from __future__ import annotations

import uuid

import pytest
from dibaso_common.security.security_context import SecurityContext
from dibaso_examples._customer_sql import (
    _customer_entity_schema,
    _customer_field_flags,
)
from dibaso_examples.customer_ui_plugin import register_customer_ui_plugin
from dibaso_ui_runtime import EntityRegistry


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_plugin_registers_and_schema_matches_legacy(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    headers = dev_auth_headers(tenant_id)
    ctx = SecurityContext(
        subject="test-subject",
        tenant_id=tenant_id,
        principal_id=uuid.UUID(headers["x-dibaso-principal-id"]),
        principal_type="HUMAN",
        roles=frozenset(headers["x-dibaso-roles"].split(",")),
        claims={},
    )

    registry = EntityRegistry()
    reg = register_customer_ui_plugin(registry, pool=pg_pool)
    assert reg.entity == "customer"
    assert "customer" in registry

    schema = await reg.schema_provider.entity_schema(ctx)
    # Legacy parity: plugin must emit the same field set.
    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        flags = await _customer_field_flags(conn)
    finally:
        await pg_pool.release(conn)
    legacy = _customer_entity_schema(flags)
    plugin_keys = {f["key"] for f in schema["fields"]}
    legacy_keys = {f["key"] for f in legacy["fields"]}
    assert plugin_keys == legacy_keys
    # Plan-010 additive fields surfaced.
    assert schema["businessKeyField"] == "customer_no"
    assert schema["cardViewKey"] == "default"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_plugin_reader_lists_empty_tenant(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)

    headers = dev_auth_headers(tenant_id)
    ctx = SecurityContext(
        subject="test-subject",
        tenant_id=tenant_id,
        principal_id=uuid.UUID(headers["x-dibaso-principal-id"]),
        principal_type="HUMAN",
        roles=frozenset(headers["x-dibaso-roles"].split(",")),
        claims={},
    )

    registry = EntityRegistry()
    reg = register_customer_ui_plugin(registry, pool=pg_pool)
    result = await reg.reader.list_records(ctx, {})
    assert result == {"rows": [], "total": 0}


@pytest.mark.integration
@pytest.mark.asyncio
async def test_customer_plugin_patch_keeps_unpatched_name_and_rekeys_person(
    pg_pool, tenant_seed, dev_auth_headers
) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    headers = dev_auth_headers(tenant_id)
    ctx = SecurityContext(
        subject="test-subject",
        tenant_id=tenant_id,
        principal_id=uuid.UUID(headers["x-dibaso-principal-id"]),
        principal_type="HUMAN",
        roles=frozenset(headers["x-dibaso-roles"].split(",")),
        claims={},
    )
    reg = register_customer_ui_plugin(EntityRegistry(), pool=pg_pool)
    created = await reg.writer.create_record(
        ctx, {"first_name": "Anna", "last_name": "Meier", "customer_no": "C-1"}
    )
    pk = str(created["party_id"])

    patched = await reg.writer.patch_record(ctx, pk, {"last_name": "Muster"}, "")
    assert (patched["first_name"], patched["last_name"]) == ("Anna", "Muster")

    conn = await pg_pool.acquire()
    try:
        await conn.execute("SELECT set_config('app.tenant_id', $1, true)", str(tenant_id))
        key = await conn.fetchval(
            "SELECT full_name_key FROM mdm.person WHERE party_id = $1::uuid", pk
        )
    finally:
        await pg_pool.release(conn)
    assert key == "ANNA|MUSTER"
