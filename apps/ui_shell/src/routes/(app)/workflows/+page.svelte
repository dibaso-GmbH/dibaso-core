<script lang="ts">
	import { formatDate } from '@dibaso/formatting';
	import { locale, t } from '#lib/stores/i18n.ts';
	let { data } = $props();
</script>

<h1>{$t('page.workflows.title')}</h1>

{#if data.failed}
	<p class="error">{$t('common.state.failed_to_load')}</p>
{/if}

{#if data.workflows.length > 0}
	<table>
		<thead>
			<tr>
				<th>{$t('page.workflows.col.slug')}</th>
				<th>{$t('page.workflows.col.version')}</th>
				<th>{$t('page.workflows.col.enabled')}</th>
				<th>{$t('page.workflows.col.source')}</th>
				<th>{$t('page.workflows.col.created')}</th>
			</tr>
		</thead>
		<tbody>
			{#each data.workflows as wf (wf.workflow_id)}
				<tr>
					<td>{wf.slug}</td>
					<td>{wf.version}</td>
					<td>{$t(wf.enabled ? 'common.yes' : 'common.no')}</td>
					<td>{wf.source_kind}</td>
					<td>{formatDate(wf.created_at, $locale)}</td>
				</tr>
			{/each}
		</tbody>
	</table>
{:else}
	<p>{$t('page.workflows.empty')}</p>
{/if}
