"""Compile every YAML in ``examples/workflows/`` against the native engine.

Acts as a guard so example workflows cannot drift out of sync with
``NATIVE_SUPPORTED_TASK_KINDS`` or the DSL contract.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from dibaso_workflows.compiler import compile as compile_workflow


EXAMPLES_DIR = Path(__file__).resolve().parents[2] / "examples" / "workflows"


def _yaml_files() -> list[Path]:
    return sorted(EXAMPLES_DIR.glob("*.yaml"))


@pytest.mark.parametrize("path", _yaml_files(), ids=lambda p: p.name)
def test_example_workflow_compiles(path: Path) -> None:
    compiled = compile_workflow(path.read_text(encoding="utf-8"))
    assert compiled.start_node_key in compiled.nodes
    assert compiled.topological_order
    # Every task node must use a kind the native engine actually executes.
    from dibaso_workflows.compiler import NATIVE_SUPPORTED_TASK_KINDS
    from dibaso_workflows.contracts.dsl import TaskNode

    for node in compiled.nodes.values():
        if isinstance(node, TaskNode):
            assert node.task_kind in NATIVE_SUPPORTED_TASK_KINDS, (
                f"{path.name}: task {node.node_key!r} uses unsupported kind "
                f"{node.task_kind!r}"
            )


def test_examples_directory_is_not_empty() -> None:
    assert _yaml_files(), "No example workflow YAML files found"
