"""Customer entity plugin for dibaso_ui_runtime.

Read-parity wrapper that reuses the helpers from the legacy
``ui_customer_views`` module while exposing them through the generic
EntityRegistry. The legacy router still wins on route order (it is
mounted first in core_api.main), so this plugin currently provides:

* a registration-based path that other code can call programmatically
* read-only EntityReader to satisfy unit / integration tests
* surface for future cutover (plan 010 P8)

See _devel/010_execution_plan.yaml P3.
"""

from __future__ import annotations

from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime import (
    DeleteEntityRegistration,
    EntityPolicy,
    EntityRegistration,
    EntityRegistry,
)

from .ui_customer_views import (
    ListRequest,
    _build_customer_list_queries,
    _customer_card_view_schema,
    _customer_entity_schema,
    _customer_field_flags,
    _customer_label,
    _customer_list_view_schema,
    _read_customer_records,
)

__all__ = ["register_customer_ui_plugin", "CustomerPolicy"]


class CustomerPolicy(EntityPolicy):
    """Minimal customer policy.

    Reads require any authenticated principal (RLS handles tenant scope).
    Writes/renames require the ``tenant_admin`` or ``master_data_steward``
    role. PK rename additionally requires explicit role.
    """

    def __init__(self) -> None:
        super().__init__("customer")

    def authorize_list(self, ctx: SecurityContext) -> None:
        return None

    def authorize_read(self, ctx: SecurityContext, pk: str) -> None:
        return None

    def authorize_create(self, ctx: SecurityContext) -> None:
        if not ctx.has_any_role("tenant_admin", "master_data_steward"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "customer"})

    def authorize_patch(
        self, ctx: SecurityContext, pk: str, patch: dict[str, Any]
    ) -> None:
        if not ctx.has_any_role("tenant_admin", "master_data_steward"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "customer"})

    def authorize_delete(self, ctx: SecurityContext, pk: str) -> None:
        if not ctx.has_any_role("tenant_admin"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "customer"})

    def authorize_rename_business_key(
        self, ctx: SecurityContext, pk: str
    ) -> None:
        if not ctx.has_any_role("tenant_admin", "master_data_steward"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "customer"})

    def authorize_rename_pk(self, ctx: SecurityContext, pk: str) -> None:
        if not ctx.has_any_role("tenant_admin"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "customer"})


class _CustomerSchemaProvider:
    entity = "customer"

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    async def _flags(self, ctx: SecurityContext) -> dict[str, bool]:
        async with rls_connection(self._pool, ctx) as conn:
            return await _customer_field_flags(conn)

    async def entity_schema(self, ctx: SecurityContext) -> dict[str, Any]:
        schema = _customer_entity_schema(await self._flags(ctx))
        # Surface plan-010 additive fields.
        schema.setdefault("businessKeyField", "customer_no")
        schema.setdefault("pkRenameEnabled", False)
        schema.setdefault("cardViewKey", "default")
        return schema

    async def list_view(
        self, ctx: SecurityContext, view_key: str
    ) -> dict[str, Any]:
        return _customer_list_view_schema(await self._flags(ctx))

    async def card_view(
        self, ctx: SecurityContext, view_key: str
    ) -> dict[str, Any]:
        return _customer_card_view_schema(await self._flags(ctx))

    async def role_profile(
        self, ctx: SecurityContext, view_key: str
    ) -> dict[str, Any]:
        return {
            "roleKey": "tenant_user",
            "entity": "customer",
            "viewKey": view_key,
            "defaultVisibleColumns": [
                "customer_no",
                "full_name",
                "city",
                "country_code",
                "delivery_instructions",
            ],
            "defaultExpandedSections": [
                "contact_information",
                "delivery_logistics",
            ],
        }


class _CustomerReader:
    entity = "customer"

    def __init__(self, pool: asyncpg.Pool) -> None:
        self._pool = pool

    async def list_records(
        self, ctx: SecurityContext, request: dict[str, Any]
    ) -> dict[str, Any]:
        body = ListRequest(**(request or {}))
        async with rls_connection(self._pool, ctx) as conn:
            flags = await _customer_field_flags(conn)
            rows_sql, row_params, count_sql, count_params = (
                _build_customer_list_queries(flags, body)
            )
            rows = await conn.fetch(rows_sql, *row_params)
            total = int(await conn.fetchval(count_sql, *count_params) or 0)
        return {"rows": [dict(r) for r in rows], "total": total}

    async def read_record(
        self, ctx: SecurityContext, pk: str
    ) -> dict[str, Any] | None:
        async with rls_connection(self._pool, ctx) as conn:
            flags = await _customer_field_flags(conn)
            cols = [
                "p.party_id::text AS party_id",
                "cp.customer_no",
                "per.first_name",
                "per.last_name",
                "per.first_name || ' ' || per.last_name AS full_name",
                "loc.street_line",
                "loc.postal_code",
                "loc.city",
                "loc.country_code",
                "cp.delivery_instructions",
            ]
            if flags.get("notes"):
                cols.append("cp.notes")
            if flags.get("linkedin_profile_url"):
                cols.append("cp.linkedin_profile_url")
            sql = f"""
            SELECT {', '.join(cols)}
            FROM mdm.party p
            JOIN mdm.party_role pr ON pr.tenant_id = p.tenant_id AND pr.party_id = p.party_id AND pr.role_code = 'CUSTOMER' AND pr.valid_to IS NULL
            JOIN mdm.person per ON per.tenant_id = p.tenant_id AND per.party_id = p.party_id
            JOIN mdm.customer_profile_ext cp ON cp.tenant_id = p.tenant_id AND cp.party_id = p.party_id
            LEFT JOIN LATERAL (
              SELECT l.street_line, l.postal_code, l.city, l.country_code
              FROM mdm.party_location pl
              JOIN mdm.location l ON l.tenant_id = pl.tenant_id AND l.location_id = pl.location_id
              WHERE pl.tenant_id = p.tenant_id AND pl.party_id = p.party_id AND pl.valid_to IS NULL
              ORDER BY pl.valid_from DESC
              LIMIT 1
            ) loc ON TRUE
            WHERE p.tenant_id = auth.current_tenant_id() AND p.party_id = $1::uuid
            """
            row = await conn.fetchrow(sql, pk)
        return dict(row) if row else None


def register_customer_ui_plugin(
    registry: EntityRegistry, *, pool: asyncpg.Pool
) -> EntityRegistration:
    """Register the customer entity against the dibaso_ui_runtime registry."""
    delete = DeleteEntityRegistration(
        entity_key="customer",
        principal_table="mdm.party",
        pk_column="party_id",
        title_key="entity.customer.title",
        title_plural_key="entity.customer.title_plural",
        delete_mode="hard",
        read_records=_read_customer_records,
        label_for_pk=_customer_label,
    )
    registration = EntityRegistration(
        entity="customer",
        schema_provider=_CustomerSchemaProvider(pool),
        reader=_CustomerReader(pool),
        policy=CustomerPolicy(),
        writer=None,  # legacy router still owns writes (plan 010 P5-P8)
        rename=None,  # legacy owns rename for now (plan 010 P6-P7)
        delete=delete,  # generic router can serve delete once legacy bridge is removed
        pk_rename_enabled=False,
    )
    registry.register(registration)
    return registration
