"""Native engine hardening tests covering N0, N3, N4, N5, N9, N10 from
``_devel/130_native_vs_temporal.yaml``.

All tests are pure unit tests \u2014 they do not require Postgres, Docker, or
network access. They exercise:

* N0 \u2014 engine-neutral contracts: idempotency keys, payload policy, snapshot
  canonical JSON.
* N3 \u2014 deterministic ``compute_retry_at`` under ``FrozenClock`` + ``FixedJitter``.
* N4 \u2014 compile-time rejection of unsupported task kinds.
* N5 \u2014 DSL ``compensation_task_key`` validation.
* N9 \u2014 ``NativeReplayer`` + ``patched()`` deterministic helper.
* N10 \u2014 deterministic-zone sandbox lint passes on current main.
"""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
import yaml
from dibaso_common.errors import AppError
from dibaso_workflows._sandbox_check import scan_deterministic_zone
from dibaso_workflows.clock import FixedJitter, FrozenClock
from dibaso_workflows.compiler import (
    NATIVE_SUPPORTED_TASK_KINDS,
    compile,
    compile_to_snapshot,
)
from dibaso_workflows.contracts.dsl import RetryPolicy
from dibaso_workflows.contracts.engine import (
    DEFAULT_INLINE_PAYLOAD_LIMIT_BYTES,
    SUPPORTED_RUNTIMES,
    EventProjection,
    assert_no_secrets,
    assert_payload_size,
    compute_definition_hash,
    format_event_key,
    is_valid_event_key,
)
from dibaso_workflows.contracts.statuses import TaskStatus, WorkflowRunStatus
from dibaso_workflows.replayer import (
    CURRENT_INTERPRETER_VERSION,
    INTERPRETER_PATCHES,
    CapturedEvent,
    NativeReplayer,
    patched,
)
from dibaso_workflows.runtime import check_timeout, compute_retry_at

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


# ---------------------------------------------------------------------------
# N0 \u2014 engine-neutral contracts
# ---------------------------------------------------------------------------


class TestN0EngineContracts:
    def test_format_event_key_canonical(self):
        key = format_event_key(
            "11111111-1111-1111-1111-111111111111",
            "step_1",
            0,
            "TASK_QUEUED",
        )
        assert (
            key == "wf:11111111-1111-1111-1111-111111111111:node:step_1:attempt:0:event:TASK_QUEUED"
        )
        assert is_valid_event_key(key)

    def test_format_event_key_rejects_lowercase_event_type(self):
        with pytest.raises(ValueError):
            format_event_key("11111111-1111-1111-1111-111111111111", "n", 0, "task_queued")

    def test_format_event_key_rejects_negative_attempt(self):
        with pytest.raises(ValueError):
            format_event_key("11111111-1111-1111-1111-111111111111", "n", -1, "TASK_QUEUED")

    def test_is_valid_event_key_rejects_garbage(self):
        assert not is_valid_event_key("not a key")
        assert not is_valid_event_key("wf:bad:node:x:attempt:0:event:X")

    def test_assert_no_secrets_passes_clean_payload(self):
        assert_no_secrets({"name": "alice", "items": [1, 2, 3]})

    def test_assert_no_secrets_rejects_password(self):
        with pytest.raises(AppError, match="WF_SECRET_IN_PAYLOAD"):
            assert_no_secrets({"name": "alice", "password": "x"})

    def test_assert_no_secrets_rejects_nested(self):
        with pytest.raises(AppError, match="WF_SECRET_IN_PAYLOAD"):
            assert_no_secrets({"creds": {"api_key": "x"}})

    def test_assert_no_secrets_case_insensitive(self):
        with pytest.raises(AppError, match="WF_SECRET_IN_PAYLOAD"):
            assert_no_secrets({"API_KEY": "x"})

    def test_assert_payload_size_passes_small(self):
        assert_payload_size({"x": "hello"})

    def test_assert_payload_size_rejects_large(self):
        big = {"data": "x" * (DEFAULT_INLINE_PAYLOAD_LIMIT_BYTES + 10)}
        with pytest.raises(AppError, match="WF_PAYLOAD_TOO_LARGE"):
            assert_payload_size(big)

    def test_compute_definition_hash_is_deterministic(self):
        h1 = compute_definition_hash(_LINEAR_YAML)
        h2 = compute_definition_hash(_LINEAR_YAML)
        assert h1 == h2
        assert len(h1) == 64

    def test_supported_runtimes(self):
        assert {"native", "temporal"} == SUPPORTED_RUNTIMES

    def test_event_projection_event_key_derived(self):
        evt = EventProjection(
            tenant_id="t",
            run_id="11111111-1111-1111-1111-111111111111",
            node_key="n",
            event_type="TASK_COMPLETED",
            attempt_no=1,
            source_engine="native",
        )
        assert is_valid_event_key(evt.assigned_event_key())

    def test_compiled_snapshot_canonical_json_stable(self):
        s1 = compile_to_snapshot(_LINEAR_YAML).to_canonical_json()
        s2 = compile_to_snapshot(_LINEAR_YAML).to_canonical_json()
        assert s1 == s2

    def test_compiled_snapshot_records_definition_hash(self):
        snap = compile_to_snapshot(_LINEAR_YAML)
        assert snap.definition_hash == compute_definition_hash(_LINEAR_YAML)
        assert snap.interpreter_version == CURRENT_INTERPRETER_VERSION
        assert set(snap.supported_task_kinds) == NATIVE_SUPPORTED_TASK_KINDS


