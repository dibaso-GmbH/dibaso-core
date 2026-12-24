"""Measure of cases with and without a person (plan 213 M1, M3): counts for one definition and period, and for each human task its wait time and the false terms of the edges its gateway examined first."""

from contextlib import suppress
from dataclasses import dataclass
from datetime import datetime
from itertools import groupby, takewhile
from operator import itemgetter
from typing import Any

from celpy.celparser import CELParser
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.compiler import CompiledWorkflow, GatewayNode
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import (
    ACTIVE_RUN_STATUSES,
    TERMINAL_RUN_STATUSES,
    ActorKind,
    WorkflowRunStatus,
)
from dibaso_workflows.runtime import evaluate_cel
from dibaso_workflows.scheduler import load_json, run_context

_DECISION_EVENTS = ("TASK_SUBMITTED", "TASK_APPROVED", "TASK_REJECTED")
_MANUAL_EVENTS = ("RUN_REWOUND", "TASK_RETRY_MANUAL")
_ROBOT_EVENTS = ("ROBOT_COMPLETED", "ROBOT_FAILED")


@dataclass(frozen=True)
class HumanTask:
    node_key: str
    gateway: str | None
    reason: tuple[str, ...] | None
    wait_seconds: float


@dataclass(frozen=True)
class CaseMeasure:
    started: int
    complete_without_person: int
    complete_with_person: int
    manual_act: int
    closed_not_complete: int
    open: int
    approved_by_system: int
    human_tasks: tuple[HumanTask, ...]


def _terms(expression: str) -> list[str]:
    cuts, depth = [], 0
    for lexeme in CELParser().CEL_PARSER.lex(expression):
        depth += (lexeme in ("(", "[", "{")) - (lexeme in (")", "]", "}"))
        if depth == 0 and lexeme in ("||", "?"):
            return [expression.strip()]
        if depth == 0 and lexeme == "&&":
            cuts.append(lexeme.start_pos)
    starts = [0, *(cut + 2 for cut in cuts)]
    return [expression[a:b].strip() for a, b in zip(starts, [*cuts, len(expression)], strict=True)]


def _reason(
    compiled: CompiledWorkflow, gateway: str, node_key: str, context: dict[str, Any]
) -> tuple[str, ...] | None:
    edges = [e for e in compiled.definition.edges if e.from_node == gateway and e.condition_cel]
    false = []
    for edge in takewhile(lambda e: e.to_node != node_key, edges):
        for term in _terms(edge.condition_cel):
            with suppress(AppError):
                if not evaluate_cel(term, context):
                    false.append(term)
    return tuple(false) or None


async def measure_cases(
    pool: Any, ctx: SecurityContext, slug: str, since: datetime, until: datetime
) -> CaseMeasure:
    """Runs of *slug* that started in [since, until) in the tenant of *ctx*; a reason only where the measure has the context of the decision; no task output and no actor."""
    async with rls_connection(pool, ctx) as conn:
        runs = await conn.fetch(
            """
            SELECT r.run_id, r.status, r.input_json, d.definition_yaml
            FROM workflow.biz_workflow_run r
            JOIN workflow.biz_workflow_definition d
              ON d.workflow_id = r.workflow_id AND d.tenant_id = r.tenant_id
            WHERE r.tenant_id = $1 AND r.slug = $2 AND r.started_at >= $3 AND r.started_at < $4
            """,
            ctx.tenant_id,
            slug,
            since,
            until,
        )
        run_ids = [r["run_id"] for r in runs]
        tasks = await conn.fetch(
            """
            SELECT task_id, run_id, node_key, iteration, status, actor_kind, output_json,
                   extract(epoch FROM coalesce(ended_at, now()) - created_at)::float AS wait
            FROM workflow.biz_task_instance
            WHERE tenant_id = $1 AND run_id = ANY($2::uuid[])
            ORDER BY run_id
            """,
            ctx.tenant_id,
            run_ids,
        )
        events = await conn.fetch(
            "SELECT run_id, task_id, node_key, event_type, data_json FROM workflow.biz_run_event"
            " WHERE tenant_id = $1 AND run_id = ANY($2::uuid[]) AND event_type = ANY($3::text[])",
            ctx.tenant_id,
            run_ids,
            [*_DECISION_EVENTS, *_MANUAL_EVENTS, *_ROBOT_EVENTS, "GATEWAY_DECISION"],
        )

    by_run = {r["run_id"]: r for r in runs}
    rows_of = {run_id: list(rows) for run_id, rows in groupby(tasks, key=itemgetter("run_id"))}
    compiled = {y: compile_workflow(y) for y in {r["definition_yaml"] for r in runs}}
    chosen = {
        (e["run_id"], e["node_key"]): (load_json(e["data_json"]) or {}).get("chosen")
        for e in events
        if e["event_type"] == "GATEWAY_DECISION"
    }
    decided = {e["task_id"] for e in events if e["event_type"] in _DECISION_EVENTS}
    manual = {
        e["run_id"]
        for e in events
        if e["event_type"] in _MANUAL_EVENTS
        or (
            e["event_type"] in _ROBOT_EVENTS
            and (load_json(e["data_json"]) or {}).get("override") is True
        )
    }
    human = [t for t in tasks if t["actor_kind"] == ActorKind.HUMAN]
    person = (
        {t["run_id"] for t in human}
        | manual
        | {e["run_id"] for e in events if e["event_type"] in _DECISION_EVENTS}
    )
    complete = {r["run_id"] for r in runs if r["status"] == WorkflowRunStatus.COMPLETED}

    human_tasks = []
    for task in human:
        run_id, node_key, rows = task["run_id"], task["node_key"], rows_of[task["run_id"]]
        workflow = compiled[by_run[run_id]["definition_yaml"]]
        run_input = load_json(by_run[run_id]["input_json"]) or {}
        preds = workflow.reverse_adjacency
        gateway = next(
            (g for g in preds.get(node_key, []) if chosen.get((run_id, g)) == node_key), None
        )
        ancestors, stack = set(), [gateway]
        while stack:
            for pred in set(preds.get(stack.pop(), [])) - ancestors:
                ancestors.add(pred)
                stack.append(pred)
        proven = (
            gateway is not None
            and workflow.nodes[gateway].gateway_type in ("if", "switch")
            and run_id not in manual
            and len({t["node_key"] for t in rows}) == len(rows)
            and not set(run_input) & set(workflow.nodes)
            and all(
                len(preds.get(g, [])) == 1
                for g in {gateway, *ancestors}
                if isinstance(workflow.nodes[g], GatewayNode)
            )
        )
        context = run_context([t for t in rows if t["node_key"] in ancestors], run_input)[2]
        reason = _reason(workflow, gateway, node_key, context) if proven else None
        human_tasks.append(HumanTask(node_key, gateway, reason, task["wait"]))

    return CaseMeasure(
        started=len(runs),
        complete_without_person=len(complete - person),
        complete_with_person=len(complete & person),
        manual_act=len(manual),
        closed_not_complete=sum(r["status"] in TERMINAL_RUN_STATUSES for r in runs) - len(complete),
        open=sum(r["status"] in ACTIVE_RUN_STATUSES for r in runs),
        approved_by_system=sum(
            isinstance(out := load_json(t["output_json"]), dict)
            and out.get("auto") is True
            and t["task_id"] not in decided
            for t in human
        ),
        human_tasks=tuple(human_tasks),
    )
