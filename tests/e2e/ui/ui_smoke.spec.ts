// Plan 110 P6 — DOM-level smoke probes for the UI shell.
//
// Per docs/agents/skills/ui_rendering_verification.md: a UI bug is a
// pixel/DOM bug. Counting rows in Postgres or in the API JSON response,
// or getting HTTP 200 on the route, does NOT prove the page rendered.
// These probes assert on rendered DOM so "renders correctly" claims have
// observable evidence.

import { expect, test } from '@playwright/test';

test.describe('UI shell — flagship routes', () => {
  test('customer list renders with at least one data row', async ({ page }) => {
    await page.goto('/e/customer/list');
    // Either AG-Grid surface or the dibaso-grid wrapper, whichever is mounted.
    const grid = page.locator('.ag-center-cols-container, .dibaso-grid');
    await expect(grid).toBeVisible({ timeout: 15_000 });
    const rows = page.locator('.ag-center-cols-container .ag-row, .dibaso-grid [data-row]');
    await expect(rows.first()).toBeVisible({ timeout: 15_000 });
    expect(await rows.count()).toBeGreaterThan(0);
  });

  test('customer detail card has non-zero height', async ({ page }) => {
    await page.goto('/e/customer/list');
    const firstRow = page.locator('.ag-center-cols-container .ag-row, .dibaso-grid [data-row]').first();
    await firstRow.click();
    const card = page.locator('.dibaso-card, [data-testid="entity-card"]').first();
    await expect(card).toBeVisible({ timeout: 10_000 });
    const box = await card.boundingBox();
    expect(box?.height ?? 0).toBeGreaterThan(0);
  });

  test('workflows list page mounts', async ({ page }) => {
    await page.goto('/workflows');
    await expect(page.locator('main, [data-testid="workflows"]').first()).toBeVisible({ timeout: 10_000 });
  });
});
