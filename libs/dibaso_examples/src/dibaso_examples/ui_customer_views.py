from __future__ import annotations

import json
from typing import Any

from dibaso_common.optional_deps import asyncpg
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext
from dibaso_common.ui_messages import resolve as ui_messages_resolve
from dibaso_ui_runtime.delete_service import (
    DeleteEntityRegistration,
    DeleteService,
)
from dibaso_ui_runtime.etag import compute_etag
from dibaso_ui_runtime.preview_tokens import PreviewTokenStore

router = APIRouter(prefix="/v1/ui", tags=["ui"])

_pool: asyncpg.Pool | None = None


_CUSTOMER_SORT_FIELDS: dict[str, tuple[str, ...]] = {
    "customer_no": ("cp.customer_no",),
    "full_name": ("per.last_name", "per.first_name"),
    "street_line": ("loc.street_line",),
    "postal_code": ("loc.postal_code",),
    "city": ("loc.city",),
    "country_code": ("loc.country_code",),
}

_CUSTOMER_FILTER_FIELDS: dict[str, str] = {
    "customer_no": "cp.customer_no",
    "full_name": "per.first_name || ' ' || per.last_name",
    "street_line": "loc.street_line",
    "postal_code": "loc.postal_code",
    "city": "loc.city",
    "country_code": "loc.country_code",
}

_QUICK_FILTER_EXPRESSIONS = (
    "cp.customer_no",
    "per.first_name || ' ' || per.last_name",
    "loc.city",
    "loc.street_line",
)


def set_pool(pool: asyncpg.Pool) -> None:
    global _pool
    _pool = pool


async def _require_pool() -> asyncpg.Pool:
    if _pool is None:
        raise AppError("DB_NOT_READY")
    return _pool


# ── Omnibar command-log helpers ────────────────────────────────────────

async def _log_omnibar_command(
    conn: asyncpg.Connection,
    ctx: SecurityContext,
    *,
    original_query: str,
    refined_query: str | None = None,
    query_parameters: dict[str, Any] | None = None,
    response_references: list[dict[str, Any]] | None = None,
) -> str:
    """Insert one row into ui.omnibar_command_log and return the log_id."""
    row = await conn.fetchrow(
        """
        INSERT INTO ui.omnibar_command_log
            (tenant_id, principal_id, principal_name,
             original_query, refined_query,
             query_parameters, query_response_references)
        VALUES (auth.current_tenant_id(), auth.current_principal_id(), $1,
                $2, $3, $4::jsonb, $5::jsonb)
        RETURNING log_id::text
        """,
        ctx.claims.get("preferred_username") or ctx.claims.get("name") or str(ctx.principal_id),
        original_query,
        refined_query,
        json.dumps(query_parameters or {}),
        json.dumps(response_references or []),
    )
    return row["log_id"]


# ── Omnibar history endpoints ─────────────────────────────────────────


