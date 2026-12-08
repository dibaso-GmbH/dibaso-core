"""Per-operation entity authorization: ``EntityPolicy`` denies every data operation unless a plugin overrides it; preference access is always the caller's own."""

from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext


class EntityPolicy:
    def __init__(self, entity: str) -> None:
        self.entity = entity

    def authorize_list(self, ctx: SecurityContext) -> None:
        self._deny()

    def authorize_read(self, ctx: SecurityContext, pk: str) -> None:
        self._deny()

    def authorize_create(self, ctx: SecurityContext) -> None:
        self._deny()

    def authorize_patch(self, ctx: SecurityContext, pk: str, patch: dict[str, Any]) -> None:
        self._deny()

    def authorize_delete(self, ctx: SecurityContext, pk: str) -> None:
        self._deny()

    def authorize_rename_business_key(self, ctx: SecurityContext, pk: str) -> None:
        self._deny()

    def authorize_rename_pk(self, ctx: SecurityContext, pk: str) -> None:
        self._deny()

    def authorize_prefs_read(self, ctx: SecurityContext, view_key: str) -> None:
        return None

    def authorize_prefs_write(self, ctx: SecurityContext, view_key: str) -> None:
        return None

    def _deny(self) -> None:
        raise AppError("ENTITY_FORBIDDEN", meta={"entity": self.entity})


class DenyAllPolicy(EntityPolicy):
    pass


class AllowAllPolicy(EntityPolicy):
    """Tests and dev only."""

    def _deny(self) -> None:
        return None
