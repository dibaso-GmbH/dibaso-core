// Missing-label telemetry: browser-only, de-duplicated per locale+key, batched (20 events or 5 s) to POST /v1/ui/telemetry/i18n-miss; failures are ignored.

import { apiPost } from '#lib/api/client.ts';

type MissEvent = { key: string; locale: string; snapshot_id?: string };

const MAX_BATCH = 20;
const pending = new Map<string, MissEvent>();
let timer: ReturnType<typeof setTimeout> | null = null;

export async function flush(): Promise<void> {
  if (timer !== null) clearTimeout(timer);
  timer = null;
  const batch = [...pending].slice(0, MAX_BATCH);
  if (batch.length === 0) return;
  for (const [k] of batch) pending.delete(k);
  await apiPost('/v1/ui/telemetry/i18n-miss', { events: batch.map(([, e]) => e) }).catch(() => null);
  if (pending.size > 0) timer = setTimeout(flush, 5000);
}

export function recordMissingKey(event: MissEvent): void {
  if (typeof window === 'undefined' || !event.key) return;
  const id = `${event.locale}::${event.key}`;
  if (!pending.has(id)) pending.set(id, event);
  if (pending.size >= MAX_BATCH) void flush();
  else timer ??= setTimeout(flush, 5000);
}
