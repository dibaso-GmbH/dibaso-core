from __future__ import annotations

import json
from pathlib import Path

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.activator import build_plan
from dibaso_composition.registry import (
    bundle_registry_key,
    discover_bundles,
    discover_packages,
    package_registry_key,
)


def test_customer_master_data_bundle_discovery_is_versioned() -> None:
    bundles = discover_bundles()
    assert bundle_registry_key("customer-master-data-pack", "1.0.0") in bundles

    packages = discover_packages()
    assert package_registry_key("customer-notes", "1.0.0") in packages
    assert package_registry_key("customer-linkedin-profile", "1.0.0") in packages
    assert package_registry_key("party-bank-accounts", "1.0.0") in packages


def test_customer_master_data_bundle_plan_is_deterministic() -> None:
    plan = build_plan("customer-master-data-pack")
    assert plan.selected_extension_refs == [
        {"extension_id": "customer-notes", "version": "1.0.0"},
        {"extension_id": "customer-linkedin-profile", "version": "1.0.0"},
        {"extension_id": "party-bank-accounts", "version": "1.0.0"},
    ]
    assert plan.resolved_order == [
        "customer-notes",
        "customer-linkedin-profile",
        "party-bank-accounts",
    ]
    assert plan.snapshot.hash
    assert plan.requires_hitl is True
    assert plan.auto_promote_eligible is False
    assert plan.migration_plan["zero_downtime_eligible"] is True
    assert all(item["extension_version"] == "1.0.0" for item in plan.migration_plan["items"])


def test_composition_plan_has_no_hard_conflicts_for_builtin_bundle() -> None:
    plan = build_plan("customer-master-data-pack")
    assert [c for c in plan.hard_conflicts if c.severity == "ERROR"] == []


def test_bundle_validation_requires_version_pin(tmp_path: Path) -> None:
    extension_dir = tmp_path / "single_extension"
    extension_dir.mkdir(parents=True)
    (extension_dir / "extension.manifest.json").write_text(
        json.dumps(
            {
                "extension_id": "sample-extension",
                "version": "1.0.0",
                "kind": "field_extension",
                "description": "sample",
                "artifacts": {},
            }
        )
    )

    bundle_dir = tmp_path / "bundle"
    bundle_dir.mkdir(parents=True)
    (bundle_dir / "bundle.manifest.json").write_text(
        json.dumps(
            {
                "bundle_id": "sample-bundle",
                "version": "1.0.0",
                "description": "sample bundle",
                "extensions": [{"extension_id": "sample-extension"}],
            }
        )
    )

    with pytest.raises(AppError, match="COMP_ACTIVATION_ERROR"):
        build_plan("sample-bundle", examples_dir=str(tmp_path))


def test_discover_packages_rejects_duplicate_versioned_manifests(tmp_path: Path) -> None:
    for dirname in ("one", "two"):
        base = tmp_path / dirname
        base.mkdir(parents=True)
        (base / "extension.manifest.json").write_text(
            json.dumps(
                {
                    "extension_id": "duplicate-extension",
                    "version": "1.2.3",
                    "kind": "field_extension",
                    "description": dirname,
                    "artifacts": {},
                }
            )
        )

    with pytest.raises(AppError, match="COMP_DUPLICATE_MANIFEST"):
        discover_packages(tmp_path)


@pytest.mark.asyncio
async def test_plan_endpoint_keeps_the_specific_error_code(monkeypatch) -> None:
    from dibaso_composition import api

    def _fail(*_args):
        raise AppError("COMP_ACTIVATION_ERROR", meta={"detail": "bad bundle"})

    monkeypatch.setattr(api, "build_plan", _fail)
    with pytest.raises(AppError) as exc:
        await api.plan_bundle(api.PlanRequest(bundle_id="x"), None)
    assert exc.value.code == "COMP_ACTIVATION_ERROR"
