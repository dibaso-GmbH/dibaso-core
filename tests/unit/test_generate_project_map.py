"""generate_project_map output does not depend on the filesystem's directory listing order."""

import os
import runpy
import shutil
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "generate_project_map.py"


def test_sections_are_sorted_whatever_the_listing_order(tmp_path, monkeypatch):
    (tmp_path / "scripts").mkdir()
    shutil.copy(SCRIPT, tmp_path / "scripts")
    for name in ["a", "b"]:
        (tmp_path / name).mkdir()
        (tmp_path / name / "m.py").write_text('"""m."""\n')
    scandir = os.scandir

    class Reversed:
        def __init__(self, path):
            with scandir(path) as entries:
                self.entries = sorted(entries, key=lambda e: e.name, reverse=True)

        def __enter__(self):
            return iter(self.entries)

        def __exit__(self, *exc):
            return False

    monkeypatch.setattr(os, "scandir", Reversed)
    runpy.run_path(str(tmp_path / "scripts" / "generate_project_map.py"))
    sections = [
        s for s in (tmp_path / "PROJECT_MAP.md").read_text().splitlines() if s.startswith("## ")
    ]
    assert sections == ["## `a`", "## `b`", "## `scripts`"]
