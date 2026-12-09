"""EntityWriter and RenameCapability protocols; the runtime checks etag and field validation before calling them."""

from typing import Any, Protocol

from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext


class EntityWriter(Protocol):
    entity: str

    @log_call("create_record")
    async def create_record(
        self, ctx: SecurityContext, payload: dict[str, Any]
    ) -> dict[str, Any]: ...

    @log_call("patch_record")
    async def patch_record(
        self,
        ctx: SecurityContext,
        pk: str,
        patch: dict[str, Any],
        if_match: str,
    ) -> dict[str, Any]: ...


class RenameCapability(Protocol):
    entity: str

    @log_call("rename_business_key")
    async def rename_business_key(
        self, ctx: SecurityContext, pk: str, new_value: str
    ) -> dict[str, Any]: ...

    @log_call("rename_pk")
    async def rename_pk(self, ctx: SecurityContext, old_pk: str, new_pk: str) -> dict[str, Any]: ...
