<script lang="ts">
  import { apiPost } from '$lib/api/client';
  let { data } = $props();

  let status = $state('awaiting_user_confirmation');
  let message = $state('Approval required for this action.');
  let busy = $state(false);

  async function approve() {
    busy = true;
    try {
      const res = await apiPost('/v1/examples/master-data/hitl/approve', { responseId: data.taskId });
      status = res.status ?? 'approved';
      message = res.message ?? 'Contact creation approved.';
    } catch (e) {
      message = e instanceof Error ? e.message : 'Approve failed';
    } finally {
      busy = false;
    }
  }

  async function reject() {
    busy = true;
    try {
      const res = await apiPost('/v1/examples/master-data/hitl/reject', {
        responseId: data.taskId,
        reason: 'Rejected from UI shell'
      });
      status = res.status ?? 'rejected';
      message = res.message ?? 'Contact creation rejected.';
    } catch (e) {
      message = e instanceof Error ? e.message : 'Reject failed';
    } finally {
      busy = false;
    }
  }
</script>

<h1>Approval Task</h1>
<p>Task / Response ID: <code>{data.taskId}</code></p>
<p>Status: <strong>{status}</strong></p>
<p>{message}</p>

{#if status === 'awaiting_user_confirmation'}
  <div style="display:flex; gap:1rem;">
    <button onclick={approve} disabled={busy}>Approve</button>
    <button onclick={reject} disabled={busy}>Reject</button>
  </div>
{/if}
