"""A3 security test — RAG ingestion must not run before scan + policy + human
approval. Demonstrated at the engine readiness layer (pure, no DB): the
``rag.ingest_document`` task is never materializable until the approval gateway
sees ``human_approval.decision == 'approved'``.
"""

from __future__ import annotations

import yaml
from dibaso_workflows.compiler import compile as compile_workflow
from dibaso_workflows.contracts.statuses import TaskStatus
from dibaso_workflows.runtime import compute_ready_tasks, select_gateway_branch

_RAG_YAML = yaml.dump(
    {
        "nodes": [
            {
                "node_type": "task",
                "node_key": "rag_scan_document",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "human_approval",
                "task_kind": "human_form",
                "actor_kind": "HUMAN",
            },
            {
                "node_type": "gateway",
                "node_key": "approval_gate",
                "gateway_type": "if",
                "condition_cel": "human_approval.decision == 'approved'",
            },
            {
                "node_type": "task",
                "node_key": "rag_ingest_document",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "reject_document",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "rag_scan_document", "to_node": "human_approval"},
            {"from_node": "human_approval", "to_node": "approval_gate"},
            {
                "from_node": "approval_gate",
                "to_node": "rag_ingest_document",
                "condition_cel": "human_approval.decision == 'approved'",
            },
            {
                "from_node": "approval_gate",
                "to_node": "reject_document",
                "condition_cel": "human_approval.decision != 'approved'",
            },
        ],
    }
)


def _compiled():
    return compile_workflow(_RAG_YAML)


def test_ingest_not_ready_before_scan():
    cw = _compiled()
    # Nothing done yet -> only the scan step is ready.
    assert compute_ready_tasks({}, cw, {}) == ["rag_scan_document"]


def test_ingest_not_ready_before_human_approval():
    cw = _compiled()
    ts = {"rag_scan_document": TaskStatus.COMPLETED}
    # Scan done -> human approval pending; ingest NOT ready, no gateway decision.
    ready = compute_ready_tasks(ts, cw, {})
    assert "rag_ingest_document" not in ready
    assert ready == ["human_approval"]


def test_ingest_ready_only_after_approval():
    cw = _compiled()
    ts = {
        "rag_scan_document": TaskStatus.COMPLETED,
        "human_approval": TaskStatus.APPROVED,
    }
    gw = cw.nodes["approval_gate"]
    out_edges = [e for e in cw.definition.edges if e.from_node == "approval_gate"]
    chosen = select_gateway_branch(gw, out_edges, {"human_approval": {"decision": "approved"}})
    assert chosen == "rag_ingest_document"
    assert compute_ready_tasks(ts, cw, {"approval_gate": chosen}) == ["rag_ingest_document"]


def test_ingest_never_runs_on_rejection():
    cw = _compiled()
    ts = {
        "rag_scan_document": TaskStatus.COMPLETED,
        "human_approval": TaskStatus.REJECTED,
    }
    gw = cw.nodes["approval_gate"]
    out_edges = [e for e in cw.definition.edges if e.from_node == "approval_gate"]
    chosen = select_gateway_branch(gw, out_edges, {"human_approval": {"decision": "rejected"}})
    assert chosen == "reject_document"
    ready = compute_ready_tasks(ts, cw, {"approval_gate": chosen})
    assert "rag_ingest_document" not in ready
    assert ready == ["reject_document"]
