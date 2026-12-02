#!/.venv/bin/python3
"""Verify skill registry freshness — regenerate and diff against checked-in catalogs.

Exit 0 if registry is up to date, exit 1 if drift or validation errors detected.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import yaml


def _find_repo_root() -> Path:
    """Walk up from CWD to find the repo root."""
    candidate = Path.cwd()
    while candidate != candidate.parent:
        if (candidate / "pyproject.toml").exists() and (candidate / "Cargo.toml").exists():
            return candidate
        candidate = candidate.parent
    return Path.cwd()


# Catalog files to compare (YAML — parsed comparison to avoid whitespace diffs).
_CATALOG_FILES = [
    "component_catalog.yaml",
    "resource_catalog.yaml",
    "prompt_catalog.yaml",
    "source_map.yaml",
]

# Valid enum values for validation.
_VALID_SCOPES = {
    "public_framework",
    "public_example",
    "public_contract",
    "public_mock",
    "external_proprietary",
    "planned_only",
}
_VALID_STATUSES = {
    "implemented",
    "partially_implemented",
    "planned",
    "missing",
    "deprecated",
}


def _load_yaml(path: Path) -> list | dict | None:
    if not path.exists():
        return None
    with open(path) as fh:
        return yaml.safe_load(fh)


def _normalize_for_comparison(data: list | dict | None, filename: str) -> list | dict | None:
    """Strip volatile fields (timestamps) before comparison."""
    if data is None:
        return None
    if filename == "source_map.yaml" and isinstance(data, list):
        return [{k: v for k, v in entry.items() if k != "extraction_timestamp"} for entry in data]
    return data


def _compare_catalogs(checked_in_dir: Path, fresh_dir: Path) -> list[str]:
    """Compare YAML catalogs parsed content. Return list of drift messages."""
    diffs: list[str] = []
    for name in _CATALOG_FILES:
        checked_in = _normalize_for_comparison(_load_yaml(checked_in_dir / name), name)
        fresh = _normalize_for_comparison(_load_yaml(fresh_dir / name), name)
        if checked_in is None and fresh is None:
            continue
        if checked_in is None:
            diffs.append(f"  {name}: missing from checked-in (new file)")
            continue
        if fresh is None:
            diffs.append(f"  {name}: missing from fresh generation")
            continue
        if checked_in != fresh:
            # Count entry-level diffs
            if isinstance(checked_in, list) and isinstance(fresh, list):
                n_checked = len(checked_in)
                n_fresh = len(fresh)
                diffs.append(
                    f"  {name}: content differs ({n_checked} checked-in vs {n_fresh} fresh entries)"
                )
            else:
                diffs.append(f"  {name}: content differs")
    return diffs


def _validate_component_catalog(catalog: list[dict]) -> list[str]:
    """Validate component catalog entries."""
    errors: list[str] = []
    seen_ids: set[str] = set()
    for entry in catalog:
        cid = entry.get("component_id", "")
        if cid in seen_ids:
            errors.append(f"  Duplicate component_id: {cid}")
        seen_ids.add(cid)

        scope = entry.get("implementation_scope", "")
        if scope not in _VALID_SCOPES:
            errors.append(f"  Invalid scope '{scope}' for component {cid}")

        status = entry.get("implementation_status", "")
        if status not in _VALID_STATUSES:
            errors.append(f"  Invalid status '{status}' for component {cid}")
    return errors


def _validate_resource_catalog(catalog: list[dict]) -> list[str]:
    """Validate resource catalog entries."""
    errors: list[str] = []
    seen_ids: set[str] = set()
    for entry in catalog:
        rid = entry.get("resource_id", "")
        if rid in seen_ids:
            errors.append(f"  Duplicate resource_id: {rid}")
        seen_ids.add(rid)
        path = entry.get("path", "")
        if (path.startswith("docs/_archive/") or path.startswith("_devel/archive/")) and entry.get(
            "implementation_status"
        ) == "implemented":
            errors.append(f"  Archive resource marked as implemented: {rid}")
    return errors


def _validate_prompt_catalog(catalog: list[dict]) -> list[str]:
    """Validate prompt catalog entries."""
    errors: list[str] = []
    seen_ids: set[str] = set()
    for entry in catalog:
        pid = entry.get("prompt_id", "")
        if pid in seen_ids:
            errors.append(f"  Duplicate prompt_id: {pid}")
        seen_ids.add(pid)
    return errors


def main() -> int:
    repo_root = _find_repo_root()
    checked_in_dir = repo_root / "scripts" / "skill_extractor" / "extracted_skills"

    if not checked_in_dir.is_dir():
        print("Error: checked-in catalog directory not found", file=sys.stderr)
        return 1

    # Regenerate to temp directory
    print("Regenerating catalogs to temp directory...")
    with tempfile.TemporaryDirectory() as tmp:
        import subprocess

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "scripts.skill_extractor",
                "--catalogs",
                "all",
                "--output-dir",
                tmp,
            ],
            cwd=repo_root,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"Error: pipeline failed:\n{result.stderr}", file=sys.stderr)
            return 1

        # Compare catalogs
        diffs = _compare_catalogs(checked_in_dir, Path(tmp))

    # Validate checked-in catalogs
    validation_errors: list[str] = []

    comp_data = _load_yaml(checked_in_dir / "component_catalog.yaml")
    if isinstance(comp_data, list):
        validation_errors.extend(_validate_component_catalog(comp_data))

    res_data = _load_yaml(checked_in_dir / "resource_catalog.yaml")
    if isinstance(res_data, list):
        validation_errors.extend(_validate_resource_catalog(res_data))

    prompt_data = _load_yaml(checked_in_dir / "prompt_catalog.yaml")
    if isinstance(prompt_data, list):
        validation_errors.extend(_validate_prompt_catalog(prompt_data))

    # Report
    has_errors = bool(diffs or validation_errors)

    if diffs:
        print(f"\nDrift detected ({len(diffs)} file(s)):")
        for d in diffs:
            print(d)
        print("\nRun 'make registry-generate' to update catalogs.")

    if validation_errors:
        print(f"\nValidation errors ({len(validation_errors)}):")
        for e in validation_errors:
            print(e)

    if not has_errors:
        print("Registry is up to date.")
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
