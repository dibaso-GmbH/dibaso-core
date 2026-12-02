"""A0 unit tests — canonical task-input envelope (FIT-GAP-03)."""

from __future__ import annotations

from dibaso_workflows.contracts.engine import (
    TASK_INPUT_ENVELOPE_KEYS,
    build_task_input_envelope,
)


def test_envelope_has_canonical_keys():
    env = build_task_input_envelope(
        task_kind="system_step",
        mapping={"purpose": "extension.static_admission"},
        run_input={"capsule_digest": "sha256:abc"},
        upstream={"prev": {"verdict": "ALLOW"}},
    )
    assert set(env.keys()) == set(TASK_INPUT_ENVELOPE_KEYS)
    assert env["task_kind"] == "system_step"
    assert env["mapping"]["purpose"] == "extension.static_admission"
    assert env["run_input"]["capsule_digest"] == "sha256:abc"
    assert env["upstream"]["prev"]["verdict"] == "ALLOW"


def test_envelope_defaults_are_empty_dicts():
    env = build_task_input_envelope(task_kind="ai_step")
    assert env == {
        "task_kind": "ai_step",
        "mapping": {},
        "run_input": {},
        "upstream": {},
    }


def test_envelope_copies_inputs_defensively():
    mapping = {"purpose": "x"}
    env = build_task_input_envelope(task_kind="system_step", mapping=mapping)
    env["mapping"]["purpose"] = "tampered"
    assert mapping["purpose"] == "x"  # source not mutated


def test_root_and_downstream_envelopes_have_identical_shape():
    root = build_task_input_envelope(
        task_kind="system_step", mapping={"purpose": "a"}, run_input={"k": 1}
    )
    downstream = build_task_input_envelope(
        task_kind="system_step",
        mapping={"purpose": "b"},
        run_input={"k": 1},
        upstream={"a": {"ok": True}},
    )
    assert set(root.keys()) == set(downstream.keys())
