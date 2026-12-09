"""Customer schema, list-query and record SQL helpers over an RLS-scoped asyncpg connection."""

from typing import Any

from dibaso_common.optional_deps import asyncpg
from pydantic import BaseModel

_EXTENSION_COLUMNS = ("notes", "linkedin_profile_url")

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

_FILTER_OPS: dict[str, tuple[str, str]] = {
    "eq": ("=", "{}"),
    "equals": ("=", "{}"),
    "=": ("=", "{}"),
    "neq": ("<>", "{}"),
    "notequal": ("<>", "{}"),
    "!=": ("<>", "{}"),
    "startswith": ("ILIKE", "{}%"),
    "endswith": ("ILIKE", "%{}"),
}

_CUSTOMER_FROM_SQL = """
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
    return {col: col in cols for col in _EXTENSION_COLUMNS}


def _field(
    key: str,
    label: str,
    type_: str,
    nullable: bool,
    editable: bool,
    visible: bool,
    queryable: bool,
    **extra: str,
) -> dict[str, Any]:
    return {
        "key": key,
        "label": label,
        "type": type_,
        "nullable": nullable,
        "editable": editable,
        "visibleByDefault": visible,
        "searchable": queryable,
        "sortable": queryable,
        "filterable": queryable,
        **extra,
    }


def _customer_entity_schema(flags: dict[str, bool]) -> dict[str, Any]:
    extension_fields = {
        "notes": _field(
            "notes",
            "Notes",
            "text",
            True,
            True,
            False,
            False,
            labelKey="customer_notes.field.notes.label",
            portalVisibility="internal",
            importance="extended",
        ),
        "linkedin_profile_url": _field(
            "linkedin_profile_url",
            "LinkedIn Profile",
            "url",
            True,
            True,
            False,
            False,
            labelKey="customer_linkedin.field.linkedin_profile_url.label",
            portalVisibility="internal",
            importance="extended",
        ),
    }
    return {
        "entity": "customer",
        "version": "1.0",
        "title": "Customers",
        "primaryKey": "party_id",
        "fields": [
            _field("party_id", "Party ID", "string", False, False, False, False),
            _field(
                "customer_no",
                "Customer No",
                "string",
                False,
                False,
                True,
                True,
                importance="primary",
            ),
            _field("first_name", "First Name", "string", False, True, False, True),
            _field("last_name", "Last Name", "string", False, True, False, True),
            _field("full_name", "Name", "string", False, False, True, True, importance="primary"),
            _field("street_line", "Street", "string", True, False, True, True),
            _field("postal_code", "Postal Code", "string", True, False, True, True),
            _field("city", "City", "string", True, False, True, True),
            _field("country_code", "Country", "string", True, False, True, True),
            _field(
                "delivery_instructions",
                "Delivery Instructions",
                "text",
                True,
                True,
                True,
                False,
                importance="secondary",
            ),
            *(field for key, field in extension_fields.items() if flags.get(key)),
        ],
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


def _customer_columns(flags: dict[str, bool], *, with_name_parts: bool = False) -> list[str]:
    return [
        "p.party_id::text AS party_id",
        "cp.customer_no",
        *(("per.first_name", "per.last_name") if with_name_parts else ()),
        "per.first_name || ' ' || per.last_name AS full_name",
        "loc.street_line",
        "loc.postal_code",
        "loc.city",
        "loc.country_code",
        "cp.delivery_instructions",
        *(f"cp.{col}" for col in _EXTENSION_COLUMNS if flags.get(col)),
    ]


def _pagination(pagination: dict[str, int] | None) -> tuple[int, int]:
    pagination = pagination or {}
    limit = max(1, min(int(pagination.get("limit") or pagination.get("pageSize") or 50), 200))
    if "offset" in pagination:
        offset = int(pagination.get("offset") or 0)
    else:
        offset = max(0, int(pagination.get("page") or 0)) * limit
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
    clauses: list[str], params: list[Any], field: str, op: str, value: Any
) -> None:
    expr = _CUSTOMER_FILTER_FIELDS.get(field)
    if not expr or value is None or value == "":
        return
    if op.lower() == "in" and isinstance(value, list) and value:
        params.append([str(item) for item in value])
        clauses.append(f"{expr} = ANY(${len(params)}::text[])")
        return
    sql_op, pattern = _FILTER_OPS.get(op.lower(), ("ILIKE", "%{}%"))
    params.append(pattern.format(value))
    clauses.append(f"{expr} {sql_op} ${len(params)}")


def _order_by(sort: list[dict[str, str]] | None) -> str:
    clauses: list[str] = []
    for item in sort or []:
        expressions = _CUSTOMER_SORT_FIELDS.get(item.get("field") or "")
        if not expressions:
            continue
        direction = (
            "DESC" if str(item.get("dir") or item.get("sort") or "asc").lower() == "desc" else "ASC"
        )
        clauses.extend(f"{expression} {direction}" for expression in expressions)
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
        clauses.append(
            "("
            + " OR ".join(f"{expr} ILIKE ${len(params)}" for expr in _QUICK_FILTER_EXPRESSIONS)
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

    base_from_sql = _CUSTOMER_FROM_SQL
    if clauses:
        operator = " OR " if logic == "or" else " AND "
        base_from_sql += f"\n    AND ({operator.join(clauses)})"
    offset, limit = _pagination(body.pagination)

    # catalog: mdm.party/count_customers
    count_sql = "SELECT COUNT(*) " + base_from_sql

    # catalog: mdm.party/list_customers
    rows_sql = f"""
    SELECT {", ".join(_customer_columns(flags))}
    {base_from_sql}
    ORDER BY {_order_by(body.sort)}
    LIMIT ${len(params) + 1}
    OFFSET ${len(params) + 2}
    """

    return rows_sql, [*params, limit, offset], count_sql, params


async def _read_customer_records(*, conn: Any, pk_values: list[str]) -> dict[str, dict[str, Any]]:
    """Deterministic minimal records keyed by party_id, for delete labels and etags."""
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
