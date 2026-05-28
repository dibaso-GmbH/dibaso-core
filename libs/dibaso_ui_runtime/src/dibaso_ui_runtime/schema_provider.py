"""SchemaProvider ABC.

A plugin returns the EntitySchema / ListViewSchema / CardViewSchema /
RoleProfile artefacts as plain dicts (JSON-compatible). The runtime
performs only structural checks (presence of ``entity``, ``fields``,
``primaryKey``); deep validation lives in ``dibaso-ui-contracts`` Zod
schemas on the TypeScript side.
"""

from __future__ import annotations

from dibaso_common.observability import log_call

from typing import Any, Protocol

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

__all__ = ["SchemaProvider"]


class SchemaProvider(Protocol):
    entity: str

    @log_call("entity_schema")
    async def entity_schema(self, ctx: SecurityContext) -> dict[str, Any]: ...

    @log_call("list_view")
    async def list_view(
        self, ctx: SecurityContext, view_key: str
    ) -> dict[str, Any]: ...

    @log_call("card_view")
    async def card_view(
        self, ctx: SecurityContext, view_key: str
    ) -> dict[str, Any]: ...

    @log_call("role_profile")
    async def role_profile(
        self, ctx: SecurityContext, view_key: str
    ) -> dict[str, Any]: ...


def assert_field_known(schema: dict[str, Any], field: str) -> None:
    """Raise ENTITY_UNKNOWN_FIELD if *field* is not in *schema*."""
    fields = {f["key"] for f in schema.get("fields", [])}
    if field not in fields:
        raise AppError("ENTITY_UNKNOWN_FIELD", meta={"field": field})
