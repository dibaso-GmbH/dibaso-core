// Settings page SSR-rendered with the German catalog shows German labels and none of the English flag-words a hardcoded string would leak.

import { describe, expect, it } from 'vitest';
import { render } from 'svelte/server';

import { catalog } from './_catalog';
import SettingsPage from '../../src/routes/(app)/settings/+page.svelte';
import { hydrateI18n } from '#lib/stores/i18n.ts';

const data = {
  settings: {
    identity: { email: 'user@example.com', email_verified: true },
    email_change: { pending_email: null },
    preferences: { locale_code: 'de-DE', timezone: 'Europe/Berlin', ui_density: 'comfortable', notification_prefs: {} }
  },
  error: null
};

describe('settings page has no hardcoded English chrome', () => {
  it('renders German labels and no English flag-words under de-DE', () => {
    const de = catalog('de');
    hydrateI18n({ locale: 'de-DE', bundle: de });
    const { body } = render(SettingsPage, { props: { data } as never });
    for (const key of ['page.settings.title', 'page.settings.section.profile', 'page.settings.field.email_verified']) {
      expect(body).toContain(de[key]);
    }
    for (const word of ['Settings', 'Profile', 'Email verified', 'Save']) {
      expect(body.includes(word), `English flag-word "${word}" leaked into the German render`).toBe(false);
    }
  });
});
