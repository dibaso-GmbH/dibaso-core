"""Plan 120 P4 — APPEND_ONLY_TABLES centralization tests.

Asserts the canonical set exists, contains the two append-only tables,
and that the rewrite-safe wrapper actually filters them out.
"""
from __future__ import annotations

from unittest.mock import AsyncMock

import pytest

from dibaso_ui_runtime.fk_discovery import (
    APPEND_ONLY_TABLES,
    FkChild,
    discover_fk_children_for_rewrite,
)


def test_append_only_tables_contains_canonical_pair() -> None:
    assert ("audit", "event_log") in APPEND_ONLY_TABLES
    assert ("collab", "notification_event") in APPEND_ONLY_TABLES


def test_append_only_tables_contains_extension_approval_event() -> None:
    # Plan 170 B1 — the extension approval ledger is append-only.
    assert ("platform", "extension_approval_event") in APPEND_ONLY_TABLES


def test_append_only_tables_is_frozen() -> None:
    assert isinstance(APPEND_ONLY_TABLES, frozenset)
    with pytest.raises(AttributeError):
        APPEND_ONLY_TABLES.add(("x", "y"))  # type: ignore[attr-defined]


@pytest.mark.asyncio
async def test_rewrite_wrapper_filters_append_only_tables(monkeypatch) -> None:
    rows = [
        FkChild("fk_one", "mdm", "customer_profile_ext", ("party_id",), ("party_id",), True),
        FkChild("fk_two", "audit", "event_log", ("party_id",), ("party_id",), True),
        FkChild("fk_three", "collab", "notification_event", ("party_id",), ("party_id",), True),
        FkChild("fk_four", "mdm", "address", ("party_id",), ("party_id",), True),
    ]

    async def fake_discover(conn, schema, table):  # noqa: ARG001
        return rows

    monkeypatch.setattr(
        "dibaso_ui_runtime.fk_discovery.discover_fk_children", fake_discover
    )
    result = await discover_fk_children_for_rewrite(AsyncMock(), "mdm", "party")
    names = {(c.child_schema, c.child_table) for c in result}
    assert names == {("mdm", "customer_profile_ext"), ("mdm", "address")}