@router.get("/omnibar/history")
async def omnibar_history(
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    """Return the caller's visible omnibar history, newest first."""
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        rows = await conn.fetch(
            """
            SELECT log_id::text, created_at, original_query, refined_query,
                   query_parameters, query_response_references
            FROM ui.omnibar_command_log
            WHERE visible_in_ui = true
            ORDER BY created_at DESC
            LIMIT $1 OFFSET $2
            """,
            limit, offset,
        )
        total_row = await conn.fetchrow(
            "SELECT count(*)::int AS cnt FROM ui.omnibar_command_log WHERE visible_in_ui = true"
        )
    return {
        "rows": [dict(r) for r in rows],
        "total": total_row["cnt"] if total_row else 0,
        "limit": limit,
        "offset": offset,
    }


@router.post("/omnibar/history/clear")
async def omnibar_history_clear(
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    """Soft-delete: mark all entries as invisible for the caller."""
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        result = await conn.execute(
            """
            UPDATE ui.omnibar_command_log
            SET visible_in_ui = false
            WHERE visible_in_ui = true
            """
        )
        # result is e.g. "UPDATE 42"
        affected = int(result.split()[-1]) if result else 0
    return {"cleared": affected}


async def _customer_field_flags(conn: asyncpg.Connection) -> dict[str, bool]:
    # catalog: information_schema.columns/list_ext_columns
    rows = await conn.fetch(
        """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'mdm' AND table_name = 'customer_profile_ext'
        """
    )
    cols = {r["column_name"] for r in rows}
    return {
        "notes": "notes" in cols,
        "linkedin_profile_url": "linkedin_profile_url" in cols,
    }


def _customer_entity_schema(flags: dict[str, bool]) -> dict[str, Any]:
    fields = [
        {"key": "party_id", "label": "Party ID", "type": "string", "nullable": False, "editable": False, "visibleByDefault": False, "searchable": False, "sortable": False, "filterable": False},
        {"key": "customer_no", "label": "Customer No", "type": "string", "nullable": False, "editable": False, "visibleByDefault": True, "searchable": True, "sortable": True, "filterable": True, "importance": "primary"},
        {"key": "first_name", "label": "First Name", "type": "string", "nullable": False, "editable": True, "visibleByDefault": False, "searchable": True, "sortable": True, "filterable": True},
        {"key": "last_name", "label": "Last Name", "type": "string", "nullable": False, "editable": True, "visibleByDefault": False, "searchable": True, "sortable": True, "filterable": True},
        {"key": "full_name", "label": "Name", "type": "string", "nullable": False, "editable": False, "visibleByDefault": True, "searchable": True, "sortable": True, "filterable": True, "importance": "primary"},
        {"key": "street_line", "label": "Street", "type": "string", "nullable": True, "editable": False, "visibleByDefault": True, "searchable": True, "sortable": True, "filterable": True},
        {"key": "postal_code", "label": "Postal Code", "type": "string", "nullable": True, "editable": False, "visibleByDefault": True, "searchable": True, "sortable": True, "filterable": True},
        {"key": "city", "label": "City", "type": "string", "nullable": True, "editable": False, "visibleByDefault": True, "searchable": True, "sortable": True, "filterable": True},
        {"key": "country_code", "label": "Country", "type": "string", "nullable": True, "editable": False, "visibleByDefault": True, "searchable": True, "sortable": True, "filterable": True},
        {"key": "delivery_instructions", "label": "Delivery Instructions", "type": "text", "nullable": True, "editable": True, "visibleByDefault": True, "searchable": False, "sortable": False, "filterable": False, "importance": "secondary"},
    ]
    if flags.get("notes"):
        fields.append(
            {
                "key": "notes",
                "label": "Notes",
                "type": "text",
                "nullable": True,
                "editable": True,
                "visibleByDefault": False,
                "searchable": False,
                "sortable": False,
                "filterable": False,
                "portalVisibility": "internal",
                "importance": "extended",
            }
        )
    if flags.get("linkedin_profile_url"):
        fields.append(
            {
                "key": "linkedin_profile_url",
                "label": "LinkedIn Profile",
                "type": "url",
                "nullable": True,
                "editable": True,
                "visibleByDefault": False,
                "searchable": False,
                "sortable": False,
                "filterable": False,
                "portalVisibility": "internal",
                "importance": "extended",
            }
        )
    return {
        "entity": "customer",
        "version": "1.0",
        "title": "Customers",
        "primaryKey": "party_id",
        "fields": fields,
        "relations": [],
    }


def _customer_list_view_schema(flags: dict[str, bool]) -> dict[str, Any]:
    columns = [
        {"field": "customer_no", "headerName": "Customer No", "width": 140},
        {"field": "full_name", "headerName": "Name", "width": 220},
        {"field": "city", "headerName": "City", "width": 160},
        {"field": "country_code", "headerName": "Country", "width": 120},
        {"field": "delivery_instructions", "headerName": "Delivery Instructions", "width": 220},
    ]
    if flags.get("notes"):
        columns.append({"field": "notes", "headerName": "Notes", "width": 260})
    if flags.get("linkedin_profile_url"):
        columns.append({"field": "linkedin_profile_url", "headerName": "LinkedIn", "width": 220})
    return {
        "entity": "customer",
        "viewKey": "default",
        "projection": "basicList",
        "columns": columns,
        "defaultSort": [{"field": "full_name", "dir": "asc"}],
        "quickFilterFields": ["customer_no", "full_name", "city", "street_line"],
        "toolbarActions": [{"key": "refresh", "label": "Refresh"}],
        "roleProfiles": ["tenant_user"],
    }


def _customer_card_view_schema(flags: dict[str, bool]) -> dict[str, Any]:
    contact_fields = ["street_line", "postal_code", "city", "country_code"]
    if flags.get("linkedin_profile_url"):
        contact_fields.append("linkedin_profile_url")
    logistics_fields = ["delivery_instructions"]
    if flags.get("notes"):
        logistics_fields.append("notes")
    return {
        "entity": "customer",
        "viewKey": "default",
        "header": {
            "titleField": "full_name",
            "subtitleFields": ["customer_no", "city", "country_code"],
        },
        "tabs": [
            {
                "key": "general",
                "title": "General",
                "sections": [
                    {"key": "contact_information", "title": "Contact Information", "kind": "section", "importance": "primary", "fields": contact_fields},
                    {"key": "delivery_logistics", "title": "Delivery / Logistics", "kind": "section", "importance": "secondary", "fields": logistics_fields},
                ],
            }
        ],
        "sidePanels": [{"key": "evidence", "title": "Evidence", "kind": "evidence"}],
    }


class PreferenceUpdate(BaseModel):
    principalId: str | None = None
    entity: str
    viewKey: str
    hiddenColumns: list[str] | None = None
    columnOrder: list[str] | None = None
    columnWidths: dict[str, int] | None = None
    pinnedColumns: dict[str, str | None] | None = None
    sort: list[dict[str, str]] | None = None
    filters: Any | None = None
    expandedSections: list[str] | None = None
    formattingOverrides: list[dict[str, Any]] | None = None


class ListRequest(BaseModel):
    viewKey: str = "default"
    pagination: dict[str, int] | None = None
    sort: list[dict[str, str]] | None = None
    filters: Any | None = None
    quickFilter: str | None = None


class OmnibarRequest(BaseModel):
    query: str


def _customer_list_columns(flags: dict[str, bool]) -> list[str]:
    cols = [
        "p.party_id::text AS party_id",
        "cp.customer_no",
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
    return cols


def _customer_list_from_sql() -> str:
    return """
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
    WHERE p.tenant_id = auth.current_tenant_id()
    """


def _pagination(pagination: dict[str, int] | None) -> tuple[int, int]:
    pagination = pagination or {}
    limit = int(pagination.get("limit") or pagination.get("pageSize") or 50)
    limit = max(1, min(limit, 200))
    if "offset" in pagination:
        offset = int(pagination.get("offset") or 0)
    else:
        page = max(0, int(pagination.get("page") or 0))
        offset = page * limit
    return max(offset, 0), limit


def _normalized_filter_conditions(filters: Any) -> tuple[str, list[dict[str, Any]]]:
    if not filters:
        return "and", []
    if isinstance(filters, dict) and isinstance(filters.get("conditions"), list):
        logic = str(filters.get("logic") or "and").lower()
        return logic, [condition for condition in filters["conditions"] if isinstance(condition, dict)]

    conditions: list[dict[str, Any]] = []
    if isinstance(filters, dict):
        for field, spec in filters.items():
            if not isinstance(spec, dict):
                continue
            if isinstance(spec.get("conditions"), list):
                for nested in spec["conditions"]:
                    if isinstance(nested, dict):
                        conditions.append(
                            {
                                "field": field,
                                "op": nested.get("type") or nested.get("op") or spec.get("operator"),
                                "value": nested.get("filter", nested.get("value")),
                            }
                        )
                continue
            conditions.append(
                {
                    "field": field,
                    "op": spec.get("type") or spec.get("op"),
                    "value": spec.get("filter", spec.get("value")),
                }
            )
    return "and", conditions


def _append_filter_clause(clauses: list[str], params: list[Any], field: str, op: str | None, value: Any) -> None:
    expr = _CUSTOMER_FILTER_FIELDS.get(field)
    if not expr or value is None or value == "":
        return

    op_normalized = (op or "contains").lower()
    if op_normalized in {"eq", "equals", "="}:
        params.append(str(value))
        clauses.append(f"{expr} = ${len(params)}")
        return
    if op_normalized in {"neq", "notequal", "!="}:
        params.append(str(value))
        clauses.append(f"{expr} <> ${len(params)}")
        return
    if op_normalized in {"startswith"}:
        params.append(f"{value}%")
        clauses.append(f"{expr} ILIKE ${len(params)}")
        return
    if op_normalized in {"endswith"}:
        params.append(f"%{value}")
        clauses.append(f"{expr} ILIKE ${len(params)}")
        return
    if op_normalized in {"in"} and isinstance(value, list) and value:
        params.append([str(item) for item in value])
        clauses.append(f"{expr} = ANY(${len(params)}::text[])")
        return

    params.append(f"%{value}%")
    clauses.append(f"{expr} ILIKE ${len(params)}")


def _order_by(sort: list[dict[str, str]] | None) -> str:
    clauses: list[str] = []
    for item in sort or []:
        field = item.get("field")
        expressions = _CUSTOMER_SORT_FIELDS.get(field or "")
        if not expressions:
            continue
        direction = str(item.get("dir") or item.get("sort") or "asc").lower()
        sql_direction = "DESC" if direction == "desc" else "ASC"
        for expression in expressions:
            clauses.append(f"{expression} {sql_direction}")
    if not clauses:
        clauses.extend(["per.last_name ASC", "per.first_name ASC"])
    clauses.append("p.party_id ASC")
    return ", ".join(clauses)


def _build_customer_list_queries(
    flags: dict[str, bool],
    body: ListRequest,
) -> tuple[str, list[Any], str, list[Any]]:
    params: list[Any] = []
    clauses: list[str] = []

    quick_filter = (body.quickFilter or "").strip()
    if quick_filter:
        params.append(f"%{quick_filter}%")
        placeholder = f"${len(params)}"
        clauses.append("(" + " OR ".join(f"{expr} ILIKE {placeholder}" for expr in _QUICK_FILTER_EXPRESSIONS) + ")")

    logic, conditions = _normalized_filter_conditions(body.filters)
    for condition in conditions:
        _append_filter_clause(
            clauses,
            params,
            str(condition.get("field") or ""),
            str(condition.get("op") or "contains"),
            condition.get("value"),
        )

    where_sql = ""
    if clauses:
        operator = " OR " if logic == "or" else " AND "
        where_sql = f"\n    AND ({operator.join(clauses)})"

    base_from_sql = _customer_list_from_sql() + where_sql
    order_clause = _order_by(body.sort)
    offset, limit = _pagination(body.pagination)

    # catalog: mdm.party/count_customers
    count_sql = "SELECT COUNT(*) " + base_from_sql

    row_params = list(params)
    row_params.append(limit)
    limit_placeholder = f"${len(row_params)}"
    row_params.append(offset)
    offset_placeholder = f"${len(row_params)}"
    # catalog: mdm.party/list_customers
    rows_sql = f"""
    SELECT {', '.join(_customer_list_columns(flags))}
    {base_from_sql}
    ORDER BY {order_clause}
    LIMIT {limit_placeholder}
    OFFSET {offset_placeholder}
    """

    return rows_sql, row_params, count_sql, params


@router.get("/entities/customer/schema")
async def get_customer_entity_schema(ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        flags = await _customer_field_flags(conn)
    return _customer_entity_schema(flags)


@router.get("/views/customer/default/list")
async def get_customer_list_view(ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        flags = await _customer_field_flags(conn)
    return _customer_list_view_schema(flags)


@router.get("/views/customer/default/card")
async def get_customer_card_view(ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        flags = await _customer_field_flags(conn)
    return _customer_card_view_schema(flags)


@router.get("/role-profiles/customer/default")
async def get_customer_role_profile(ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    return {
        "roleKey": "tenant_user",
        "entity": "customer",
        "viewKey": "default",
        "defaultVisibleColumns": ["customer_no", "full_name", "city", "country_code", "delivery_instructions"],
        "defaultExpandedSections": ["contact_information", "delivery_logistics"],
    }


@router.get("/preferences/customer/default")
async def get_customer_preferences(ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        # catalog: ui.user_view_preference/lookup
        row = await conn.fetchrow(
            """
            SELECT payload
            FROM ui.user_view_preference
            WHERE tenant_id = auth.current_tenant_id()
              AND principal_id = auth.current_principal_id()
              AND entity_key = 'customer'
              AND view_key = 'default'
            """
        )
    if row:
        payload = row["payload"]
        # asyncpg returns jsonb as a string unless a codec is registered.
        if isinstance(payload, str):
            payload = json.loads(payload)
        return payload
    return {
        "principalId": str(ctx.principal_id) if ctx.principal_id else "",
        "entity": "customer",
        "viewKey": "default",
    }


@router.put("/preferences/customer/default")
@router.post("/preferences/customer/default")
async def put_customer_preferences(
    body: PreferenceUpdate,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    pool = await _require_pool()
    payload = body.model_dump()
    payload["principalId"] = str(ctx.principal_id) if ctx.principal_id else ""
    async with rls_connection(pool, ctx) as conn:
        # WRITE — not catalog-managed
        await conn.execute(
            """
            INSERT INTO ui.user_view_preference(tenant_id, principal_id, entity_key, view_key, payload)
            VALUES (auth.current_tenant_id(), auth.current_principal_id(), 'customer', 'default', $1::jsonb)
            ON CONFLICT (tenant_id, principal_id, entity_key, view_key)
            DO UPDATE SET payload = EXCLUDED.payload, updated_at = now()
            """,
            json.dumps(payload),
        )
    return payload


@router.post("/data/customer/list")
async def list_customers(
    body: ListRequest,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        flags = await _customer_field_flags(conn)
        rows_sql, row_params, count_sql, count_params = _build_customer_list_queries(flags, body)
        rows = await conn.fetch(rows_sql, *row_params)
        total = int(await conn.fetchval(count_sql, *count_params) or 0)
    return {"rows": [dict(r) for r in rows], "total": total, "traceId": None}


@router.get("/data/customer/{party_id}")
async def get_customer(
    party_id: str,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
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
        # catalog: mdm.party/customer_detail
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
        row = await conn.fetchrow(sql, party_id)
    if not row:
        raise AppError("MASTER_DATA_NOT_FOUND")
    record = dict(row)
    etag = compute_etag(record)
    return {"record": record, "_etag": etag, "relations": {}, "actions": [], "evidence": {"items": []}}


# ---------------------------------------------------------------------------
# Generic delete (preview + commit) — wired via dibaso_ui_runtime.
# See _devel/020_delete_cascade_plan.yaml.
# ---------------------------------------------------------------------------

class DeletePreviewBody(BaseModel):
    pk_values: list[str]


class DeleteCommitBody(BaseModel):
    confirmation_text: str
    if_match: list[str]
    preview_token: str


class DeleteBatchBody(BaseModel):
    pk_values: list[str]
    confirmation_text: str
    if_match: list[str]
    preview_token: str


async def _read_customer_records(
    *, conn: Any, pk_values: list[str]
) -> dict[str, dict[str, Any]]:
    """Read minimal canonical records for the given party_ids.

    Returned dict is keyed by party_id; values are dicts used for both
    label resolution and etag computation. Must be deterministic so etag
    is stable.
    """
    if not pk_values:
        return {}
    rows = await conn.fetch(
        """
        SELECT p.party_id::text                   AS party_id,
               cp.customer_no                     AS customer_no,
               per.first_name || ' ' || per.last_name AS full_name
        FROM mdm.party p
        JOIN mdm.party_role pr ON pr.tenant_id = p.tenant_id
                              AND pr.party_id  = p.party_id
                              AND pr.role_code = 'CUSTOMER'
                              AND pr.valid_to IS NULL
        JOIN mdm.person per ON per.tenant_id = p.tenant_id
                           AND per.party_id  = p.party_id
        JOIN mdm.customer_profile_ext cp ON cp.tenant_id = p.tenant_id
                                        AND cp.party_id  = p.party_id
        WHERE p.tenant_id = auth.current_tenant_id()
          AND p.party_id  = ANY($1::uuid[])
        """,
        pk_values,
    )
    return {r["party_id"]: dict(r) for r in rows}


def _customer_label(record: dict[str, Any]) -> str:
    return f"{record.get('customer_no') or '?'} — {record.get('full_name') or '?'}"


_delete_token_store: PreviewTokenStore | None = None


def _get_delete_service() -> DeleteService:
    global _delete_token_store
    if _delete_token_store is None:
        _delete_token_store = PreviewTokenStore()
    # New service per call is fine (it just wraps the shared store + pool).
    pool = _pool
    if pool is None:
        raise AppError("INTERNAL_DB_NOT_READY")
    return DeleteService(token_store=_delete_token_store, pool=pool)


def _customer_delete_registration(ctx: SecurityContext) -> DeleteEntityRegistration:
    # Title resolved server-side from the request locale so the user must
    # type the localised label, not an English string.
    title = ui_messages_resolve("entity.customer.title", ctx.locale)
    title_plural = ui_messages_resolve("entity.customer.title_plural", ctx.locale)
    reg = DeleteEntityRegistration(
        entity_key="customer",
        principal_table="mdm.party",
        pk_column="party_id",
        title_key="entity.customer.title",
        title_plural_key="entity.customer.title_plural",
        delete_mode="hard",
        read_records=_read_customer_records,
        label_for_pk=_customer_label,
    )
    # Stash the localised titles on the reg via attributes the service does
    # not need to know about — used here in the handlers.
    reg._title_singular = title          # type: ignore[attr-defined]
    reg._title_plural = title_plural     # type: ignore[attr-defined]
    return reg


@router.post("/data/customer/delete-preview")
async def customer_delete_preview(
    body: DeletePreviewBody,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    reg = _customer_delete_registration(ctx)
    expected = reg._title_plural if len(body.pk_values) != 1 else reg._title_singular  # type: ignore[attr-defined]
    svc = _get_delete_service()
    res = await svc.preview(
        ctx=ctx,
        registration=reg,
        pk_values=body.pk_values,
        confirmation_text=expected,
    )
    return res.to_dict()


@router.delete("/data/customer/{party_id}")
async def customer_delete_one(
    party_id: str,
    body: DeleteCommitBody,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    reg = _customer_delete_registration(ctx)
    expected = reg._title_singular  # type: ignore[attr-defined]
    svc = _get_delete_service()
    return await svc.commit(
        ctx=ctx,
        registration=reg,
        pk_values=[party_id],
        if_match_etags=body.if_match,
        preview_token=body.preview_token,
        confirmation_text=body.confirmation_text,
        expected_confirmation_text=expected,
    )


@router.post("/data/customer/delete-batch")
async def customer_delete_batch(
    body: DeleteBatchBody,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    reg = _customer_delete_registration(ctx)
    expected = reg._title_plural if len(body.pk_values) != 1 else reg._title_singular  # type: ignore[attr-defined]
    svc = _get_delete_service()
    return await svc.commit(
        ctx=ctx,
        registration=reg,
        pk_values=body.pk_values,
        if_match_etags=body.if_match,
        preview_token=body.preview_token,
        confirmation_text=body.confirmation_text,
        expected_confirmation_text=expected,
    )


class DeleteBatchBody(BaseModel):
    pk_values: list[str]
    confirmation_text: str
    if_match: list[str]
    preview_token: str


@router.post("/omnibar/resolve")
async def omnibar_resolve(body: OmnibarRequest, ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    q = body.query.strip()
    q_lower = q.lower()
    # Verb classification ----------------------------------------------------
    create_verbs = ("create", " new ", "add ", "add a", "register", "insert ")
    edit_verbs   = ("edit", "change", "modify", "update", "patch ", "rename")
    list_hints   = ("list", "all ", "every ", "overview")
    if any(v in f" {q_lower} " for v in create_verbs) or q_lower.startswith("new ") or q_lower.startswith("add ") or q_lower.startswith("create "):
        mode = "create"
    elif any(v in q_lower for v in edit_verbs):
        mode = "edit"
    else:
        mode = "view"
    wants_list = any(h in q_lower for h in list_hints)

    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        if "customer" not in q_lower:
            resolution: dict[str, Any] = {"intent": "search", "mode": mode, "confidence": 0.5, "alternatives": []}
            await _log_omnibar_command(conn, ctx, original_query=q, query_parameters={"mode": mode, "intent": "search"})
            return resolution

        # CREATE: send the user to the new-customer card form.
        if mode == "create":
            resolution = {
                "intent": "navigate_create",
                "entity": "customer",
                "mode": "create",
                "confidence": 0.95,
                "alternatives": [],
            }
            await _log_omnibar_command(conn, ctx, original_query=q,
                                       query_parameters={"mode": "create", "intent": "navigate_create", "entity": "customer"})
            return resolution

        # LIST: "show me a list of all customers", "edit the customer list", etc.
        if wants_list:
            resolution = {
                "intent": "navigate_list",
                "entity": "customer",
                "mode": mode,
                "confidence": 0.92,
                "alternatives": [],
            }
            await _log_omnibar_command(conn, ctx, original_query=q,
                                       query_parameters={"mode": mode, "intent": "navigate_list", "entity": "customer"})
            return resolution

        # CARD: a single customer is implied (e.g. by name fragment or number).
        # catalog: mdm.party/omnibar_search
        sql = """
        SELECT p.party_id::text AS party_id, per.first_name || ' ' || per.last_name AS full_name
        FROM mdm.party p
        JOIN mdm.party_role pr ON pr.tenant_id = p.tenant_id AND pr.party_id = p.party_id AND pr.role_code = 'CUSTOMER' AND pr.valid_to IS NULL
        JOIN mdm.person per ON per.tenant_id = p.tenant_id AND per.party_id = p.party_id
        WHERE p.tenant_id = auth.current_tenant_id()
        ORDER BY per.last_name, per.first_name
        LIMIT 5
        """
        rows = await conn.fetch(sql)
        if rows:
            refs = [{"entity": "customer", "targetId": r["party_id"], "label": r["full_name"]} for r in rows]
            resolution = {
                "intent": "navigate_card",
                "entity": "customer",
                "targetId": rows[0]["party_id"],
                "mode": mode,
                "confidence": 0.9,
                "alternatives": refs,
            }
            await _log_omnibar_command(conn, ctx, original_query=q,
                                       query_parameters={"mode": mode, "intent": "navigate_card", "entity": "customer"},
                                       response_references=refs)
            return resolution

    # Fallback
    pool2 = await _require_pool()
    async with rls_connection(pool2, ctx) as conn2:
        await _log_omnibar_command(conn2, ctx, original_query=q, query_parameters={"mode": mode, "intent": "search"})
    return {"intent": "search", "mode": mode, "confidence": 0.5, "alternatives": []}


class CustomerPatch(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    delivery_instructions: str | None = None


@router.patch("/data/customer/{party_id}")
async def patch_customer(
    party_id: str,
    body: CustomerPatch,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    """Update editable customer fields (first_name, last_name,
    delivery_instructions). RLS restricts to the caller's tenant.
    Raises MASTER_DATA_NOT_FOUND if the party does not exist for the
    caller's tenant or does not currently have the CUSTOMER role.
    """
    updates = {k: v for k, v in body.model_dump(exclude_unset=True).items() if v is not None}
    if not updates:
        raise AppError("VALIDATION_FAILED", meta={"reason": "no editable fields supplied"})
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        # Ensure the target party exists, is a CUSTOMER, and is visible under RLS.
        exists = await conn.fetchrow(
            """
            SELECT 1
            FROM mdm.party p
            JOIN mdm.party_role pr ON pr.tenant_id = p.tenant_id
                                  AND pr.party_id  = p.party_id
                                  AND pr.role_code = 'CUSTOMER'
                                  AND pr.valid_to IS NULL
            WHERE p.tenant_id = auth.current_tenant_id()
              AND p.party_id  = $1::uuid
            """,
            party_id,
        )
        if not exists:
            raise AppError("MASTER_DATA_NOT_FOUND")

        # Update mdm.person columns (first_name, last_name) if present.
        person_fields = {k: updates[k] for k in ("first_name", "last_name") if k in updates}
        if person_fields:
            await conn.execute(
                f"""
                UPDATE mdm.person
                SET { ', '.join(f"{col} = ${i + 2}" for i, col in enumerate(person_fields)) }
                WHERE tenant_id = auth.current_tenant_id()
                  AND party_id  = $1::uuid
                """,
                party_id, *person_fields.values(),
            )
            # Recompute full_name_key deterministically from the updated row.
            await conn.execute(
                """
                UPDATE mdm.person
                SET full_name_key = upper(first_name) || '|' || upper(last_name)
                WHERE tenant_id = auth.current_tenant_id()
                  AND party_id  = $1::uuid
                """,
                party_id,
            )

        # Update mdm.customer_profile_ext.delivery_instructions if present.
        if "delivery_instructions" in updates:
            await conn.execute(
                """
                UPDATE mdm.customer_profile_ext
                SET delivery_instructions = $2,
                    updated_at = now()
                WHERE tenant_id = auth.current_tenant_id()
                  AND party_id  = $1::uuid
                """,
                party_id, updates["delivery_instructions"],
            )

    # Return the updated record using the existing read path for consistency.
    return await get_customer(party_id, ctx)  # type: ignore[arg-type]


class CustomerCreate(BaseModel):
    first_name: str
    last_name: str
    customer_no: str
    delivery_instructions: str | None = None
    street_line: str | None = None
    postal_code: str | None = None
    city: str | None = None
    country_code: str | None = None  # ISO-2


@router.post("/data/customer", status_code=201)
async def create_customer(
    body: CustomerCreate,
    ctx: SecurityContext = Depends(get_security_context),
) -> dict[str, Any]:
    """Create a new customer party (PERSON + CUSTOMER role + customer_no).
    Optional address creates a location and party_location row. Returns
    the new record envelope, identical in shape to GET /data/customer/{id}.
    """
    import uuid as _uuid
    if not body.first_name.strip() or not body.last_name.strip() or not body.customer_no.strip():
        raise AppError("VALIDATION_FAILED",
                       meta={"reason": "first_name, last_name, customer_no are required"})

    pool = await _require_pool()
    party_id = _uuid.uuid4()
    async with rls_connection(pool, ctx) as conn:
        # Reject duplicate customer_no early with a stable error code.
        existing = await conn.fetchrow(
            """
            SELECT 1 FROM mdm.customer_profile_ext
            WHERE tenant_id = auth.current_tenant_id() AND customer_no = $1
            """,
            body.customer_no,
        )
        if existing:
            raise AppError("VALIDATION_FAILED",
                           meta={"reason": "customer_no already exists",
                                 "customer_no": body.customer_no})

        # WRITE — not catalog-managed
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
            party_id, body.first_name, body.last_name,
        )
        await conn.execute(
            "INSERT INTO mdm.party_role(tenant_id, party_id, role_code) "
            "VALUES (auth.current_tenant_id(), $1::uuid, 'CUSTOMER')",
            party_id,
        )
        await conn.execute(
            """
            INSERT INTO mdm.customer_profile_ext(tenant_id, party_id, customer_no,
                                                 delivery_instructions)
            VALUES (auth.current_tenant_id(), $1::uuid, $2, $3)
            """,
            party_id, body.customer_no, body.delivery_instructions,
        )

        if body.street_line and body.postal_code and body.city and body.country_code:
            location_id = _uuid.uuid4()
            address_hash = f"adhoc:{party_id}"
            await conn.execute(
                """
                INSERT INTO mdm.location(tenant_id, location_id, country_code,
                                         postal_code, city, street_line,
                                         normalized_json, address_hash)
                VALUES (auth.current_tenant_id(), $1::uuid, $2, $3, $4, $5,
                        $6::jsonb, $7)
                """,
                location_id, body.country_code.upper(), body.postal_code,
                body.city, body.street_line,
                json.dumps({"country_code": body.country_code.upper(),
                            "postal_code": body.postal_code,
                            "city": body.city,
                            "street_line": body.street_line}),
                address_hash,
            )
            await conn.execute(
                "INSERT INTO mdm.party_location(tenant_id, party_id, location_id) "
                "VALUES (auth.current_tenant_id(), $1::uuid, $2::uuid)",
                party_id, location_id,
            )

    return await get_customer(str(party_id), ctx)  # type: ignore[arg-type]