# ---------------------------------------------------------------------------
# N3 \u2014 deterministic clock + jitter
# ---------------------------------------------------------------------------


class TestN3DeterministicClock:
    def test_compute_retry_at_pure(self):
        policy = RetryPolicy(
            initial_interval_seconds=10,
            max_interval_seconds=300,
            backoff_coefficient=2.0,
            max_attempts=3,
        )
        now = datetime(2026, 1, 1, tzinfo=UTC)
        a = compute_retry_at(policy, 1, now=now, jitter=FixedJitter(0.0))
        b = compute_retry_at(policy, 1, now=now, jitter=FixedJitter(0.0))
        assert a == b  # byte-identical for identical inputs

    def test_compute_retry_at_backoff_grows(self):
        policy = RetryPolicy(
            initial_interval_seconds=10,
            max_interval_seconds=300,
            backoff_coefficient=2.0,
            max_attempts=5,
        )
        now = datetime(2026, 1, 1, tzinfo=UTC)
        jitter = FixedJitter(0.0)
        intervals = [
            (compute_retry_at(policy, n, now=now, jitter=jitter) - now).total_seconds()
            for n in (1, 2, 3, 4)
        ]
        assert intervals == sorted(intervals)
        assert intervals[0] == 10  # initial_interval
        assert intervals[1] == 20
        assert intervals[2] == 40

    def test_compute_retry_at_caps_at_max(self):
        policy = RetryPolicy(
            initial_interval_seconds=10,
            max_interval_seconds=30,
            backoff_coefficient=2.0,
            max_attempts=10,
        )
        now = datetime(2026, 1, 1, tzinfo=UTC)
        v = compute_retry_at(policy, 8, now=now, jitter=FixedJitter(0.0))
        assert (v - now).total_seconds() == 30  # capped

    def test_frozen_clock_advance(self):
        clk = FrozenClock(datetime(2026, 1, 1, tzinfo=UTC))
        t0 = clk.now()
        clk.advance(60)
        t1 = clk.now()
        assert (t1 - t0).total_seconds() == 60

    def test_frozen_clock_requires_tz(self):
        with pytest.raises(ValueError):
            FrozenClock(datetime(2026, 1, 1))

    def test_check_timeout_uses_injected_now(self):
        now = datetime(2026, 1, 1, 12, 0, 0, tzinfo=UTC)
        from datetime import timedelta

        assert check_timeout(now + timedelta(seconds=1), now=now) is False
        assert check_timeout(now - timedelta(seconds=1), now=now) is True
        assert check_timeout(None, now=now) is False


# ---------------------------------------------------------------------------
# N4 \u2014 task kind reality check
# ---------------------------------------------------------------------------


class TestN4TaskKindRejection:
    @pytest.mark.parametrize("kind", ["external_call"])
    def test_compile_rejects_unsupported_kind(self, kind):
        bad = yaml.dump(
            {
                "nodes": [
                    {
                        "node_type": "task",
                        "node_key": "x",
                        "task_kind": kind,
                        "actor_kind": "SYSTEM",
                    }
                ],
                "edges": [],
            }
        )
        with pytest.raises(AppError, match="WF_TASK_KIND_UNSUPPORTED"):
            compile(bad)

    @pytest.mark.parametrize(
        "kind", ["human_form", "ai_step", "system_step", "robot_call", "agent_tool"]
    )
    def test_compile_accepts_supported_kind(self, kind):
        good = yaml.dump(
            {
                "nodes": [
                    {
                        "node_type": "task",
                        "node_key": "x",
                        "task_kind": kind,
                        "actor_kind": "SYSTEM",
                    }
                ],
                "edges": [],
            }
        )
        cw = compile(good)
        assert cw.start_node_key == "x"

    @pytest.mark.asyncio
    @pytest.mark.parametrize("kind", ["external_call"])
    async def test_executor_defense_in_depth_raises(self, kind):
        # Even if the compiler is bypassed, the executor itself must refuse
        # to fabricate success.
        from dibaso_workflows.executors import get_executor

        executor = get_executor(kind)
        with pytest.raises(AppError, match="WF_TASK_KIND_UNSUPPORTED"):
            await executor.execute({"node_key": "n"}, {}, {}, None, None)


# ---------------------------------------------------------------------------
# N5 \u2014 DSL compensation_task_key + cancel semantics
# ---------------------------------------------------------------------------


