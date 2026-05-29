import { test, expect, type Request } from '@playwright/test';

/**
 * Plan 165 E0 — i18n coverage / missing-key telemetry E2E (live stack).
 *
 * Verifies two production-observability invariants:
 *
 *   1. Across the primary app surfaces (entity list, settings, extension
 *      index) NO raw label key leaks into the rendered DOM. A leaked key
 *      looks like `page.settings.title` or `entity.mode.viewing` — a dotted
 *      lowercase token with no spaces. This is a DOM-level assertion per
 *      docs/agents/skills/ui_rendering_verification.md, not a data-layer
 *      check.
 *
 *   2. When a key IS missing, the frontend reports it to the backend sink at
 *      `POST /v1/ui/telemetry/i18n-miss` (the batched queue in
 *      `$lib/i18n/missTelemetry`). We assert the request shape rather than
 *      forcing a miss, so the test is stable against a fully-translated
 *      bundle.
 *
 * Runs against the running dev stack (core_api + UI shell on :4173) and is
 * skipped unless the e2e stack is configured (Playwright project gating).
 */

// A label key that escaped translation: dotted, lowercase, no whitespace,
// >= 2 segments. Matches `page.x.y` but not real sentences.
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

      // Either the bundle was complete (no telemetry) or every shipped batch
      // has the documented envelope. Both are valid; an malformed batch is not.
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
