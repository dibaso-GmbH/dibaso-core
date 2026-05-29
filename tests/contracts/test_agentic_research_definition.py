"""H4 — the CORE agentic_research example workflow definition.

Guards the packaged YAML: it compiles via compile_to_snapshot, the agent_tool
node carries tool_budget + ai_budget + allowed_tools, and the mutating persist
step sits AFTER the human approval gate (LLM proposes, human decides).
"""
from __future__ import annotations

from pathlib import Path

import pytest

from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.compiler import compile_to_snapshot
from dibaso_workflows.contracts.dsl import GatewayNode, TaskNode

REPO_ROOT = Path(__file__).resolve().parents[2]
YAML_PATH = REPO_ROOT / "examples" / "workflows" / "agentic_research.yaml"


@pytest.fixture(scope="module")
def yaml_text():
    return YAML_PATH.read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def compiled(yaml_text):
    return compile_workflow(yaml_text)


def test_definition_compiles_to_snapshot(yaml_text):
    snap = compile_to_snapshot(yaml_text)
    assert snap is not None


def test_agent_tool_node_has_budgets_and_allowlist(compiled):
    node = compiled.nodes["research"]
    assert isinstance(node, TaskNode)
    assert node.task_kind == "agent_tool"
    assert node.ai_budget is not None
    assert node.tool_budget is not None
    assert set(node.tool_budget.allowed_tools) == {"web.search", "web.fetch"}
    assert node.output_schema is not None


def test_only_read_only_tools_advertised(compiled):
    node = compiled.nodes["research"]
    # The agent is restricted to read-only web tools; no shell / mutating tool.
    assert "shell.run" not in node.tool_budget.allowed_tools


def test_persist_step_is_after_human_approval(compiled):
    # human_approval -> approval_gate -> persist_summary
    approval = compiled.nodes["human_approval"]
    assert isinstance(approval, TaskNode)
    assert approval.task_kind == "human_form"
    gate = compiled.nodes["approval_gate"]
    assert isinstance(gate, GatewayNode)
    persist = compiled.nodes["persist_summary"]
    assert isinstance(persist, TaskNode)
    assert persist.task_kind == "system_step"
    # The persist (mutating) node must be downstream of the approval gate.
    targets = {e.to_node for e in compiled.definition.edges if e.from_node == "approval_gate"}
    assert "persist_summary" in targets
