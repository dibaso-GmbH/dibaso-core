// Live stack: the customer list renders German chrome under de-DE (per-extension card assertions live in extension-index.spec.ts).

import { test, expect } from '@playwright/test';

test.describe('customer entity — German (de-DE) chrome (live stack)', () => {
  test('customer list renders the German entity title from the capsule', async ({
    page,
    context,
  }) => {
    await context.addCookies([
      { name: 'dibaso_locale', value: 'de-DE', url: 'http://127.0.0.1:4173' },
    ]);

    await page.goto('/e/customer/list');

    const bodyText = await page.locator('body').innerText();
    expect(bodyText).toContain('Kunden');

    expect(bodyText).not.toContain('Customers');
  });

});
