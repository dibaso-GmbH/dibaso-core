<!-- Root layout: hydrates the label bundle of +layout.ts before the first paint, revalidates it after 5 minutes hidden, flushes i18n-miss telemetry on pagehide. -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { QueryClient, QueryClientProvider } from '@tanstack/svelte-query';
  import ServiceAvailabilityBanner from '#lib/components/ServiceAvailabilityBanner.svelte';
  import { flush as flushI18nMiss } from '#lib/i18n/missTelemetry.ts';
  import { hydrateI18n, locale, setLocale } from '#lib/stores/i18n.ts';
  import { fetchServiceAvailability } from '#lib/stores/serviceAvailability.ts';
  import '#lib/styles.css';

  let { data, children } = $props();

  const queryClient = new QueryClient({ defaultOptions: { queries: { staleTime: 30_000, gcTime: 300_000, refetchOnWindowFocus: false } } });

  // svelte-ignore state_referenced_locally
  hydrateI18n(data);

  onMount(() => {
    fetchServiceAvailability();
    let hiddenAt = 0;
    const onVisibility = () => {
      if (document.hidden) hiddenAt = Date.now();
      else if (hiddenAt && Date.now() - hiddenAt > 5 * 60 * 1000) setLocale($locale).catch(() => {});
    };
    const onPageHide = () => void flushI18nMiss();
    document.addEventListener('visibilitychange', onVisibility);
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
