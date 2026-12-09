<script lang="ts">
  import { page } from '$app/state';
  import { t } from '#lib/stores/i18n.ts';
  const q = $derived(page.url.searchParams.get('q') ?? '');
</script>

<h1>{$t('search.title')}</h1>
<p>{$t('search.query_label')}: {q}</p>
<p>{$t('search.intro')}</p>
