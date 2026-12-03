"""Unit tests for workflow contracts: statuses, DSL, and API DTOs."""

from __future__ import annotations

import pytest
import yaml
from dibaso_common.errors import AppError
from dibaso_workflows.contracts.api import (
    RunRewindRequest,
    TaskApproveRequest,
    TaskSubmitRequest,
    WorkflowDefinitionCreateRequest,
    WorkflowRunStartRequest,
)
from dibaso_workflows.contracts.dsl import (
    RetryPolicy,
    WorkflowDefinitionDSL,
)
from dibaso_workflows.contracts.statuses import (
    ActorKind,
    AssigneeKind,
    SourceKind,
    TaskStatus,
    TriggerKind,
    WorkflowRunStatus,
)

# ── Status enum completeness ────────────────────────────────────────────────


class TestStatusEnums:
    def test_workflow_run_status_count(self):
        assert len(WorkflowRunStatus) == 9

    def test_task_status_count(self):
        assert len(TaskStatus) == 13

    def test_actor_kind_count(self):
        assert len(ActorKind) == 4

    def test_trigger_kind_count(self):
        assert len(TriggerKind) == 5

    def test_assignee_kind_count(self):
        assert len(AssigneeKind) == 4

    def test_source_kind_count(self):
        assert len(SourceKind) == 3

    def test_status_values_are_strings(self):
        assert WorkflowRunStatus.QUEUED == "QUEUED"
        assert TaskStatus.WAITING_APPROVAL == "WAITING_APPROVAL"
        assert ActorKind.HUMAN == "HUMAN"


# ── DSL model validation ────────────────────────────────────────────────────

_MINIMAL_WORKFLOW = {
    "nodes": [
        {
            "node_type": "task",
            "node_key": "start",
            "task_kind": "system_step",
            "actor_kind": "SYSTEM",
        },
        {
            "node_type": "task",
            "node_key": "end",
            "task_kind": "system_step",
            "actor_kind": "SYSTEM",
        },
    ],
    "edges": [
        {"from_node": "start", "to_node": "end"},
    ],
}


class TestDSLValidation:
    def test_valid_minimal_workflow(self):
        wf = WorkflowDefinitionDSL(**_MINIMAL_WORKFLOW)
        assert len(wf.nodes) == 2
        assert len(wf.edges) == 1

    def test_duplicate_node_key_rejected(self):
        data = {
            "nodes": [
                {
                    "node_type": "task",
                    "node_key": "dup",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
                {
                    "node_type": "task",
                    "node_key": "dup",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
            ],
            "edges": [{"from_node": "dup", "to_node": "dup"}],
        }
        with pytest.raises(AppError, match="WF_DUPLICATE_NODE"):
            WorkflowDefinitionDSL(**data)

    def test_edge_nonexistent_node_rejected(self):
        data = {
            "nodes": [
                {
                    "node_type": "task",
                    "node_key": "a",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
            ],
            "edges": [{"from_node": "a", "to_node": "nonexistent"}],
        }
        with pytest.raises(AppError, match="WF_INVALID_EDGE"):
            WorkflowDefinitionDSL(**data)

    def test_dangling_node_rejected(self):
        data = {
            "nodes": [
                {
                    "node_type": "task",
                    "node_key": "a",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
                {
                    "node_type": "task",
                    "node_key": "b",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
                {
                    "node_type": "task",
                    "node_key": "orphan",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
            ],
            "edges": [{"from_node": "a", "to_node": "b"}],
        }
        with pytest.raises(AppError, match="WF_MULTIPLE_START_NODES"):
            WorkflowDefinitionDSL(**data)

    def test_no_start_node_rejected(self):
        data = {
            "nodes": [
                {
                    "node_type": "task",
                    "node_key": "a",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
                {
                    "node_type": "task",
                    "node_key": "b",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
            ],
            "edges": [
                {"from_node": "a", "to_node": "b"},
                {"from_node": "b", "to_node": "a"},
            ],
        }
        with pytest.raises(AppError, match="WF_NO_START_NODE"):
            WorkflowDefinitionDSL(**data)

    def test_gateway_workflow(self):
        data = {
            "nodes": [
                {
                    "node_type": "task",
                    "node_key": "start",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
                {
                    "node_type": "gateway",
                    "node_key": "check",
                    "gateway_type": "if",
                    "condition_cel": "x > 0",
                },
                {
                    "node_type": "task",
                    "node_key": "yes",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
                {
                    "node_type": "task",
                    "node_key": "no",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
            ],
            "edges": [
                {"from_node": "start", "to_node": "check"},
                {"from_node": "check", "to_node": "yes", "condition_cel": "x > 0"},
                {"from_node": "check", "to_node": "no", "condition_cel": "x <= 0"},
            ],
        }
        wf = WorkflowDefinitionDSL(**data)
        assert len(wf.nodes) == 4

    def test_timer_node(self):
        data = {
            "nodes": [
                {
                    "node_type": "task",
                    "node_key": "start",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
                {"node_type": "timer", "node_key": "wait", "delay_seconds": 300},
                {
                    "node_type": "task",
                    "node_key": "end",
                    "task_kind": "system_step",
                    "actor_kind": "SYSTEM",
                },
            ],
            "edges": [
                {"from_node": "start", "to_node": "wait"},
                {"from_node": "wait", "to_node": "end"},
            ],
        }
        wf = WorkflowDefinitionDSL(**data)
        assert len(wf.nodes) == 3

    def test_retry_policy_defaults(self):
        rp = RetryPolicy()
        assert rp.initial_interval_seconds == 5
        assert rp.max_interval_seconds == 300
        assert rp.backoff_coefficient == 2.0
        assert rp.max_attempts == 3

    def test_from_yaml_string(self):
        yaml_str = yaml.dump(_MINIMAL_WORKFLOW)
        data = yaml.safe_load(yaml_str)
        wf = WorkflowDefinitionDSL(**data)
        assert len(wf.nodes) == 2

    def test_example_product_development(self):
        with open("examples/workflows/product_development_new_item.yaml") as f:
            data = yaml.safe_load(f)
        wf = WorkflowDefinitionDSL(**data)
        assert len(wf.nodes) >= 6

    def test_example_customer_dedupe(self):
        with open("examples/workflows/customer_dedupe_then_extension_pivot.yaml") as f:
            data = yaml.safe_load(f)
        wf = WorkflowDefinitionDSL(**data)
        assert len(wf.nodes) >= 4


# ── API DTO round-trip ───────────────────────────────────────────────────────


class TestAPIDTOs:
    def test_definition_create_request(self):
        r = WorkflowDefinitionCreateRequest(
            slug="test-wf",
            version="1.0.0",
            definition_yaml="nodes: []\nedges: []",
        )
        assert r.slug == "test-wf"
        assert r.source_kind == "CORE"

    def test_run_start_request(self):
        r = WorkflowRunStartRequest(
            input_json={"key": "value"},
            trigger_kind="MANUAL",
        )
        assert r.trigger_kind == "MANUAL"

    def test_task_approve_request(self):
        r = TaskApproveRequest(reason="Looks good")
        assert r.reason == "Looks good"

    def test_task_submit_request(self):
        r = TaskSubmitRequest(output_json={"result": 42})
        data = r.model_dump()
        roundtrip = TaskSubmitRequest(**data)
        assert roundtrip.output_json == {"result": 42}

    def test_run_rewind_request(self):
        r = RunRewindRequest(from_node_key="step_2", mode="reset_downstream")
        assert r.from_node_key == "step_2"
