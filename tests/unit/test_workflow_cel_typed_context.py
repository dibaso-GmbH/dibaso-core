"""A0 unit tests — typed CEL context (FIT-GAP-02). No eval/exec."""

from __future__ import annotations

import pytest
from dibaso_common.errors import AppError
from dibaso_workflows.runtime import _evaluate_cel, _truthy


def test_numeric_threshold():
    assert _truthy(_evaluate_cel("amount > 1000", {"amount": 1500})) is True
    assert _truthy(_evaluate_cel("amount > 1000", {"amount": 999})) is False


def test_boolean_equality():
    assert _truthy(_evaluate_cel("passed == true", {"passed": True})) is True
    assert _truthy(_evaluate_cel("passed == true", {"passed": False})) is False


def test_string_equality():
    ctx = {"verdict": "ALLOW"}
    assert _truthy(_evaluate_cel("verdict == 'ALLOW'", ctx)) is True
    assert _truthy(_evaluate_cel("verdict != 'ALLOW'", ctx)) is False


def test_nested_node_output_path():
    ctx = {"verify_artifact": {"verified": True, "reasons": []}}
    assert _truthy(_evaluate_cel("verify_artifact.verified == true", ctx)) is True
    ctx2 = {"verify_artifact": {"verified": False}}
    assert _truthy(_evaluate_cel("verify_artifact.verified == true", ctx2)) is False


def test_list_and_map_values_preserve_type():
    ctx = {"picks": [3, 5, 2], "meta": {"shelf_empty": False}}
    # sum() over a typed list
    assert _truthy(_evaluate_cel("picks[0] + picks[1] + picks[2] >= 10", ctx)) is True
    assert _truthy(_evaluate_cel("meta.shelf_empty == false", ctx)) is True


def test_human_decision_path():
    ctx = {"human_approval": {"decision": "approved"}}
    assert _truthy(_evaluate_cel("human_approval.decision == 'approved'", ctx)) is True
    ctx2 = {"human_approval": {"decision": "rejected"}}
    assert _truthy(_evaluate_cel("human_approval.decision == 'approved'", ctx2)) is False


def test_invalid_expression_raises_apperror():
    with pytest.raises(AppError, match="WF_CEL_EVALUATION_FAILED"):
        _evaluate_cel("missing_var.field == 1", {})
