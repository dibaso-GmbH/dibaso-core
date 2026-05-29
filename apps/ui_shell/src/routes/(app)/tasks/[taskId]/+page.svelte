<script lang="ts">
  import { apiPost } from '$lib/api/client';
  import { t } from '$lib/stores/i18n';
  let { data } = $props();

  let status = $state('awaiting_user_confirmation');
  let message = $state($t('task.message.approval_required'));
  let busy = $state(false);

  async function approve() {
    busy = true;
    try {
      const res = await apiPost('/v1/examples/master-data/hitl/approve', { responseId: data.taskId });
      status = res.status ?? 'approved';
      message = res.message ?? $t('task.message.contact_creation_approved');
    } catch (e) {
      message = e instanceof Error ? e.message : $t('task.action.approve_failed');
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
      message = res.message ?? $t('task.message.contact_creation_rejected');
    } catch (e) {
      message = e instanceof Error ? e.message : $t('task.action.reject_failed');
    } finally {
      busy = false;
    }
  }
</script>

<h1>{$t('task.title')}</h1>
<p>{$t('task.field.response_id')}: <code>{data.taskId}</code></p>
<p>{$t('task.field.status')}: <strong>{status}</strong></p>
<p>{message}</p>

{#if status === 'awaiting_user_confirmation'}
  <div style="display:flex; gap:1rem;">
    <button onclick={approve} disabled={busy}>{$t('task.action.approve')}</button>
    <button onclick={reject} disabled={busy}>{$t('task.action.reject')}</button>
  </div>
{/if}
