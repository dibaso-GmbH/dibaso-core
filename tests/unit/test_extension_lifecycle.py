"""Unit tests for the extension lifecycle state machine (plan 165 G4)."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.lifecycle import (
    ROLLBACK_LEAVE_DORMANT,
    ROLLBACK_MANUAL_REQUIRED,
    ROLLBACK_UNLOAD_IMMEDIATE,
    ExtensionLifecycle,
    HealthContract,
    is_transition_allowed,
    rollback_plan,
)
from dibaso_composition.lifecycle import (
    ExtensionLifecycleState as State,
)


def _full_promote(lc: ExtensionLifecycle, tenants=None):
    lc.transition(State.VALIDATED_STATIC, reason="static", requester="agent")
    lc.transition(State.PREVIEW_TESTED, reason="preview", requester="ci")
    lc.transition(State.APPROVED, reason="approved", requester="op", approver="lead")
    if tenants is not None:
        lc.stage_canary(tenants, requester="op")


def test_valid_full_promotion_path():
    lc = ExtensionLifecycle("party-bank-accounts", "sha256:abc")
    _full_promote(lc, ["tenant-a"])
    lc.promote_broad(requester="op", approver="lead")
    assert lc.state == State.ACTIVE
    # Audit trail recorded every transition.
    assert [a["to"] for a in lc.audit_trail][-1] == "ACTIVE"


def test_invalid_transition_rejected():
    lc = ExtensionLifecycle("x", "sha256:1")
    with pytest.raises(AppError) as ei:
        lc.transition(State.ACTIVE, reason="skip", requester="op")
    assert ei.value.code == "EXT_INVALID_LIFECYCLE_TRANSITION"
    assert ei.value.meta["src"] == "DRAFT"
    assert ei.value.meta["dst"] == "ACTIVE"


def test_rolled_back_is_terminal():
    lc = ExtensionLifecycle("x", "sha256:1")
    _full_promote(lc)
    lc.transition(State.STAGED, reason="stage", requester="op")
    lc.transition(State.ROLLED_BACK, reason="rb", requester="op")
    assert not is_transition_allowed(State.ROLLED_BACK, State.ACTIVE)
    with pytest.raises(AppError):
        lc.transition(State.ACTIVE, reason="resurrect", requester="op")


def test_canary_limits_visibility():
    lc = ExtensionLifecycle("x", "sha256:1")
    _full_promote(lc, ["tenant-a"])
    assert lc.state == State.STAGED
    assert lc.is_visible_to("tenant-a") is True
    assert lc.is_visible_to("tenant-b") is False
    lc.promote_broad(requester="op")
    assert lc.is_visible_to("tenant-b") is True


def test_health_breach_auto_quarantines():
    lc = ExtensionLifecycle("x", "sha256:1", health_contract=HealthContract(max_error_rate=0.05))
    _full_promote(lc)
    lc.transition(State.STAGED, reason="stage", requester="op")
    lc.transition(State.ACTIVE, reason="active", requester="op")
    triggered = lc.evaluate_health({"error_rate": 0.5})
    assert triggered is True
    assert lc.state == State.QUARANTINED
    assert "health contract breach" in lc.audit_trail[-1]["reason"]


def test_health_ok_does_not_quarantine():
    lc = ExtensionLifecycle("x", "sha256:1")
    _full_promote(lc)
    lc.transition(State.STAGED, reason="stage", requester="op")
    lc.transition(State.ACTIVE, reason="active", requester="op")
    assert lc.evaluate_health({"error_rate": 0.0, "p95_latency_ms": 10.0}) is False
    assert lc.state == State.ACTIVE


def test_health_ignored_when_not_live():
    lc = ExtensionLifecycle("x", "sha256:1")
    assert lc.evaluate_health({"error_rate": 0.9}) is False
    assert lc.state == State.DRAFT


def test_operator_disable_produces_audit_record():
    lc = ExtensionLifecycle("x", "sha256:digest1")
    _full_promote(lc)
    lc.transition(State.STAGED, reason="stage", requester="op")
    lc.transition(State.ACTIVE, reason="active", requester="op")
    record = lc.operator_disable(
        reason="security incident",
        requester="alice",
        approver="bob",
        affected_tenants=["tenant-a", "tenant-b"],
    )
    assert lc.state == State.DISABLED
    assert record["reason"] == "security incident"
    assert record["requester"] == "alice"
    assert record["approver"] == "bob"
    assert record["affected_tenants"] == ["tenant-a", "tenant-b"]
    assert record["digest"] == "sha256:digest1"


def test_rollback_plan_dispositions():
    plan = rollback_plan(["ui", "i18n", "mcp", "db_additive", "db_destructive"])
    assert plan["ui"] == ROLLBACK_UNLOAD_IMMEDIATE
    assert plan["i18n"] == ROLLBACK_UNLOAD_IMMEDIATE
    assert plan["mcp"] == ROLLBACK_UNLOAD_IMMEDIATE
    assert plan["db_additive"] == ROLLBACK_LEAVE_DORMANT
    assert plan["db_destructive"] == ROLLBACK_MANUAL_REQUIRED


def test_rollback_plan_unknown_kind_rejected():
    with pytest.raises(AppError) as ei:
        rollback_plan(["mystery"])
    assert ei.value.code == "EXT_UNKNOWN_ARTIFACT_KIND"
