import { test, expect } from '@playwright/test';

/**
 * 160 / 161 — multilingual extension entity E2E (live stack).
 *
 * Verifies that a customer entity surface — whose labels come from the
 * `customer-core` base capsule and the active field extensions
 * (customer-notes / customer-linkedin / customer-vendor-bank-accounts) —
 * renders German chrome when the session locale is `de-DE`.
 *
 * Unlike the mocked specs, this one runs against the running dev stack
 * (core_api + UI shell). It is exercised in the Docker + Keycloak
 * iteration described in _devel/152 and _devel/160. The cookie drives
 * the SSR locale resolution in `+layout.server.ts`.
 *
 * DOM-level evidence per docs/agents/skills/ui_rendering_verification.md.
 */

test.describe('customer entity — German (de-DE) chrome (live stack)', () => {
  test('customer list renders the German entity title from the capsule', async ({
    page,
    context,
  }) => {
    await context.addCookies([
      { name: 'dibaso_locale', value: 'de-DE', url: 'http://127.0.0.1:4173' },
    ]);

    await page.goto('/e/customer/list');

    // The list heading uses the customer-core capsule title_plural key,
    // which resolves to "Kunden" in German.
    const bodyText = await page.locator('body').innerText();
    expect(bodyText).toContain('Kunden');

    // English entity title must not leak.
    expect(bodyText).not.toContain('Customers');
  });

  // NOTE: the per-extension card assertions (bank-accounts tab, notes /
  // linkedin fields) are owned by the extensions themselves and exercised by
  // the presence-driven index spec `extension-index.spec.ts` (plan 162 R5).
  // They are intentionally NOT duplicated here.
});
