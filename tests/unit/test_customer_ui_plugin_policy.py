"""Unit tests for the customer_ui_plugin policy + plugin assembly.

These do not touch the database. DB-bound parity tests live under
tests/integration/test_customer_ui_plugin.py.
"""

from __future__ import annotations

from uuid import uuid4

import pytest

from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext
from dibaso_examples.customer_ui_plugin import (
    CustomerPolicy,
    register_customer_ui_plugin,
)
from dibaso_ui_runtime import EntityRegistry


def _ctx(*roles: str) -> SecurityContext:
    return SecurityContext(
        subject="u1",
        tenant_id=uuid4(),
        principal_id=uuid4(),
        principal_type="HUMAN",
        roles=frozenset(roles),
        claims={},
    )


def test_customer_policy_read_open_to_authenticated() -> None:
    p = CustomerPolicy()
    p.authorize_list(_ctx())
    p.authorize_read(_ctx(), "1")


@pytest.mark.parametrize("role", ["tenant_admin", "master_data_steward"])
def test_customer_policy_patch_allowed_for_known_roles(role: str) -> None:
    CustomerPolicy().authorize_patch(_ctx(role), "1", {})


def test_customer_policy_patch_denied_without_role() -> None:
    with pytest.raises(AppError) as exc:
        CustomerPolicy().authorize_patch(_ctx("tenant_user"), "1", {})
    assert exc.value.code == "ENTITY_FORBIDDEN"


def test_customer_policy_create_requires_admin_or_steward() -> None:
    with pytest.raises(AppError):
        CustomerPolicy().authorize_create(_ctx("guest"))
    CustomerPolicy().authorize_create(_ctx("tenant_admin"))


def test_customer_policy_delete_requires_admin() -> None:
    with pytest.raises(AppError):
        CustomerPolicy().authorize_delete(_ctx("master_data_steward"), "1")
    CustomerPolicy().authorize_delete(_ctx("tenant_admin"), "1")


def test_customer_policy_rename_pk_requires_admin() -> None:
    with pytest.raises(AppError):
        CustomerPolicy().authorize_rename_pk(_ctx("master_data_steward"), "1")
    CustomerPolicy().authorize_rename_pk(_ctx("tenant_admin"), "1")


def test_register_customer_plugin_adds_entity() -> None:
    registry = EntityRegistry()
    reg = register_customer_ui_plugin(registry, pool=object())
    assert reg.entity == "customer"
    assert "customer" in registry
    # Plan 100 P2 cutover (2026-05-28): customer plugin owns the full
    # capability surface — writer (create + patch), rename (business-key
    # + PK with alias), delete, schema, reader, policy.
    assert reg.writer is not None
    assert reg.writer.entity == "customer"
    assert reg.rename is not None
    assert reg.rename.entity == "customer"
    assert reg.delete is not None
    assert reg.pk_rename_enabled is True


def test_register_customer_plugin_idempotent_protection() -> None:
    registry = EntityRegistry()
    register_customer_ui_plugin(registry, pool=object())
    with pytest.raises(ValueError):
        register_customer_ui_plugin(registry, pool=object())