class TestN5CompensationAndCancel:
    def test_compensation_task_key_round_trip(self):
        cw = compile(
            yaml.dump(
                {
                    "nodes": [
                        {
                            "node_type": "task",
                            "node_key": "main",
                            "task_kind": "system_step",
                            "actor_kind": "SYSTEM",
                            "compensation_task_key": "comp",
                        },
                        {
                            "node_type": "task",
                            "node_key": "comp",
                            "task_kind": "system_step",
                            "actor_kind": "SYSTEM",
                        },
                    ],
                    "edges": [{"from_node": "main", "to_node": "comp"}],
                }
            )
        )
        node = cw.nodes["main"]
        assert getattr(node, "compensation_task_key", None) == "comp"

    def test_compile_rejects_dangling_compensation(self):
        bad = yaml.dump(
            {
                "nodes": [
                    {
                        "node_type": "task",
                        "node_key": "main",
                        "task_kind": "system_step",
                        "actor_kind": "SYSTEM",
                        "compensation_task_key": "nope",
                    },
                ],
                "edges": [],
            }
        )
        with pytest.raises(AppError, match="WF_INVALID_EDGE_TARGET"):
            compile(bad)


# ---------------------------------------------------------------------------
# N9 \u2014 NativeReplayer + patched()
# ---------------------------------------------------------------------------


class TestN9ReplayerAndPatched:
    def test_patched_returns_false_for_unknown(self):
        assert patched(CURRENT_INTERPRETER_VERSION, "no-such-patch") is False

    def test_patched_returns_true_when_active(self):
        # Mutate the patches map for the duration of the test only.
        change_id = "test-only-patch"
        INTERPRETER_PATCHES[change_id] = frozenset({CURRENT_INTERPRETER_VERSION})
        try:
            assert patched(CURRENT_INTERPRETER_VERSION, change_id) is True
            assert patched("9999", change_id) is False
        finally:
            INTERPRETER_PATCHES.pop(change_id, None)

    def test_replayer_linear_history_green(self):
        cw = compile(_LINEAR_YAML)
        events = [
            CapturedEvent("step_1", "TASK_QUEUED"),
            CapturedEvent("step_1", "TASK_COMPLETED"),
            CapturedEvent("step_2", "TASK_QUEUED"),
            CapturedEvent("step_2", "TASK_COMPLETED"),
            CapturedEvent("step_3", "TASK_QUEUED"),
            CapturedEvent("step_3", "TASK_COMPLETED"),
        ]
        report = NativeReplayer().replay(cw, events)
        assert report.ok is True
        assert report.final_run_status == WorkflowRunStatus.COMPLETED
        assert report.final_task_statuses["step_3"] == TaskStatus.COMPLETED

    def test_replayer_detects_divergence_when_node_not_ready(self):
        cw = compile(_LINEAR_YAML)
        # step_2 queued before step_1 completes \u2014 must diverge.
        events = [
            CapturedEvent("step_1", "TASK_QUEUED"),
            CapturedEvent("step_2", "TASK_QUEUED"),
        ]
        report = NativeReplayer().replay(cw, events)
        assert report.ok is False
        assert report.divergences[0].node_key == "step_2"
        with pytest.raises(AppError, match="WF_REPLAY_DIVERGED"):
            report.raise_if_diverged()

    def test_replayer_accepts_dict_events(self):
        cw = compile(_LINEAR_YAML)
        events = [
            {"node_key": "step_1", "event_type": "TASK_QUEUED"},
            {"node_key": "step_1", "event_type": "TASK_COMPLETED"},
        ]
        report = NativeReplayer().replay(cw, events)
        assert report.ok is True


# ---------------------------------------------------------------------------
# N10 \u2014 sandbox lint enforcement
# ---------------------------------------------------------------------------


class TestN10SandboxLint:
    def test_deterministic_zone_clean_on_current_main(self):
        violations = scan_deterministic_zone()
        if violations:
            msg = "\n".join(v.format() for v in violations)
            pytest.fail(
                "Deterministic-zone violations (see N10 in "
                "_devel/130_native_vs_temporal.yaml):\n" + msg
            )

    def test_lint_catches_injected_random_import(self, tmp_path):
        from dibaso_workflows._sandbox_check import scan_file

        f = tmp_path / "bad.py"
        f.write_text("import random\nrandom.random()\n")
        violations = scan_file(f)
        assert any(v.rule == "forbidden-import" for v in violations)

    def test_lint_catches_datetime_now(self, tmp_path):
        from dibaso_workflows._sandbox_check import scan_file

        f = tmp_path / "bad.py"
        f.write_text("from datetime import datetime\nx = datetime.now()\n")
        violations = scan_file(f)
        assert any(v.rule == "forbidden-call" for v in violations)

    def test_lint_catches_open(self, tmp_path):
        from dibaso_workflows._sandbox_check import scan_file

        f = tmp_path / "bad.py"
        f.write_text("open('/tmp/x')\n")
        violations = scan_file(f)
        assert any(v.rule == "forbidden-builtin" for v in violations)
