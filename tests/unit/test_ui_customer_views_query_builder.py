from __future__ import annotations

from dibaso_examples.ui_customer_views import ListRequest, _build_customer_list_queries


def test_customer_list_queries_honor_sort_filter_and_pagination() -> None:
    body = ListRequest(
        pagination={"page": 2, "pageSize": 25},
        sort=[{"field": "customer_no", "dir": "desc"}, {"field": "city", "dir": "asc"}],
        filters={
            "city": {"type": "contains", "filter": "Geneva"},
            "country_code": {"type": "eq", "filter": "CH"},
        },
        quickFilter="Meyer",
    )

    rows_sql, row_params, count_sql, count_params = _build_customer_list_queries(
        {"notes": True, "linkedin_profile_url": True},
        body,
    )

    assert "ORDER BY cp.customer_no DESC, loc.city ASC, p.party_id ASC" in rows_sql
    assert "LIMIT $4" in rows_sql
    assert "OFFSET $5" in rows_sql
    assert "ILIKE $1" in rows_sql
    assert "loc.city ILIKE $2" in rows_sql
    assert "loc.country_code = $3" in rows_sql
    assert row_params[:3] == ["%Meyer%", "%Geneva%", "CH"]
    assert row_params[3:] == [25, 50]
    assert count_params == ["%Meyer%", "%Geneva%", "CH"]
    assert count_sql.startswith("SELECT COUNT(*)")


def test_customer_list_queries_support_or_filter_groups() -> None:
    body = ListRequest(
        filters={
            "logic": "or",
            "conditions": [
                {"field": "city", "op": "startsWith", "value": "Gen"},
                {"field": "postal_code", "op": "in", "value": ["1201", "8001"]},
            ],
        }
    )

    rows_sql, row_params, _, count_params = _build_customer_list_queries(
        {"notes": False, "linkedin_profile_url": False},
        body,
    )

    assert "loc.city ILIKE $1" in rows_sql
    assert "loc.postal_code = ANY($2::text[])" in rows_sql
    assert " OR " in rows_sql
    assert row_params[:2] == ["Gen%", ["1201", "8001"]]
    assert count_params == ["Gen%", ["1201", "8001"]]
