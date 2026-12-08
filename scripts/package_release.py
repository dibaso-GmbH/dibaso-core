#!/.venv/bin/python3
"""Zip the repo into a release artifact without banned paths and inject a fresh artifact-manifest.json.

.venv/bin/python3 scripts/package_release.py --src . --output dist/x.zip [--manifest dist/artifact-manifest.json]
"""

import argparse
import json
import zipfile
from pathlib import Path

from _release_common import BANNED_SEGMENTS, is_banned


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, help="Also write the manifest to this path.")
    args = parser.parse_args()
    src = args.src.resolve()
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    included = 0
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in src.rglob("*"):
            rel = path.relative_to(src).as_posix()
            if (
                path.is_file()
                and rel != "artifact-manifest.json"
                and path.resolve() != output
                and not is_banned(rel)
            ):
                zf.write(path, rel)
                included += 1
        manifest = {
            "source": str(src),
            "output": str(output),
            "included_files": included + 1,
            "excluded_segments": sorted(BANNED_SEGMENTS),
            "generated": True,
        }
        manifest_json = json.dumps(manifest, indent=2) + "\n"
        zf.writestr("artifact-manifest.json", manifest_json)

    if args.manifest:
        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        args.manifest.write_text(manifest_json, encoding="utf-8")
    print(f"Created {output} with {included + 1} files")


if __name__ == "__main__":
    main()
