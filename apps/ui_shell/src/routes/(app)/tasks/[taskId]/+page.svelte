<script lang="ts">
  import { apiPost } from '#lib/api/client.ts';
  import { t } from '#lib/stores/i18n.ts';
  let { data } = $props();

  let status = $state('WAITING_APPROVAL');
  let message: string | null = $state(null);
  let busy = $state(false);

  async function decide(decision: 'approve' | 'reject') {
    busy = true;
    try {
      status = (await apiPost(`/v1/hitl/${decision}`, { responseId: data.taskId })).status;
      message = $t(decision === 'approve' ? 'page.tasks.toast.approved' : 'page.tasks.toast.rejected');
    } catch (e) {
      message = (e as Error).message;
    } finally {
      busy = false;
    }
  }
</script>

<h1>{$t('task.title')}</h1>
<p>{$t('task.field.response_id')}: <code>{data.taskId}</code></p>
<p>{$t('task.field.status')}: <strong>{$t(`ui.workflow.status.${status}`)}</strong></p>
<p>{message ?? $t('task.message.approval_required')}</p>

{#if status === 'WAITING_APPROVAL'}
  <div style="display:flex; gap:1rem;">
    <button data-testid="task-approve" onclick={() => decide('approve')} disabled={busy}>{$t('task.action.approve')}</button>
    <button data-testid="task-reject" onclick={() => decide('reject')} disabled={busy}>{$t('task.action.reject')}</button>
  </div>
{/if}
