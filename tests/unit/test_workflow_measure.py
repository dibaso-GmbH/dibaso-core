"""The reason of plan 213 G1: the terms of a condition, and the false terms of the edges that the engine examined before its choice."""

import pytest
import yaml
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.measure import _reason, _terms
from dibaso_workflows.runtime import select_gateway_branch


def _step(key: str, actor: str = "SYSTEM") -> dict:
    kind = "human_form" if actor == "HUMAN" else "system_step"
    return {"node_type": "task", "node_key": key, "task_kind": kind, "actor_kind": actor}


GATE = compile_workflow(
    yaml.dump(
        {
            "nodes": [
                _step("check"),
                {
                    "node_type": "gateway",
                    "node_key": "gate",
                    "gateway_type": "if",
                    "condition_cel": "true",
                },
                _step("review", "HUMAN"),
                _step("fast"),
                _step("slow"),
            ],
            "edges": [
                {"from_node": "check", "to_node": "gate"},
                {"from_node": "gate", "to_node": "review"},
                {
                    "from_node": "gate",
                    "to_node": "fast",
                    "condition_cel": "check.ok == true && check.amount < 100",
                },
                {
                    "from_node": "gate",
                    "to_node": "slow",
                    "condition_cel": "check.amount >= 100 && check.missing == 1",
                },
            ],
        }
    )
)


@pytest.mark.parametrize(
    ("expression", "terms"),
    [
        ("a == true", ["a == true"]),
        ("a == true && (b || c) && d[0] == null", ["a == true", "(b || c)", "d[0] == null"]),
        ("a && b || c", ["a && b || c"]),
        ("a ? b : c && d", ["a ? b : c && d"]),
    ],
)
def test_a_condition_splits_only_at_a_top_level_and(expression, terms):
    assert _terms(expression) == terms


def test_an_unconditioned_choice_lists_the_false_terms_of_all_conditioned_edges():
    context = {"check": {"ok": False, "amount": 50}}
    assert select_gateway_branch(GATE.nodes["gate"], GATE.definition.edges[1:], context) == "review"
    assert _reason(GATE, "gate", "review", context) == ("check.ok == true", "check.amount >= 100")
