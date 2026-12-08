// Active locale and label bundle (GET /v1/ui/labels/{locale}?scope=active, hydrated from SSR) behind the $t translator; misses are reported to i18n-miss telemetry.
import { derived, get, writable } from 'svelte/store';
import { apiGet } from '$lib/api/client';
import { recordMissingKey } from '$lib/i18n/missTelemetry';

type Bundle = Record<string, string>;
type Labels = { locale: string; bundle: Bundle; snapshotId?: string | null; bundleEtag?: string | null };

export const locale = writable('en-US');
const bundle = writable<Bundle>({});
let snapshotId: string | undefined;
let bundleEtag: string | undefined;

export const t = derived([bundle, locale], ([$bundle, $locale]) => (key: string, params: Record<string, unknown> = {}) => {
  if (!(key in $bundle)) recordMissingKey({ key, locale: $locale, snapshot_id: snapshotId });
  return ($bundle[key] ?? key).replace(/\{(\w+)\}/g, (placeholder, name) =>
    params[name] === undefined ? placeholder : String(params[name])
  );
});

export function hydrateI18n(labels: Labels): void {
  locale.set(labels.locale);
  bundle.set(labels.bundle);
  snapshotId = labels.snapshotId ?? undefined;
  bundleEtag = labels.bundleEtag ?? undefined;
}

/** Switch to `next`, or revalidate the current locale; an unchanged bundle ETag is a no-op. */
export async function setLocale(next: string): Promise<void> {
  const labels = await apiGet(`/v1/ui/labels/${encodeURIComponent(next)}?scope=active`);
  if (next === get(locale) && labels.bundle_etag === bundleEtag) return;
  hydrateI18n({ locale: next, bundle: labels.keys, snapshotId: labels.snapshot_id, bundleEtag: labels.bundle_etag });
}
