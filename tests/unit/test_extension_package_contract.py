"""Plan 160 E0 — package contract (manifest schema + dependency edges)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.manifest import load_extension_manifest
from dibaso_composition.models import CapabilityDecl, DependencyEdge, ExtensionPackage
from dibaso_composition.package_resolver import resolve_dependencies
from dibaso_composition.validator import validate_manifest_dict

_VALID = {
    "extension_id": "customer-notes",
    "version": "1.0.0",
    "framework_version_range": ">=0.10,<0.99",
    "kind": "field_extension",
    "capabilities": ["metadata.patch"],
    "artifacts": {"i18n": {"namespace_prefixes": ["customer_notes."]}},
    "security": {"posture": "sandboxed"},
}


def _pkg(eid: str, version: str, **kw) -> ExtensionPackage:
    return ExtensionPackage(
        extension_id=eid, version=version, kind="field_extension", description="", **kw
    )


def test_valid_manifest_passes_schema() -> None:
    assert validate_manifest_dict(_VALID) == []


def test_missing_required_keys_fail_schema() -> None:
    bad = {"extension_id": "x", "version": "1.0.0"}
    errors = validate_manifest_dict(bad)
    assert errors


def test_bad_version_pattern_fails_schema() -> None:
    bad = dict(_VALID, version="1.0")
    errors = validate_manifest_dict(bad)
    assert any("version" in e for e in errors)


def test_manifest_loader_parses_dependency_edges(tmp_path: Path) -> None:
    manifest = dict(
        _VALID,
        extension_id="customer-linkedin-profile",
        depends=[{"target": "customer-core", "version": "^1.0"}],
        after=["customer-notes"],
        provides=[{"id": "customer.enrichment.linkedin", "version": "1.0.0"}],
    )
    p = tmp_path / "extension.manifest.json"
    p.write_text(json.dumps(manifest), "utf-8")
    pkg = load_extension_manifest(p)
    assert pkg.depends == (DependencyEdge(target="customer-core", version="^1.0", kind="depends"),)
    assert pkg.provides == (CapabilityDecl(id="customer.enrichment.linkedin", version="1.0.0"),)


def test_conflicts_with_normalised_into_conflict_edges(tmp_path: Path) -> None:
    manifest = dict(_VALID, conflicts_with=["legacy-notes"])
    p = tmp_path / "extension.manifest.json"
    p.write_text(json.dumps(manifest), "utf-8")
    pkg = load_extension_manifest(p)
    assert pkg.conflicts == (DependencyEdge(target="legacy-notes", kind="conflicts"),)


def test_standalone_package_resolves_alone() -> None:
    pkg = _pkg("customer-notes", "1.0.0")
    result = resolve_dependencies([pkg])
    assert result.missing == ()
    assert result.selected == ("customer-notes@1.0.0",)


def test_stacked_package_resolves_through_depends() -> None:
    base = _pkg("customer-core", "1.2.0")
    field_ext = _pkg(
        "customer-notes",
        "1.0.0",
        depends=(DependencyEdge(target="customer-core", version="^1.0"),),
    )
    result = resolve_dependencies([base, field_ext])
    assert result.missing == ()


def test_capability_provides_satisfies_depends() -> None:
    provider = _pkg(
        "linkedin-pack",
        "2.0.0",
        provides=(CapabilityDecl(id="customer.enrichment", version="2.0.0"),),
    )
    consumer = _pkg(
        "crm", "1.0.0", depends=(DependencyEdge(target="customer.enrichment", version=">=2,<3"),)
    )
    result = resolve_dependencies([provider, consumer])
    assert result.missing == ()


def test_missing_hard_dependency_reported() -> None:
    field_ext = _pkg(
        "customer-notes", "1.0.0", depends=(DependencyEdge(target="customer-core", version="^1.0"),)
    )
    result = resolve_dependencies([field_ext])
    assert "customer-core" in result.missing


def test_conflict_edge_blocks_activation() -> None:
    a = _pkg("a", "1.0.0", conflicts=(DependencyEdge(target="b", kind="conflicts"),))
    b = _pkg("b", "1.0.0")
    with pytest.raises(AppError) as exc:
        resolve_dependencies([a, b])
    assert exc.value.code == "EXT_CONFLICT"


def test_breaks_edge_blocks_activation() -> None:
    a = _pkg("a", "1.0.0", breaks=(DependencyEdge(target="b", version="<2.0", kind="breaks"),))
    b = _pkg("b", "1.0.0")
    with pytest.raises(AppError) as exc:
        resolve_dependencies([a, b])
    assert exc.value.code == "EXT_BREAKS"
