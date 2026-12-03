"""Pure SQL/schema helpers for the customer domain.

Module-private helpers shared by the customer UI runtime plugin
(``customer_ui_plugin``) and the customer integration tests. No FastAPI
imports — every function here is callable from any async context that
holds an RLS-scoped asyncpg connection.

Extraction from the legacy ``ui_customer_views`` module (plan 120 P2).
"""

from __future__ import annotations

from typing import Any

from dibaso_common.optional_deps import asyncpg
from pydantic import BaseModel

__all__ = [
    "ListRequest",
    "_build_customer_list_queries",
    "_customer_card_view_schema",
    "_customer_entity_schema",
    "_customer_field_flags",
    "_customer_label",
    "_customer_list_view_schema",
    "_read_customer_records",
]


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


class ListRequest(BaseModel):
    viewKey: str = "default"
    pagination: dict[str, int] | None = None
    sort: list[dict[str, str]] | None = None
    filters: Any | None = None
    quickFilter: str | None = None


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
        {
            "key": "party_id",
            "label": "Party ID",
            "type": "string",
            "nullable": False,
            "editable": False,
            "visibleByDefault": False,
            "searchable": False,
            "sortable": False,
            "filterable": False,
        },
        {
            "key": "customer_no",
            "label": "Customer No",
            "type": "string",
            "nullable": False,
            "editable": False,
            "visibleByDefault": True,
            "searchable": True,
            "sortable": True,
            "filterable": True,
            "importance": "primary",
        },
        {
            "key": "first_name",
            "label": "First Name",
            "type": "string",
            "nullable": False,
            "editable": True,
            "visibleByDefault": False,
            "searchable": True,
            "sortable": True,
            "filterable": True,
        },
        {
            "key": "last_name",
            "label": "Last Name",
            "type": "string",
            "nullable": False,
            "editable": True,
            "visibleByDefault": False,
            "searchable": True,
            "sortable": True,
            "filterable": True,
        },
        {
            "key": "full_name",
            "label": "Name",
            "type": "string",
            "nullable": False,
            "editable": False,
            "visibleByDefault": True,
            "searchable": True,
            "sortable": True,
            "filterable": True,
            "importance": "primary",
        },
        {
            "key": "street_line",
            "label": "Street",
            "type": "string",
            "nullable": True,
            "editable": False,
            "visibleByDefault": True,
            "searchable": True,
            "sortable": True,
            "filterable": True,
        },
        {
            "key": "postal_code",
            "label": "Postal Code",
            "type": "string",
            "nullable": True,
            "editable": False,
            "visibleByDefault": True,
            "searchable": True,
            "sortable": True,
            "filterable": True,
        },
        {
            "key": "city",
            "label": "City",
            "type": "string",
            "nullable": True,
            "editable": False,
            "visibleByDefault": True,
            "searchable": True,
            "sortable": True,
            "filterable": True,
        },
        {
            "key": "country_code",
            "label": "Country",
            "type": "string",
            "nullable": True,
            "editable": False,
            "visibleByDefault": True,
            "searchable": True,
            "sortable": True,
            "filterable": True,
        },
        {
            "key": "delivery_instructions",
            "label": "Delivery Instructions",
            "type": "text",
            "nullable": True,
            "editable": True,
            "visibleByDefault": True,
            "searchable": False,
            "sortable": False,
            "filterable": False,
            "importance": "secondary",
        },
    ]
    if flags.get("notes"):
        fields.append(
            {
                "key": "notes",
                "label": "Notes",
                "labelKey": "customer_notes.field.notes.label",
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
                "labelKey": "customer_linkedin.field.linkedin_profile_url.label",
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
                    {
                        "key": "contact_information",
                        "title": "Contact Information",
                        "kind": "section",
                        "importance": "primary",
                        "fields": contact_fields,
                    },
                    {
                        "key": "delivery_logistics",
                        "title": "Delivery / Logistics",
                        "kind": "section",
                        "importance": "secondary",
                        "fields": logistics_fields,
                    },
                ],
            }
        ],
        "sidePanels": [{"key": "evidence", "title": "Evidence", "kind": "evidence"}],
    }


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
        return logic, [
            condition for condition in filters["conditions"] if isinstance(condition, dict)
        ]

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
                                "op": nested.get("type")
                                or nested.get("op")
                                or spec.get("operator"),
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


def _append_filter_clause(
    clauses: list[str], params: list[Any], field: str, op: str | None, value: Any
) -> None:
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
        clauses.append(
            "("
            + " OR ".join(f"{expr} ILIKE {placeholder}" for expr in _QUICK_FILTER_EXPRESSIONS)
            + ")"
        )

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
    SELECT {", ".join(_customer_list_columns(flags))}
    {base_from_sql}
    ORDER BY {order_clause}
    LIMIT {limit_placeholder}
    OFFSET {offset_placeholder}
    """

    return rows_sql, row_params, count_sql, params


async def _read_customer_records(*, conn: Any, pk_values: list[str]) -> dict[str, dict[str, Any]]:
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
