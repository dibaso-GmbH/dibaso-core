import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

/**
 * 152 P4 / 160 — multilingual settings E2E (LIVE stack).
 *
 * Drives the /settings page under locale `de-DE` (via the `dibaso_locale`
 * cookie that `+layout.server.ts` reads) and asserts the chrome renders
 * the German labels served by the real `GET /v1/ui/labels/de-DE` endpoint.
 *
 * Requires the dev stack to be running (core_api + UI shell). The bundle
 * is fetched server-side during SSR, so a browser-level network mock
 * cannot substitute for it — this spec is intentionally an integration
 * test against the live backend.
 *
 * DOM-level evidence per docs/agents/skills/ui_rendering_verification.md.
 */

const deJsonPath = fileURLToPath(
  new URL(
    '../../../../libs/dibaso_common/src/dibaso_common/ui_messages/de.json',
    import.meta.url,
  ),
);
const DE_BUNDLE: Record<string, string> = JSON.parse(
  readFileSync(deJsonPath, 'utf-8'),
);

test.describe('/settings — German (de-DE) chrome (live stack)', () => {
  test('renders German title and section labels under locale=de-DE', async ({
    page,
    context,
  }) => {
    await context.addCookies([
      { name: 'dibaso_locale', value: 'de-DE', url: 'http://127.0.0.1:4173' },
    ]);

    await page.goto('/settings');

    // The page <h1> must be the German title from the backend bundle.
    await expect(
      page.getByRole('heading', { level: 1 }),
    ).toHaveText(DE_BUNDLE['page.settings.title']); // Einstellungen

    const bodyText = await page.locator('body').innerText();
    expect(bodyText).toContain(DE_BUNDLE['page.settings.section.profile']); // Profil

    // No English flag-words leaked into the German render.
    for (const word of ['Settings', 'Profile', 'Email verified']) {
      expect(bodyText).not.toContain(word);
    }
  });
});
