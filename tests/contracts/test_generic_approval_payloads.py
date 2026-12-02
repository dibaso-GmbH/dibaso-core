"""A3 contract tests — generic approval payload shapes are stable and
JSON-serialisable for a future Temporal adapter."""

from __future__ import annotations

import json

import pytest
from dibaso_workflows.contracts.approval import (
    ApprovalDecision,
    ApprovalPolicySnapshot,
    ApprovalSubject,
)


def test_subject_round_trips_through_json():
    subject = ApprovalSubject(
        subject_urn="urn:dibaso:extension:acme-crm@1.2.3",
        subject_kind="extension",
        subject_digest="sha256:deadbeef",
        tenant_id="11111111-1111-1111-1111-111111111111",
        requested_by="alice",
    )
    blob = json.dumps(subject.to_dict())
    restored = ApprovalSubject.from_dict(json.loads(blob))
    assert restored == subject


def test_decision_round_trips_and_classifies():
    approved = ApprovalDecision(
        decision="approved",
        decided_by="bob",
        decided_at="2026-05-29T10:00:00+00:00",
        reason="ok",
        evidence_ref="ref-1",
    )
    restored = ApprovalDecision.from_dict(json.loads(json.dumps(approved.to_dict())))
    assert restored == approved
    assert restored.is_approved is True

    rejected = ApprovalDecision(
        decision="rejected",
        decided_by="carol",
        decided_at="2026-05-29T11:00:00+00:00",
    )
    assert rejected.is_approved is False
    # optional fields serialise as null and restore as None
    assert json.loads(json.dumps(rejected.to_dict()))["reason"] is None


def test_decision_rejects_invalid_verdict():
    with pytest.raises(ValueError):
        ApprovalDecision.from_dict({"decision": "maybe", "decided_by": "x", "decided_at": "t"})


def test_policy_snapshot_round_trips():
    policy = ApprovalPolicySnapshot(
        policy_id="invoice-approval",
        policy_version="3",
        approver_role="finance_approver",
        require_distinct_approver=True,
        due_seconds=86400,
    )
    restored = ApprovalPolicySnapshot.from_dict(json.loads(json.dumps(policy.to_dict())))
    assert restored == policy


def test_decision_is_the_gateway_readable_value():
    # The decision dict is exactly what a gateway reads as human_approval.decision.
    decision = ApprovalDecision(
        decision="approved", decided_by="bob", decided_at="2026-05-29T10:00:00+00:00"
    )
    upstream = {"human_approval": decision.to_dict()}
    assert upstream["human_approval"]["decision"] == "approved"
