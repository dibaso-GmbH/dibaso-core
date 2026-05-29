// i18n missing-key telemetry queue (plan 165 E0)
//
// The reactive translator (`$lib/stores/i18n`) calls `recordMissingKey`
// whenever a label key has no translation in the active bundle. Events are
// de-duplicated within a flush window and shipped to the backend sink at
// `POST /v1/ui/telemetry/i18n-miss` in batches. This makes missing
// translations observable in production without spamming the network on
// every render.
//
// The sink is rate-limited (60 req/min/IP); the batching here keeps us well
// under that ceiling. Failures are swallowed — telemetry must never break
// the page.

import { apiPost } from '$lib/api/client';

export interface I18nMissEvent {
  key: string;
  locale: string;
  snapshot_id?: string;
  owner_expected?: string;
}

// `$app/environment` is not resolvable outside the SvelteKit runtime (e.g.
// vitest), so detect the browser via `window` directly. Telemetry is a
// no-op during SSR / unit tests.
const isBrowser = typeof window !== 'undefined';

const FLUSH_INTERVAL_MS = 5000;
const MAX_BATCH = 20;

// De-dupe within the current window keyed by `${locale}::${key}`.
const pending = new Map<string, I18nMissEvent>();
let timer: ReturnType<typeof setTimeout> | null = null;

function scheduleFlush(): void {
  if (timer !== null) return;
  timer = setTimeout(flush, FLUSH_INTERVAL_MS);
}

export async function flush(): Promise<void> {
  if (timer !== null) {
    clearTimeout(timer);
    timer = null;
  }
  if (pending.size === 0) return;
  const events = Array.from(pending.values()).slice(0, MAX_BATCH);
  // Keep any overflow beyond MAX_BATCH for the next window.
  const keep = Array.from(pending.entries()).slice(MAX_BATCH);
  pending.clear();
  for (const [k, v] of keep) pending.set(k, v);
  try {
    await apiPost('/v1/ui/telemetry/i18n-miss', { events });
  } catch {
    // Swallow — telemetry is best-effort and must not surface to the user.
  }
  if (pending.size > 0) scheduleFlush();
}

export function recordMissingKey(event: I18nMissEvent): void {
  if (!isBrowser || !event.key) return;
  const dedupeKey = `${event.locale}::${event.key}`;
  if (!pending.has(dedupeKey)) {
    pending.set(dedupeKey, event);
  }
  if (pending.size >= MAX_BATCH) {
    void flush();
    return;
  }
  scheduleFlush();
}

/** Test-only: clear pending state between cases. */
export function __resetForTests(): void {
  pending.clear();
  if (timer !== null) {
    clearTimeout(timer);
    timer = null;
  }
}
