"""Plan 162 R4 — extension-owned e2e scenario contracts.

Each extension capsule that ships an ``artifacts.e2e_scenarios`` file is the
sole owner of its UI acceptance scenarios. The Playwright *index* spec merely
enumerates these files and runs (or presence-skips) them — so the scenario
contracts must stay well-formed independently of the running stack.

This lint enforces:
  * every manifest that declares ``e2e_scenarios`` points at a file that
    exists and parses as JSON with the expected shape;
  * every scenario has the required keys with valid enum values;
  * scenario ids are unique within a capsule;
  * the declaring manifest's ``extension_id`` matches the file's.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

_EXAMPLES = Path(__file__).resolve().parents[2] / "examples"

_PROBE_KINDS = {"dom_text", "selector"}
_ASSERT_KINDS = {"dom_text_present", "dom_text_absent", "selector_present", "selector_absent"}
_NAVIGATE = {None, "first_customer_card"}


def _manifests_with_scenarios() -> list[tuple[Path, Path]]:
    pairs: list[tuple[Path, Path]] = []
    for manifest_path in sorted(_EXAMPLES.glob("*/extension.manifest.json")):
        manifest = json.loads(manifest_path.read_text("utf-8"))
        rel = (manifest.get("artifacts") or {}).get("e2e_scenarios")
        if rel:
            pairs.append((manifest_path, manifest_path.parent / rel))
    return pairs


def test_at_least_one_extension_declares_scenarios() -> None:
    assert _manifests_with_scenarios(), "no extension declares artifacts.e2e_scenarios"


@pytest.mark.parametrize(
    "manifest_path,scenario_path",
    _manifests_with_scenarios(),
    ids=lambda p: p.parent.name if isinstance(p, Path) else str(p),
)
def test_scenario_file_is_valid(manifest_path: Path, scenario_path: Path) -> None:
    assert scenario_path.is_file(), f"{manifest_path} declares missing {scenario_path}"
    doc = json.loads(scenario_path.read_text("utf-8"))

    manifest = json.loads(manifest_path.read_text("utf-8"))
    assert doc.get("extension_id") == manifest.get("extension_id"), (
        f"extension_id mismatch in {scenario_path}"
    )

    scenarios = doc.get("scenarios")
    assert isinstance(scenarios, list) and scenarios, f"no scenarios in {scenario_path}"

    seen_ids: set[str] = set()
    for sc in scenarios:
        sid = sc.get("id")
        assert sid and sid not in seen_ids, f"duplicate/missing scenario id in {scenario_path}"
        seen_ids.add(sid)

        assert sc.get("title"), f"{sid}: missing title"
        assert sc.get("locale"), f"{sid}: missing locale"
        assert sc.get("entry_route", "").startswith("/"), f"{sid}: entry_route must be a path"
        assert sc.get("navigate") in _NAVIGATE, f"{sid}: invalid navigate"

        probe = sc.get("presence_probe") or {}
        assert probe.get("kind") in _PROBE_KINDS, f"{sid}: invalid presence_probe.kind"
        assert probe.get("value"), f"{sid}: presence_probe.value required"

        asserts = sc.get("asserts")
        assert isinstance(asserts, list) and asserts, f"{sid}: asserts required"
        for a in asserts:
            assert a.get("kind") in _ASSERT_KINDS, f"{sid}: invalid assert kind {a.get('kind')}"
            assert a.get("value"), f"{sid}: assert.value required"
