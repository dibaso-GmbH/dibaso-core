<script lang="ts">
	import { t } from '$lib/stores/i18n';
	let { data } = $props();
</script>

<h1>{$t('workflow.run.title')}</h1>

{#if data.error}
	<p class="error">{data.error}</p>
{/if}

{#if data.run}
	<section>
		<h2>{data.run.slug} v{data.run.version}</h2>
		<dl>
			<dt>{$t('workflow.run.field.run_id')}</dt>
			<dd>{data.run.run_id}</dd>
			<dt>{$t('workflow.run.field.status')}</dt>
			<dd>{data.run.status}</dd>
			<dt>{$t('workflow.run.field.started')}</dt>
			<dd>{data.run.started_at ? new Date(data.run.started_at).toLocaleString() : '—'}</dd>
			<dt>{$t('workflow.run.field.ended')}</dt>
			<dd>{data.run.ended_at ? new Date(data.run.ended_at).toLocaleString() : '—'}</dd>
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
						<th>Node</th>
						<th>{$t('workflow.run.tasks.col.status')}</th>
						<th>{$t('workflow.run.tasks.col.actor')}</th>
						<th>{$t('workflow.run.tasks.col.attempt')}</th>
						<th>{$t('workflow.run.tasks.col.started')}</th>
						<th>{$t('workflow.run.tasks.col.ended')}</th>
						<th>{$t('workflow.run.tasks.col.actions')}</th>
					</tr>
				</thead>
				<tbody>
					{#each data.tasks as task}
						<tr>
							<td>{task.node_key}</td>
							<td>{task.status}</td>
							<td>{task.actor_kind}</td>
							<td>{task.attempt}</td>
							<td>{task.started_at ? new Date(task.started_at).toLocaleString() : '—'}</td>
							<td>{task.ended_at ? new Date(task.ended_at).toLocaleString() : '—'}</td>
							<td>
								{#if task.status === 'WAITING_APPROVAL'}
									<form method="POST" action="/api/v1/workflow-tasks/{task.task_id}/approve">
										<button type="submit">{$t('workflow.task.action.approve')}</button>
									</form>
								{/if}
								{#if task.status === 'WAITING_INPUT'}
									<form method="POST" action="/api/v1/workflow-tasks/{task.task_id}/submit">
										<button type="submit">{$t('workflow.task.action.submit')}</button>
									</form>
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
				{#each data.events as event}
					<li>
						<strong>{event.event_type}</strong>
						{#if event.from_status}
							{event.from_status} → {event.to_status}
						{/if}
						<span class="meta">
							{new Date(event.created_at).toLocaleString()}
							{#if event.actor}by {event.actor}{/if}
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
