// Live stack: /settings under the de-DE cookie renders the German labels from GET /v1/ui/labels/de-DE with no English flag-words.

import { test, expect } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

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

    await expect(
      page.getByRole('heading', { level: 1 }),
    ).toHaveText(DE_BUNDLE['page.settings.title']);

    const bodyText = await page.locator('body').innerText();
    expect(bodyText).toContain(DE_BUNDLE['page.settings.section.profile']);

    for (const word of ['Settings', 'Profile', 'Email verified']) {
      expect(bodyText).not.toContain(word);
    }
  });
});
