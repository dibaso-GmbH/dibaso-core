// 152 P4 guardrail — no hardcoded English chrome on the settings page.
//
// Renders the settings `+page.svelte` via Svelte 5's `svelte/server`
// `render()` API after hydrating the i18n store with the bundled German
// catalog (`de.json`). This is a DOM-level observation (we assert on the
// produced HTML string), not a DB/API substitute — see
// docs/agents/skills/ui_rendering_verification.md.
//
// The test fails if a known English flag-word leaks into the German
// render, which is exactly what a hardcoded (non-`$t`) string would do.

import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { render } from 'svelte/server';

import SettingsPage from '../../src/routes/(app)/settings/+page.svelte';
import { hydrateI18n } from '../../src/lib/stores/i18n';

const deJsonPath = fileURLToPath(
  new URL(
    '../../../../libs/dibaso_common/src/dibaso_common/ui_messages/de.json',
    import.meta.url,
  ),
);

const deBundle: Record<string, string> = JSON.parse(
  readFileSync(deJsonPath, 'utf-8'),
);

const settingsData = {
  settings: {
    identity: { email: 'user@example.com', email_verified: true },
    email_change: { pending_email: null },
    preferences: {
      locale_code: 'de-DE',
      timezone: 'Europe/Berlin',
      ui_density: 'comfortable',
      notification_prefs: {},
    },
  },
  error: null,
};

describe('152 P4 — settings page has no hardcoded English chrome', () => {
  it('renders German labels and no English flag-words under locale=de-DE', () => {
    hydrateI18n({ locale: 'de-DE', bundle: deBundle });

    const { body } = render(SettingsPage, { props: { data: settingsData } });

    // German labels must be present (proves the keys resolved).
    expect(body).toContain(deBundle['page.settings.title']); // Einstellungen
    expect(body).toContain(deBundle['page.settings.section.profile']); // Profil
    expect(body).toContain(deBundle['page.settings.field.email_verified']);

    // English flag-words must be absent — a hardcoded string would leak them.
    const forbidden = ['Settings', 'Profile', 'Email verified', 'Save'];
    for (const word of forbidden) {
      expect(
        body.includes(word),
        `English flag-word "${word}" leaked into the German render`,
      ).toBe(false);
    }
  });
});
