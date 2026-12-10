<!-- What an AI model may read of each field (plan 199 C2): labels and levels only, no data; a withheld field can be requested for release. -->
<script lang="ts">
	import { formatDate } from '@dibaso/formatting';
	import { apiPost } from '#lib/api/client.ts';
	import { locale, t } from '#lib/stores/i18n.ts';
	let { data } = $props();

	let filter = $state('');
	let column: string | null = $state(null);
	let until = $state('');
	let reason = $state('');
	let message: string | null = $state(null);

	const level = (value: string) => $t(value === 'CLEAR' ? 'page.ai_access.readable' : 'page.ai_access.withheld');

	async function request() {
		try {
			await apiPost('/v1/ai/clearance/releases', { column, until, reason });
			message = $t('page.ai_access.requested');
			column = null;
		} catch (e) {
			message = (e as Error).message;
		}
	}
</script>

<h1>{$t('page.ai_access.title')}</h1>
<p>{$t('page.ai_access.intro')}</p>

{#if data.failed}
	<p class="error">{$t('common.state.failed_to_load')}</p>
{/if}
{#if message}
	<p data-testid="ai-access-message">{message}</p>
{/if}

{#if column}
	<form data-testid="ai-access-request" onsubmit={(event) => (event.preventDefault(), request())}>
		<p>{$t('page.ai_access.request_for')} <code>{column}</code></p>
		<label>{$t('page.ai_access.until')} <input type="date" bind:value={until} required /></label>
		<label>{$t('page.ai_access.reason')} <input bind:value={reason} required /></label>
		<button type="submit">{$t('page.ai_access.request')}</button>
	</form>
{/if}

<label>{$t('page.ai_access.filter')} <input bind:value={filter} /></label>
<table>
	<thead>
		<tr>
			<th>{$t('page.ai_access.col.field')}</th>
			<th>{$t('page.ai_access.col.classification')}</th>
			<th>{$t('page.ai_access.col.local')}</th>
			<th>{$t('page.ai_access.col.external')}</th>
			<th>{$t('page.ai_access.col.released_until')}</th>
			<th></th>
		</tr>
	</thead>
	<tbody>
		{#each data.fields.filter((f: { column: string }) => f.column.includes(filter)) as field (field.column)}
			<tr>
				<td><code>{field.column}</code></td>
				<td>{field.classification}</td>
				<td>{level(field.local)}</td>
				<td>{level(field.external)}</td>
				<td>{field.released_until ? formatDate(field.released_until, $locale) : ''}</td>
				<td>
					{#if field.local === 'CLEAR' && field.external !== 'CLEAR'}
						<button onclick={() => (column = field.column)}>{$t('page.ai_access.request')}</button>
					{/if}
				</td>
			</tr>
		{/each}
	</tbody>
</table>
