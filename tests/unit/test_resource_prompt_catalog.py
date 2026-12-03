"""Unit tests for resource and prompt catalog generators."""

from __future__ import annotations

from pathlib import Path

import pytest

from scripts.skill_extractor.config import SwarmConfig
from scripts.skill_extractor.models import PromptCatalogEntry, ResourceCatalogEntry


def _make_config() -> SwarmConfig:
    return SwarmConfig(name="test", version="1.0.0", description="test")


# ── Resource catalog tests ──────────────────────────────────────────


class TestResourceCatalog:
    @pytest.fixture
    def real_entries(self) -> list[ResourceCatalogEntry]:
        """Generate resource catalog from real repo."""
        from scripts.skill_extractor.resource_catalog import generate_resource_catalog

        return generate_resource_catalog(Path.cwd(), _make_config())

    @pytest.mark.skipif(
        not (Path.cwd() / "ROADMAP.md").exists(),
        reason="Must run from repo root",
    )
    def test_roadmap_has_rank_1(self, real_entries):
        roadmap = [e for e in real_entries if e.resource_id == "ROADMAP.md"]
        assert len(roadmap) == 1
        assert roadmap[0].source_priority_rank == 1

    @pytest.mark.skipif(
        not (Path.cwd() / "docs" / "architecture").exists(),
        reason="Must run from repo root",
    )
    def test_architecture_docs_discovered(self, real_entries):
        arch = [e for e in real_entries if e.path.startswith("docs/architecture/")]
        assert len(arch) >= 5, f"Expected >= 5 arch docs, got {len(arch)}"
        assert all(e.resource_type == "doc" for e in arch)

    @pytest.mark.skipif(
        not (Path.cwd() / "examples").exists(),
        reason="Must run from repo root",
    )
    def test_extension_manifests_discovered(self, real_entries):
        manifests = [e for e in real_entries if e.resource_type == "manifest"]
        assert len(manifests) >= 1, f"Expected >= 1 manifest, got {len(manifests)}"

    @pytest.mark.skipif(
        not (Path.cwd() / "ROADMAP.md").exists(),
        reason="Must run from repo root",
    )
    def test_no_stale_resources(self, real_entries):
        stale = [
            e
            for e in real_entries
            if e.path.startswith("docs/_archive/") or e.path.startswith("_devel/archive/")
        ]
        assert len(stale) == 0, f"Found stale resources: {[e.path for e in stale]}"

    @pytest.mark.skipif(
        not (Path.cwd() / "ROADMAP.md").exists(),
        reason="Must run from repo root",
    )
    def test_at_least_10_resources(self, real_entries):
        assert len(real_entries) >= 10, f"Expected >= 10 resources, got {len(real_entries)}"


# ── Prompt catalog tests ────────────────────────────────────────────


class TestPromptCatalog:
    @pytest.fixture
    def real_entries(self) -> list[PromptCatalogEntry]:
        """Generate prompt catalog from real repo."""
        from scripts.skill_extractor.prompt_catalog import generate_prompt_catalog

        return generate_prompt_catalog(Path.cwd(), {"customer_search", "customer_create"})

    @pytest.mark.skipif(
        not (Path.cwd() / "docs" / "agents" / "examples").exists(),
        reason="Must run from repo root",
    )
    def test_all_six_prompts_discovered(self, real_entries):
        assert len(real_entries) >= 6, f"Expected >= 6 prompts, got {len(real_entries)}"

    @pytest.mark.skipif(
        not (Path.cwd() / "docs" / "agents" / "examples").exists(),
        reason="Must run from repo root",
    )
    def test_prompt_id_derived_from_filename(self, real_entries):
        ids = {e.prompt_id for e in real_entries}
        assert "add_customer_notes" in ids, f"Missing add_customer_notes in {ids}"
        # Should NOT have _prompt suffix
        assert not any(pid.endswith("_prompt") for pid in ids), f"Found _prompt suffix in {ids}"

    @pytest.mark.skipif(
        not (Path.cwd() / "docs" / "agents" / "examples").exists(),
        reason="Must run from repo root",
    )
    def test_workflow_scope_assigned(self, real_entries):
        add_notes = [e for e in real_entries if e.prompt_id == "add_customer_notes"]
        assert len(add_notes) == 1
        assert add_notes[0].workflow_scope == "extension_authoring"

    @pytest.mark.skipif(
        not (Path.cwd() / "docs" / "agents" / "examples").exists(),
        reason="Must run from repo root",
    )
    def test_stewardship_scope(self, real_entries):
        steward = [e for e in real_entries if e.prompt_id == "customer_master_data_stewardship"]
        assert len(steward) == 1
        assert steward[0].workflow_scope == "customer_stewardship"
