// @vitest-environment happy-dom
// Plan 209 A2: the root layout takes the locale from a well-formed dibaso_locale cookie, else from navigator.language, sets lang and dir, and loads its labels into the i18n store.

import { afterEach, expect, it, vi } from 'vitest';
import { get } from 'svelte/store';

import { locale as activeLocale, t } from '../../src/lib/stores/i18n';
import { load } from '../../src/routes/+layout';

const json = (body: unknown) => new Response(JSON.stringify(body), { headers: { 'content-type': 'application/json' } });

function stubFetch(response: () => Response) {
  const fetch = vi.fn<typeof globalThis.fetch>(async () => response());
  vi.stubGlobal('fetch', fetch);
  vi.stubGlobal('navigator', { language: 'en-US' });
  return fetch;
}

afterEach(() => {
  vi.unstubAllGlobals();
  document.cookie = 'dibaso_locale=; max-age=0';
});

it.each([
  ['de-DE', 'de-DE', 'de', 'ltr'],
  ['ar-EG', 'ar-EG', 'ar', 'rtl'],
  ['de%', 'en-US', 'en', 'ltr'],
  ['%E0%A4%A', 'en-US', 'en', 'ltr'],
  ['', 'en-US', 'en', 'ltr']
])('the cookie "%s" gives the locale %s', async (cookie, locale, lang, dir) => {
  if (cookie) document.cookie = `dibaso_locale=${cookie}`;
  const fetch = stubFetch(() => json({ keys: { k: `Label ${cookie}` }, snapshot_id: 's', bundle_etag: `e-${cookie}` }));
  await load({} as never);
  expect([document.documentElement.lang, document.documentElement.dir]).toEqual([lang, dir]);
  expect(fetch.mock.calls[0][0]).toBe(`/api/backend/v1/ui/labels/${locale}?scope=active`);
  expect([get(activeLocale), get(t)('k')]).toEqual([locale, `Label ${cookie}`]);
});

it('a failed second load keeps the labels of the first', async () => {
  stubFetch(() => json({ keys: { k: 'Kept' }, snapshot_id: 's', bundle_etag: 'e-kept' }));
  await load({} as never);
  stubFetch(() => new Response('', { status: 502 }));
  await load({} as never);
  expect(get(t)('k')).toBe('Kept');
});
