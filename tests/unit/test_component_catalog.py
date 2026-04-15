"""Unit tests for the component catalog generator."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from scripts.skill_extractor.component_catalog import (
    _read_readme_purpose,
    _determine_phase,
    _determine_scope,
    _determine_status,
    _validation_command,
    generate_component_catalog,
)
from scripts.skill_extractor.config import SwarmConfig
from scripts.skill_extractor.models import ComponentInfo, RepoMap


def _make_comp(name: str, kind: str, **kwargs) -> ComponentInfo:
    return ComponentInfo(
        name=name,
        path=f"{kind}s/{name}" if kind != "infra" else f"infra/{name}",
        kind=kind,
        has_readme=kwargs.get("has_readme", False),
        has_agent_checklist=kwargs.get("has_agent_checklist", False),
        has_source=kwargs.get("has_source", False),
        source_files=kwargs.get("source_files", []),
    )


def _make_repo_map(components: list[ComponentInfo]) -> RepoMap:
    return RepoMap(
        git_head="abc123",
        components=components,
        phase_status={"phase_0": "signed_off", "phase_1": "signed_off"},
    )


def _make_config() -> SwarmConfig:
    return SwarmConfig(name="test", version="1.0.0", description="test")


class TestReadmePurpose:
    def test_extracts_first_paragraph(self, tmp_path):
        readme = tmp_path / "README.md"
        readme.write_text("# My Lib\n\nDoes stuff.\n\nMore details here.\n")
        assert _read_readme_purpose(readme) == "Does stuff."

    def test_empty_readme(self, tmp_path):
        readme = tmp_path / "README.md"
        readme.write_text("# My Lib\n\n")
        assert _read_readme_purpose(readme) == ""

    def test_missing_readme(self, tmp_path):
        assert _read_readme_purpose(tmp_path / "README.md") == ""


class TestDetermineScope:
    def test_scaffold_app_is_public_contract(self):
        comp = _make_comp("enterprise_core_gateway", "app")
        assert _determine_scope(comp) == "public_contract"

    def test_edge_gateway_is_public_contract(self):
        comp = _make_comp("edge_gateway", "app")
        assert _determine_scope(comp) == "public_contract"

    def test_testkit_is_public_mock(self):
        comp = _make_comp("dibaso_testkit", "lib")
        assert _determine_scope(comp) == "public_mock"

    def test_example_is_public_example(self):
        comp = _make_comp("customer_notes_extension", "example")
        assert _determine_scope(comp) == "public_example"

    def test_regular_app_is_public_framework(self):
        comp = _make_comp("core_api", "app")
        assert _determine_scope(comp) == "public_framework"


class TestDetermineStatus:
    def test_scaffold_is_planned(self):
        comp = _make_comp("enterprise_core_gateway", "app")
        assert _determine_status(comp) == "planned"

    def test_with_source_is_implemented(self):
        comp = _make_comp("core_api", "app", has_source=True)
        assert _determine_status(comp) == "implemented"

    def test_readme_only_is_planned(self):
        comp = _make_comp("some_lib", "lib", has_readme=True, has_source=False)
        assert _determine_status(comp) == "planned"

    def test_nothing_is_missing(self):
        comp = _make_comp("ghost", "lib")
        assert _determine_status(comp) == "missing"


class TestDeterminePhase:
    def test_core_api_is_phase_1(self):
        comp = _make_comp("core_api", "app")
        assert _determine_phase(comp) == "phase_1"

    def test_composition_is_phase_2(self):
        comp = _make_comp("dibaso_composition", "lib")
        assert _determine_phase(comp) == "phase_2"

    def test_infra_defaults_to_phase_0(self):
        comp = _make_comp("postgres", "infra")
        assert _determine_phase(comp) == "phase_0"


class TestValidationCommand:
    def test_app_gets_pytest(self):
        comp = _make_comp("core_api", "app")
        assert "pytest" in _validation_command(comp)
        assert "core_api" in _validation_command(comp)

    def test_package_gets_pnpm(self):
        comp = _make_comp("dibaso-grid", "package")
        assert "pnpm" in _validation_command(comp)

    def test_crate_gets_cargo(self):
        comp = _make_comp("dibaso_rust_core", "crate")
        assert "cargo" in _validation_command(comp)

    def test_example_is_empty(self):
        comp = _make_comp("customer_notes", "example")
        assert _validation_command(comp) == ""


class TestAllComponentKinds:
    def test_six_types_discovered(self, tmp_path):
        components = [
            _make_comp("core_api", "app", has_source=True),
            _make_comp("dibaso_common", "lib", has_source=True),
            _make_comp("dibaso-grid", "package", has_source=True),
            _make_comp("dibaso_rust_core", "crate", has_source=True),
            _make_comp("customer_notes", "example", has_source=True),
            _make_comp("postgres", "infra", has_source=True),
        ]
        repo_map = _make_repo_map(components)
        config = _make_config()
        entries = generate_component_catalog(repo_map, config, tmp_path)
        assert len(entries) == 6
        types = {e.component_type for e in entries}
        assert types == {"app", "lib", "package", "crate", "example", "infra"}


class TestRealRepo:
    @pytest.mark.skipif(
        not (Path.cwd() / "pyproject.toml").exists(),
        reason="Must run from repo root",
    )
    def test_real_repo_generates_at_least_15_components(self):
        from scripts.skill_extractor.preflight import run_preflight

        repo_root = Path.cwd()
        repo_map = run_preflight(repo_root)
        config = _make_config()
        entries = generate_component_catalog(repo_map, config, repo_root)
        assert len(entries) >= 15, f"Expected >= 15 components, got {len(entries)}"
