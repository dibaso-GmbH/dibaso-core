// Live stack: one test per e2e scenario declared by each examples/*/extension.manifest.json; a scenario is skipped when its presence probe fails.

import { test, expect, type Page } from '@playwright/test';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join, dirname } from 'node:path';

const examplesDir = fileURLToPath(new URL('../../../../examples', import.meta.url));

type Probe = { kind: 'dom_text' | 'selector'; value: string };
type Assert = {
  kind: 'dom_text_present' | 'dom_text_absent' | 'selector_present' | 'selector_absent';
  value: string;
};
type Scenario = {
  id: string;
  title: string;
  locale: string;
  entry_route: string;
  navigate?: 'first_customer_card' | null;
  requires_seed?: boolean;
  presence_probe: Probe;
  asserts: Assert[];
};
type LoadedScenario = Scenario & { extensionId: string };

function loadScenarios(): LoadedScenario[] {
  const out: LoadedScenario[] = [];
  if (!existsSync(examplesDir)) return out;
  for (const entry of readdirSync(examplesDir, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const manifestPath = join(examplesDir, entry.name, 'extension.manifest.json');
    if (!existsSync(manifestPath)) continue;
    const manifest = JSON.parse(readFileSync(manifestPath, 'utf-8'));
    const rel = manifest?.artifacts?.e2e_scenarios;
    if (!rel) continue;
    const scenarioPath = join(dirname(manifestPath), rel);
    if (!existsSync(scenarioPath)) continue;
    const doc = JSON.parse(readFileSync(scenarioPath, 'utf-8'));
    for (const sc of doc.scenarios ?? []) {
      out.push({ ...sc, extensionId: doc.extension_id });
    }
  }
  return out;
}

async function probeMatches(page: Page, probe: Probe): Promise<boolean> {
  if (probe.kind === 'dom_text') {
    return page
      .getByText(probe.value, { exact: false })
      .first()
      .waitFor({ state: 'visible', timeout: 3000 })
      .then(() => true)
      .catch(() => false);
  }
  return page
    .locator(probe.value)
    .first()
    .waitFor({ state: 'visible', timeout: 3000 })
    .then(() => true)
    .catch(() => false);
}

const scenarios = loadScenarios();

test.describe('extension e2e index (live stack)', () => {
  test('discovers at least one extension scenario contract', () => {
    expect(scenarios.length).toBeGreaterThan(0);
  });

  for (const sc of scenarios) {
    test(`[${sc.extensionId}] ${sc.title}`, async ({ page, context }) => {
      await context.addCookies([
        { name: 'dibaso_locale', value: sc.locale, url: 'http://127.0.0.1:4173' },
      ]);

      await page.goto(sc.entry_route);

      if (sc.navigate === 'first_customer_card') {
        const firstRow = page.locator('.ag-center-cols-container .ag-row').first();
        const hasRows = await firstRow
          .waitFor({ state: 'visible', timeout: 3000 })
          .then(() => true)
          .catch(() => false);
        test.skip(
          !hasRows && !!sc.requires_seed,
          `${sc.extensionId}: no seed rows in target stack`,
        );
        if (!hasRows) return;
        await firstRow.dblclick();
      }

      const present = await probeMatches(page, sc.presence_probe);
      test.skip(!present, `${sc.extensionId}: extension not active in target stack`);

      for (const a of sc.asserts) {
        if (a.kind === 'dom_text_present') {
          await expect(page.getByText(a.value, { exact: false }).first()).toBeVisible();
        } else if (a.kind === 'dom_text_absent') {
          const body = await page.locator('body').innerText();
          expect(body).not.toContain(a.value);
        } else if (a.kind === 'selector_present') {
          await expect(page.locator(a.value).first()).toBeVisible();
        } else if (a.kind === 'selector_absent') {
          await expect(page.locator(a.value)).toHaveCount(0);
        }
      }
    });
  }
});
