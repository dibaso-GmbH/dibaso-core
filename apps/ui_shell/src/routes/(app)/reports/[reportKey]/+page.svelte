<script lang="ts">
  import { t } from '#lib/stores/i18n.ts';
  let { data } = $props();
</script>

<h1>{$t('page.report.title')}</h1>
<p>{$t('page.report.field.job_id')}: {data.job?.jobId ?? data.reportKey}</p>
<p>{$t('page.report.field.status')}: {data.job?.status ?? 'UNKNOWN'}</p>

{#if data.job?.artifact?.artifactId}
  <p>{$t('page.report.field.artifact_id')}: {data.job.artifact.artifactId}</p>
{/if}
