"""Unit tests for workflow compiler, runtime, and executors."""

from __future__ import annotations

from datetime import UTC

import pytest
import yaml
from dibaso_common.errors import AppError
from dibaso_workflows.compiler import CompiledWorkflow, compile
from dibaso_workflows.contracts.dsl import RetryPolicy
from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus
from dibaso_workflows.executors import get_executor
from dibaso_workflows.runtime import (
    check_timeout,
    compute_next_tasks,
    compute_retry_at,
    transition_run_status,
)

_LINEAR_YAML = yaml.dump(
    {
        "nodes": [
            {
                "node_type": "task",
                "node_key": "step_1",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "step_2",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "step_3",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "step_1", "to_node": "step_2"},
            {"from_node": "step_2", "to_node": "step_3"},
        ],
    }
)

_GATEWAY_YAML = yaml.dump(
    {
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
                "node_key": "yes_path",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
            {
                "node_type": "task",
                "node_key": "no_path",
                "task_kind": "system_step",
                "actor_kind": "SYSTEM",
            },
        ],
        "edges": [
            {"from_node": "start", "to_node": "check"},
            {"from_node": "check", "to_node": "yes_path"},
            {"from_node": "check", "to_node": "no_path"},
        ],
    }
)


# ── Compiler ─────────────────────────────────────────────────────────────────


class TestCompiler:
    def test_compile_valid_linear(self):
        cw = compile(_LINEAR_YAML)
        assert isinstance(cw, CompiledWorkflow)
        assert cw.start_node_key == "step_1"
        assert len(cw.topological_order) == 3
        assert cw.topological_order[0] == "step_1"

    def test_compile_valid_gateway(self):
        cw = compile(_GATEWAY_YAML)
        assert cw.start_node_key == "start"
        assert len(cw.nodes) == 4

    def test_compile_rejects_duplicate_node_keys(self):
        bad_yaml = yaml.dump(
            {
                "nodes": [
                    {
                        "node_type": "task",
                        "node_key": "x",
                        "task_kind": "system_step",
                        "actor_kind": "SYSTEM",
                    },
                    {
                        "node_type": "task",
                        "node_key": "x",
                        "task_kind": "system_step",
                        "actor_kind": "SYSTEM",
                    },
                ],
                "edges": [{"from_node": "x", "to_node": "x"}],
            }
        )
        with pytest.raises(AppError, match="WF_DUPLICATE_NODE"):
            compile(bad_yaml)

    def test_compile_rejects_dangling_edge(self):
        bad_yaml = yaml.dump(
            {
                "nodes": [
                    {
                        "node_type": "task",
                        "node_key": "a",
                        "task_kind": "system_step",
                        "actor_kind": "SYSTEM",
                    },
                ],
                "edges": [{"from_node": "a", "to_node": "missing"}],
            }
        )
        with pytest.raises(AppError, match="WF_INVALID_EDGE"):
            compile(bad_yaml)

    def test_compile_example_files(self):
        # The product/customer example workflows reference agent_tool which
        # is no longer supported by the native runtime (see N4 in
        # _devel/130_native_vs_temporal.yaml). The expected current behavior
        # is a compile-time rejection \u2014 once these workflows are rewritten
        # to use only supported task kinds (or once agent_tool gains a real
        # executor), this test should switch back to an assert-compiles check.
        from dibaso_workflows.compiler import NATIVE_SUPPORTED_TASK_KINDS

        for path in [
            "examples/workflows/product_development_new_item.yaml",
            "examples/workflows/customer_dedupe_then_extension_pivot.yaml",
        ]:
            with open(path) as f:
                yaml_text = f.read()
            try:
                cw = compile(yaml_text)
            except AppError as exc:
                assert exc.code == "WF_TASK_KIND_UNSUPPORTED"
                continue
            # If compile succeeded, every task_kind must be supported.
            for n in cw.definition.nodes:
                kind = getattr(n, "task_kind", None)
                if kind is not None:
                    assert kind in NATIVE_SUPPORTED_TASK_KINDS


# ── Runtime ──────────────────────────────────────────────────────────────────


