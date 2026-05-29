import type { LayoutServerLoad } from './$types';

/**
 * Resolve the active locale and pre-fetch its label bundle (plan 152 P6).
 *
 * Locale priority order:
 *   1. `dibaso_locale` cookie (set by the user via /settings)
 *   2. `Accept-Language` header (first tag)
 *   3. `en-US` default
 *
 * The bundle is fetched server-side using SvelteKit's `fetch` (which
 * resolves the relative proxy path against the app origin and forwards
 * the request cookies) so the very first paint is already localised.
 * If the backend is unavailable the layout falls back to the built-in
 * catalog on the client.
 */
function resolveLocale(
  request: Request,
  cookies: { get: (name: string) => string | undefined }
): string {
  const cookieLocale = cookies.get('dibaso_locale');
  if (cookieLocale) return cookieLocale;
  const accept = request.headers.get('accept-language') ?? '';
  const first = accept.split(',')[0]?.trim();
  if (first) return first;
  return 'en-US';
}

export const load: LayoutServerLoad = async ({ request, cookies, fetch }) => {
  const locale = resolveLocale(request, cookies);

  let bundle: Record<string, string> = {};
  let bundleEtag: string | null = null;
  let snapshotId: string | null = null;
  try {
    const res = await fetch(
      `/api/backend/v1/ui/labels/${encodeURIComponent(locale)}?scope=active`
    );
    if (res.ok) {
      const data = (await res.json()) as {
        keys?: Record<string, string>;
        snapshot_id?: string;
        bundle_etag?: string;
      };
      bundle = data.keys ?? {};
      snapshotId = data.snapshot_id ?? null;
      bundleEtag = data.bundle_etag ?? res.headers.get('etag');
    }
  } catch {
    // Leave bundle empty; the client hydrates the fallback catalog.
  }

  return { appName: 'dibaso Framework UI', locale, bundle, bundleEtag, snapshotId };
};
