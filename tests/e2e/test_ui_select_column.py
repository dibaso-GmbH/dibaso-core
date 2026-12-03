#!/usr/bin/env python3
"""DOM-level verification of the generic multi-select column on every grid.

Per docs/agents/skills/ui_rendering_verification.md: we observe the
rendered DOM, NOT just upstream data. Counts rendered rows and
asserts on the synthetic `__select` column produced by
`packages/dibaso-grid/src/buildColumnDefs.ts`.

Skips gracefully if Playwright/Chromium are unavailable.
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
    repo = Path(__file__).resolve().parents[2]
    base = repo / "node_modules" / ".pnpm"
    if not base.exists():
        return None
    for p in base.glob("playwright@*/node_modules/playwright/index.mjs"):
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
const ctx = await b.newContext();
const p = await ctx.newPage();
const errs = [];
p.on('pageerror', e => errs.push('PE:' + e.message.slice(0, 200)));
p.on('console', m => {{
  // Only treat AG Grid runtime errors as failures. Generic 404s for
  // unrelated endpoints (e.g. /diagnostics/services) are not caused
  // by the grid and would mask real grid regressions if asserted on.
  const t = m.text();
  if (m.type() === 'error' && t.includes('AG Grid')) errs.push('AGE:' + t.slice(0, 200));
}});

await p.goto('{UI}/e/customer/list', {{ waitUntil: 'domcontentloaded', timeout: 15000 }});
await p.waitForTimeout(2500);

// DOM evidence
const wrapperHeight = await p.$eval('.dibaso-grid', el => el.clientHeight).catch(() => 0);
const rows = await p.$$eval('[data-testid="grid"] .ag-center-cols-container .ag-row', els => els.length).catch(() => 0);
const selectHeaderExists = await p.$('[data-testid="grid"] [col-id="__select"]') !== null;
// __select is pinned-left, so its cells render in the pinned-left container, not the center one.
const selectCellsCount = await p.$$eval('[data-testid="grid"] .ag-pinned-left-cols-container [col-id="__select"]', els => els.length).catch(() => 0);
const headerCheckbox = await p.$('[data-testid="grid"] .ag-header-cell[col-id="__select"] .ag-checkbox-input');
const rowCheckboxes = await p.$$eval('[data-testid="grid"] .ag-pinned-left-cols-container [col-id="__select"] .ag-checkbox-input', els => els.length).catch(() => 0);

// Click the header checkbox -> all rows selected?
let selectedAfterHeader = 0;
let firstRowCellEditableNotToggled = null;
if (headerCheckbox) {{
  await headerCheckbox.click();
  await p.waitForTimeout(400);
  selectedAfterHeader = await p.$$eval('[data-testid="grid"] .ag-center-cols-container .ag-row[aria-selected="true"]', els => els.length).catch(() => 0);
  // Click on a non-select data cell — must NOT change selection (suppressRowClickSelection).
  const before = selectedAfterHeader;
  const firstNonSelectCell = await p.$('[data-testid="grid"] .ag-center-cols-container .ag-row:first-child .ag-cell:not([col-id="__select"])');
  if (firstNonSelectCell) {{
    await firstNonSelectCell.click();
    await p.waitForTimeout(200);
    const after = await p.$$eval('[data-testid="grid"] .ag-center-cols-container .ag-row[aria-selected="true"]', els => els.length).catch(() => 0);
    firstRowCellEditableNotToggled = (after === before);
  }}
}}

console.log('::RESULT::' + JSON.stringify({{
  wrapperHeight, rows, selectHeaderExists, selectCellsCount, rowCheckboxes,
  selectedAfterHeader, firstRowCellEditableNotToggled, errs
}}));
await b.close();
process.exit(0);
"""
    tmp = Path("/tmp/dibaso_select_probe.mjs")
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
    d = json.loads(line[len("::RESULT::") :])

    checks: list[tuple[str, bool, str]] = []

    def chk(name: str, ok: bool, detail: str) -> None:
        checks.append((name, ok, detail))
        print(f"[{'PASS' if ok else 'FAIL'}] {name} — {detail}")

    chk("grid.wrapper.height>0", d["wrapperHeight"] > 0, f"px={d['wrapperHeight']}")
    chk("grid.rendered.rows>=5", d["rows"] >= 5, f"rows={d['rows']}")
    chk("select.header.column.present", d["selectHeaderExists"], "col-id='__select' header found")
    chk(
        "select.row.cells.count==rows",
        d["selectCellsCount"] == d["rows"],
        f"cells={d['selectCellsCount']} rows={d['rows']}",
    )
    chk(
        "select.row.checkboxes.count==rows",
        d["rowCheckboxes"] == d["rows"],
        f"checkboxes={d['rowCheckboxes']} rows={d['rows']}",
    )
    chk(
        "select.header.checkbox.selectsAll",
        d["selectedAfterHeader"] == d["rows"] and d["rows"] > 0,
        f"selectedAfterHeader={d['selectedAfterHeader']} rows={d['rows']}",
    )
    chk(
        "select.row.click.does.not.toggle.selection",
        d["firstRowCellEditableNotToggled"] is True,
        f"firstRowCellEditableNotToggled={d['firstRowCellEditableNotToggled']}",
    )
    chk("page.no.runtime.errors", len(d["errs"]) == 0, f"errs={d['errs']}")

    passed = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    print(f"\n== {passed}/{total} checks passed ==")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
