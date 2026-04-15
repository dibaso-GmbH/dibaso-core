#!/.venv/bin/python3
"""Create a clean release zip for dibaso-framework.

Usage:
    .venv/bin/python3 scripts/package_release.py --src . --output /tmp/dibaso-framework-vX.Y.zip --manifest dist/artifact-manifest.json

The generated ``artifact-manifest.json`` is injected into the ZIP archive at
the root and optionally written to a separate path on disk.

Exclusion logic uses **path-segment matching** (not glob patterns) so that
banned directories like ``node_modules`` or ``.git`` are rejected at any
nesting depth — not only at the repository root.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import zipfile

from _release_common import BANNED_SEGMENTS, is_banned


def iter_files(src: Path, output: Path):
    """Yield (absolute_path, posix_rel_path) for every file to include."""
    for path in src.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(src).as_posix()
        # Always inject a fresh generated manifest into the zip.
        if rel == "artifact-manifest.json":
            continue
        # Never re-include the output zip itself if it lives under src.
        try:
            if path.resolve() == output.resolve():
                continue
        except OSError:
            pass
        if is_banned(rel):
            continue
        yield path, rel


def build_manifest(src: Path, output: Path, included: list[str]) -> dict:
    return {
        "source": str(src),
        "output": str(output),
        "included_files": len(included) + 1,  # +1 for the generated artifact-manifest.json
        "excluded_segments": sorted(BANNED_SEGMENTS),
        "generated": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help="Optional path to write a copy of the generated manifest outside the zip",
    )
    args = parser.parse_args()

    src = args.src.resolve()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    included: list[str] = []
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path, rel in iter_files(src, output):
            zf.write(path, rel)
            included.append(rel)

        manifest = build_manifest(src, output, included)
        manifest_json = json.dumps(manifest, indent=2) + "\n"
        zf.writestr("artifact-manifest.json", manifest_json)

    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(manifest_json, encoding="utf-8")

    print(f"Created {output} with {len(included) + 1} files")


if __name__ == "__main__":
    main()
