"""SchemaProvider protocol: a plugin returns its entity schema, list view, card view and role profile as JSON-compatible dicts."""

from typing import Any, Protocol

from dibaso_common.observability import log_call
from dibaso_common.security.security_context import SecurityContext


class SchemaProvider(Protocol):
    entity: str

    @log_call("entity_schema")
    async def entity_schema(self, ctx: SecurityContext) -> dict[str, Any]: ...

    @log_call("list_view")
    async def list_view(self, ctx: SecurityContext, view_key: str) -> dict[str, Any]: ...

    @log_call("card_view")
    async def card_view(self, ctx: SecurityContext, view_key: str) -> dict[str, Any]: ...

    @log_call("role_profile")
    async def role_profile(self, ctx: SecurityContext, view_key: str) -> dict[str, Any]: ...
