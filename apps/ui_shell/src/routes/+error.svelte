<!-- Route error page: status, error message and a link home. -->
<script lang="ts">
  import { page } from '$app/state';
  import { t } from '#lib/stores/i18n.ts';
</script>

<h1>{page.status} — {$t('page.error.title')}</h1>
<p>{page.error?.message ?? $t('page.error.message')}</p>
<a href="/">{$t('page.error.home')}</a>
