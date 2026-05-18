"""EntityReader Protocol — list + read by primary key."""

from __future__ import annotations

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

    async def list_records(
        self, ctx: SecurityContext, request: dict[str, Any]
    ) -> dict[str, Any]: ...

    async def read_record(
        self, ctx: SecurityContext, pk: str
    ) -> dict[str, Any] | None: ...
