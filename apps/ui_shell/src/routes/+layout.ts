// Client-only app (plan 209): the locale (dibaso_locale cookie > navigator.language > en-US) sets <html lang dir>, and its active label bundle is loaded before the first paint.
import type { LayoutLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const ssr = false;

const RTL_LANGUAGES = new Set(['ar', 'he', 'fa', 'ur', 'ps', 'sd', 'yi', 'dv', 'ckb']);

export const load: LayoutLoad = async () => {
  const cookie = document.cookie.match(/(?:^|; )dibaso_locale=([^;]*)/)?.[1];
  const locale = (cookie && decodeURIComponent(cookie)) || navigator.language || 'en-US';
  const lang = locale.split('-')[0].toLowerCase();
  document.documentElement.lang = lang;
  document.documentElement.dir = RTL_LANGUAGES.has(lang) ? 'rtl' : 'ltr';
  const labels = await apiGet(`/v1/ui/labels/${encodeURIComponent(locale)}?scope=active`).catch(() => ({}));
  return { locale, bundle: labels.keys ?? {}, snapshotId: labels.snapshot_id ?? null, bundleEtag: labels.bundle_etag ?? null };
};
