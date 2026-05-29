"""Unit tests for preview required-mode gating + evidence (plan 165 G2)."""

from __future__ import annotations

from dibaso_composition.preview import (
    PreviewEvidence,
    ScenarioResult,
    evaluate_required_mode,
)
from dibaso_composition.preview.contract import FAILED, PASSED, SKIPPED


def test_selected_extension_skip_is_required_failure():
    results = [
        ScenarioResult("s1", "party-bank-accounts", SKIPPED),
    ]
    failures = evaluate_required_mode(["party-bank-accounts"], results)
    assert failures
    assert "party-bank-accounts:s1" in failures[0]
    assert "SKIPPED" in failures[0]


def test_selected_extension_fail_is_required_failure():
    results = [ScenarioResult("s1", "party-bank-accounts", FAILED)]
    failures = evaluate_required_mode(["party-bank-accounts"], results)
    assert failures


def test_selected_extension_pass_is_clean():
    results = [ScenarioResult("s1", "party-bank-accounts", PASSED)]
    failures = evaluate_required_mode(["party-bank-accounts"], results)
    assert failures == []


def test_non_selected_extension_skip_is_allowed():
    results = [
        ScenarioResult("s1", "party-bank-accounts", PASSED),
        ScenarioResult("s2", "customer-notes", SKIPPED),
    ]
    failures = evaluate_required_mode(["party-bank-accounts"], results)
    assert failures == []


def test_selected_extension_with_no_scenarios_fails():
    failures = evaluate_required_mode(["party-bank-accounts"], [])
    assert failures
    assert "no e2e scenarios executed" in failures[0]


def test_evidence_to_dict_roundtrip():
    ev = PreviewEvidence(
        run_id="abc",
        schema_name="preview_abc",
        tenant_id="t",
        snapshot_id="snap",
        activated_extensions=["party-bank-accounts"],
        scenario_results=[ScenarioResult("s1", "party-bank-accounts", PASSED).to_dict()],
        conformance={"i18n": True},
        row_counts={"mdm.party": 3},
        events=[{"event": "provision"}],
        passed=True,
        failures=[],
    )
    d = ev.to_dict()
    assert d["passed"] is True
    assert d["row_counts"]["mdm.party"] == 3
    assert d["scenario_results"][0]["status"] == PASSED
    assert d["snapshot_id"] == "snap"
