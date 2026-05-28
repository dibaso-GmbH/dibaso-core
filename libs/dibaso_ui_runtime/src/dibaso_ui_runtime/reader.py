"""EntityReader Protocol — list + read by primary key."""

from __future__ import annotations

from dibaso_common.observability import log_call

from typing import Any, Protocol

from dibaso_common.security.security_context import SecurityContext

__all__ = ["EntityReader", "ListRequest", "ListResponse", "ReadResponse"]


class ListRequest(dict):
    """A free-form dict — every plugin defines its own filter/sort shape."""


class ListResponse(dict):
    """Expected keys: ``rows`` (list[dict]), ``total`` (int)."""


class ReadResponse(dict):
    """Expected keys: ``record`` (dict). Etag + evaluatedConditions are
    computed by the runtime, not the reader."""


class EntityReader(Protocol):
    entity: str

    @log_call("list_records")
    async def list_records(
        self, ctx: SecurityContext, request: dict[str, Any]
    ) -> dict[str, Any]: ...

    @log_call("read_record")
    async def read_record(
        self, ctx: SecurityContext, pk: str
    ) -> dict[str, Any] | None: ...
