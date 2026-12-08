"""Plan 120 P6 — OmnibarService unit tests.

Stubs the asyncpg pool/conn so the tests run without a live DB. Verifies:
  * resolver registration is idempotent (same entity replaces).
  * resolve() dispatches to the first claimant resolver.
  * resolve() falls through to "search" when no resolver claims.
  * resolve() logs every command (logged via fetchrow on log INSERT).
  * verb classifier covers create / edit / view + wants_list hints.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, MagicMock

import pytest
from dibaso_ui_runtime.omnibar import OmnibarService


class _FakeConn:
    def __init__(self) -> None:
        self.fetchrow = AsyncMock(return_value={"log_id": "00000000-0000-0000-0000-000000000001"})
        self.fetch = AsyncMock(return_value=[])
        self.execute = AsyncMock(return_value="UPDATE 0")

    def transaction(self):
        return _FakeCM(self)


class _FakeCM:
    def __init__(self, conn: _FakeConn) -> None:
        self._conn = conn

    async def __aenter__(self) -> _FakeConn:
        return self._conn

    async def __aexit__(self, *_args: Any) -> None:
        return None


@pytest.fixture
def fake_ctx() -> MagicMock:
    ctx = MagicMock()
    ctx.claims = {"preferred_username": "alice"}
    ctx.principal_id = "00000000-0000-0000-0000-0000000000aa"
    return ctx


@pytest.fixture
def svc_and_conn(monkeypatch: pytest.MonkeyPatch) -> tuple[OmnibarService, _FakeConn]:
    conn = _FakeConn()
    pool = MagicMock()
    svc = OmnibarService(pool)
    monkeypatch.setattr(
        "dibaso_ui_runtime.omnibar.rls_connection",
        lambda *_a, **_kw: _FakeCM(conn),
    )
    return svc, conn


def test_register_idempotent() -> None:
    svc = OmnibarService(MagicMock())

    async def r1(*_a: Any) -> None:
        return None  # noqa: E306

    async def r2(*_a: Any) -> None:
        return None  # noqa: E306

    svc.register("customer", r1)
    svc.register("customer", r2)
    assert svc.registered_entities == ("customer",)


@pytest.mark.parametrize(
    ("query", "expected_mode"),
    [
        ("create a new customer", "create"),
        ("new customer", "create"),
        ("edit the customer", "edit"),
        ("rename party id", "edit"),
        ("show me customers", "view"),
    ],
)
def test_classify_mode(query: str, expected_mode: str) -> None:
    assert OmnibarService._classify_mode(query.lower()) == expected_mode


@pytest.mark.parametrize(
    ("query", "wants"),
    [("list all customers", True), ("every customer", True), ("show alice", False)],
)
def test_classify_wants_list(query: str, wants: bool) -> None:
    assert OmnibarService._classify_wants_list(query.lower()) is wants


@pytest.mark.asyncio
async def test_resolve_dispatches_to_first_claimant(svc_and_conn, fake_ctx) -> None:
    svc, conn = svc_and_conn
    claims: list[str] = []

    async def r_a(*_a: Any) -> None:
        claims.append("a")
        return None

    async def r_b(*args: Any) -> dict[str, Any]:
        claims.append("b")
        return {"intent": "navigate_card", "confidence": 0.9, "alternatives": []}

    async def r_c(*_a: Any) -> None:  # pragma: no cover - should never run
        claims.append("c")
        return None

    svc.register("a", r_a)
    svc.register("b", r_b)
    svc.register("c", r_c)
    result = await svc.resolve(fake_ctx, "find customer alice")
    assert result["intent"] == "navigate_card"
    assert claims == ["a", "b"]
    assert conn.fetchrow.call_count == 1  # one log entry


@pytest.mark.asyncio
async def test_resolve_falls_through_to_search(svc_and_conn, fake_ctx) -> None:
    svc, conn = svc_and_conn
    result = await svc.resolve(fake_ctx, "asdf qwerty")
    assert result == {
        "intent": "search",
        "mode": "view",
        "confidence": 0.5,
        "alternatives": [],
    }
    assert conn.fetchrow.call_count == 1  # one log entry


@pytest.mark.asyncio
async def test_clear_history_returns_count(svc_and_conn, fake_ctx) -> None:
    svc, conn = svc_and_conn
    conn.execute.return_value = "UPDATE 7"
    n = await svc.clear_history(fake_ctx)
    assert n == 7
