"""Plan 165 A5 — every example capsule manifest validates against the schema.

The package contract (`libs/dibaso_composition/schema/extension.manifest.schema.json`)
is authoritative. Every `examples/**/extension.manifest.json` MUST validate
against it, and every declared migration's checksum MUST match the SQL file on
disk. This freezes the capsule contract so an AI-authored or hand-edited
manifest that drifts from the schema fails in CI, not at activation time.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from dibaso_composition.validator import validate_manifest_dict

_REPO_ROOT = Path(__file__).resolve().parents[2]
_EXAMPLES_ROOT = _REPO_ROOT / "examples"


def _manifests() -> list[Path]:
    return sorted(_EXAMPLES_ROOT.glob("**/extension.manifest.json"))


def test_at_least_one_example_manifest_exists() -> None:
    assert _manifests(), "no example extension manifests found"


@pytest.mark.parametrize(
    "manifest_path",
    _manifests(),
    ids=lambda p: p.parent.name if isinstance(p, Path) else str(p),
)
def test_manifest_validates_against_schema(manifest_path: Path) -> None:
    raw = json.loads(manifest_path.read_text("utf-8"))
    errors = validate_manifest_dict(raw)
    assert not errors, f"{manifest_path} fails schema:\n" + "\n".join(errors)


@pytest.mark.parametrize(
    "manifest_path",
    _manifests(),
    ids=lambda p: p.parent.name if isinstance(p, Path) else str(p),
)
def test_migration_checksums_match_sql_files(manifest_path: Path) -> None:
    raw = json.loads(manifest_path.read_text("utf-8"))
    migrations = (raw.get("artifacts") or {}).get("migrations") or []
    for mig in migrations:
        sql_path = manifest_path.parent / mig["path"]
        assert sql_path.is_file(), f"{manifest_path}: missing {mig['path']}"
        actual = f"sha256:{hashlib.sha256(sql_path.read_bytes()).hexdigest()}"
        assert mig["checksum"] == actual, (
            f"{manifest_path}: checksum drift for {mig['id']}"
        )
