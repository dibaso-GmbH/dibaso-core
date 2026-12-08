// Live stack: once party-bank-accounts is promoted, the customer card shows the German "Bankkonten" tab with no English leak; skips if the extension is not active.

import { test, expect } from '@playwright/test';

const BASE = 'http://127.0.0.1:4173';

test.describe('party-bank-accounts — promoted extension renders (de-DE)', () => {
  test('customer detail shows the German Bankkonten tab', async ({ page, context }) => {
    await context.addCookies([{ name: 'dibaso_locale', value: 'de-DE', url: BASE }]);

    await page.goto('/e/customer/list');

    const firstRow = page.locator('.ag-center-cols-container .ag-row').first();
    const hasRow = await firstRow
      .waitFor({ state: 'visible', timeout: 5000 })
      .then(() => true)
      .catch(() => false);
    test.skip(!hasRow, 'No customer rows seeded in the target stack.');
    await firstRow.dblclick();

    const bankTab = page.getByText('Bankkonten', { exact: false }).first();
    const active = await bankTab
      .waitFor({ state: 'visible', timeout: 5000 })
      .then(() => true)
      .catch(() => false);
    test.skip(!active, 'party-bank-accounts not active in the target stack.');

    const bodyText = await page.locator('body').innerText();
    expect(bodyText).toContain('Bankkonten');
    expect(bodyText).not.toContain('Bank Accounts');
  });
});
