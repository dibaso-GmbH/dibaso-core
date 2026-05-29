// Plan 152 P2/P6 — frontend i18n runtime unit tests.
//
// Verifies the SSR bundle seeding path (`seedBundle` → `tSync`/`makeT`)
// and the store hydration helper, without a backend, so the very first
// paint can be localised from server-provided data.

import { describe, expect, it } from 'vitest';

import { seedBundle, makeT, tSync, format } from '$lib/ui/i18n';
import { get } from 'svelte/store';
import { hydrateI18n, t, locale } from '$lib/stores/i18n';

describe('plan 152 — i18n runtime', () => {
  it('format interpolates named placeholders and preserves unknown ones', () => {
    expect(format('Max {limit} chars', { limit: 5 })).toBe('Max 5 chars');
    expect(format('Hello {name}', {})).toBe('Hello {name}');
  });

  it('seedBundle merges over the built-in fallback and feeds tSync', () => {
    seedBundle('de-test', { 'customer_notes.field.notes.label': 'Notizen' });
    expect(tSync('de-test', 'customer_notes.field.notes.label')).toBe('Notizen');
    // Built-in fallback key still resolves from the merged cache.
    expect(tSync('de-test', 'ui.action.cancel')).toBeTruthy();
  });

  it('makeT resolves seeded keys and falls back to the raw key', () => {
    const bundle = seedBundle('en-test', { 'bank_account.tab.bank_accounts.title': 'Bank Accounts' });
    const tr = makeT(bundle);
    expect(tr('bank_account.tab.bank_accounts.title')).toBe('Bank Accounts');
    expect(tr('totally.unknown.key')).toBe('totally.unknown.key');
  });

  it('hydrateI18n seeds the reactive store from SSR data', () => {
    hydrateI18n({
      locale: 'de-DE',
      bundle: { 'customer.entity.title': 'Kunde' },
    });
    expect(get(locale)).toBe('de-DE');
    expect(get(t)('customer.entity.title')).toBe('Kunde');
  });
});
