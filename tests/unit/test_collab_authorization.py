"""Unit tests for dibaso_collaboration.authorization."""

import uuid

import pytest
from dibaso_collaboration.authorization import (
    assert_mention_visibility,
    assert_scope_access,
    can_access_with_scope,
    check_visibility_inheritance,
    resolve_principal_boundary,
)
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext


def _ctx(principal_type: str, boundary: str | None = None) -> SecurityContext:
    return SecurityContext(
        subject="s",
        tenant_id=uuid.uuid4(),
        principal_id=uuid.uuid4(),
        principal_type=principal_type,
        roles=frozenset(),
        claims={},
        principal_boundary=boundary,
    )


@pytest.mark.parametrize(
    ("principal_type", "boundary", "expected"),
    [
        ("HUMAN", None, "INTERNAL"),
        ("AGENT", None, "INTERNAL"),
        ("VENDOR", None, "EXTERNAL"),
        ("CUSTOMER", None, "EXTERNAL"),
        ("HUMAN", "EXTERNAL", "EXTERNAL"),
        ("VENDOR", "INTERNAL", "INTERNAL"),
    ],
)
def test_resolve_principal_boundary(principal_type, boundary, expected):
    assert resolve_principal_boundary(_ctx(principal_type, boundary)) == expected


@pytest.mark.parametrize(
    ("principal_type", "scope", "allowed"),
    [
        ("HUMAN", "TENANT_INTERNAL", True),
        ("VENDOR", "TENANT_INTERNAL", False),
        ("CUSTOMER", "PROJECT_INTERNAL", False),
        ("VENDOR", "GROUP_SHARED", True),
        ("CUSTOMER", "EXPLICIT_ACL", True),
    ],
)
def test_scope_access(principal_type, scope, allowed):
    ctx = _ctx(principal_type)
    assert can_access_with_scope(ctx, scope) is allowed
    if not allowed:
        with pytest.raises(AppError, match="COLLAB_SCOPE_DENIED"):
            assert_scope_access(ctx, scope)


@pytest.mark.parametrize(
    ("requested", "resource", "valid"),
    [
        ("GROUP_SHARED", "GROUP_SHARED", True),
        ("OWNER_CONFIDENTIAL", "TENANT_INTERNAL", True),
        ("EXPLICIT_ACL", "PROJECT_MEMBERS", True),
        ("TENANT_INTERNAL", "EXPLICIT_ACL", False),
    ],
)
def test_check_visibility_inheritance(requested, resource, valid):
    assert check_visibility_inheritance(requested, resource) is valid


@pytest.mark.parametrize(
    ("link_type", "scope", "denied"),
    [
        ("HUMAN", "TENANT_INTERNAL", False),
        ("VENDOR", "TENANT_INTERNAL", True),
        ("CUSTOMER", "PROJECT_INTERNAL", True),
        ("VENDOR", "GROUP_SHARED", False),
        ("CUSTOMER", "EXPLICIT_ACL", False),
    ],
)
def test_assert_mention_visibility(link_type, scope, denied):
    if denied:
        with pytest.raises(AppError, match="COLLAB_MENTION_DENIED"):
            assert_mention_visibility(uuid.uuid4(), link_type, scope)
    else:
        assert_mention_visibility(uuid.uuid4(), link_type, scope)
