"""Integration tests for AliasService against ui.entity_identifier_alias.

Verifies that:
* record() inserts a row scoped to the current tenant + principal.
* resolve() returns the most recent mapping.
* RLS scopes the table by tenant (cross-tenant lookups return None).
"""

from __future__ import annotations

import uuid

import asyncpg
import pytest
from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime import AliasService


def _ctx(tenant_id: uuid.UUID, principal_id: uuid.UUID) -> SecurityContext:
    return SecurityContext(
        subject="test-subject",
        tenant_id=tenant_id,
        principal_id=principal_id,
        principal_type="HUMAN",
        roles=frozenset({"tenant_user"}),
        claims={},
    )


@pytest.mark.integration
@pytest.mark.asyncio
async def test_alias_record_and_resolve_round_trip(pg_pool, tenant_seed) -> None:
    tenant_id = uuid.uuid4()
    principal_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    ctx = _ctx(tenant_id, principal_id)

    svc = AliasService(pg_pool)
    await svc.record(
        ctx,
        entity="customer",
        alias_kind="business_key",
        old_value="C-0001",
        new_value="C-1001",
    )
    resolved = await svc.resolve(ctx, entity="customer", old_value="C-0001")
    assert resolved is not None
    assert resolved["new_value"] == "C-1001"
    assert resolved["alias_kind"] == "business_key"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_alias_resolve_missing_returns_none(pg_pool, tenant_seed) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    ctx = _ctx(tenant_id, uuid.uuid4())
    svc = AliasService(pg_pool)
    assert await svc.resolve(ctx, entity="customer", old_value="nope") is None


@pytest.mark.integration
@pytest.mark.asyncio
async def test_alias_upsert_replaces_new_value(pg_pool, tenant_seed) -> None:
    tenant_id = uuid.uuid4()
    await tenant_seed(tenant_id)
    ctx = _ctx(tenant_id, uuid.uuid4())
    svc = AliasService(pg_pool)
    await svc.record(
        ctx,
        entity="customer",
        alias_kind="pk",
        old_value="OLD",
        new_value="MID",
    )
    await svc.record(
        ctx,
        entity="customer",
        alias_kind="pk",
        old_value="OLD",
        new_value="NEW",
    )
    resolved = await svc.resolve(ctx, entity="customer", old_value="OLD")
    assert resolved is not None
    assert resolved["new_value"] == "NEW"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_alias_rls_isolates_tenants(pg_env, tenant_seed) -> None:
    tenant_a = uuid.uuid4()
    tenant_b = uuid.uuid4()
    await tenant_seed(tenant_a)
    await tenant_seed(tenant_b)
    async with asyncpg.create_pool(pg_env.dsn, server_settings={"role": "dibaso_app"}) as pool:
        svc = AliasService(pool)
        await svc.record(
            _ctx(tenant_a, uuid.uuid4()),
            entity="customer",
            alias_kind="business_key",
            old_value="SHARED",
            new_value="A-NEW",
        )
        resolved = await svc.resolve(
            _ctx(tenant_b, uuid.uuid4()), entity="customer", old_value="SHARED"
        )
    assert resolved is None
