"""The validated caller of a request, built from Keycloak JWT claims or dev headers."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any
from uuid import UUID


@dataclass(frozen=True, slots=True)
class SecurityContext:
    subject: str
    tenant_id: UUID | None
    principal_id: UUID | None
    principal_type: str
    roles: frozenset[str]
    claims: Mapping[str, Any]
    tenant_group_id: UUID | None = None
    tenant_ids: tuple[UUID, ...] = ()
    scopes: frozenset[str] = frozenset()
    principal_boundary: str | None = None
    locale: str = "en-US"

    def has_any_role(self, *roles: str) -> bool:
        return bool(self.roles.intersection(role for role in roles if role))

    def has_all_roles(self, *roles: str) -> bool:
        return {role for role in roles if role}.issubset(self.roles)

    def has_any_scope(self, *scopes: str) -> bool:
        return bool(self.scopes.intersection(scope for scope in scopes if scope))
