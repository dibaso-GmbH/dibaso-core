"""E1 unit tests — the CORE extension-approval workflow definition.

Guards the packaged YAML that ships as the platform approval workflow: it must
compile, every task_kind must be engine-supported, every gateway must carry a
condition, the human approval node must be in ``approval`` mode, and the
human-approval node must be reachable ONLY after all deterministic gates.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.dsl import GatewayNode, TaskNode

REPO_ROOT = Path(__file__).resolve().parents[2]
YAML_PATH = REPO_ROOT / "examples" / "workflows" / "extension_approval.yaml"

# Task kinds the native engine can execute (see NATIVE_SUPPORTED_TASK_KINDS).
_SUPPORTED_TASK_KINDS = {"system_step", "human_form"}


@pytest.fixture(scope="module")
def compiled():
    return compile_workflow(YAML_PATH.read_text(encoding="utf-8"))


def test_definition_compiles(compiled):
    assert compiled.start_node_key == "static_admission"
    assert len(compiled.nodes) == 11


def test_all_task_kinds_supported(compiled):
    for node in compiled.nodes.values():
        if isinstance(node, TaskNode):
            assert node.task_kind in _SUPPORTED_TASK_KINDS, node.node_key


def test_all_gateways_have_a_condition(compiled):
    gateways = [n for n in compiled.nodes.values() if isinstance(n, GatewayNode)]
    assert gateways, "expected gateway nodes"
    for gw in gateways:
        assert getattr(gw, "condition_cel", None), gw.node_key


def test_human_approval_is_approval_mode(compiled):
    node = compiled.nodes["human_approval"]
    assert isinstance(node, TaskNode)
    assert node.task_kind == "human_form"
    assert (node.input_mapping or {}).get("mode") == "approval"


def test_system_steps_declare_a_purpose(compiled):
    for node in compiled.nodes.values():
        if isinstance(node, TaskNode) and node.task_kind == "system_step":
            assert (node.input_mapping or {}).get("purpose"), node.node_key


def test_human_approval_reachable_only_after_all_gates(compiled):
    """The approval node must be downstream of admission, preview and verify —
    a human can never approve before the deterministic gates have passed."""
    edges = compiled.definition.edges
    incoming = {e.from_node for e in edges if e.to_node == "human_approval"}
    assert incoming == {"verify_gate"}
    # verify_gate is fed by verify_artifact, which is gated by preview, which is
    # gated by admission — confirm the deterministic chain exists.
    froms = {(e.from_node, e.to_node) for e in edges}
    assert ("admission_gate", "hermetic_preview") in froms
    assert ("preview_gate", "verify_artifact") in froms
    assert ("verify_gate", "human_approval") in froms


@pytest.mark.parametrize(
    "verdict,target",
    [("ALLOW", "hermetic_preview"), ("WARN", "hermetic_preview"), ("DENY", "quarantine")],
)
def test_admission_gate_routes_warn_on_and_deny_to_quarantine(compiled, verdict, target):
    from dibaso_workflows.runtime import _evaluate_cel

    context = {"static_admission": {"verdict": verdict}}
    taken = {
        e.to_node
        for e in compiled.definition.edges
        if e.from_node == "admission_gate" and _evaluate_cel(e.condition_cel, context)
    }
    assert taken == {target}
