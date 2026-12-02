"""Async-call duration logging operator.

Provides a single decorator, :func:`log_call`, that wraps a sync or async
callable and emits two structured log records around its execution:

* ``<event>.start`` — INFO, before the call
* ``<event>.end``   — INFO on success, ERROR on exception, with
  ``duration_ms`` and (on failure) ``error_code`` keys

All records flow through :class:`DibasoJsonFormatter` and inherit the
ambient request/trace context, so Grafana / Loki / any structured-log
aggregator can group them by ``request_id`` or ``trace_id``.

Usage::

    from dibaso_common.observability import log_call

    @log_call("ec.client.fetch_document")
    async def fetch_document(doc_id: str) -> Document:
        ...

For ad-hoc blocks, the synchronous form is also exposed as a context
manager::

    from dibaso_common.observability.operators import logged_block

    with logged_block("db.bulk_import", payload={"rows": len(rows)}):
        bulk_import(rows)
"""

from __future__ import annotations

import functools
import inspect
import logging
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any, TypeVar

from ..settings import get_setting

T = TypeVar("T")

_log = logging.getLogger("dibaso.calls")
_global_call_log_level = logging.getLevelNamesMapping().get(
    get_setting("DIBASO_CALL_LOG_LEVEL", "INFO").upper(), logging.INFO
)


def _app_error_cls() -> type:
    """Lazy import to avoid a circular dependency with :mod:`dibaso_common.errors`."""
    from ..errors import AppError

    return AppError


def _emit(
    level: int,
    event: str,
    message: str,
    *,
    payload: dict[str, Any] | None = None,
    duration_ms: float | None = None,
    exc_info: bool = False,
) -> None:
    if level < _global_call_log_level:
        return
    if not _log.isEnabledFor(level):
        return

    extra: dict[str, Any] = {"event": event}
    if payload is not None:
        extra["payload"] = payload
    if duration_ms is not None:
        extra["duration_ms"] = round(duration_ms, 3)
    _log.log(level, message, extra=extra, exc_info=exc_info)


def log_call(
    event: str,
    *,
    level_start: int = logging.INFO,
    level_end: int = logging.INFO,
    level_error: int = logging.ERROR,
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Decorator that emits structured start/end/error log records.

    Works on both ``def`` and ``async def`` callables. The emitted log
    records carry ``event=<event>.start`` and ``event=<event>.end`` (or
    ``<event>.error``), enabling agents to reconstruct call timelines
    from the JSON log stream.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        is_coro = inspect.iscoroutinefunction(func)

        if is_coro:

            @functools.wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                _emit(level_start, f"{event}.start", f"{event} start")
                t0 = time.perf_counter()
                try:
                    result = await func(*args, **kwargs)
                except _app_error_cls() as exc:
                    dur = (time.perf_counter() - t0) * 1000
                    _emit(
                        level_error,
                        f"{event}.error",
                        f"{event} failed",
                        payload={"error_code": exc.code, "meta": dict(exc.meta or {})},
                        duration_ms=dur,
                        exc_info=False,
                    )
                    raise
                except Exception:
                    dur = (time.perf_counter() - t0) * 1000
                    _emit(
                        level_error,
                        f"{event}.error",
                        f"{event} failed",
                        payload={"error_code": "UNHANDLED"},
                        duration_ms=dur,
                        exc_info=True,
                    )
                    raise
                dur = (time.perf_counter() - t0) * 1000
                _emit(level_end, f"{event}.end", f"{event} ok", duration_ms=dur)
                return result

            return async_wrapper

        @functools.wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            _emit(level_start, f"{event}.start", f"{event} start")
            t0 = time.perf_counter()
            try:
                result = func(*args, **kwargs)
            except _app_error_cls() as exc:
                dur = (time.perf_counter() - t0) * 1000
                _emit(
                    level_error,
                    f"{event}.error",
                    f"{event} failed",
                    payload={"error_code": exc.code, "meta": dict(exc.meta or {})},
                    duration_ms=dur,
                    exc_info=False,
                )
                raise
            except Exception:
                dur = (time.perf_counter() - t0) * 1000
                _emit(
                    level_error,
                    f"{event}.error",
                    f"{event} failed",
                    payload={"error_code": "UNHANDLED"},
                    duration_ms=dur,
                    exc_info=True,
                )
                raise
            dur = (time.perf_counter() - t0) * 1000
            _emit(level_end, f"{event}.end", f"{event} ok", duration_ms=dur)
            return result

        return sync_wrapper

    return decorator


@contextmanager
def logged_block(event: str, *, payload: dict[str, Any] | None = None) -> Iterator[None]:
    """Synchronous context-manager variant of :func:`log_call`."""
    _emit(logging.INFO, f"{event}.start", f"{event} start", payload=payload)
    t0 = time.perf_counter()
    try:
        yield
    except _app_error_cls() as exc:
        dur = (time.perf_counter() - t0) * 1000
        _emit(
            logging.ERROR,
            f"{event}.error",
            f"{event} failed",
            payload={"error_code": exc.code, "meta": dict(exc.meta or {})},
            duration_ms=dur,
        )
        raise
    except Exception:
        dur = (time.perf_counter() - t0) * 1000
        _emit(
            logging.ERROR,
            f"{event}.error",
            f"{event} failed",
            payload={"error_code": "UNHANDLED"},
            duration_ms=dur,
            exc_info=True,
        )
        raise
    dur = (time.perf_counter() - t0) * 1000
    _emit(logging.INFO, f"{event}.end", f"{event} ok", duration_ms=dur)
