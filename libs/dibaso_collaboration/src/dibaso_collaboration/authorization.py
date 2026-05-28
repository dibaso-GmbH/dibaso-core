"""Authorization helpers for the Collaboration Foundation.

Enforces the 4 security policy rules from 006:
  COLLAB-SEC-001: thread/comment inherits resource visibility
  COLLAB-SEC-002: EXTERNAL cannot read TENANT_INTERNAL / PROJECT_INTERNAL
  COLLAB-SEC-003: mentions don't override visibility
  COLLAB-SEC-004: all reads tenant-scoped + RLS
"""

from __future__ import annotations

from dibaso_common.security.security_context import SecurityContext

from dibaso_collaboration.models import (
    INTERNAL_ONLY_SCOPES,
    PrincipalBoundary,
    VisibilityScope,
)


# ── Visibility ordering (most permissive → most restrictive) ─────────────────

_SCOPE_ORDER = {
    VisibilityScope.TENANT_INTERNAL: 5,
    VisibilityScope.PROJECT_INTERNAL: 4,
    VisibilityScope.PROJECT_MEMBERS: 3,
    VisibilityScope.GROUP_SHARED: 2,
    VisibilityScope.EXPLICIT_ACL: 1,
    VisibilityScope.OWNER_CONFIDENTIAL: 0,
}


def resolve_principal_boundary(ctx: SecurityContext) -> PrincipalBoundary:
    """Resolve the principal boundary from the security context.

    If ``principal_boundary`` is set on the context, use it directly.
    Otherwise, principals with type VENDOR or CUSTOMER are EXTERNAL.
    All others (HUMAN, AGENT, SYSTEM) are INTERNAL.
    """
    if ctx.principal_boundary is not None:
        return PrincipalBoundary(ctx.principal_boundary)
    if ctx.principal_type in ("VENDOR", "CUSTOMER"):
        return PrincipalBoundary.EXTERNAL
    return PrincipalBoundary.INTERNAL


def is_internal_principal(ctx: SecurityContext) -> bool:
    return resolve_principal_boundary(ctx) == PrincipalBoundary.INTERNAL


def can_access_with_scope(ctx: SecurityContext, scope: VisibilityScope | str) -> bool:
    """Check whether *ctx* is allowed to access content at *scope*.

    COLLAB-SEC-002: EXTERNAL principals cannot access TENANT_INTERNAL
    or PROJECT_INTERNAL scope content.
    """
    scope = VisibilityScope(scope)
    if scope in INTERNAL_ONLY_SCOPES and not is_internal_principal(ctx):
        return False
    return True


def check_visibility_inheritance(requested_scope: VisibilityScope | str, resource_scope: VisibilityScope | str) -> bool:
    """Check that *requested_scope* is equal to or stricter than *resource_scope*.

    COLLAB-SEC-001: a thread or comment cannot be more permissive than
    the resource it is attached to.
    """
    requested_scope = VisibilityScope(requested_scope)
    resource_scope = VisibilityScope(resource_scope)
    return _SCOPE_ORDER.get(requested_scope, 0) <= _SCOPE_ORDER.get(resource_scope, 0)


def assert_mention_visibility(
    ctx: SecurityContext,
    mentioned_principal_type: str,
    thread_scope: VisibilityScope | str,
) -> None:
    """COLLAB-SEC-003: mentioning a principal does not grant access.

    If the thread is in an internal-only scope, the mentioned principal
    must also be internal.
    """
    thread_scope = VisibilityScope(thread_scope)
    if thread_scope in INTERNAL_ONLY_SCOPES and mentioned_principal_type in ("VENDOR", "CUSTOMER"):
        raise PermissionError(
            f"Cannot mention an external principal in a {thread_scope} thread"
        )
