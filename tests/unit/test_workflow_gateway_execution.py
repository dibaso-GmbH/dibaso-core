"""A0 unit tests — gateway-aware branch materialization (FIT-GAP-01)."""

from __future__ import annotations

import yaml
from dibaso_workflows.compiler import compile
from dibaso_workflows.contracts.statuses import TaskStatus
from dibaso_workflows.runtime import (
    compute_ready_tasks,
    forward_reached,
    select_gateway_branch,
)

# A diamond approval-shaped graph: task -> gateway -> (pass | quarantine).
_APPROVAL_YAML = yaml.dump(
    {
        "nodes": [
            {
                "node_type": "task",
                "node_key": "admission",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "gateway",
                "node_key": "admission_gate",
                "gateway_type": "if",
                "condition_cel": "admission.verdict == 'ALLOW'",
            },
            {
                "node_type": "task",
                "node_key": "preview",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "gateway",
                "node_key": "preview_gate",
                "gateway_type": "if",
                "condition_cel": "preview.passed == true",
            },
            {
                "node_type": "task",
                "node_key": "approve",
                "task_kind": "human_form",
                "actor_kind": "HUMAN",
            },
            {
                "node_type": "task",
                "node_key": "quarantine",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "admission", "to_node": "admission_gate"},
            {
                "from_node": "admission_gate",
                "to_node": "preview",
                "condition_cel": "admission.verdict == 'ALLOW'",
            },
            {
                "from_node": "admission_gate",
                "to_node": "quarantine",
                "condition_cel": "admission.verdict != 'ALLOW'",
            },
            {"from_node": "preview", "to_node": "preview_gate"},
            {
                "from_node": "preview_gate",
                "to_node": "approve",
                "condition_cel": "preview.passed == true",
            },
            {
                "from_node": "preview_gate",
                "to_node": "quarantine",
                "condition_cel": "preview.passed != true",
            },
        ],
    }
)


def _cw():
    return compile(_APPROVAL_YAML)


def test_gateway_positive_branch_materializes_only_winner():
    cw = _cw()
    ts = {"admission": TaskStatus.COMPLETED}
    ready = compute_ready_tasks(ts, cw, {"admission_gate": "preview"})
    assert ready == ["preview"]


def test_gateway_negative_branch_routes_to_quarantine():
    cw = _cw()
    ts = {"admission": TaskStatus.COMPLETED}
    ready = compute_ready_tasks(ts, cw, {"admission_gate": "quarantine"})
    assert ready == ["quarantine"]


def test_no_downstream_until_gateway_decided():
    cw = _cw()
    ts = {"admission": TaskStatus.COMPLETED}
    assert compute_ready_tasks(ts, cw, {}) == []


def test_select_branch_picks_allow_then_deny():
    cw = _cw()
    gw = cw.nodes["admission_gate"]
    out_edges = [e for e in cw.definition.edges if e.from_node == "admission_gate"]
    assert select_gateway_branch(gw, out_edges, {"admission": {"verdict": "ALLOW"}}) == "preview"
    assert select_gateway_branch(gw, out_edges, {"admission": {"verdict": "DENY"}}) == "quarantine"


def test_full_happy_path_progression():
    cw = _cw()
    # admission done + gate allows -> preview ready
    ts = {"admission": TaskStatus.COMPLETED}
    decisions = {"admission_gate": "preview"}
    assert compute_ready_tasks(ts, cw, decisions) == ["preview"]
    # preview done + gate passes -> approve ready
    ts["preview"] = TaskStatus.COMPLETED
    decisions["preview_gate"] = "approve"
    assert compute_ready_tasks(ts, cw, decisions) == ["approve"]
    # approve (human) approved -> nothing else (terminal in this graph)
    ts["approve"] = TaskStatus.APPROVED
    assert compute_ready_tasks(ts, cw, decisions) == []


def test_quarantine_xor_merge_ready_from_single_gateway():
    cw = _cw()
    # preview failed at preview_gate -> quarantine via second gateway only
    ts = {"admission": TaskStatus.COMPLETED, "preview": TaskStatus.COMPLETED}
    decisions = {"admission_gate": "preview", "preview_gate": "quarantine"}
    assert compute_ready_tasks(ts, cw, decisions) == ["quarantine"]


def test_forward_reached_respects_branch():
    cw = _cw()
    ts = {"admission": TaskStatus.COMPLETED}
    reached = forward_reached(ts, cw, {"admission_gate": "preview"})
    assert "preview" in reached
    assert "quarantine" not in reached
