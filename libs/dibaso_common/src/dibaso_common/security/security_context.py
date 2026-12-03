from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class SecurityContext:
    """A validated security context for the current request.

    Values come from Keycloak JWT claims (or dev-mode headers).
    """

    subject: str  # Keycloak sub
    tenant_id: UUID | None
    principal_id: UUID | None
    principal_type: str  # HUMAN|AGENT|VENDOR|CUSTOMER
    roles: frozenset[str]
    claims: Mapping[str, Any]
    tenant_group_id: UUID | None = None
    tenant_ids: tuple[UUID, ...] = ()
    scopes: frozenset[str] = frozenset()
    principal_boundary: str | None = None  # "INTERNAL" or "EXTERNAL"
    locale: str = "en-US"  # BCP 47 locale code (language + region)

    def has_any_role(self, *roles: str) -> bool:
        return bool(self.roles.intersection(role for role in roles if role))

    def has_all_roles(self, *roles: str) -> bool:
        required = {role for role in roles if role}
        return required.issubset(self.roles)

    def has_any_scope(self, *scopes: str) -> bool:
        return bool(self.scopes.intersection(scope for scope in scopes if scope))
