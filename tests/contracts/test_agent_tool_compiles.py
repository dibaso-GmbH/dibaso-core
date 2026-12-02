"""H1 — a workflow with an agent_tool node compiles (no WF_TASK_KIND_UNSUPPORTED);
robot_call now compiles too, while external_call STILL rejects."""

from __future__ import annotations

import pytest
import yaml
from dibaso_common.errors import AppError
from dibaso_workflows.compiler import NATIVE_SUPPORTED_TASK_KINDS, compile


def _single_task_yaml(task_kind: str) -> str:
    return yaml.dump(
        {
            "nodes": [
                {
                    "node_type": "task",
                    "node_key": "only",
                    "task_kind": task_kind,
                    "actor_kind": "AGENT",
                },
            ],
            "edges": [],
        }
    )


def test_agent_tool_is_supported():
    assert "agent_tool" in NATIVE_SUPPORTED_TASK_KINDS
    compiled = compile(_single_task_yaml("agent_tool"))
    assert "only" in compiled.nodes


def test_external_call_still_rejects():
    assert "external_call" not in NATIVE_SUPPORTED_TASK_KINDS
    with pytest.raises(AppError, match="WF_TASK_KIND_UNSUPPORTED"):
        compile(_single_task_yaml("external_call"))
