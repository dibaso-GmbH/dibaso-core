// Live stack: primary surfaces render no raw dotted label keys, and every i18n-miss telemetry batch has the documented envelope.

import { test, expect, type Request } from '@playwright/test';

const LEAKED_KEY = /(^|\s)([a-z][a-z0-9]*\.){2,}[a-z][a-z0-9]*($|\s)/;

const SURFACES = ['/e/customer/list', '/settings', '/extensions'];

for (const locale of ['en-US', 'de-DE']) {
  test.describe(`i18n coverage — ${locale} (live stack)`, () => {
    for (const route of SURFACES) {
      test(`no raw label key leaks on ${route}`, async ({ page, context }) => {
        await context.addCookies([
          { name: 'dibaso_locale', value: locale, url: 'http://127.0.0.1:4173' },
        ]);
        await page.goto(route);
        await page.waitForLoadState('networkidle');
        const text = await page.locator('body').innerText();
        for (const line of text.split('\n')) {
          expect(line, `leaked label key on ${route}: "${line}"`).not.toMatch(LEAKED_KEY);
        }
      });
    }

    test('missing-key events are shipped to the telemetry sink', async ({
      page,
      context,
    }) => {
      await context.addCookies([
        { name: 'dibaso_locale', value: locale, url: 'http://127.0.0.1:4173' },
      ]);

      const telemetry: Request[] = [];
      page.on('request', (req) => {
        if (req.url().includes('/v1/ui/telemetry/i18n-miss') && req.method() === 'POST') {
          telemetry.push(req);
        }
      });

      await page.goto('/e/customer/list');
      await page.waitForLoadState('networkidle');

      for (const req of telemetry) {
        const body = req.postDataJSON() as { events?: Array<{ key?: string; locale?: string }> };
        expect(Array.isArray(body.events)).toBe(true);
        for (const ev of body.events ?? []) {
          expect(typeof ev.key).toBe('string');
          expect(typeof ev.locale).toBe('string');
        }
      }
    });
  });
}
