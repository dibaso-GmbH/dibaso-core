<script lang="ts">
  import { page } from '$app/state';
  const q = $derived(page.url.searchParams.get('q') ?? '');
</script>

<h1>Search</h1>
<p>Query: {q}</p>
<p>The omnibar can resolve to a card view, a list view, or a future chat/action flow.</p>
