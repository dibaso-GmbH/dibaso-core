#!/usr/bin/env python3
"""End-to-end UI render tests using headless Chrome (Playwright).

Catches a class of regressions that pure-curl tests can't see: SSR HTML
contains row data in the SvelteKit data island, but the AG Grid widget
fails to hydrate and renders zero rows in the browser. That is exactly
what happened when:

  1. ag-grid-community v32+ requires explicit ``ModuleRegistry`` setup;
     without it the grid mounts empty (error #272).
  2. The customer list page bound ``rowData={$listQuery.data?.rows ??
     []}`` to GridRenderer; svelte-query's hydration didn't surface
     ``initialData`` reactively in Svelte 5 runes mode, so the grid
     received an empty array even though SSR loaded the rows.

What this test validates (browser-level, not just SSR text):

  1) /e/customer/list renders >= 5 visible AG Grid rows.
  2) Omnibar "list customers in Berlin" navigates to /e/customer/list
     and the grid renders >= 5 rows.
  3) Omnibar "list all customer" (singular, typo-tolerant) does the
     same.
  4) Grid header cells render (Customer No, Name, City, ...).
  5) No AG Grid runtime errors in the console (#272, #239, etc).

Requirements:
  * Playwright with chromium support OR system google-chrome.
  * UI shell + core API up at default ports (4173 + 8010).

Skips gracefully if Playwright/Chromium are not available.

Run:  .venv/bin/python tests/e2e/test_ui_grid_render.py
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

UI = os.getenv("UI_SHELL_BASE_URL", "http://127.0.0.1:4173")


def _find_playwright_entry() -> str | None:
    """Locate playwright's ESM entry inside the pnpm store."""
    repo = Path(__file__).resolve().parents[2]
    pattern = repo / "node_modules" / ".pnpm"
    if not pattern.exists():
        return None
    for p in pattern.glob("playwright@*/node_modules/playwright/index.mjs"):
        return str(p)
    return None


def _find_chrome() -> str | None:
    for c in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(c).exists():
            return c
    return None


def main() -> int:
    pw_entry = _find_playwright_entry()
    chrome = _find_chrome()
    node = shutil.which("node")
    if not (pw_entry and chrome and node):
        print(f"SKIP: playwright_entry={bool(pw_entry)} chrome={chrome} node={node}")
        return 0

    script = f"""
import {{ chromium }} from '{pw_entry}';
const b = await chromium.launch({{ executablePath: '{chrome}' }});
const p = await (await b.newContext()).newPage();
const errs = [];
p.on('pageerror', e => errs.push('PE:' + e.message.slice(0, 200)));
p.on('console', m => {{
  const t = m.text();
  if (m.type() === 'error' && t.includes('AG Grid')) errs.push('AGE:' + t.slice(0, 200));
}});

async function gridStateAt(url, opts = {{}}) {{
  if (opts.viaOmnibar) {{
    await p.goto('{UI}/', {{ waitUntil: 'domcontentloaded', timeout: 15000 }});
    await p.waitForTimeout(500);
    await p.fill('[data-testid="omnibar-input"]', opts.viaOmnibar);
    await p.click('[data-testid="omnibar-go"]');
  }} else {{
    await p.goto(url, {{ waitUntil: 'domcontentloaded', timeout: 15000 }});
  }}
  await p.waitForTimeout(2500);
  return {{
    url: p.url(),
    rows: await p.$$eval('[data-testid="grid"] .ag-row', els => els.length).catch(() => 0),
    headers: await p.$$eval('[data-testid="grid"] .ag-header-cell-text', els => els.map(e => e.innerText)).catch(() => []),
    overlay: await p.$eval('[data-testid="grid"] .ag-overlay-no-rows-center', el => el.innerText).catch(() => null)
  }};
}}

const out = {{
  direct: await gridStateAt('{UI}/e/customer/list'),
  omnibarBerlin: await gridStateAt('', {{ viaOmnibar: 'list customers in Berlin' }}),
  omnibarAll:   await gridStateAt('', {{ viaOmnibar: 'list all customer' }}),
  errs
}};
console.log('::RESULT::' + JSON.stringify(out));
await b.close();
process.exit(0);
"""
    tmp = Path("/tmp/dibaso_ui_grid_probe.mjs")
    tmp.write_text(script)

    proc = subprocess.run(
        ["timeout", "60", node, str(tmp)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    out = proc.stdout + "\n" + proc.stderr
    line = next((ln for ln in out.splitlines() if ln.startswith("::RESULT::")), None)
    if not line:
        print(f"PROBE FAILED:\n{out[-2000:]}")
        return 1
    data = json.loads(line[len("::RESULT::") :])

    checks: list[tuple[str, bool, str]] = []

    def chk(name: str, ok: bool, detail: str) -> None:
        checks.append((name, ok, detail))
        print(f"[{'PASS' if ok else 'FAIL'}] {name} — {detail}")

    direct = data["direct"]
    chk(
        "direct.list-page.rows>=5",
        direct["rows"] >= 5,
        f"rows={direct['rows']} url={direct['url']}",
    )
    chk("direct.list-page.headers", len(direct["headers"]) >= 4, f"headers={direct['headers']}")
    chk(
        "direct.list-page.no-empty-overlay",
        direct["overlay"] in (None, ""),
        f"overlay={direct['overlay']!r}",
    )

    berlin = data["omnibarBerlin"]
    chk(
        "omnibar.'list customers in Berlin'.routed-to-list",
        berlin["url"].endswith("/e/customer/list"),
        f"url={berlin['url']}",
    )
    chk("omnibar.'list customers in Berlin'.rows>=5", berlin["rows"] >= 5, f"rows={berlin['rows']}")

    everyone = data["omnibarAll"]
    chk(
        "omnibar.'list all customer'.routed-to-list",
        everyone["url"].endswith("/e/customer/list"),
        f"url={everyone['url']}",
    )
    chk("omnibar.'list all customer'.rows>=5", everyone["rows"] >= 5, f"rows={everyone['rows']}")

    chk("ag-grid.no-runtime-errors", len(data["errs"]) == 0, f"errs={data['errs']}")

    passed = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    print(f"\n== {passed}/{total} checks passed ==")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
