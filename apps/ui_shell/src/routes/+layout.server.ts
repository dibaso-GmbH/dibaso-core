// Request locale (resolved in hooks.server.ts) and its active label bundle, so the first server-rendered paint is already localised.
import type { LayoutServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: LayoutServerLoad = async (event) => {
  const { locale } = event.locals;
  const labels = await backendJson(event, `/v1/ui/labels/${encodeURIComponent(locale)}?scope=active`).catch(() => ({}));
  return { locale, bundle: labels.keys ?? {}, snapshotId: labels.snapshot_id ?? null, bundleEtag: labels.bundle_etag ?? null };
};
