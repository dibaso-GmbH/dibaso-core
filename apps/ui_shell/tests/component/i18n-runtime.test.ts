// i18n store: SSR hydration, placeholder interpolation, raw-key fallback and locale switching via /v1/ui/labels?scope=active.

import { afterEach, describe, expect, it, vi } from 'vitest';
import { get } from 'svelte/store';
import { hydrateI18n, locale, setLocale, t } from '#lib/stores/i18n.ts';

const labels = (keys: Record<string, string>, bundle_etag: string) =>
  new Response(JSON.stringify({ keys, bundle_etag }), { headers: { 'content-type': 'application/json' } });

afterEach(() => vi.unstubAllGlobals());

describe('i18n store', () => {
  it('translates hydrated keys, interpolates known placeholders and echoes unknown keys', () => {
    hydrateI18n({ locale: 'de-DE', bundle: { 'x.limit': 'Max {limit} von {total}' } });
    expect(get(t)('x.limit', { limit: 5 })).toBe('Max 5 von {total}');
    expect(get(t)('totally.unknown.key')).toBe('totally.unknown.key');
  });

  it('setLocale loads the active bundle and skips an unchanged ETag', async () => {
    hydrateI18n({ locale: 'en-US', bundle: {} });
    const fetch = vi.fn<typeof globalThis.fetch>(async () => labels({ 'customer.entity.title': 'Kunde' }, '"e1"'));
    vi.stubGlobal('fetch', fetch);
    await setLocale('de-DE');
    expect(fetch.mock.calls[0][0]).toBe('/api/backend/v1/ui/labels/de-DE?scope=active');
    expect(get(locale)).toBe('de-DE');
    expect(get(t)('customer.entity.title')).toBe('Kunde');
    fetch.mockResolvedValueOnce(labels({}, '"e1"'));
    await setLocale('de-DE');
    expect(get(t)('customer.entity.title')).toBe('Kunde');
  });
});
