// Frontend i18n store (plan 140)
//
// Holds the active locale and label bundle for the running session.
// The bundle is hydrated from `/v1/ui/labels/{locale}` (served by
// `libs/dibaso_ui_runtime`) and falls back to the small built-in
// catalog in `$lib/ui/i18n` when the backend is unavailable.
//
// Usage in a component:
//
//   import { t, locale } from '$lib/stores/i18n';
//   <h1>{$t('page.settings.title')}</h1>
//
// Always prefer keys over raw strings. New keys MUST be added to both
// `libs/dibaso_common/src/dibaso_common/ui_messages/en.json` AND `de.json`.

import { derived, get, writable } from 'svelte/store';
import { loadBundle, refreshActiveBundle, format, type Bundle } from '$lib/ui/i18n';
import { recordMissingKey } from '$lib/i18n/missTelemetry';

export const DEFAULT_LOCALE = 'en-US';

export const locale = writable<string>(DEFAULT_LOCALE);
export const bundle = writable<Bundle>({});

/** Active-snapshot bundle version (plan 165 D1/D2/G5). */
export const snapshotId = writable<string | null>(null);
/** Strong ETag of the active label bundle, used to skip no-op refreshes. */
export const bundleEtag = writable<string | null>(null);

export type Translator = (key: string, params?: Record<string, unknown>) => string;

/**
 * Reactive translator. Re-evaluates whenever the bundle or locale changes.
 * Falls back to the raw key when no translation is available — this keeps
 * the UI testable and also makes missing keys visible in dev.
 *
 * On a cache miss the key is reported to the i18n-miss telemetry sink
 * (plan 165 E0) so missing translations become observable in production.
 */
export const t = derived([bundle, locale, snapshotId], ([$bundle, $locale, $snapshotId]): Translator => {
  return (key: string, params: Record<string, unknown> = {}) => {
    const tpl = $bundle[key];
    if (tpl === undefined) {
      recordMissingKey({ key, locale: $locale, snapshot_id: $snapshotId ?? undefined });
      return format(key, params);
    }
    return format(tpl, params);
  };
});

/**
 * Hydrate (or switch) the active locale. Idempotent per locale —
 * `loadBundle` caches bundles internally.
 */
export async function setLocale(next: string): Promise<void> {
  if (!next) return;
  const merged = await loadBundle(next);
  locale.set(next);
  bundle.set(merged);
}

/**
 * Seed the store from SSR-provided data. Use this in
 * `+layout.svelte#onMount` (or top-level script) when the server has
 * already resolved both the locale and the bundle.
 */
export function hydrateI18n(initial: {
  locale?: string;
  bundle?: Bundle;
  snapshotId?: string | null;
  bundleEtag?: string | null;
}): void {
  if (initial.locale) locale.set(initial.locale);
  if (initial.bundle) bundle.set(initial.bundle);
  if (initial.snapshotId !== undefined) snapshotId.set(initial.snapshotId);
  if (initial.bundleEtag !== undefined) bundleEtag.set(initial.bundleEtag);
}

/**
 * Revalidate the active-snapshot bundle against the backend (plan 165 D1).
 * No-op when the returned ETag is unchanged, so it is safe to call on
 * `visibilitychange` after an idle period. Updates the bundle + snapshotId
 * in place when the active bundle version has moved.
 */
export async function refresh(force = false): Promise<void> {
  const current = get(locale);
  const { bundle: merged, snapshotId: sid, etag } = await refreshActiveBundle(current);
  if (!force && etag && etag === get(bundleEtag)) return;
  bundle.set(merged);
  if (sid !== null) snapshotId.set(sid);
  if (etag !== null) bundleEtag.set(etag);
}

/**
 * Synchronous accessor — useful inside non-reactive code paths
 * (event handlers building toast messages, etc.). Reactive components
 * should prefer `$t('key')`.
 */
export function tNow(key: string, params: Record<string, unknown> = {}): string {
  return get(t)(key, params);
}
