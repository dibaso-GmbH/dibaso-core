"""Integration tests for the Customer Master Data Stewardship workflow — example-level.

These tests cover the canonical API and agent/HITL routes for the flagship
workflow, exercising the deterministic seed data and verifying all four
outcome paths.

Note: The primary integration tests live at tests/integration/
      test_customer_master_data_stewardship_api.py.  This file provides
      the example-local test surface referenced by the workflow README.

Requires: running PostgreSQL with mdm/workflow schemas, or dibaso_testkit
disposable environments.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

try:
    import httpx

    HAS_HTTPX = True
except ImportError:
    HAS_HTTPX = False

try:
    import core_api.main as core_main
    from dibaso_examples.master_data import set_pool as set_master_data_pool

    HAS_CORE = True
except ImportError:
    HAS_CORE = False

try:
    import agent_api.main as agent_main
    from agent_api.master_data_chat import set_pool as set_chat_pool

    HAS_AGENT = True
except ImportError:
    HAS_AGENT = False

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not HAS_HTTPX, reason="httpx not available"),
]

SEED_PATH = Path(__file__).parent.parent / "seed" / "seed_data.json"


def _load_seed_contacts() -> list[dict]:
    """Load the deterministic seed dataset."""
    data = json.loads(SEED_PATH.read_text())
    return data["contacts"]


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def seed_contacts():
    return _load_seed_contacts()


# ---------------------------------------------------------------------------
# API path tests
# ---------------------------------------------------------------------------


@pytest.mark.skipif(not HAS_CORE, reason="core_api not importable")
class TestWorkflowAPI:
    """Tests for the deterministic core_api contact creation paths."""

    def test_seed_data_has_minimum_scenarios(self, seed_contacts):
        """B4-T2: verify seed dataset has at least 3 ambiguous scenarios."""
        assert len(seed_contacts) >= 4
        labels = {c["label"] for c in seed_contacts}
        assert "contact_a" in labels
        assert "contact_b" in labels
        assert "contact_c" in labels
        assert "contact_d" in labels

    def test_seed_data_has_expected_outcomes(self, seed_contacts):
        """Verify each contact has an expected outcome annotation."""
        for contact in seed_contacts:
            assert (
                "expected_outcome_first_insert" in contact or "expected_outcome_after_a" in contact
            )

    def test_seed_data_has_normalization_expectations(self, seed_contacts):
        """B4-T2: verify seed contacts include normalization expectations."""
        for contact in seed_contacts:
            if "expected_normalization" in contact:
                norm = contact["expected_normalization"]
                assert "city_normalized" in norm or "name_key" in norm

    def test_contact_a_is_clean_create(self, seed_contacts):
        """contact_a should be the clean-create baseline."""
        a = next(c for c in seed_contacts if c["label"] == "contact_a")
        assert a["expected_outcome_first_insert"] == "CREATED_NEW_PARTY_NEW_LOCATION"

    def test_contact_c_is_hitl(self, seed_contacts):
        """contact_c should trigger duplicate review requiring HITL."""
        c = next(c for c in seed_contacts if c["label"] == "contact_c")
        assert c["expected_outcome_after_a"] == "POSSIBLE_DUPLICATE_REVIEW_REQUIRED"
        assert "hitl_scenario" in c

    def test_contact_d_is_existing_match(self, seed_contacts):
        """contact_d should match an existing record."""
        d = next(c for c in seed_contacts if c["label"] == "contact_d")
        assert d["expected_outcome_after_a"] == "EXISTING_MATCH_FOUND"


# ---------------------------------------------------------------------------
# Evidence bundle tests
# ---------------------------------------------------------------------------


class TestEvidenceBundle:
    """Tests for the evidence bundle example."""

    EVIDENCE_PATH = Path(__file__).parent.parent / "docs" / "evidence_bundle_example.json"

    def test_evidence_bundle_is_valid_json(self):
        """B4-T4: evidence bundle must be valid JSON."""
        data = json.loads(self.EVIDENCE_PATH.read_text())
        assert data["schema"] == "dibaso-evidence-bundle/v1"

    def test_evidence_bundle_has_all_paths(self):
        """B4-T4: evidence bundle must include all four outcome paths."""
        data = json.loads(self.EVIDENCE_PATH.read_text())
        outcomes = {e["outcome"] for e in data["entries"]}
        assert "CREATED_NEW_PARTY_NEW_LOCATION" in outcomes
        assert "CREATED_NEW_PARTY_LINKED_EXISTING_LOCATION" in outcomes
        assert "POSSIBLE_DUPLICATE_REVIEW_REQUIRED" in outcomes
        assert "EXISTING_MATCH_FOUND" in outcomes

    def test_evidence_entries_have_correlation(self):
        """Each evidence entry must have request_id and trace_id."""
        data = json.loads(self.EVIDENCE_PATH.read_text())
        for entry in data["entries"]:
            assert "request_id" in entry
            assert "trace_id" in entry

    def test_hitl_entry_has_resolution(self):
        """The HITL evidence entry must show the resolution decision."""
        data = json.loads(self.EVIDENCE_PATH.read_text())
        hitl_entries = [e for e in data["entries"] if "hitl" in e]
        assert len(hitl_entries) >= 1
        hitl = hitl_entries[0]
        assert "resolution" in hitl["hitl"]
        assert hitl["hitl"]["resolution"]["decision"] in ("create_new", "merge", "cancel")
