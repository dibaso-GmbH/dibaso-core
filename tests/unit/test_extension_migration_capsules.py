"""Plan 160 E2b — migration capsule loader tests."""

from __future__ import annotations

from pathlib import Path

import pytest
from dibaso_common.errors import AppError
from dibaso_composition.migration_capsule import load_migration_capsules
from dibaso_composition.migration_graph import (
    MigrationNode,
    order_across_packages,
    order_within_package,
)
from dibaso_composition.models import ExtensionPackage
from dibaso_composition.signing import text_checksum


def _write(tmp_path: Path, name: str, sql: str) -> str:
    d = tmp_path / "sql"
    d.mkdir(exist_ok=True)
    (d / name).write_text(sql)
    return f"sql/{name}"


def _package(tmp_path: Path, migrations: list[dict]) -> ExtensionPackage:
    return ExtensionPackage(
        extension_id="ext.test",
        version="1.0.0",
        kind="field_extension",
        description="",
        artifacts={"migrations": migrations},
        root_dir=str(tmp_path),
    )


def test_capsule_classifies_additive_migration(tmp_path: Path) -> None:
    rel = _write(
        tmp_path, "0001_add.sql", "ALTER TABLE mdm.customer_profile_ext ADD COLUMN notes text;"
    )
    pkg = _package(tmp_path, [{"id": "0001", "path": rel, "phase": "expand"}])
    nodes = load_migration_capsules(pkg, framework_objects={"mdm.customer"})
    assert len(nodes) == 1
    assert nodes[0].classification == "ADDITIVE_SAFE"
    assert nodes[0].owns == ("mdm.customer_profile_ext",)


def test_capsule_checksum_drift_raises(tmp_path: Path) -> None:
    rel = _write(tmp_path, "0001_add.sql", "ALTER TABLE mdm.ext ADD COLUMN x text;")
    pkg = _package(tmp_path, [{"id": "0001", "path": rel, "checksum": "sha256:deadbeef"}])
    with pytest.raises(AppError) as exc:
        load_migration_capsules(pkg)
    assert exc.value.code == "EXT_MIGRATION_DRIFT"


def test_capsule_matching_checksum_passes(tmp_path: Path) -> None:
    sql = "ALTER TABLE mdm.ext ADD COLUMN x text;"
    rel = _write(tmp_path, "0001_add.sql", sql)
    pkg = _package(tmp_path, [{"id": "0001", "path": rel, "checksum": text_checksum(sql)}])
    nodes = load_migration_capsules(pkg)
    assert nodes[0].checksum == text_checksum(sql)


def test_capsule_forbidden_framework_mutation_raises(tmp_path: Path) -> None:
    rel = _write(tmp_path, "0001_bad.sql", "ALTER TABLE mdm.customer ADD COLUMN sneaky text;")
    pkg = _package(tmp_path, [{"id": "0001", "path": rel}])
    with pytest.raises(AppError) as exc:
        load_migration_capsules(pkg, framework_objects={"mdm.customer"})
    assert exc.value.code == "EXT_MIGRATION_FORBIDDEN_REF"


def test_capsule_missing_file_raises(tmp_path: Path) -> None:
    pkg = _package(tmp_path, [{"id": "0001", "path": "sql/nope.sql"}])
    with pytest.raises(AppError) as exc:
        load_migration_capsules(pkg)
    assert exc.value.code == "EXT_MIGRATION_FORBIDDEN_REF"


def test_legacy_sql_migration_field_supported(tmp_path: Path) -> None:
    rel = _write(tmp_path, "legacy.sql", "CREATE TABLE mdm.thing (id uuid PRIMARY KEY);")
    pkg = ExtensionPackage(
        extension_id="ext.legacy",
        version="1.0.0",
        kind="field_extension",
        description="",
        artifacts={"sql_migration": rel},
        root_dir=str(tmp_path),
    )
    nodes = load_migration_capsules(pkg)
    assert len(nodes) == 1
    assert nodes[0].classification == "ADDITIVE_SAFE"


def test_intra_package_order_is_phase_then_id() -> None:
    nodes = [
        MigrationNode("e", "1", "0003", "p", phase="contract"),
        MigrationNode("e", "1", "0001", "p", phase="expand"),
        MigrationNode("e", "1", "0002", "p", phase="migrate"),
    ]
    ordered = order_within_package(nodes)
    assert [n.id for n in ordered] == ["0001", "0002", "0003"]


def test_cross_package_order_respects_pre_depends() -> None:
    pkg_nodes = {
        "b": [MigrationNode("b", "1", "b1", "p")],
        "a": [MigrationNode("a", "1", "a1", "p")],
    }
    ordered = order_across_packages(pkg_nodes, pre_depends={"b": ["a"]})
    assert [n.extension_id for n in ordered] == ["a", "b"]


def test_cross_package_cycle_raises() -> None:
    pkg_nodes = {
        "a": [MigrationNode("a", "1", "a1", "p")],
        "b": [MigrationNode("b", "1", "b1", "p")],
    }
    with pytest.raises(AppError) as exc:
        order_across_packages(pkg_nodes, pre_depends={"a": ["b"], "b": ["a"]})
    assert exc.value.code == "EXT_CONFLICT"
