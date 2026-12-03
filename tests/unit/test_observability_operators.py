"""Tests for the structured-call logging operator."""

from __future__ import annotations

import asyncio
import logging

import pytest
from dibaso_common.errors import AppError
from dibaso_common.observability.operators import log_call, logged_block


@pytest.fixture
def caplog_calls(caplog):
    caplog.set_level(logging.DEBUG, logger="dibaso.calls")
    return caplog


def _events(caplog) -> list[tuple[str, int, float | None, dict | None]]:
    out = []
    for r in caplog.records:
        if r.name != "dibaso.calls":
            continue
        out.append(
            (
                getattr(r, "event", None),
                r.levelno,
                getattr(r, "duration_ms", None),
                getattr(r, "payload", None),
            )
        )
    return out


class TestLogCallSync:
    def test_success_emits_start_and_end(self, caplog_calls) -> None:
        @log_call("svc.op")
        def add(a: int, b: int) -> int:
            return a + b

        assert add(2, 3) == 5
        events = _events(caplog_calls)
        assert [e[0] for e in events] == ["svc.op.start", "svc.op.end"]
        assert events[1][1] == logging.INFO
        assert events[1][2] is not None and events[1][2] >= 0

    def test_apperror_emits_error_with_code(self, caplog_calls) -> None:
        @log_call("svc.fail")
        def boom() -> None:
            raise AppError("DB_NOT_READY")

        with pytest.raises(AppError):
            boom()
        events = _events(caplog_calls)
        kinds = [e[0] for e in events]
        assert "svc.fail.start" in kinds and "svc.fail.error" in kinds
        err = next(e for e in events if e[0] == "svc.fail.error")
        assert err[1] == logging.ERROR
        assert err[3] is not None and err[3]["error_code"] == "DB_NOT_READY"

    def test_unexpected_exception_logs_unhandled(self, caplog_calls) -> None:
        @log_call("svc.crash")
        def crash() -> None:
            raise RuntimeError("oops")

        with pytest.raises(RuntimeError):
            crash()
        err = next(e for e in _events(caplog_calls) if e[0] == "svc.crash.error")
        assert err[3]["error_code"] == "UNHANDLED"


class TestLogCallAsync:
    def test_async_success(self, caplog_calls) -> None:
        @log_call("svc.aop")
        async def fetch() -> str:
            await asyncio.sleep(0)
            return "ok"

        assert asyncio.run(fetch()) == "ok"
        events = _events(caplog_calls)
        assert [e[0] for e in events] == ["svc.aop.start", "svc.aop.end"]
        assert events[1][2] is not None

    def test_async_apperror(self, caplog_calls) -> None:
        @log_call("svc.afail")
        async def fail() -> None:
            raise AppError("AUTH_FORBIDDEN")

        with pytest.raises(AppError):
            asyncio.run(fail())
        err = next(e for e in _events(caplog_calls) if e[0] == "svc.afail.error")
        assert err[3]["error_code"] == "AUTH_FORBIDDEN"


class TestLoggedBlock:
    def test_block_success(self, caplog_calls) -> None:
        with logged_block("svc.block", payload={"rows": 10}):
            pass
        events = _events(caplog_calls)
        assert [e[0] for e in events] == ["svc.block.start", "svc.block.end"]

    def test_block_apperror(self, caplog_calls) -> None:
        with pytest.raises(AppError), logged_block("svc.block"):
            raise AppError("DB_NOT_READY")
        err = next(e for e in _events(caplog_calls) if e[0] == "svc.block.error")
        assert err[3]["error_code"] == "DB_NOT_READY"
