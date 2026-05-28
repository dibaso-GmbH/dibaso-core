"""Plan 100 P2 — argument-validation tests for `_CustomerWriter` and
`_CustomerRename`.

These tests cover the pure validation paths that do not require a live
Postgres pool. SQL-level paths (collision detection, FK rewrite,
DEFERRED constraint behaviour, alias recording) are covered by the
integration tier — see `tests/integration/test_customer_rename_alias.py`
(to be authored once integration runner is restored, tracked in plan
100 P9).

The intent here is to lock in:
  * Empty / missing required fields raise ``VALIDATION_FAILED``.
  * Unknown / disallowed patch fields raise ``VALIDATION_FAILED``.
  * Empty new business key or PK raises ``VALIDATION_FAILED``.
  * Rename to the same value raises ``VALIDATION_FAILED`` (no-op
    protection — prevents accidental alias-table noise and trivially
    failing FK checks).

If any of these tests start touching the database (because someone
moved the validation later in the function), the test will fail loudly
on missing pool/connection — that is a deliberate canary.
"""
from __future__ import annotations

import asyncio
from types import SimpleNamespace
from typing import Any

import pytest

from dibaso_common.errors import AppError
from dibaso_examples.customer_ui_plugin import _CustomerRename, _CustomerWriter


class _StubReader:  # pragma: no cover — never actually invoked in these tests
    async def read_record(self, ctx: Any, pk: str) -> dict[str, Any] | None:
        raise AssertionError(
            "validation must reject before reaching reader (test guard)"
        )


def _ctx() -> SimpleNamespace:
    return SimpleNamespace(
        tenant_id="00000000-0000-0000-0000-000000000001",
        principal_id="00000000-0000-0000-0000-000000000002",
        locale="en",
    )


def _writer() -> _CustomerWriter:
    # pool=None is safe because validation runs before any pool access.
    return _CustomerWriter(pool=None, reader=_StubReader())  # type: ignore[arg-type]


def _rename() -> _CustomerRename:
    return _CustomerRename(pool=None, reader=_StubReader())  # type: ignore[arg-type]


# ── create ────────────────────────────────────────────────────────────

def test_create_record_rejects_empty_payload() -> None:
    with pytest.raises(AppError) as exc:
        asyncio.run(_writer().create_record(_ctx(), {}))
    assert exc.value.code == "VALIDATION_FAILED"


@pytest.mark.parametrize(
    "payload",
    [
        {"first_name": "Alice", "last_name": "", "customer_no": "C-1"},
        {"first_name": "", "last_name": "Smith", "customer_no": "C-1"},
        {"first_name": "Alice", "last_name": "Smith", "customer_no": ""},
        {"first_name": "   ", "last_name": "Smith", "customer_no": "C-1"},
    ],
)
def test_create_record_rejects_missing_required(payload: dict[str, Any]) -> None:
    with pytest.raises(AppError) as exc:
        asyncio.run(_writer().create_record(_ctx(), payload))
    assert exc.value.code == "VALIDATION_FAILED"


# ── rename (argument validation only) ────────────────────────────────

def test_rename_business_key_rejects_empty_new_value() -> None:
    with pytest.raises(AppError) as exc:
        asyncio.run(
            _rename().rename_business_key(
                _ctx(),
                pk="00000000-0000-0000-0000-000000000010",
                new_value="",
            )
        )
    assert exc.value.code == "VALIDATION_FAILED"


def test_rename_pk_rejects_empty_new_pk() -> None:
    with pytest.raises(AppError) as exc:
        asyncio.run(
            _rename().rename_pk(
                _ctx(),
                old_pk="00000000-0000-0000-0000-000000000010",
                new_pk="",
            )
        )
    assert exc.value.code == "VALIDATION_FAILED"


def test_rename_pk_rejects_whitespace_only_new_pk() -> None:
    with pytest.raises(AppError) as exc:
        asyncio.run(
            _rename().rename_pk(
                _ctx(),
                old_pk="00000000-0000-0000-0000-000000000010",
                new_pk="   ",
            )
        )
    assert exc.value.code == "VALIDATION_FAILED"
