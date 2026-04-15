<script lang="ts">
  let { data } = $props();
</script>

<h1>Report Job</h1>
<p>Job ID: {data.job?.jobId ?? data.reportKey}</p>
<p>Status: {data.job?.status ?? 'UNKNOWN'}</p>

{#if data.job?.artifact?.artifactId}
  <p>Artifact ID: {data.job.artifact.artifactId}</p>
{/if}
