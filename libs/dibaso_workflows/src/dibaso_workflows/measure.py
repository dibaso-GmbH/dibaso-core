"""Measure of cases with and without a person (plan 213 M1, M3): counts for one definition and period, and for each human task its wait time and the false terms of the edges its gateway examined first."""

from dataclasses import dataclass
from datetime import datetime
from itertools import groupby, takewhile
from typing import Any

from celpy.celparser import CELParser
from dibaso_common.db.rls import rls_connection
from dibaso_common.errors import AppError
from dibaso_common.security.security_context import SecurityContext

from dibaso_workflows.compiler import CompiledWorkflow
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import (
    ACTIVE_RUN_STATUSES,
    TERMINAL_RUN_STATUSES,
    ActorKind,
    WorkflowRunStatus,
)
from dibaso_workflows.runtime import _evaluate_cel
from dibaso_workflows.scheduler import _load, run_context

_PERSON_EVENTS = ("TASK_SUBMITTED", "TASK_APPROVED", "TASK_REJECTED")
_MANUAL_EVENTS = ("RUN_REWOUND", "TASK_RETRY_MANUAL")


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


def _terms(expression: str) -> list[str] | None:
    """The terms of a top-level conjunction, split at each ``&&`` outside brackets; None for any other form."""
    cuts, depth = [], 0
    for lexeme in CELParser().CEL_PARSER.lex(expression):
        depth += (lexeme in ("(", "[", "{")) - (lexeme in (")", "]", "}"))
        if depth == 0 and lexeme in ("||", "?"):
            return None
        if depth == 0 and lexeme == "&&":
            cuts.append(lexeme.start_pos)
    starts = [0, *(cut + 2 for cut in cuts)]
    ends = [*cuts, len(expression)]
    return [expression[a:b].strip() for a, b in zip(starts, ends, strict=True)] if cuts else None


def _reason(
    compiled: CompiledWorkflow, gateway: str, node_key: str, context: dict[str, Any]
) -> tuple[str, ...] | None:
    """The false terms of the conditioned edges before the chosen one; None when an edge is not a conjunction or no term is false."""
    edges = [e for e in compiled.definition.edges if e.from_node == gateway]
    before = takewhile(lambda e: e.to_node != node_key, edges)
    groups = [_terms(e.condition_cel) for e in before if e.condition_cel]
    if not groups or None in groups:
        return None
    try:
        false = tuple(t for group in groups for t in group if not _evaluate_cel(t, context))
    except AppError:
        return None
    return false or None


async def measure_cases(
    pool: Any, ctx: SecurityContext, slug: str, since: datetime, until: datetime
) -> CaseMeasure:
    """Runs of *slug* that started in [since, until) in the tenant of *ctx*; returns no task output and no actor."""
    async with rls_connection(pool, ctx) as conn:
        runs = await conn.fetch(
            """
            SELECT r.run_id, r.status, r.input_json, d.definition_yaml
            FROM workflow.biz_workflow_run r
            JOIN workflow.biz_workflow_definition d ON d.workflow_id = r.workflow_id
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
            SELECT run_id, node_key, iteration, status, actor_kind, output_json,
                   extract(epoch FROM coalesce(ended_at, now()) - created_at)::float AS wait
            FROM workflow.biz_task_instance
            WHERE tenant_id = $1 AND run_id = ANY($2::uuid[])
            ORDER BY run_id
            """,
            ctx.tenant_id,
            run_ids,
        )
        events = await conn.fetch(
            "SELECT run_id, node_key, event_type, data_json FROM workflow.biz_run_event"
            " WHERE tenant_id = $1 AND run_id = ANY($2::uuid[]) AND event_type = ANY($3::text[])",
            ctx.tenant_id,
            run_ids,
            [*_PERSON_EVENTS, *_MANUAL_EVENTS, "GATEWAY_DECISION"],
        )

    by_run = {r["run_id"]: r for r in runs}
    compiled = {y: compile_workflow(y) for y in {r["definition_yaml"] for r in runs}}
    chosen = {
        (e["run_id"], e["node_key"]): (_load(e["data_json"]) or {}).get("chosen")
        for e in events
        if e["event_type"] == "GATEWAY_DECISION"
    }
    human = [t for t in tasks if t["actor_kind"] == ActorKind.HUMAN]
    person = {t["run_id"] for t in human} | {
        e["run_id"] for e in events if e["event_type"] in _PERSON_EVENTS
    }
    complete = {r["run_id"] for r in runs if r["status"] == WorkflowRunStatus.COMPLETED}

    human_tasks = []
    for run_id, rows in groupby(tasks, key=lambda t: t["run_id"]):
        rows = list(rows)
        run = by_run[run_id]
        workflow = compiled[run["definition_yaml"]]
        context = run_context(rows, _load(run["input_json"]) or {})[2]
        for task in (t for t in rows if t["actor_kind"] == ActorKind.HUMAN):
            gateway = next(
                (
                    g
                    for g in workflow.reverse_adjacency.get(task["node_key"], [])
                    if chosen.get((run_id, g)) == task["node_key"]
                ),
                None,
            )
            reason = gateway and _reason(workflow, gateway, task["node_key"], context)
            human_tasks.append(HumanTask(task["node_key"], gateway, reason, task["wait"]))

    return CaseMeasure(
        started=len(runs),
        complete_without_person=len(complete - person),
        complete_with_person=len(complete & person),
        manual_act=len({e["run_id"] for e in events if e["event_type"] in _MANUAL_EVENTS}),
        closed_not_complete=sum(r["status"] in TERMINAL_RUN_STATUSES for r in runs) - len(complete),
        open=sum(r["status"] in ACTIVE_RUN_STATUSES for r in runs),
        approved_by_system=sum(
            isinstance(out := _load(t["output_json"]), dict) and out.get("auto") is True
            for t in human
        ),
        human_tasks=tuple(human_tasks),
    )
