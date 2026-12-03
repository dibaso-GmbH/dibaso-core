"""Security integration tests for the Collaboration Foundation.

Tests COLLAB-SEC-001 through SEC-004 enforcement.
"""

from __future__ import annotations

import uuid

import pytest
from dibaso_collaboration.authorization import (
    assert_mention_visibility,
    can_access_with_scope,
    check_visibility_inheritance,
    is_internal_principal,
    resolve_principal_boundary,
)
from dibaso_collaboration.models import PrincipalBoundary, VisibilityScope
from dibaso_common.security.security_context import SecurityContext


def _ctx(
    principal_type: str = "HUMAN", *, principal_boundary: str | None = None
) -> SecurityContext:
    return SecurityContext(
        subject="test-sub",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type=principal_type,
        roles=frozenset(),
        claims={},
        principal_boundary=principal_boundary,
    )


# ── COLLAB-SEC-001: Visibility inheritance ───────────────────────────────────


def test_visibility_inheritance_from_resource():
    """A thread can only be equal to or stricter than the resource."""
    # A TENANT_INTERNAL resource cannot host a GROUP_SHARED thread (looser)
    assert (
        check_visibility_inheritance(
            VisibilityScope.TENANT_INTERNAL, VisibilityScope.TENANT_INTERNAL
        )
        is True
    )
    assert (
        check_visibility_inheritance(
            VisibilityScope.OWNER_CONFIDENTIAL, VisibilityScope.TENANT_INTERNAL
        )
        is True
    )
    assert (
        check_visibility_inheritance(VisibilityScope.TENANT_INTERNAL, VisibilityScope.EXPLICIT_ACL)
        is False
    )


def test_stricter_subset_visibility_allowed():
    """A thread whose scope is stricter than the resource is fine."""
    assert (
        check_visibility_inheritance(VisibilityScope.EXPLICIT_ACL, VisibilityScope.PROJECT_MEMBERS)
        is True
    )
    assert (
        check_visibility_inheritance(
            VisibilityScope.OWNER_CONFIDENTIAL, VisibilityScope.GROUP_SHARED
        )
        is True
    )


# ── COLLAB-SEC-002: External blocked from internal ───────────────────────────


def test_external_principal_denied_on_internal_content():
    """EXTERNAL principals cannot read TENANT_INTERNAL or PROJECT_INTERNAL."""
    vendor = _ctx("VENDOR")
    customer = _ctx("CUSTOMER")

    assert can_access_with_scope(vendor, VisibilityScope.TENANT_INTERNAL) is False
    assert can_access_with_scope(vendor, VisibilityScope.PROJECT_INTERNAL) is False
    assert can_access_with_scope(customer, VisibilityScope.TENANT_INTERNAL) is False
    assert can_access_with_scope(customer, VisibilityScope.PROJECT_INTERNAL) is False

    # But they can access group-shared and explicit-ACL
    assert can_access_with_scope(vendor, VisibilityScope.GROUP_SHARED) is True
    assert can_access_with_scope(customer, VisibilityScope.EXPLICIT_ACL) is True


def test_principal_boundary_field_override():
    """When principal_boundary is explicitly set, it overrides type-based logic."""
    # A HUMAN that is marked EXTERNAL should be blocked from internal
    human_external = _ctx("HUMAN", principal_boundary="EXTERNAL")
    assert resolve_principal_boundary(human_external) == PrincipalBoundary.EXTERNAL
    assert is_internal_principal(human_external) is False
    assert can_access_with_scope(human_external, VisibilityScope.TENANT_INTERNAL) is False

    # A VENDOR that is marked INTERNAL should be allowed
    vendor_internal = _ctx("VENDOR", principal_boundary="INTERNAL")
    assert resolve_principal_boundary(vendor_internal) == PrincipalBoundary.INTERNAL
    assert is_internal_principal(vendor_internal) is True
    assert can_access_with_scope(vendor_internal, VisibilityScope.TENANT_INTERNAL) is True


# ── COLLAB-SEC-003: Mentions don't override visibility ───────────────────────


def test_mention_does_not_bypass_visibility():
    """Mentioning an external principal in an internal thread should fail."""
    ctx = _ctx("HUMAN")
    with pytest.raises(PermissionError):
        assert_mention_visibility(ctx, "VENDOR", VisibilityScope.TENANT_INTERNAL)
    with pytest.raises(PermissionError):
        assert_mention_visibility(ctx, "CUSTOMER", VisibilityScope.PROJECT_INTERNAL)


def test_mention_allowed_in_non_internal_scope():
    """Mentioning an external principal in a non-internal scope is fine."""
    ctx = _ctx("HUMAN")
    assert_mention_visibility(ctx, "VENDOR", VisibilityScope.GROUP_SHARED)
    assert_mention_visibility(ctx, "CUSTOMER", VisibilityScope.EXPLICIT_ACL)
    assert_mention_visibility(ctx, "VENDOR", VisibilityScope.PROJECT_MEMBERS)


# ── COLLAB-SEC-004: Tenant isolation via RLS ─────────────────────────────────


def test_cross_tenant_isolation():
    """SecurityContext always carries tenant_id; RLS enforces isolation in DB.

    This is a documentation/design test — actual RLS enforcement is tested
    by the DB integration tests. Here we verify the SecurityContext always
    has a tenant_id in normal usage.
    """
    ctx = _ctx("HUMAN")
    assert ctx.tenant_id is not None
