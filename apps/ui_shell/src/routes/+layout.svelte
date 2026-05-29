<script lang="ts">
  import { QueryClientProvider } from '@tanstack/svelte-query';
  import { queryClient } from '$lib/api/queryClient';
  import { fetchServiceAvailability } from '$lib/stores/serviceAvailability';
  import ServiceAvailabilityBanner from '$lib/components/ServiceAvailabilityBanner.svelte';
  import { hydrateI18n, setLocale, refresh } from '$lib/stores/i18n';
  import { flush as flushI18nMiss } from '$lib/i18n/missTelemetry';  import { seedBundle } from '$lib/ui/i18n';
  import '$lib/styles.css';
  import { onMount } from 'svelte';
  let { data, children } = $props();

  const RTL_LANGUAGES = new Set(['ar', 'he', 'fa', 'ur', 'ps', 'sd', 'yi', 'dv', 'ckb']);
  function langOf(loc: string): string {
    return (loc.split('-')[0] || 'en').toLowerCase();
  }
  function dirOf(loc: string): 'ltr' | 'rtl' {
    return RTL_LANGUAGES.has(langOf(loc)) ? 'rtl' : 'ltr';
  }

  // Plan 152 P6 / 165 D1: hydrate the SSR-resolved locale + bundle (plus the
  // active snapshot version) synchronously so the very first paint (server
  // and client) is already localised. Intentionally captures the initial
  // `data` value (stable for the lifetime of the page).
  {
    // svelte-ignore state_referenced_locally
    const ssrLocale = data?.locale ?? 'en-US';
    // svelte-ignore state_referenced_locally
    const ssrBundle = data?.bundle ?? {};
    const merged = seedBundle(ssrLocale, ssrBundle);
    hydrateI18n({
      locale: ssrLocale,
      bundle: merged,
      // svelte-ignore state_referenced_locally
      snapshotId: data?.snapshotId ?? null,
      // svelte-ignore state_referenced_locally
      bundleEtag: data?.bundleEtag ?? null
    });
  }

  onMount(() => {
    const apiBase = import.meta.env.VITE_DIBASO_API_BASE_URL ?? '';
    fetchServiceAvailability(apiBase);
    // Keep <html lang dir> in sync after client-side navigation / locale change.
    const loc = data?.locale ?? 'en-US';
    document.documentElement.lang = langOf(loc);
    document.documentElement.dir = dirOf(loc);
    // Refresh the bundle from the backend in case the SSR fetch was skipped
    // or stale; `loadBundle` short-circuits when already cached.
    setLocale(loc).catch(() => {
      /* fallback bundle is used automatically */
    });

    // Plan 165 D1: revalidate the active bundle when the tab regains focus
    // after being idle for >5 minutes (cheap ETag check; no-op when unchanged).
    const IDLE_MS = 5 * 60 * 1000;
    let hiddenAt = 0;
    const onVisibility = () => {
      if (document.hidden) {
        hiddenAt = Date.now();
        return;
      }
      if (hiddenAt && Date.now() - hiddenAt > IDLE_MS) {
        refresh().catch(() => {
          /* keep current bundle on failure */
        });
      }
      hiddenAt = 0;
    };
    document.addEventListener('visibilitychange', onVisibility);
    // Plan 165 E0: drain any queued i18n missing-key events before the tab
    // is backgrounded or unloaded so they are not lost.
    const onPageHide = () => {
      void flushI18nMiss();
    };
    window.addEventListener('pagehide', onPageHide);
    return () => {
      document.removeEventListener('visibilitychange', onVisibility);
      window.removeEventListener('pagehide', onPageHide);
    };
  });
</script>

<QueryClientProvider client={queryClient}>
  <ServiceAvailabilityBanner />
  {@render children()}
</QueryClientProvider>
