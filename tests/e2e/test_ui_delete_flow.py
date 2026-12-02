#!/usr/bin/env python3
"""DOM-level verification of the generic Delete flow (P1).

Per docs/agents/skills/ui_rendering_verification.md: observe the
rendered DOM, not just upstream JSON. This probe:

  1. Loads /e/customer/list and counts rendered rows.
  2. Selects exactly the LAST row via its row-level checkbox.
  3. Asserts the [data-testid="delete-selected"] button appears.
  4. Clicks it and asserts the [data-testid="delete-dialog"] mounts
     with cascade-node entries populated and a typed-confirmation gate.
  5. Types the localised required text and clicks delete-commit.
  6. Reloads and asserts the row count dropped by exactly 1.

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
  const t = m.text();
  if (m.type() === 'error' && (t.includes('AG Grid') || t.includes('DeleteDialog'))) errs.push('CE:' + t.slice(0, 200));
}});

await p.goto('{UI}/e/customer/list', {{ waitUntil: 'domcontentloaded', timeout: 15000 }});
await p.waitForTimeout(2500);

const initialRows = await p.$$eval('[data-testid="grid"] .ag-center-cols-container .ag-row', els => els.length).catch(() => 0);
const deleteBtnHiddenInitially = (await p.$('[data-testid="delete-selected"]')) === null;

// Click the LAST row's select checkbox.
const lastRowCheckbox = await p.$('[data-testid="grid"] .ag-pinned-left-cols-container .ag-row:last-child [col-id="__select"] .ag-checkbox-input');
let clickedRow = false;
if (lastRowCheckbox) {{
  await lastRowCheckbox.click();
  await p.waitForTimeout(400);
  clickedRow = true;
}}

const deleteBtnVisibleAfterSelect = (await p.$('[data-testid="delete-selected"]')) !== null;
const selectionCountText = await p.$eval('[data-testid="selection-count"]', el => el.textContent || '').catch(() => '');

// Open the dialog.
let dialogMounted = false;
let cascadeNodeCount = 0;
let confirmInputPresent = false;
let commitDisabledInitially = null;
let requiredText = '';
let commitDisabledAfterType = null;

if (deleteBtnVisibleAfterSelect) {{
  await p.click('[data-testid="delete-selected"]');
  await p.waitForSelector('[data-testid="delete-dialog"]', {{ timeout: 8000 }}).catch(() => {{}});
  dialogMounted = (await p.$('[data-testid="delete-dialog"]')) !== null;
  if (dialogMounted) {{
    // Wait for preview AJAX.
    await p.waitForSelector('[data-testid="cascade-node"], [data-testid="delete-blocked"]', {{ timeout: 8000 }}).catch(() => {{}});
    cascadeNodeCount = await p.$$eval('[data-testid="cascade-node"]', els => els.length).catch(() => 0);
    confirmInputPresent = (await p.$('[data-testid="delete-confirm-input"]')) !== null;
    commitDisabledInitially = await p.$eval('[data-testid="delete-commit"]', el => el.disabled).catch(() => null);
    // Discover the required confirmation text by reading the prompt or hint.
    requiredText = await p.evaluate(() => {{
      const m = document.body.innerText.match(/type[:\\s]+["']?([A-Za-z][\\w \\-]+)["']?/i);
      return m ? m[1].trim() : '';
    }}).catch(() => '');
    // The skill: required text in dev = "Customer".
    if (!requiredText) requiredText = 'Customer';
    await p.fill('[data-testid="delete-confirm-input"]', requiredText);
    await p.waitForTimeout(200);
    commitDisabledAfterType = await p.$eval('[data-testid="delete-commit"]', el => el.disabled).catch(() => null);
  }}
}}

// Commit, wait for dialog to close, reload, recount.
let postRows = -1;
let commitClicked = false;
if (dialogMounted && commitDisabledAfterType === false) {{
  await p.click('[data-testid="delete-commit"]');
  commitClicked = true;
  await p.waitForSelector('[data-testid="delete-dialog"]', {{ state: 'detached', timeout: 8000 }}).catch(() => {{}});
  await p.waitForTimeout(800);
  await p.goto('{UI}/e/customer/list', {{ waitUntil: 'domcontentloaded', timeout: 15000 }});
  await p.waitForTimeout(2500);
  postRows = await p.$$eval('[data-testid="grid"] .ag-center-cols-container .ag-row', els => els.length).catch(() => 0);
}}

console.log('::RESULT::' + JSON.stringify({{
  initialRows, deleteBtnHiddenInitially, clickedRow, deleteBtnVisibleAfterSelect,
  selectionCountText, dialogMounted, cascadeNodeCount, confirmInputPresent,
  commitDisabledInitially, requiredText, commitDisabledAfterType, commitClicked, postRows, errs
}}));
await b.close();
process.exit(0);
"""
    tmp = Path("/tmp/dibaso_delete_probe.mjs")
    tmp.write_text(script)

    proc = subprocess.run(
        ["timeout", "90", node, str(tmp)],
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

    chk("grid.initial.rows>=2", d["initialRows"] >= 2, f"initialRows={d['initialRows']}")
    chk(
        "delete.button.hidden.when.no.selection",
        d["deleteBtnHiddenInitially"],
        "no [data-testid=delete-selected] before select",
    )
    chk("row.checkbox.clicked", d["clickedRow"], "clicked last-row __select checkbox")
    chk(
        "delete.button.visible.after.select",
        d["deleteBtnVisibleAfterSelect"],
        "[data-testid=delete-selected] now in DOM",
    )
    chk(
        "selection.count.shows.1",
        "1" in d["selectionCountText"],
        f"text={d['selectionCountText']!r}",
    )
    chk("delete.dialog.mounts", d["dialogMounted"], "[data-testid=delete-dialog] present")
    chk(
        "cascade.nodes.populated",
        d["cascadeNodeCount"] >= 1,
        f"cascade_nodes={d['cascadeNodeCount']}",
    )
    chk(
        "confirm.input.present",
        d["confirmInputPresent"],
        "[data-testid=delete-confirm-input] present",
    )
    chk(
        "commit.disabled.before.type",
        d["commitDisabledInitially"] is True,
        f"disabled={d['commitDisabledInitially']}",
    )
    chk(
        "commit.enabled.after.correct.type",
        d["commitDisabledAfterType"] is False,
        f"disabled_after={d['commitDisabledAfterType']!r} typed={d['requiredText']!r}",
    )
    chk("commit.clicked", d["commitClicked"], "commit button clicked")
    chk(
        "grid.row.count.dropped.by.one",
        d["postRows"] == d["initialRows"] - 1,
        f"post={d['postRows']} initial={d['initialRows']}",
    )
    chk("page.no.runtime.errors", len(d["errs"]) == 0, f"errs={d['errs']}")

    passed = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    print(f"\n== {passed}/{total} checks passed ==")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
