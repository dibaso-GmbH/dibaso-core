"""Customer entity plugin for dibaso_ui_runtime.

Generic plugin that exposes the customer entity through the
``dibaso_ui_runtime`` registry: schema provider, reader, policy,
writer (create + patch), rename capability (business-key + PK with
alias resolution), and delete registration.

Pure SQL/schema helpers live in ``_customer_sql`` (plan 120 P2).
"""

from __future__ import annotations

import json
import uuid
from typing import Any

from dibaso_common.db.rls import rls_connection
from dibaso_common.db.sql import quote_ident
from dibaso_common.errors import AppError
from dibaso_common.observability import log_call
from dibaso_common.optional_deps import asyncpg
from dibaso_common.security.security_context import SecurityContext
from dibaso_ui_runtime import (
    DeleteEntityRegistration,
    EntityPolicy,
    EntityRegistration,
    EntityRegistry,
)
from dibaso_ui_runtime.alias_service import AliasService

from ._customer_sql import (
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

    def authorize_patch(self, ctx: SecurityContext, pk: str, patch: dict[str, Any]) -> None:
        if not ctx.has_any_role("tenant_admin", "master_data_steward"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "customer"})

    def authorize_delete(self, ctx: SecurityContext, pk: str) -> None:
        if not ctx.has_any_role("tenant_admin"):
            raise AppError("ENTITY_FORBIDDEN", meta={"entity": "customer"})

    def authorize_rename_business_key(self, ctx: SecurityContext, pk: str) -> None:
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

    @log_call("entity_schema")
    async def entity_schema(self, ctx: SecurityContext) -> dict[str, Any]:
        schema = _customer_entity_schema(await self._flags(ctx))
        # Surface plan-010 additive fields.
        schema.setdefault("businessKeyField", "customer_no")
        schema.setdefault("pkRenameEnabled", False)
        schema.setdefault("cardViewKey", "default")
        return schema

    @log_call("list_view")
    async def list_view(self, ctx: SecurityContext, view_key: str) -> dict[str, Any]:
        return _customer_list_view_schema(await self._flags(ctx))

    @log_call("card_view")
    async def card_view(self, ctx: SecurityContext, view_key: str) -> dict[str, Any]:
        return _customer_card_view_schema(await self._flags(ctx))

    @log_call("role_profile")
    async def role_profile(self, ctx: SecurityContext, view_key: str) -> dict[str, Any]:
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

    @log_call("list_records")
    async def list_records(self, ctx: SecurityContext, request: dict[str, Any]) -> dict[str, Any]:
        body = ListRequest(**(request or {}))
        async with rls_connection(self._pool, ctx) as conn:
            flags = await _customer_field_flags(conn)
            rows_sql, row_params, count_sql, count_params = _build_customer_list_queries(
                flags, body
            )
            rows = await conn.fetch(rows_sql, *row_params)
            total = int(await conn.fetchval(count_sql, *count_params) or 0)
        return {"rows": [dict(r) for r in rows], "total": total}

    @log_call("read_record")
    async def read_record(self, ctx: SecurityContext, pk: str) -> dict[str, Any] | None:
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
            SELECT {", ".join(cols)}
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
            """  # noqa: S608 -- column names are code literals; values are bind parameters
            row = await conn.fetchrow(sql, pk)
        return dict(row) if row else None

    @log_call("read_relations")
    async def read_relations(self, ctx: SecurityContext, pk: str) -> dict[str, Any]:
        """Return extension-contributed related records for a customer.

        Lifecycle-isolated: each related set is guarded by table existence
        (``to_regclass``) so if the party-bank-accounts extension's tables
        are not present, the relation is simply absent — no error, no leak.
        This is what lets the bank-accounts UI tab show real seeded rows when
        the extension is active and an empty state when it is not.
        """
        relations: dict[str, Any] = {}
        async with rls_connection(self._pool, ctx) as conn:
            has_pba = await conn.fetchval(
                "SELECT to_regclass('mdm.party_bank_account') IS NOT NULL"
            )
            if has_pba:
                rows = await conn.fetch(
                    """
                    SELECT
                      ba.iban_masked,
                      ba.swift_bic,
                      ba.bank_name_input AS bank_name,
                      pba.usage_type,
                      pba.display_label
                    FROM mdm.party_bank_account pba
                    JOIN mdm.bank_account ba
                      ON ba.tenant_id = pba.tenant_id
                     AND ba.bank_account_id = pba.bank_account_id
                    WHERE pba.tenant_id = auth.current_tenant_id()
                      AND pba.party_id = $1::uuid
                    ORDER BY pba.priority, pba.created_at
                    """,
                    pk,
                )
                relations["party_bank_account"] = [dict(r) for r in rows]
        return relations


def register_customer_ui_plugin(
    registry: EntityRegistry, *, pool: asyncpg.Pool
) -> EntityRegistration:
    """Register the customer entity against the dibaso_ui_runtime registry."""
    delete = DeleteEntityRegistration(
        entity_key="customer",
        principal_table="mdm.party",
        pk_column="party_id",
        title_key="customer.entity.title",
        title_plural_key="customer.entity.title_plural",
        delete_mode="hard",
        read_records=_read_customer_records,
        label_for_pk=_customer_label,
    )
    reader = _CustomerReader(pool)
    registration = EntityRegistration(
        entity="customer",
        schema_provider=_CustomerSchemaProvider(pool),
        reader=reader,
        policy=CustomerPolicy(),
        writer=_CustomerWriter(pool, reader),
        rename=_CustomerRename(pool, reader),
        delete=delete,
        pk_rename_enabled=True,
    )
    registry.register(registration)
    return registration


async def _customer_omnibar_resolver(
    conn: asyncpg.Connection,
    ctx: SecurityContext,
    query: str,
    mode: str,
    wants_list: bool,
) -> dict[str, Any] | None:
    """Customer-aware omnibar resolver — plan 120 P6.

    Returns ``None`` when the query has nothing customer-shaped, allowing
    the generic ``OmnibarService`` to fall through to the next resolver
    (or the default ``search`` intent).
    """
    q_lower = query.lower()
    if "customer" not in q_lower:
        return None
    if mode == "create":
        return {
            "intent": "navigate_create",
            "entity": "customer",
            "mode": "create",
            "confidence": 0.95,
            "alternatives": [],
        }
    if wants_list:
        return {
            "intent": "navigate_list",
            "entity": "customer",
            "mode": mode,
            "confidence": 0.92,
            "alternatives": [],
        }
    rows = await conn.fetch(
        """
        SELECT p.party_id::text AS party_id,
               per.first_name || ' ' || per.last_name AS full_name
        FROM mdm.party p
        JOIN mdm.party_role pr
          ON pr.tenant_id = p.tenant_id AND pr.party_id = p.party_id
         AND pr.role_code = 'CUSTOMER' AND pr.valid_to IS NULL
        JOIN mdm.person per
          ON per.tenant_id = p.tenant_id AND per.party_id = p.party_id
        WHERE p.tenant_id = auth.current_tenant_id()
        ORDER BY per.last_name, per.first_name
        LIMIT 5
        """
    )
    if not rows:
        return None
    refs = [
        {"entity": "customer", "targetId": r["party_id"], "label": r["full_name"]} for r in rows
    ]
    return {
        "intent": "navigate_card",
        "entity": "customer",
        "targetId": rows[0]["party_id"],
        "mode": mode,
        "confidence": 0.9,
        "alternatives": refs,
    }


def register_customer_omnibar_resolver(omnibar: Any) -> None:
    """Register the customer resolver against a generic OmnibarService."""
    omnibar.register("customer", _customer_omnibar_resolver)


class _CustomerWriter:
    """Generic write capability for the customer entity.

    Implements the ``EntityWriter`` protocol (see
    ``libs/dibaso_ui_runtime/src/dibaso_ui_runtime/writer.py``).
    """

    entity = "customer"

    def __init__(self, pool: asyncpg.Pool, reader: _CustomerReader) -> None:
        self._pool = pool
        self._reader = reader

    @log_call("create_record")
    async def create_record(self, ctx: SecurityContext, payload: dict[str, Any]) -> dict[str, Any]:
        first_name = (payload.get("first_name") or "").strip()
        last_name = (payload.get("last_name") or "").strip()
        customer_no = (payload.get("customer_no") or "").strip()
        if not first_name or not last_name or not customer_no:
            raise AppError(
                "VALIDATION_FAILED",
                meta={"reason": "first_name, last_name, customer_no are required"},
            )

        delivery_instructions = payload.get("delivery_instructions")
        street_line = payload.get("street_line")
        postal_code = payload.get("postal_code")
        city = payload.get("city")
        country_code = payload.get("country_code")
        party_id = uuid.uuid4()

        async with rls_connection(self._pool, ctx) as conn:
            existing = await conn.fetchrow(
                "SELECT 1 FROM mdm.customer_profile_ext "
                "WHERE tenant_id = auth.current_tenant_id() AND customer_no = $1",
                customer_no,
            )
            if existing:
                raise AppError(
                    "VALIDATION_FAILED",
                    meta={
                        "reason": "customer_no already exists",
                        "customer_no": customer_no,
                    },
                )
            await conn.execute(
                "INSERT INTO mdm.party(tenant_id, party_id, party_type) "
                "VALUES (auth.current_tenant_id(), $1::uuid, 'PERSON')",
                party_id,
            )
            await conn.execute(
                """
                INSERT INTO mdm.person(tenant_id, party_id, first_name, last_name,
                                       full_name_key, phonetic_tokens)
                VALUES (auth.current_tenant_id(), $1::uuid, $2, $3,
                        upper($2) || '|' || upper($3), ARRAY[]::text[])
                """,
                party_id,
                first_name,
                last_name,
            )
            await conn.execute(
                "INSERT INTO mdm.party_role(tenant_id, party_id, role_code) "
                "VALUES (auth.current_tenant_id(), $1::uuid, 'CUSTOMER')",
                party_id,
            )
            await conn.execute(
                """
                INSERT INTO mdm.customer_profile_ext
                    (tenant_id, party_id, customer_no, delivery_instructions)
                VALUES (auth.current_tenant_id(), $1::uuid, $2, $3)
                """,
                party_id,
                customer_no,
                delivery_instructions,
            )
            if street_line and postal_code and city and country_code:
                location_id = uuid.uuid4()
                await conn.execute(
                    """
                    INSERT INTO mdm.location(tenant_id, location_id, country_code,
                                             postal_code, city, street_line,
                                             normalized_json, address_hash)
                    VALUES (auth.current_tenant_id(), $1::uuid, $2, $3, $4, $5,
                            $6::jsonb, $7)
                    """,
                    location_id,
                    country_code.upper(),
                    postal_code,
                    city,
                    street_line,
                    json.dumps(
                        {
                            "country_code": country_code.upper(),
                            "postal_code": postal_code,
                            "city": city,
                            "street_line": street_line,
                        }
                    ),
                    f"adhoc:{party_id}",
                )
                await conn.execute(
                    "INSERT INTO mdm.party_location(tenant_id, party_id, location_id) "
                    "VALUES (auth.current_tenant_id(), $1::uuid, $2::uuid)",
                    party_id,
                    location_id,
                )

        record = await self._reader.read_record(ctx, str(party_id))
        if record is None:  # pragma: no cover — should never happen
            raise AppError("INTERNAL_ERROR", meta={"reason": "created record disappeared"})
        return record

    @log_call("patch_record")
    async def patch_record(
        self,
        ctx: SecurityContext,
        pk: str,
        patch: dict[str, Any],
        if_match: str,
    ) -> dict[str, Any]:
        # Etag is enforced by the router layer (see dibaso_ui_runtime.router);
        # this method just performs the UPDATE within the same RLS connection.
        updates = {k: v for k, v in patch.items() if v is not None}
        if not updates:
            raise AppError(
                "VALIDATION_FAILED",
                meta={"reason": "no editable fields supplied"},
            )
        allowed = {"first_name", "last_name", "delivery_instructions"}
        bad = sorted(set(updates) - allowed)
        if bad:
            raise AppError(
                "VALIDATION_FAILED",
                meta={"reason": "unknown editable fields", "fields": bad},
            )

        async with rls_connection(self._pool, ctx) as conn:
            row = await conn.fetchrow(
                """
                SELECT 1 FROM mdm.party p
                JOIN mdm.party_role pr ON pr.tenant_id = p.tenant_id
                                      AND pr.party_id = p.party_id
                                      AND pr.role_code = 'CUSTOMER'
                                      AND pr.valid_to IS NULL
                WHERE p.tenant_id = auth.current_tenant_id() AND p.party_id = $1::uuid
                """,
                pk,
            )
            if not row:
                raise AppError("MASTER_DATA_NOT_FOUND")

            person_fields = {k: updates[k] for k in ("first_name", "last_name") if k in updates}
            if person_fields:
                set_clause = ", ".join(f"{col} = ${i + 2}" for i, col in enumerate(person_fields))
                await conn.execute(  # nosemgrep: python.sqlalchemy.security.sqlalchemy-execute-raw-query -- column names from a fixed tuple; values are bind parameters
                    f"""
                    UPDATE mdm.person SET {set_clause}
                    WHERE tenant_id = auth.current_tenant_id() AND party_id = $1::uuid
                    """,
                    pk,
                    *person_fields.values(),
                )
                await conn.execute(
                    """  # noqa: S608 -- column names are code literals; values are bind parameters
                    UPDATE mdm.person
                    SET full_name_key = upper(first_name) || '|' || upper(last_name)
                    WHERE tenant_id = auth.current_tenant_id() AND party_id = $1::uuid
                    """,
                    pk,
                )
            if "delivery_instructions" in updates:
                await conn.execute(
                    """
                    UPDATE mdm.customer_profile_ext
                    SET delivery_instructions = $2, updated_at = now()
                    WHERE tenant_id = auth.current_tenant_id() AND party_id = $1::uuid
                    """,
                    pk,
                    updates["delivery_instructions"],
                )

        record = await self._reader.read_record(ctx, pk)
        if record is None:  # pragma: no cover
            raise AppError("MASTER_DATA_NOT_FOUND")
        return record


class _CustomerRename:
    """Rename capability for customer.

    * Business-key rename updates ``mdm.customer_profile_ext.customer_no``
      and does not touch the PK.
    * PK rename updates ``mdm.party.party_id`` plus all relational child
      rows discovered via ``pg_constraint``; an alias row is appended to
      ``ui.entity_identifier_alias`` so historical references continue to
      resolve. Append-only history (``audit.event_log``,
      ``collab.notification_event``) is **never** rewritten — per the
      generic UI runtime invariant.
    """

    entity = "customer"

    def __init__(self, pool: asyncpg.Pool, reader: _CustomerReader) -> None:
        self._pool = pool
        self._reader = reader
        self._alias = AliasService(pool)

    @log_call("rename_business_key")
    async def rename_business_key(
        self, ctx: SecurityContext, pk: str, new_value: str
    ) -> dict[str, Any]:
        new_value = (new_value or "").strip()
        if not new_value:
            raise AppError("VALIDATION_FAILED", meta={"reason": "customer_no is empty"})
        async with rls_connection(self._pool, ctx) as conn:
            collision = await conn.fetchrow(
                """
                SELECT 1 FROM mdm.customer_profile_ext
                WHERE tenant_id = auth.current_tenant_id()
                  AND customer_no = $1
                  AND party_id <> $2::uuid
                """,
                new_value,
                pk,
            )
            if collision:
                raise AppError(
                    "VALIDATION_FAILED",
                    meta={"reason": "customer_no already exists", "customer_no": new_value},
                )
            updated = await conn.execute(
                """
                UPDATE mdm.customer_profile_ext
                SET customer_no = $2, updated_at = now()
                WHERE tenant_id = auth.current_tenant_id() AND party_id = $1::uuid
                """,
                pk,
                new_value,
            )
            if updated.endswith(" 0"):
                raise AppError("MASTER_DATA_NOT_FOUND")
        record = await self._reader.read_record(ctx, pk)
        if record is None:  # pragma: no cover
            raise AppError("MASTER_DATA_NOT_FOUND")
        return record

    @log_call("rename_pk")
    async def rename_pk(self, ctx: SecurityContext, old_pk: str, new_pk: str) -> dict[str, Any]:
        """Rewrite ``mdm.party.party_id`` and all FK children atomically.

        Performs the rename inside a single transaction with
        ``SET CONSTRAINTS ALL DEFERRED`` so child rows can be updated
        before the parent. Discovers children via ``pg_constraint``
        (see ``dibaso_ui_runtime.fk_discovery``). Append-only history
        tables (``audit.event_log``, ``collab.notification_event``) are
        **never** rewritten — instead an alias row is appended to
        ``ui.entity_identifier_alias`` for old-id resolution, per the
        generic UI runtime invariant.
        """
        from dibaso_ui_runtime.fk_discovery import (
            APPEND_ONLY_TABLES,
            discover_fk_children_for_rewrite,
        )

        new_pk_clean = (new_pk or "").strip()
        if not new_pk_clean:
            raise AppError("VALIDATION_FAILED", meta={"reason": "new_pk is empty"})
        if new_pk_clean == old_pk:
            raise AppError("VALIDATION_FAILED", meta={"reason": "new_pk equals old_pk"})

        async with rls_connection(self._pool, ctx) as conn:
            async with conn.transaction():
                await conn.execute("SET CONSTRAINTS ALL DEFERRED")
                # Refuse if the new PK already exists for this tenant.
                clash = await conn.fetchrow(
                    "SELECT 1 FROM mdm.party "
                    "WHERE tenant_id = auth.current_tenant_id() AND party_id = $1::uuid",
                    new_pk_clean,
                )
                if clash:
                    raise AppError(
                        "VALIDATION_FAILED",
                        meta={"reason": "new party_id already exists", "new_pk": new_pk_clean},
                    )
                # Plan 120 P4: use the shared rewrite-safe wrapper so
                # APPEND_ONLY_TABLES is filtered centrally. Defence-in-depth
                # assert below ensures the wrapper contract is honoured even
                # if it changes in the future.
                children = await discover_fk_children_for_rewrite(conn, "mdm", "party")
                for ch in children:
                    assert (ch.child_schema, ch.child_table) not in APPEND_ONLY_TABLES
                    if "party_id" not in ch.child_columns:
                        continue
                    await conn.execute(
                        f"UPDATE {quote_ident(ch.child_schema, ch.child_table)} "
                        f"SET party_id = $1::uuid "
                        f"WHERE tenant_id = auth.current_tenant_id() AND party_id = $2::uuid",  # noqa: S608 -- identifiers from pg_catalog, quoted via quote_ident; values are bind parameters
                        new_pk_clean,
                        old_pk,
                    )
                # Then the parent.
                updated = await conn.execute(
                    "UPDATE mdm.party SET party_id = $1::uuid "
                    "WHERE tenant_id = auth.current_tenant_id() AND party_id = $2::uuid",
                    new_pk_clean,
                    old_pk,
                )
                if updated.endswith(" 0"):
                    raise AppError("MASTER_DATA_NOT_FOUND")

            # Append alias row OUTSIDE the rename txn so it lives even if
            # downstream re-read fails.
            await self._alias.record(
                ctx,
                entity="customer",
                alias_kind="pk",
                old_value=old_pk,
                new_value=new_pk_clean,
            )

        record = await self._reader.read_record(ctx, new_pk_clean)
        if record is None:
            raise AppError("MASTER_DATA_NOT_FOUND")
        return record
