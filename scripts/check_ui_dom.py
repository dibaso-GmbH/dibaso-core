#!/usr/bin/env python3
"""Live-stack SSR probe: fetch UI pages and count data-testid attributes on real elements (html.parser).

Evidence for SSR-rendered structure only (mode toggle, action buttons, links), not for hydration or
client-only behaviour; use Playwright (tests/e2e/ui/) for that. See
docs/agents/skills/ui_rendering_verification.md.

    .venv/bin/python3 scripts/check_ui_dom.py [--base-url http://127.0.0.1:4173]

Exit 0 all probes pass, 1 a probe failed, 2 the UI shell is unreachable.
"""

import argparse
import sys
import urllib.error
import urllib.request
from collections import Counter
from html.parser import HTMLParser

PROBES = [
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


class TestIdCounter(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.counts: Counter[str] = Counter()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.counts.update(value for name, value in attrs if name == "data-testid" and value)


def fetch(url: str) -> tuple[int, str]:
    """(status, body); status -1 when unreachable."""
    try:
        with urllib.request.urlopen(url, timeout=10.0) as r:
            return r.status, r.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, ConnectionResetError) as e:
        return -1, str(e)


def probe(base_url: str, path: str, must_have: list[str]) -> tuple[bool, str]:
    status, body = fetch(f"{base_url.rstrip('/')}{path}")
    if status == -1:
        return False, f"UNREACHABLE: {body}"
    if status >= 400:
        return False, f"HTTP {status}"
    parser = TestIdCounter()
    parser.feed(body)
    missing = [tid for tid in must_have if not parser.counts[tid]]
    if missing:
        sample = sorted(parser.counts)[:8]
        return False, f"missing testid(s): {', '.join(missing)} (present sample: {sample})"
    found = {tid: parser.counts[tid] for tid in must_have}
    return True, f"HTTP {status} testids={found}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:4173")
    base = ap.parse_args().base_url
    if fetch(f"{base}/")[0] == -1:
        print(f"UI shell unreachable at {base} — start dev-fast first.", file=sys.stderr)
        return 2
    failures = 0
    for path, label, ids in PROBES:
        ok, detail = probe(base, path, ids)
        print(f"[{'PASS' if ok else 'FAIL'}] {label} {path} — {detail}")
        failures += not ok
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
