"""Integration tests for fk_discovery against the live mdm schema.

Verifies that:
* discover_fk_children returns child rows pointing at mdm.party.
* ensure_deferrable_fks raises PK_RENAME_FK_NOT_DEFERRABLE when at
  least one FK is non-deferrable (default in the current schema).
* the DIBASO_SKIP_FK_DEFERRABILITY_CHECK=1 env var bypasses the
  guard and logs a WARN.
"""

from __future__ import annotations

import logging

import pytest

from dibaso_common.errors import AppError
from dibaso_ui_runtime import discover_fk_children, ensure_deferrable_fks


@pytest.mark.integration
@pytest.mark.asyncio
async def test_discover_fk_children_returns_mdm_party_dependents(pg_pool) -> None:
    conn = await pg_pool.acquire()
    try:
        children = await discover_fk_children(conn, "mdm", "party")
    finally:
        await pg_pool.release(conn)
    assert children, "expected at least one FK pointing at mdm.party"
    assert all(c.parent_columns for c in children)


@pytest.mark.integration
@pytest.mark.asyncio
async def test_ensure_deferrable_fks_raises_on_non_deferrable(
    pg_pool, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("DIBASO_SKIP_FK_DEFERRABILITY_CHECK", raising=False)
    conn = await pg_pool.acquire()
    try:
        children = await discover_fk_children(conn, "mdm", "party")
        if all(c.deferrable for c in children):
            pytest.skip(
                "schema unexpectedly already has all FKs deferrable; "
                "test only meaningful when at least one is not"
            )
        with pytest.raises(AppError) as exc:
            await ensure_deferrable_fks(conn, "mdm", "party")
    finally:
        await pg_pool.release(conn)
    assert exc.value.code == "PK_RENAME_FK_NOT_DEFERRABLE"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_ensure_deferrable_fks_bypass_env_logs_warning(
    pg_pool, monkeypatch: pytest.MonkeyPatch, caplog
) -> None:
    monkeypatch.setenv("DIBASO_SKIP_FK_DEFERRABILITY_CHECK", "1")
    conn = await pg_pool.acquire()
    try:
        with caplog.at_level(logging.WARNING, logger="dibaso.fk_discovery"):
            result = await ensure_deferrable_fks(conn, "mdm", "party")
    finally:
        await pg_pool.release(conn)
    assert result, "expected child FKs to be returned even when bypass is set"
    # When all FKs are deferrable we'd not log; only assert if there were any non-deferrable.
    if any(not c.deferrable for c in result):
        assert any("FK deferrability check bypassed" in r.getMessage() for r in caplog.records)
