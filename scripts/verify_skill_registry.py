#!/.venv/bin/python3
"""Regenerate the skill registry into a temp dir; exit 1 on drift from or invalid entries in the checked-in catalogs."""

import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
CHECKED_IN = REPO_ROOT / "scripts" / "skill_extractor" / "extracted_skills"
ID_KEYS = {
    "component_catalog.yaml": "component_id",
    "resource_catalog.yaml": "resource_id",
    "prompt_catalog.yaml": "prompt_id",
    "source_map.yaml": None,
}
COMPONENT_ENUMS = [
    (
        "implementation_scope",
        "scope",
        {
            "public_framework",
            "public_example",
            "public_contract",
            "public_mock",
            "external_proprietary",
            "planned_only",
        },
    ),
    (
        "implementation_status",
        "status",
        {"implemented", "partially_implemented", "planned", "missing", "deprecated"},
    ),
]


def _load(path: Path) -> list | dict | None:
    """Parsed YAML without the volatile source_map timestamps."""
    data = yaml.safe_load(path.read_text()) if path.exists() else None
    if path.name == "source_map.yaml" and isinstance(data, list):
        return [{k: v for k, v in e.items() if k != "extraction_timestamp"} for e in data]
    return data


def _drift(fresh_dir: Path) -> list[str]:
    diffs = []
    for name in ID_KEYS:
        checked_in, fresh = _load(CHECKED_IN / name), _load(fresh_dir / name)
        if checked_in == fresh:
            continue
        if checked_in is None:
            diffs.append(f"  {name}: missing from checked-in (new file)")
        elif fresh is None:
            diffs.append(f"  {name}: missing from fresh generation")
        elif isinstance(checked_in, list) and isinstance(fresh, list):
            diffs.append(
                f"  {name}: content differs ({len(checked_in)} checked-in vs {len(fresh)} fresh entries)"
            )
        else:
            diffs.append(f"  {name}: content differs")
    return diffs


def _invalid() -> list[str]:
    errors = []
    for name, id_key in ID_KEYS.items():
        data = _load(CHECKED_IN / name)
        if not id_key or not isinstance(data, list):
            continue
        seen = set()
        for entry in data:
            eid = entry.get(id_key, "")
            if eid in seen:
                errors.append(f"  Duplicate {id_key}: {eid}")
            seen.add(eid)
            for field, label, valid in COMPONENT_ENUMS if id_key == "component_id" else []:
                if entry.get(field, "") not in valid:
                    errors.append(f"  Invalid {label} '{entry.get(field, '')}' for component {eid}")
    return errors


def main() -> int:
    print("Regenerating catalogs to temp directory...")
    with tempfile.TemporaryDirectory() as tmp:
        result = subprocess.run(
            [sys.executable, "-m", "scripts.skill_extractor", "--output-dir", tmp],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            print(f"Error: pipeline failed:\n{result.stderr}", file=sys.stderr)
            return 1
        diffs = _drift(Path(tmp))
    errors = _invalid()
    if diffs:
        print(f"\nDrift detected ({len(diffs)} file(s)):", *diffs, sep="\n")
        print("\nRun 'make registry-generate' to update catalogs.")
    if errors:
        print(f"\nValidation errors ({len(errors)}):", *errors, sep="\n")
    if diffs or errors:
        return 1
    print("Registry is up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
