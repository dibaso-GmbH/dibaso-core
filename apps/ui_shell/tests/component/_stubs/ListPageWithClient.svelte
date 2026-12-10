<!-- Test harness: the entity list page inside a QueryClientProvider, as the root layout provides it. -->
<script lang="ts">
  import { QueryClient, QueryClientProvider } from '@tanstack/svelte-query';
  import ListPage from '../../../src/routes/(app)/e/[entity]/list/+page.svelte';

  let { data } = $props();
</script>

<QueryClientProvider client={new QueryClient()}>
  <ListPage {data} />
</QueryClientProvider>
