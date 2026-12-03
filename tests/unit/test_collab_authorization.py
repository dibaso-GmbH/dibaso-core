"""Unit tests for dibaso_collaboration.authorization."""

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


def _ctx(principal_type: str = "HUMAN", **overrides) -> SecurityContext:
    defaults = dict(
        subject="test-sub",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type=principal_type,
        roles=frozenset(),
        claims={},
    )
    defaults.update(overrides)
    return SecurityContext(**defaults)


# ── resolve_principal_boundary ───────────────────────────────────────────────


def test_human_is_internal():
    assert resolve_principal_boundary(_ctx("HUMAN")) == PrincipalBoundary.INTERNAL


def test_agent_is_internal():
    assert resolve_principal_boundary(_ctx("AGENT")) == PrincipalBoundary.INTERNAL


def test_vendor_is_external():
    assert resolve_principal_boundary(_ctx("VENDOR")) == PrincipalBoundary.EXTERNAL


def test_customer_is_external():
    assert resolve_principal_boundary(_ctx("CUSTOMER")) == PrincipalBoundary.EXTERNAL


# ── is_internal_principal ────────────────────────────────────────────────────


def test_is_internal_true():
    assert is_internal_principal(_ctx("HUMAN")) is True


def test_is_internal_false():
    assert is_internal_principal(_ctx("VENDOR")) is False


# ── can_access_with_scope ────────────────────────────────────────────────────


def test_internal_can_access_tenant_internal():
    assert can_access_with_scope(_ctx("HUMAN"), VisibilityScope.TENANT_INTERNAL) is True


def test_external_cannot_access_tenant_internal():
    assert can_access_with_scope(_ctx("VENDOR"), VisibilityScope.TENANT_INTERNAL) is False


def test_external_cannot_access_project_internal():
    assert can_access_with_scope(_ctx("CUSTOMER"), VisibilityScope.PROJECT_INTERNAL) is False


def test_external_can_access_group_shared():
    assert can_access_with_scope(_ctx("VENDOR"), VisibilityScope.GROUP_SHARED) is True


def test_external_can_access_explicit_acl():
    assert can_access_with_scope(_ctx("CUSTOMER"), VisibilityScope.EXPLICIT_ACL) is True


def test_can_access_with_string_scope():
    assert can_access_with_scope(_ctx("HUMAN"), "PROJECT_MEMBERS") is True


# ── check_visibility_inheritance ─────────────────────────────────────────────


def test_same_scope_is_valid():
    assert (
        check_visibility_inheritance(VisibilityScope.GROUP_SHARED, VisibilityScope.GROUP_SHARED)
        is True
    )


def test_stricter_scope_is_valid():
    # OWNER_CONFIDENTIAL (0) <= TENANT_INTERNAL (5) → True
    assert (
        check_visibility_inheritance(
            VisibilityScope.OWNER_CONFIDENTIAL, VisibilityScope.TENANT_INTERNAL
        )
        is True
    )


def test_looser_scope_is_invalid():
    # TENANT_INTERNAL (5) > EXPLICIT_ACL (1) → False
    assert (
        check_visibility_inheritance(VisibilityScope.TENANT_INTERNAL, VisibilityScope.EXPLICIT_ACL)
        is False
    )


def test_string_scope_values():
    assert check_visibility_inheritance("EXPLICIT_ACL", "PROJECT_MEMBERS") is True


# ── assert_mention_visibility ────────────────────────────────────────────────


def test_mention_internal_in_internal_scope_ok():
    # No exception — internal principal mentioned in internal thread
    assert_mention_visibility(_ctx("HUMAN"), "HUMAN", VisibilityScope.TENANT_INTERNAL)


def test_mention_external_in_internal_scope_raises():
    with pytest.raises(PermissionError, match="external"):
        assert_mention_visibility(_ctx("HUMAN"), "VENDOR", VisibilityScope.TENANT_INTERNAL)


def test_mention_external_in_project_internal_raises():
    with pytest.raises(PermissionError, match="external"):
        assert_mention_visibility(_ctx("HUMAN"), "CUSTOMER", VisibilityScope.PROJECT_INTERNAL)


def test_mention_external_in_group_shared_ok():
    # No exception — group_shared is not internal-only
    assert_mention_visibility(_ctx("HUMAN"), "VENDOR", VisibilityScope.GROUP_SHARED)


def test_mention_external_in_explicit_acl_ok():
    assert_mention_visibility(_ctx("HUMAN"), "CUSTOMER", VisibilityScope.EXPLICIT_ACL)
