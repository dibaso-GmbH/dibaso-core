"""Visibility rules COLLAB-SEC-001..003: a thread is never wider than its resource, and external principals never see, nor are mentioned in, internal-only content."""

import uuid

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

from dibaso_collaboration.models import PrincipalBoundary, VisibilityScope

_EXTERNAL_TYPES = frozenset({"VENDOR", "CUSTOMER"})
_INTERNAL_ONLY = frozenset({VisibilityScope.TENANT_INTERNAL, VisibilityScope.PROJECT_INTERNAL})
_WIDTH = {
    VisibilityScope.OWNER_CONFIDENTIAL: 0,
    VisibilityScope.EXPLICIT_ACL: 1,
    VisibilityScope.GROUP_SHARED: 2,
    VisibilityScope.PROJECT_MEMBERS: 3,
    VisibilityScope.PROJECT_INTERNAL: 4,
    VisibilityScope.TENANT_INTERNAL: 5,
}


def resolve_principal_boundary(ctx: SecurityContext) -> PrincipalBoundary:
    """``ctx.principal_boundary`` when set, else EXTERNAL for vendor and customer principals."""
    if ctx.principal_boundary:
        return PrincipalBoundary(ctx.principal_boundary)
    if ctx.principal_type in _EXTERNAL_TYPES:
        return PrincipalBoundary.EXTERNAL
    return PrincipalBoundary.INTERNAL


def can_access_with_scope(ctx: SecurityContext, scope: str) -> bool:
    return (
        scope not in _INTERNAL_ONLY or resolve_principal_boundary(ctx) == PrincipalBoundary.INTERNAL
    )


def assert_scope_access(ctx: SecurityContext, scope: str) -> None:
    if not can_access_with_scope(ctx, scope):
        raise AppError("COLLAB_SCOPE_DENIED", meta={"scope": scope})


def check_visibility_inheritance(requested_scope: str, resource_scope: str) -> bool:
    """True when *requested_scope* is as strict as *resource_scope* or stricter."""
    return _WIDTH[VisibilityScope(requested_scope)] <= _WIDTH[VisibilityScope(resource_scope)]


def assert_mention_visibility(principal_id: uuid.UUID, link_type: str, thread_scope: str) -> None:
    if thread_scope in _INTERNAL_ONLY and link_type in _EXTERNAL_TYPES:
        raise AppError(
            "COLLAB_MENTION_DENIED", meta={"principal_id": str(principal_id), "scope": thread_scope}
        )