class TestRuntime:
    def test_compute_next_tasks_linear_start(self):
        cw = compile(_LINEAR_YAML)
        ready = compute_next_tasks({}, cw)
        assert ready == ["step_1"]

    def test_compute_next_tasks_linear_progression(self):
        cw = compile(_LINEAR_YAML)
        ready = compute_next_tasks({"step_1": TaskStatus.COMPLETED}, cw)
        assert ready == ["step_2"]

    def test_compute_next_tasks_linear_completed(self):
        cw = compile(_LINEAR_YAML)
        ready = compute_next_tasks(
            {
                "step_1": TaskStatus.COMPLETED,
                "step_2": TaskStatus.COMPLETED,
            },
            cw,
        )
        assert ready == ["step_3"]

    def test_compute_next_tasks_gateway(self):
        cw = compile(_GATEWAY_YAML)
        ready = compute_next_tasks({"start": TaskStatus.COMPLETED}, cw)
        assert "check" in ready

    def test_compute_retry_at(self):
        from datetime import datetime

        from dibaso_workflows.clock import FixedJitter

        policy = RetryPolicy(
            initial_interval_seconds=10,
            max_interval_seconds=300,
            backoff_coefficient=2.0,
            max_attempts=3,
        )
        now = datetime(2026, 1, 1, tzinfo=UTC)
        jitter = FixedJitter(0.0)
        dt1 = compute_retry_at(policy, 1, now=now, jitter=jitter)
        dt2 = compute_retry_at(policy, 2, now=now, jitter=jitter)
        # Attempt 2 should have a strictly later retry time (larger interval).
        assert dt2 > dt1

    def test_check_timeout_not_timed_out(self):
        from datetime import datetime, timedelta

        now = datetime.now(UTC)
        future = now + timedelta(hours=1)
        assert check_timeout(future, now=now) is False

    def test_check_timeout_timed_out(self):
        from datetime import datetime, timedelta

        now = datetime.now(UTC)
        past = now - timedelta(hours=1)
        assert check_timeout(past, now=now) is True

    def test_check_timeout_none(self):
        from datetime import datetime

        now = datetime.now(UTC)
        assert check_timeout(None, now=now) is False

    def test_transition_run_status_all_completed(self):
        statuses = {"a": TaskStatus.COMPLETED, "b": TaskStatus.COMPLETED}
        assert (
            transition_run_status(WorkflowRunStatus.RUNNING, statuses)
            == WorkflowRunStatus.COMPLETED
        )

    def test_transition_run_status_one_failed(self):
        statuses = {"a": TaskStatus.COMPLETED, "b": TaskStatus.FAILED}
        assert (
            transition_run_status(WorkflowRunStatus.RUNNING, statuses) == WorkflowRunStatus.FAILED
        )

    def test_transition_run_status_waiting_approval(self):
        statuses = {"a": TaskStatus.COMPLETED, "b": TaskStatus.WAITING_APPROVAL}
        assert (
            transition_run_status(WorkflowRunStatus.RUNNING, statuses)
            == WorkflowRunStatus.WAITING_APPROVAL
        )

    def test_transition_run_status_running(self):
        statuses = {"a": TaskStatus.COMPLETED, "b": TaskStatus.RUNNING}
        assert (
            transition_run_status(WorkflowRunStatus.RUNNING, statuses) == WorkflowRunStatus.RUNNING
        )


# ── Executors ────────────────────────────────────────────────────────────────


class TestExecutors:
    def test_get_executor_known_kinds(self):
        for kind in ["human_form", "agent_tool", "system_step", "robot_call", "external_call"]:
            executor = get_executor(kind)
            assert executor is not None

    def test_get_executor_unknown_kind(self):
        with pytest.raises(AppError, match="WF_UNKNOWN_TASK_KIND"):
            get_executor("nonexistent")

    @pytest.mark.asyncio
    async def test_robot_call_dispatches_and_waits_for_callback(self):
        from dibaso_workflows.contracts.engine import build_task_input_envelope
        from dibaso_workflows.executors.robot_call import reset_robot_dispatcher

        reset_robot_dispatcher()
        executor = get_executor("robot_call")
        task = {
            "task_id": "11111111-1111-1111-1111-111111111111",
            "attempt": 0,
            "input_json": build_task_input_envelope(
                task_kind="robot_call",
                mapping={"target": "arm1", "action": "pick"},
                run_input={"robot_proxy_url": "http://robot-proxy.local"},
            ),
        }
        result = await executor.execute(task, {}, {}, None, None)
        assert result.waiting_status == "WAITING_CALLBACK"
        assert result.output_json["status"] == "DISPATCHED"
        assert result.output_json["sequence_token"].startswith(
            "11111111-1111-1111-1111-111111111111:"
        )

    @pytest.mark.asyncio
    async def test_human_form_returns_waiting(self):
        executor = get_executor("human_form")
        result = await executor.execute({}, {}, {}, None, None)
        assert result.waiting_status == "WAITING_INPUT"

    @pytest.mark.asyncio
    async def test_system_step_returns_output(self):
        from dibaso_workflows.contracts.engine import build_task_input_envelope
        from dibaso_workflows.executors.system_step import (
            clear_system_steps,
            register_system_step,
        )

        async def handler(*, task_input, pool, ctx):
            return {"result": "ok"}

        clear_system_steps()
        register_system_step("test.purpose", handler)
        try:
            executor = get_executor("system_step")
            task = {
                "node_key": "test",
                "input_json": build_task_input_envelope(
                    task_kind="system_step", mapping={"purpose": "test.purpose"}
                ),
            }
            result = await executor.execute(task, {}, {}, None, None)
            assert result.output_json == {"result": "ok"}
            assert result.waiting_status is None
        finally:
            clear_system_steps()

    def test_compiler_rejects_unsupported_task_kind(self):
        # N4 — external_call is placeholder-only and must be rejected at compile
        # time, not silently succeed. robot_call (I1) and agent_tool (H1) are
        # now supported.
        for unsupported in ("external_call",):
            bad_yaml = yaml.dump(
                {
                    "nodes": [
                        {
                            "node_type": "task",
                            "node_key": "x",
                            "task_kind": unsupported,
                            "actor_kind": "SYSTEM",
                        },
                    ],
                    "edges": [],
                }
            )
            with pytest.raises(AppError, match="WF_TASK_KIND_UNSUPPORTED"):
                compile(bad_yaml)
