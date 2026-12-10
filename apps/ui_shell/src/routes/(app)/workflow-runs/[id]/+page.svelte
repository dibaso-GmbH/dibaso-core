<script lang="ts">
	import { formatDateTime } from '@dibaso/formatting';
	import { refreshAll } from '$app/navigation';
	import { apiPost } from '#lib/api/client.ts';
	import { locale, t } from '#lib/stores/i18n.ts';
	let { data } = $props();
	let error = $state('');
	const when = (iso: string | null) => (iso ? formatDateTime(iso, $locale) : '—');
	const status = (value: string) => $t(`ui.workflow.status.${value}`);

	async function act(taskId: string, action: 'approve' | 'submit') {
		error = '';
		try {
			await apiPost(`/v1/workflow-tasks/${taskId}/${action}`, {});
			await refreshAll();
		} catch (e) {
			error = (e as Error).message;
		}
	}
</script>

<h1>{$t('workflow.run.title')}</h1>

{#if error}
	<p class="error">{error}</p>
{/if}

{#if data.failed}
	<p class="error">{$t('common.state.failed_to_load')}</p>
{:else if data.run}
	<section>
		<h2>{data.run.slug} v{data.run.version}</h2>
		<dl>
			<dt>{$t('workflow.run.field.run_id')}</dt>
			<dd>{data.run.run_id}</dd>
			<dt>{$t('workflow.run.field.status')}</dt>
			<dd>{status(data.run.status)}</dd>
			<dt>{$t('workflow.run.field.started')}</dt>
			<dd>{when(data.run.started_at)}</dd>
			<dt>{$t('workflow.run.field.ended')}</dt>
			<dd>{when(data.run.ended_at)}</dd>
			<dt>{$t('workflow.run.field.trigger')}</dt>
			<dd>{data.run.trigger_kind}</dd>
			<dt>{$t('workflow.run.field.revision')}</dt>
			<dd>{data.run.run_revision}</dd>
		</dl>
	</section>

	<section>
		<h2>{$t('workflow.run.tasks.title')}</h2>
		{#if data.tasks.length > 0}
			<table>
				<thead>
					<tr>
						<th>{$t('workflow.run.tasks.col.node')}</th>
						<th>{$t('workflow.run.tasks.col.status')}</th>
						<th>{$t('workflow.run.tasks.col.actor')}</th>
						<th>{$t('workflow.run.tasks.col.attempt')}</th>
						<th>{$t('workflow.run.tasks.col.started')}</th>
						<th>{$t('workflow.run.tasks.col.ended')}</th>
						<th>{$t('workflow.run.tasks.col.actions')}</th>
					</tr>
				</thead>
				<tbody>
					{#each data.tasks as task (task.task_id)}
						<tr>
							<td>{task.node_key}</td>
							<td>{status(task.status)}</td>
							<td>{task.actor_kind}</td>
							<td>{task.attempt}</td>
							<td>{when(task.started_at)}</td>
							<td>{when(task.ended_at)}</td>
							<td>
								{#if task.status === 'WAITING_APPROVAL'}
									<button type="button" data-testid="task-action" onclick={() => act(task.task_id, 'approve')}>{$t('workflow.task.action.approve')}</button>
								{:else if task.status === 'WAITING_INPUT'}
									<button type="button" data-testid="task-action" onclick={() => act(task.task_id, 'submit')}>{$t('workflow.task.action.submit')}</button>
								{/if}
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{:else}
			<p>{$t('workflow.run.tasks.empty')}</p>
		{/if}
	</section>

	<section>
		<h2>{$t('workflow.run.timeline.title')}</h2>
		{#if data.events.length > 0}
			<ul>
				{#each data.events as event (event.event_id)}
					<li>
						<strong>{event.event_type}</strong>
						{#if event.from_status}
							{status(event.from_status)} → {status(event.to_status)}
						{/if}
						<span class="meta">
							{when(event.created_at)}
							{#if event.actor}{$t('workflow.run.timeline.by', { actor: event.actor })}{/if}
						</span>
					</li>
				{/each}
			</ul>
		{:else}
			<p>{$t('workflow.run.timeline.empty')}</p>
		{/if}
	</section>
{:else}
	<p>{$t('workflow.run.not_found')}</p>
{/if}
