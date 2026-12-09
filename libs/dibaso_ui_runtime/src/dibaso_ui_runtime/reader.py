"""EntityReader protocol: list records and read one by primary key; the runtime adds the etag."""

from typing import Any, Protocol

from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext


class EntityReader(Protocol):
    entity: str

    @log_call("list_records")
    async def list_records(
        self, ctx: SecurityContext, request: dict[str, Any]
    ) -> dict[str, Any]: ...

    @log_call("read_record")
    async def read_record(self, ctx: SecurityContext, pk: str) -> dict[str, Any] | None: ...
