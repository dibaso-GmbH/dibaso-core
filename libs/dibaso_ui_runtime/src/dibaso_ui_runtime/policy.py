"""EntityPolicy ABC + DenyAllPolicy default.

Authorization is per-operation. Each plugin overrides only the methods
it needs to permit. The default policy denies everything; this prevents
accidental exposure when a plugin forgets to wire a policy.

See _devel/010_execution_plan.yaml DR04.
"""

from __future__ import annotations


from typing import Any

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

__all__ = ["EntityPolicy", "DenyAllPolicy", "AllowAllPolicy"]


class EntityPolicy:
    """Per-operation authorization for one registered entity."""

    entity: str

    def __init__(self, entity: str) -> None:
        self.entity = entity

    # -- read --------------------------------------------------------
    def authorize_list(self, ctx: SecurityContext) -> None:
        self._deny()

    def authorize_read(self, ctx: SecurityContext, pk: str) -> None:
        self._deny()

    # -- write -------------------------------------------------------
    def authorize_create(self, ctx: SecurityContext) -> None:
        self._deny()

    def authorize_patch(
        self, ctx: SecurityContext, pk: str, patch: dict[str, Any]
    ) -> None:
        self._deny()

    def authorize_delete(self, ctx: SecurityContext, pk: str) -> None:
        self._deny()

    # -- rename ------------------------------------------------------
    def authorize_rename_business_key(
        self, ctx: SecurityContext, pk: str
    ) -> None:
        self._deny()

    def authorize_rename_pk(self, ctx: SecurityContext, pk: str) -> None:
        self._deny()

    # -- prefs (always allowed for the principal themselves) --------
    def authorize_prefs_read(self, ctx: SecurityContext, view_key: str) -> None:
        return None

    def authorize_prefs_write(self, ctx: SecurityContext, view_key: str) -> None:
        return None

    def _deny(self) -> None:
        raise AppError("ENTITY_FORBIDDEN", meta={"entity": self.entity})


class DenyAllPolicy(EntityPolicy):
    """Default — denies every operation."""


class AllowAllPolicy(EntityPolicy):
    """Test / dev policy. Allows every operation for any context."""

    def authorize_list(self, ctx: SecurityContext) -> None:  # noqa: D401
        return None

    def authorize_read(self, ctx: SecurityContext, pk: str) -> None:
        return None

    def authorize_create(self, ctx: SecurityContext) -> None:
        return None

    def authorize_patch(
        self, ctx: SecurityContext, pk: str, patch: dict[str, Any]
    ) -> None:
        return None

    def authorize_delete(self, ctx: SecurityContext, pk: str) -> None:
        return None

    def authorize_rename_business_key(
        self, ctx: SecurityContext, pk: str
    ) -> None:
        return None

    def authorize_rename_pk(self, ctx: SecurityContext, pk: str) -> None:
        return None
