<script lang="ts">
	let { data } = $props();
</script>

<h1>Workflow Run</h1>

{#if data.error}
	<p class="error">{data.error}</p>
{/if}

{#if data.run}
	<section>
		<h2>{data.run.slug} v{data.run.version}</h2>
		<dl>
			<dt>Run ID</dt>
			<dd>{data.run.run_id}</dd>
			<dt>Status</dt>
			<dd>{data.run.status}</dd>
			<dt>Started</dt>
			<dd>{data.run.started_at ? new Date(data.run.started_at).toLocaleString() : '—'}</dd>
			<dt>Ended</dt>
			<dd>{data.run.ended_at ? new Date(data.run.ended_at).toLocaleString() : '—'}</dd>
			<dt>Trigger</dt>
			<dd>{data.run.trigger_kind}</dd>
			<dt>Revision</dt>
			<dd>{data.run.run_revision}</dd>
		</dl>
	</section>

	<section>
		<h2>Tasks</h2>
		{#if data.tasks.length > 0}
			<table>
				<thead>
					<tr>
						<th>Node</th>
						<th>Status</th>
						<th>Actor</th>
						<th>Attempt</th>
						<th>Started</th>
						<th>Ended</th>
						<th>Actions</th>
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
										<button type="submit">Approve</button>
									</form>
								{/if}
								{#if task.status === 'WAITING_INPUT'}
									<form method="POST" action="/api/v1/workflow-tasks/{task.task_id}/submit">
										<button type="submit">Submit</button>
									</form>
								{/if}
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		{:else}
			<p>No tasks yet.</p>
		{/if}
	</section>

	<section>
		<h2>Timeline</h2>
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
			<p>No events yet.</p>
		{/if}
	</section>
{:else}
	<p>Run not found.</p>
{/if}
