"""Plan 213 G1: the terms of a condition, the false terms of the edges that the engine examined before its choice, and the cases where the measure gives no reason."""

import asyncio
import uuid
from contextlib import asynccontextmanager
from datetime import UTC, datetime

import pytest
import yaml
from dibaso_common.security.security_context import SecurityContext
from dibaso_workflows import measure
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.measure import _reason, _terms
from dibaso_workflows.runtime import select_gateway_branch

RUN, CHECK, REVIEW = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()


def _step(key: str, actor: str = "SYSTEM") -> dict:
    kind = "human_form" if actor == "HUMAN" else "system_step"
    return {"node_type": "task", "node_key": key, "task_kind": kind, "actor_kind": actor}


def _definition(gate_edges: list[dict], extra_edges: tuple = ()) -> str:
    pairs = [("check", "gate"), ("check", "side"), *extra_edges]
    gate = {
        "node_type": "gateway",
        "node_key": "gate",
        "gateway_type": "if",
        "condition_cel": "true",
    }
    keys = dict.fromkeys(
        [*(k for pair in pairs for k in pair), *(e["to_node"] for e in gate_edges)]
    )
    nodes = [
        gate if k == "gate" else _step(k, "HUMAN" if k == "review" else "SYSTEM") for k in keys
    ]
    edges = [{"from_node": a, "to_node": b} for a, b in pairs]
    return yaml.dump(
        {"nodes": nodes, "edges": edges + [{"from_node": "gate", **e} for e in gate_edges]}
    )


FALSE_EDGES = [
    {"to_node": "fast", "condition_cel": "check.ok == true && check.amount < 100"},
    {"to_node": "slow", "condition_cel": "check.amount >= 100 && check.missing == 1"},
]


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


@pytest.mark.parametrize(
    ("gate_edges", "reason"),
    [
        ([{"to_node": "review"}, *FALSE_EDGES], ("check.ok == true", "check.amount >= 100")),
        ([{"to_node": "review", "condition_cel": "check.ok == false"}, *FALSE_EDGES], None),
    ],
)
def test_the_reason_lists_the_false_terms_of_the_edges_before_the_choice(gate_edges, reason):
    workflow, context = (
        compile_workflow(_definition(gate_edges)),
        {"check": {"ok": False, "amount": 50}},
    )
    edges = [e for e in workflow.definition.edges if e.from_node == "gate"]
    assert select_gateway_branch(workflow.nodes["gate"], edges, context) == "review"
    assert _reason(workflow, "gate", "review", context) == reason


def _measure(
    monkeypatch, definition: str, events: list[dict], run_input: dict, review_output: dict
):
    def task(task_id, node_key, actor, output):
        return {
            "task_id": task_id,
            "run_id": RUN,
            "node_key": node_key,
            "iteration": 0,
            "status": "COMPLETED",
            "actor_kind": actor,
            "output_json": output,
            "wait": 1.0,
        }

    rows = {
        "biz_workflow_run": [
            {
                "run_id": RUN,
                "status": "COMPLETED",
                "input_json": run_input,
                "definition_yaml": definition,
            }
        ],
        "biz_task_instance": [
            task(CHECK, "check", "SYSTEM", {"ok": False, "amount": 50}),
            task(uuid.uuid4(), "side", "SYSTEM", {"ok": False}),
            task(REVIEW, "review", "HUMAN", review_output),
        ],
        "biz_run_event": [
            {
                "run_id": RUN,
                "task_id": None,
                "node_key": "gate",
                "event_type": "GATEWAY_DECISION",
                "data_json": {"chosen": "review"},
            },
            *({"run_id": RUN, "node_key": None, "data_json": {}, **e} for e in events),
        ],
    }

    class _Conn:
        async def fetch(self, sql, *args):
            value = next(value for table, value in rows.items() if table in sql)
            return (
                [e for e in value if e["event_type"] in args[2]]
                if "biz_run_event" in sql
                else value
            )

    @asynccontextmanager
    async def _rls(*_):
        yield _Conn()

    monkeypatch.setattr(measure, "rls_connection", _rls)
    ctx = SecurityContext(
        subject="s",
        tenant_id=uuid.uuid4(),
        principal_id=None,
        principal_type="USER",
        roles=frozenset(),
        claims={},
    )
    return asyncio.run(
        measure.measure_cases(None, ctx, "w", datetime.min.replace(tzinfo=UTC), datetime.now(UTC))
    )


GATE = [{"to_node": "review"}, {"to_node": "fast", "condition_cel": "check.ok == true"}]


@pytest.mark.parametrize(
    ("gate_edges", "extra_edges", "events", "run_input", "reason"),
    [
        (GATE, (), [], {}, ("check.ok == true",)),
        (GATE, (("side", "gate"),), [], {}, None),
        (
            [{"to_node": "review"}, {"to_node": "fast", "condition_cel": "side.ok == true"}],
            (),
            [],
            {},
            None,
        ),
        (GATE, (), [{"task_id": CHECK, "event_type": "TASK_RETRY_MANUAL"}], {}, None),
        (
            GATE,
            (),
            [{"task_id": CHECK, "event_type": "ROBOT_COMPLETED", "data_json": {"override": True}}],
            {},
            None,
        ),
        (GATE, (), [], {"check": {"ok": True}}, None),
        (GATE, (("check", "inputs"),), [], {}, None),
        (GATE, (("s", "check"), ("s", "x"), ("x", "check")), [], {}, None),
    ],
    ids=[
        "proven",
        "two_in_edges",
        "not_an_ancestor",
        "manual_retry",
        "robot_override",
        "input_key_is_a_node",
        "a_node_named_inputs",
        "an_ancestor_with_two_in_edges",
    ],
)
def test_the_measure_gives_a_reason_only_where_it_has_the_context_of_the_decision(
    monkeypatch, gate_edges, extra_edges, events, run_input, reason
):
    result = _measure(monkeypatch, _definition(gate_edges, extra_edges), events, run_input, {})
    assert result.human_tasks[0].reason == reason


@pytest.mark.parametrize(
    ("events", "manual_act", "approved_by_system"),
    [
        ([], 0, 1),
        ([{"task_id": REVIEW, "event_type": "TASK_APPROVED"}], 0, 0),
        (
            [{"task_id": CHECK, "event_type": "ROBOT_COMPLETED", "data_json": {"override": False}}],
            0,
            1,
        ),
        (
            [{"task_id": CHECK, "event_type": "ROBOT_COMPLETED", "data_json": {"override": True}}],
            1,
            1,
        ),
    ],
)
def test_a_robot_override_is_a_manual_act_and_a_decision_is_no_approval_by_the_system(
    monkeypatch, events, manual_act, approved_by_system
):
    result = _measure(monkeypatch, _definition(GATE), events, {}, {"auto": True})
    assert (result.manual_act, result.approved_by_system, result.complete_with_person) == (
        manual_act,
        approved_by_system,
        1,
    )
