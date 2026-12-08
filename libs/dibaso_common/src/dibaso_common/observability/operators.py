"""``log_call`` and ``logged_block``: structured ``<event>.start`` / ``.end`` / ``.error`` records with duration.

``DIBASO_CALL_LOG_LEVEL`` drops records below that level; an error carries the AppError code or ``UNHANDLED``.
"""

import functools
import inspect
import logging
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any

from ..settings import get_setting

_log = logging.getLogger("dibaso.calls")
_global_call_log_level = logging.getLevelNamesMapping().get(
    get_setting("DIBASO_CALL_LOG_LEVEL", "INFO").upper(), logging.INFO
)


def _emit(
    level: int,
    event: str,
    message: str,
    *,
    payload: dict[str, Any] | None = None,
    started: float | None = None,
    exc_info: bool = False,
) -> None:
    if level < _global_call_log_level or not _log.isEnabledFor(level):
        return
    extra: dict[str, Any] = {"event": event}
    if payload is not None:
        extra["payload"] = payload
    if started is not None:
        extra["duration_ms"] = round((time.perf_counter() - started) * 1000, 3)
    _log.log(level, message, extra=extra, exc_info=exc_info)


@contextmanager
def logged_block(event: str, *, payload: dict[str, Any] | None = None) -> Iterator[None]:
    _emit(logging.INFO, f"{event}.start", f"{event} start", payload=payload)
    started = time.perf_counter()
    try:
        yield
    except Exception as exc:
        from ..errors import AppError

        app_error = isinstance(exc, AppError)
        _emit(
            logging.ERROR,
            f"{event}.error",
            f"{event} failed",
            payload={"error_code": exc.code, "meta": dict(exc.meta or {})}
            if app_error
            else {"error_code": "UNHANDLED"},
            started=started,
            exc_info=not app_error,
        )
        raise
    _emit(logging.INFO, f"{event}.end", f"{event} ok", started=started)


def log_call(event: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        if inspect.iscoroutinefunction(func):

            @functools.wraps(func)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                with logged_block(event):
                    return await func(*args, **kwargs)

            return async_wrapper

        @functools.wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            with logged_block(event):
                return func(*args, **kwargs)

        return sync_wrapper

    return decorator
