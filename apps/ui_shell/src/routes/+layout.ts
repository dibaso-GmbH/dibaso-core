// Client-only app (plan 209): the locale (dibaso_locale cookie > navigator.language > en-US) sets <html lang dir>, and its active label bundle is loaded into the i18n store before the first paint.
import type { LayoutLoad } from './$types';
import { hydrateI18n, setLocale } from '#lib/stores/i18n.ts';

export const ssr = false;

const RTL_LANGUAGES = new Set(['ar', 'he', 'fa', 'ur', 'ps', 'sd', 'yi', 'dv', 'ckb']);

export const load: LayoutLoad = async () => {
  const locale = document.cookie.match(/(?:^|; )dibaso_locale=([\w-]+)(?:;|$)/)?.[1] || navigator.language || 'en-US';
  const lang = locale.split('-')[0].toLowerCase();
  document.documentElement.lang = lang;
  document.documentElement.dir = RTL_LANGUAGES.has(lang) ? 'rtl' : 'ltr';
  await setLocale(locale).catch(() => hydrateI18n({ locale, bundle: {} }));
};
