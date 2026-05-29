<script lang="ts">
  import { onMount } from 'svelte';
  import { apiGet, apiPost } from '$lib/api/client';
  import { t } from '$lib/stores/i18n';

  interface HitlItem {
    response_id: string;
    status: string;
    payload: Record<string, unknown>;
    created_at: string;
  }

  let items: HitlItem[] = $state([]);
  let loading = $state(false);
  let error: string | null = $state(null);

  async function refresh() {
    loading = true;
    error = null;
    try {
      items = await apiGet('/v1/examples/master-data/hitl/pending') as HitlItem[];
    } catch (e) {
      error = e instanceof Error ? e.message : $t('approval.error.load');
    } finally {
      loading = false;
    }
  }

  async function approve(responseId: string) {
    try {
      await apiPost('/v1/examples/master-data/hitl/approve', { responseId });
      items = items.filter((i) => i.response_id !== responseId);
    } catch (e) {
      error = e instanceof Error ? e.message : $t('approval.action.approve_failed');
    }
  }

  async function reject(responseId: string) {
    try {
      await apiPost('/v1/examples/master-data/hitl/reject', { responseId, reason: 'Rejected from UI' });
      items = items.filter((i) => i.response_id !== responseId);
    } catch (e) {
      error = e instanceof Error ? e.message : $t('approval.action.reject_failed');
    }
  }

  onMount(() => { refresh(); });
</script>

<section>
  <h3>{$t('approval.title')} <button class="refresh-btn" onclick={refresh} disabled={loading} title={$t('common.action.refresh')}>↻</button></h3>

  {#if loading}
    <p class="muted">{$t('common.state.loading')}</p>
  {:else if error}
    <p class="error">{error}</p>
  {:else if items.length === 0}
    <p class="muted">{$t('approval.empty')}</p>
  {:else}
    <ul class="hitl-list">
      {#each items as item (item.response_id)}
        <li class="hitl-card">
          <div class="hitl-meta">
            <strong>{item.payload?.first_name ?? ''} {item.payload?.last_name ?? ''}</strong>
            <span class="timestamp">{new Date(item.created_at).toLocaleString()}</span>
          </div>
          {#if item.payload?.street_line}
            <div class="hitl-detail">{item.payload.street_line}</div>
          {/if}
          <div class="hitl-actions">
            <button class="btn-approve" onclick={() => approve(item.response_id)}>{$t('approval.action.approve')}</button>
            <button class="btn-reject" onclick={() => reject(item.response_id)}>{$t('task.action.reject')}</button>
          </div>
        </li>
      {/each}
    </ul>
  {/if}
</section>

<style>
  section { font-size: 0.875rem; }
  h3 { display: flex; align-items: center; gap: 0.5rem; margin: 0 0 0.75rem; font-size: 1rem; }
  .refresh-btn { background: none; border: none; cursor: pointer; font-size: 1rem; padding: 0; }
  .muted { color: #6b7280; }
  .error { color: #dc2626; }
  .hitl-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 0.5rem; }
  .hitl-card { border: 1px solid #eaecf0; border-radius: 8px; padding: 0.75rem; background: #fafafa; }
  .hitl-meta { display: flex; justify-content: space-between; align-items: baseline; }
  .timestamp { font-size: 0.75rem; color: #9ca3af; }
  .hitl-detail { color: #6b7280; margin: 0.25rem 0; }
  .hitl-actions { display: flex; gap: 0.5rem; margin-top: 0.5rem; }
  .btn-approve, .btn-reject { border: none; border-radius: 4px; padding: 0.25rem 0.75rem; cursor: pointer; font-size: 0.8125rem; }
  .btn-approve { background: #059669; color: white; }
  .btn-approve:hover { background: #047857; }
  .btn-reject { background: #dc2626; color: white; }
  .btn-reject:hover { background: #b91c1c; }
</style>
