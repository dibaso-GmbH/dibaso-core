"""EntityWriter and RenameCapability Protocols.

Writers are responsible for translating a generic ``patch`` dict into
the underlying SQL UPDATE/INSERT cascade. The runtime enforces ETag
concurrency and FieldSchema.validation BEFORE calling the writer, but
plugins may raise domain-specific AppErrors (DR06 precedence).
"""

from __future__ import annotations

from dibaso_common.observability import log_call

from typing import Any, Protocol

from dibaso_common.security.security_context import SecurityContext

__all__ = ["EntityWriter", "RenameCapability"]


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
    async def rename_pk(
        self, ctx: SecurityContext, old_pk: str, new_pk: str
    ) -> dict[str, Any]: ...
