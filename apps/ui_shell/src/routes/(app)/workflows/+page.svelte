<script lang="ts">
	let { data } = $props();
</script>

<h1>Workflows</h1>

{#if data.error}
	<p class="error">{data.error}</p>
{/if}

{#if data.workflows && data.workflows.length > 0}
	<table>
		<thead>
			<tr>
				<th>Slug</th>
				<th>Version</th>
				<th>Enabled</th>
				<th>Source</th>
				<th>Created</th>
				<th>Actions</th>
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
						<a href="/workflows/{wf.slug}/runs">Runs</a>
					</td>
				</tr>
			{/each}
		</tbody>
	</table>
{:else}
	<p>No workflow definitions found.</p>
{/if}
