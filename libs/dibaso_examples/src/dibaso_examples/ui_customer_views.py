from __future__ import annotations

import json
from typing import Any

from dibaso_common.optional_deps import asyncpg
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.deps import get_security_context
from dibaso_common.security.security_context import SecurityContext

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
        return row["payload"]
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
    return {"record": dict(row), "relations": {}, "actions": [], "evidence": {"items": []}}


@router.post("/omnibar/resolve")
async def omnibar_resolve(body: OmnibarRequest, ctx: SecurityContext = Depends(get_security_context)) -> dict[str, Any]:
    q = body.query.strip()
    q_lower = q.lower()
    pool = await _require_pool()
    async with rls_connection(pool, ctx) as conn:
        if "customer" in q_lower:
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
                return {
                    "intent": "navigate_card",
                    "entity": "customer",
                    "targetId": rows[0]["party_id"],
                    "confidence": 0.9,
                    "alternatives": [
                        {"entity": "customer", "targetId": r["party_id"], "label": r["full_name"]}
                        for r in rows
                    ],
                }
    return {"intent": "search", "confidence": 0.5, "alternatives": []}
