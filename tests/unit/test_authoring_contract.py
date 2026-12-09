"""Plan 165 G0 — agent authoring contract + narrow tool boundary."""

from __future__ import annotations

import pytest
from dibaso_composition.authoring import (
    AuthoringIdentity,
    DraftWorkspace,
    DraftWorkspaceViolation,
    ToolBoundaryViolation,
    build_evidence,
)


def test_authoring_identity_must_be_agent() -> None:
    with pytest.raises(ValueError):
        AuthoringIdentity(principal_id="p1", principal_type="HUMAN")
    ident = AuthoringIdentity(principal_id="p1")
    assert ident.principal_type == "AGENT"


def test_workspace_confines_writes(tmp_path) -> None:
    ws = DraftWorkspace(tmp_path / "draft")
    ws.write_text("extension.manifest.json", "{}")
    ws.write_text("sql/0001_x.sql", "CREATE TABLE mdm.x(id uuid);")
    assert set(ws.list_files()) == {"extension.manifest.json", "sql/0001_x.sql"}


def test_workspace_rejects_parent_traversal(tmp_path) -> None:
    ws = DraftWorkspace(tmp_path / "draft")
    with pytest.raises(DraftWorkspaceViolation):
        ws.write_text("../escape.txt", "nope")
    with pytest.raises(DraftWorkspaceViolation):
        ws.write_text("a/../../escape.txt", "nope")


def test_workspace_rejects_absolute_paths(tmp_path) -> None:
    ws = DraftWorkspace(tmp_path / "draft")
    with pytest.raises(DraftWorkspaceViolation):
        ws.write_text("/etc/passwd", "nope")


def test_tool_boundary_allows_only_validation_commands() -> None:
    DraftWorkspace.assert_command_allowed("pytest")
    DraftWorkspace.assert_command_allowed("validate_manifest_schema")
    for forbidden in ("activate", "psql", "cosign", "curl", "git push"):
        with pytest.raises(ToolBoundaryViolation):
            DraftWorkspace.assert_command_allowed(forbidden)


def test_evidence_contains_required_fields(tmp_path) -> None:
    ws = DraftWorkspace(tmp_path / "draft")
    ws.write_text("extension.manifest.json", '{"extension_id":"x"}')
    ws.write_text("tests/cases.json", "{}")
    ident = AuthoringIdentity(
        principal_id="agent-007", model_alias="vllm-llama", provider_alias="vllm_remote"
    )
    ev = build_evidence(
        workspace=ws,
        identity=ident,
        prompt="add a notes field to customer",
        tool_list=["pytest", "validate_manifest_schema"],
        generated_tests=["tests/cases.json"],
        validation_outputs=[{"command": "pytest", "exit_code": 0}],
        known_limitations=["no migration backfill"],
    )
    d = ev.to_dict()
    assert d["prompt_hash"].startswith("sha256:")
    assert d["model_alias"] == "vllm-llama"
    assert d["provider_alias"] == "vllm_remote"
    assert d["tool_list"] == ["pytest", "validate_manifest_schema"]
    assert d["authoring_principal_id"] == "agent-007"
    # changed_files reflects on-disk content with checksums.
    assert "extension.manifest.json" in d["changed_files"]
    assert d["changed_files"]["extension.manifest.json"].startswith("sha256:")
    assert d["generated_tests"] == ["tests/cases.json"]
    assert d["known_limitations"] == ["no migration backfill"]
