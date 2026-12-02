#!/usr/bin/env python3
"""Live-stack UI DOM probe — curl + HTMLParser based.

This is the *live* complement to the Vitest SSR smoke suite at
``apps/ui_shell/tests/component/ssr-smoke.test.ts``. The Vitest suite
exercises components in isolation via Svelte 5's ``svelte/server``
``render()`` and proves the components emit the right testid hooks.
This script proves the *running stack* (SvelteKit + core_api) ships
those hooks to the browser by fetching the actual HTTP response and
parsing the HTML.

Why not just curl + grep? Because grep cannot distinguish a testid in a
script tag from one in the live DOM. ``html.parser`` walks the tree
and counts attributes on real elements only.

Why not Playwright? Playwright is the right tool but requires
``npx playwright install chromium`` (~120 MB) and a browser launchable
under CI. This script is a zero-install fallback that produces
*partial* DOM evidence — enough to claim "the SSR response contains
the expected hooks" but **not** enough to claim "the page hydrated and
the grid filled with data". For that, use Playwright
(``tests/e2e/ui/ui_smoke.spec.ts``).

Per docs/agents/skills/ui_rendering_verification.md this script counts
as evidence for SSR-rendered structural claims (mode toggle, action
buttons, navigation links). It does NOT count as evidence for
client-only behaviour (AG-Grid rows, $effect-driven fetches, dialog
state transitions). Be honest about which lane each assertion lives in.

Usage::

    .venv/bin/python3 scripts/check_ui_dom.py
    .venv/bin/python3 scripts/check_ui_dom.py --base-url http://127.0.0.1:4173

Exits 0 on success, 1 on any probe failure, 2 if the stack is
unreachable (so CI can distinguish "stack down" from "real regression").
"""

from __future__ import annotations

import argparse
import sys
import urllib.error
import urllib.request
from collections.abc import Iterable
from html.parser import HTMLParser


class TestIdCounter(HTMLParser):
    """Counts ``data-testid`` attribute values across all elements."""

    def __init__(self) -> None:
        super().__init__()
        self.counts: dict[str, int] = {}
        self.prefix_counts: dict[str, int] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name == "data-testid" and value:
                self.counts[value] = self.counts.get(value, 0) + 1
                # Also bucket by leading prefix up to the first dash.
                prefix = value.split("-", 1)[0]
                self.prefix_counts[prefix] = self.prefix_counts.get(prefix, 0) + 1


def fetch(url: str, *, timeout: float = 10.0) -> tuple[int, str]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else ""
    except (urllib.error.URLError, ConnectionResetError) as e:
        return -1, str(e)


def probe(base_url: str, path: str, must_have: Iterable[str]) -> tuple[bool, str]:
    url = f"{base_url.rstrip('/')}{path}"
    status, body = fetch(url)
    if status == -1:
        return False, f"UNREACHABLE: {body}"
    if status >= 400:
        return False, f"HTTP {status}"
    parser = TestIdCounter()
    parser.feed(body)
    missing = [tid for tid in must_have if parser.counts.get(tid, 0) == 0]
    if missing:
        details = ", ".join(missing)
        present = sorted(parser.counts.keys())[:8]
        return False, f"missing testid(s): {details} (present sample: {present})"
    found = {tid: parser.counts[tid] for tid in must_have}
    return True, f"HTTP {status} testids={found}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:4173")
    args = ap.parse_args()

    base = args.base_url

    # Pre-flight: is the SvelteKit shell up at all?
    status, _ = fetch(f"{base}/")
    if status == -1:
        print(f"UI shell unreachable at {base} — start dev-fast first.", file=sys.stderr)
        return 2

    probes: list[tuple[str, str, list[str]]] = [
        # path, label, required testids
        (
            "/e/customer/list",
            "customer list (SSR shell)",
            ["list-header", "mode-badge", "toggle-mode", "create-new"],
        ),
        (
            "/e/customer/list?mode=edit",
            "customer list (edit mode)",
            ["list-header", "mode-badge", "toggle-mode"],
        ),
    ]

    failures = 0
    for path, label, ids in probes:
        ok, detail = probe(base, path, ids)
        marker = "PASS" if ok else "FAIL"
        print(f"[{marker}] {label} {path} — {detail}")
        if not ok:
            failures += 1

    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
