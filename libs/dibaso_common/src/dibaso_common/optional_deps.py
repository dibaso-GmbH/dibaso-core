from __future__ import annotations

from typing import Any


class _MissingAsyncpgPool:
    pass


class _MissingAsyncpgConnection:
    pass


class _MissingAsyncpgRecord(dict):
    pass


async def _missing_create_pool(*args: Any, **kwargs: Any) -> Any:
    raise ModuleNotFoundError(
        "asyncpg is required for database-backed dibaso features. Install the runtime dependencies to enable DB access."
    )


try:  # pragma: no cover - exercised implicitly when asyncpg is installed
    import asyncpg as _asyncpg  # type: ignore[import-not-found]
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments

    class _AsyncpgModule:
        Pool = _MissingAsyncpgPool
        Connection = _MissingAsyncpgConnection
        Record = _MissingAsyncpgRecord
        create_pool = staticmethod(_missing_create_pool)

    asyncpg = _AsyncpgModule()
else:  # pragma: no cover - exercised implicitly when asyncpg is installed
    asyncpg = _asyncpg


class _MissingWebPushException(Exception):
    pass


def _missing_webpush(*args: Any, **kwargs: Any) -> Any:
    raise ModuleNotFoundError(
        "pywebpush is required for dibaso web push delivery. Install the runtime dependencies to enable Web Push."
    )


try:  # pragma: no cover - exercised implicitly when pywebpush is installed
    from pywebpush import WebPushException as _WebPushException
    from pywebpush import webpush as _webpush
except ModuleNotFoundError:  # pragma: no cover - exercised in lightweight test environments

    class _PyWebPushModule:
        WebPushException = _MissingWebPushException
        webpush = staticmethod(_missing_webpush)

    pywebpush = _PyWebPushModule()
else:  # pragma: no cover - exercised implicitly when pywebpush is installed

    class _PyWebPushModule:
        WebPushException = _WebPushException
        webpush = staticmethod(_webpush)

    pywebpush = _PyWebPushModule()


__all__ = ["asyncpg", "pywebpush"]
