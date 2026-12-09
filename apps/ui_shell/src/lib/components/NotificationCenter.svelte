<script lang="ts">
  import { onMount, onDestroy } from 'svelte';
  import { apiGet, apiPost } from '#lib/api/client.ts';
  import { connectCollabStream, type CollabSSEEvent } from '#lib/collaboration/eventSource.ts';
  import { t } from '#lib/stores/i18n.ts';
  import { resolve } from '$app/paths';

  const RUN_URN = 'urn:dibaso:workflow:run:';

  interface InboxItem {
    inbox_id: string;
    event_id: string;
    delivery_state: string;
    event_type: string | null;
    event_subject: string | null;
    event_resource_urn: string | null;
    event_time: string | null;
    created_at: string;
  }

  let items: InboxItem[] = [];
  let open = false;
  let loading = false;
  let error: string | null = null;
  let cleanup: (() => void) | null = null;

  $: unreadCount = items.filter((i) => i.delivery_state === 'PENDING').length;

  async function loadInbox() {
    loading = true;
    error = null;
    try {
      items = (await apiGet('/v1/collab/inbox?limit=50')) as InboxItem[];
    } catch (e) {
      error = e instanceof Error ? e.message : $t('notification.center.error.load');
    } finally {
      loading = false;
    }
  }

  async function markRead(item: InboxItem) {
    await apiPost(`/v1/collab/inbox/${item.inbox_id}/read`, {});
    item.delivery_state = 'READ';
    items = [...items];
  }

  async function dismiss(item: InboxItem) {
    await apiPost(`/v1/collab/inbox/${item.inbox_id}/dismiss`, {});
    items = items.filter((i) => i.inbox_id !== item.inbox_id);
  }

  function handleSSE(event: CollabSSEEvent) {
    if (event.type.startsWith('collab.')) {
      loadInbox();
    }
  }

  function toggle() {
    open = !open;
    if (open && items.length === 0) loadInbox();
  }

  onMount(() => {
    loadInbox();
    cleanup = connectCollabStream(handleSSE);
  });

  onDestroy(() => {
    cleanup?.();
  });
</script>

<div class="notification-center">
  <button type="button" class="bell" on:click={toggle} aria-label={$t('notification.center.title')}>
    🔔
    {#if unreadCount > 0}
      <span class="badge">{unreadCount}</span>
    {/if}
  </button>

  {#if open}
    <div class="dropdown">
      <h4>{$t('notification.center.title')}</h4>
      {#if loading}
        <p class="muted">{$t('common.state.loading')}</p>
      {:else if error}
        <p class="error">{error}</p>
      {:else if items.length === 0}
        <p class="muted">{$t('notification.center.empty')}</p>
      {:else}
        <ul>
          {#each items as item (item.inbox_id)}
            <li class:unread={item.delivery_state === 'PENDING'}>
              <div class="item-body">
                <span class="subject">{item.event_subject ?? item.event_type ?? $t('notification.center.fallback_subject')}</span>
                {#if item.event_resource_urn?.startsWith(RUN_URN)}
                  <a href={resolve(`workflow-runs/${item.event_resource_urn.slice(RUN_URN.length)}`)} class="resource-link">{$t('notification.center.action.open')}</a>
                {/if}
              </div>
              <div class="item-actions">
                {#if item.delivery_state === 'PENDING'}
                  <button type="button" on:click={() => markRead(item)}>{$t('notification.center.action.read')}</button>
                {/if}
                <button type="button" on:click={() => dismiss(item)}>{$t('notification.center.action.dismiss')}</button>
              </div>
            </li>
          {/each}
        </ul>
      {/if}
    </div>
  {/if}
</div>

<style>
  .notification-center { position: relative; display: inline-block; }
  .bell { background: none; border: none; font-size: 1.25rem; cursor: pointer; position: relative; }
  .badge {
    position: absolute; top: -4px; right: -6px;
    background: #f04438; color: #fff; font-size: 0.7rem;
    border-radius: 999px; padding: 0.1rem 0.35rem; font-weight: 700;
  }
  .dropdown {
    position: absolute; top: 100%; right: 0;
    width: 340px; max-height: 420px; overflow-y: auto;
    background: #fff; border: 1px solid #eaecf0;
    border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    padding: 0.75rem; z-index: 100;
  }
  h4 { margin: 0 0 0.5rem 0; }
  ul { list-style: none; padding: 0; margin: 0; }
  li { padding: 0.5rem 0; border-bottom: 1px solid #f2f4f7; }
  li.unread { font-weight: 600; }
  .item-body { display: flex; justify-content: space-between; align-items: center; }
  .subject { flex: 1; }
  .resource-link { font-size: 0.85rem; color: #6941c6; margin-left: 0.5rem; }
  .item-actions { display: flex; gap: 0.25rem; margin-top: 0.25rem; }
  .item-actions button { font-size: 0.8rem; padding: 0.2rem 0.5rem; border: 1px solid #d0d5dd; border-radius: 6px; background: #fff; cursor: pointer; }
  .muted { color: #475467; font-size: 0.9rem; }
  .error { color: #b42318; font-size: 0.9rem; }
</style>
