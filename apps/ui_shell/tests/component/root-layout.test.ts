// @vitest-environment happy-dom
// Plan 209 A2: the root layout takes the locale from a well-formed dibaso_locale cookie, else from navigator.language, sets lang and dir, and loads its labels.

import { afterEach, expect, it, vi } from 'vitest';

import { load } from '../../src/routes/+layout';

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
  const fetch = vi.fn<typeof globalThis.fetch>(
    async () => new Response('{}', { headers: { 'content-type': 'application/json' } })
  );
  vi.stubGlobal('fetch', fetch);
  vi.stubGlobal('navigator', { language: 'en-US' });
  await load({} as never);
  expect([document.documentElement.lang, document.documentElement.dir]).toEqual([lang, dir]);
  expect(fetch.mock.calls[0][0]).toBe(`/api/backend/v1/ui/labels/${locale}?scope=active`);
});
