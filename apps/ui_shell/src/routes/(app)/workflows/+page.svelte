<script lang="ts">
	import { t } from '$lib/stores/i18n';
	let { data } = $props();
</script>

<h1>{$t('page.workflows.title')}</h1>

{#if data.error}
	<p class="error">{data.error}</p>
{/if}

{#if data.workflows && data.workflows.length > 0}
	<table>
		<thead>
			<tr>
				<th>{$t('page.workflows.col.slug')}</th>
				<th>{$t('page.workflows.col.version')}</th>
				<th>{$t('page.workflows.col.enabled')}</th>
				<th>{$t('page.workflows.col.source')}</th>
				<th>{$t('page.workflows.col.created')}</th>
				<th>{$t('page.workflows.col.actions')}</th>
			</tr>
		</thead>
		<tbody>
			{#each data.workflows as wf}
				<tr>
					<td>{wf.slug}</td>
					<td>{wf.version}</td>
					<td>{wf.enabled ? '✅' : '❌'}</td>
					<td>{wf.source_kind}</td>
					<td>{new Date(wf.created_at).toLocaleDateString()}</td>
					<td>
						<a href="/workflows/{wf.slug}/runs">{$t('nav.workflow_runs')}</a>
					</td>
				</tr>
			{/each}
		</tbody>
	</table>
{:else}
	<p>{$t('page.workflows.empty')}</p>
{/if}
