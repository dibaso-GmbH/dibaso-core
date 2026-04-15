<script lang="ts">
  import { QueryClientProvider } from '@tanstack/svelte-query';
  import { queryClient } from '$lib/api/queryClient';
  import { fetchServiceAvailability } from '$lib/stores/serviceAvailability';
  import ServiceAvailabilityBanner from '$lib/components/ServiceAvailabilityBanner.svelte';
  import '$lib/styles.css';
  import { onMount } from 'svelte';
  let { children } = $props();

  onMount(() => {
    const apiBase = import.meta.env.VITE_DIBASO_API_BASE_URL ?? '';
    fetchServiceAvailability(apiBase);
  });
</script>

<QueryClientProvider client={queryClient}>
  <ServiceAvailabilityBanner />
  {@render children()}
</QueryClientProvider>
