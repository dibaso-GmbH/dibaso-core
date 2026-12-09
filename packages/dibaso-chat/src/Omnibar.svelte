<!-- Omnibar: query input with Go, plus a history panel; the host supplies localized labels and handles submit/history events. -->
<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  import { formatDateTime } from '@dibaso/formatting';

  export let placeholder: string;
  export let goLabel: string;
  export let historyTitle: string;
  export let recentLabel: string;
  export let clearLabel: string;
  export let emptyLabel: string;
  export let locale: string;
  export let value = '';
  export let historyItems: Array<{ log_id: string; created_at: string; original_query: string }> = [];
  export let showHistory = false;

  const dispatch = createEventDispatcher<{
    submit: { query: string };
    toggleHistory: void;
    clearHistory: void;
    selectHistory: { query: string };
  }>();

  const submit = () => dispatch('submit', { query: value.trim() });
</script>

<div class="omnibar-wrapper">
  <div class="omnibar">
    <input bind:value placeholder={placeholder} on:keydown={(e) => e.key === 'Enter' && submit()} data-testid="omnibar-input" />
    <button on:click={submit} data-testid="omnibar-go">{goLabel}</button>
    <button class="history-btn" on:click={() => dispatch('toggleHistory')} data-testid="omnibar-history-toggle" title={historyTitle}>⏱</button>
  </div>
  {#if showHistory}
    <div class="history-panel" data-testid="omnibar-history-panel">
      <header class="history-header">
        <span>{recentLabel}</span>
        <button class="clear-btn" on:click={() => dispatch('clearHistory')} data-testid="omnibar-history-clear">{clearLabel}</button>
      </header>
      {#if historyItems.length === 0}
        <p class="history-empty" data-testid="omnibar-history-empty">{emptyLabel}</p>
      {:else}
        <ul class="history-list">
          {#each historyItems as item (item.log_id)}
            <li>
              <button class="history-item" data-testid="omnibar-history-item" on:click={() => { value = item.original_query; dispatch('selectHistory', { query: value }); }}>
                <span class="query">{item.original_query}</span>
                <time class="ts">{formatDateTime(item.created_at, locale)}</time>
              </button>
            </li>
          {/each}
        </ul>
      {/if}
    </div>
  {/if}
</div>

<style>
  .omnibar-wrapper { position: relative; }
  .omnibar { display: grid; grid-template-columns: 1fr auto auto; gap: 0.75rem; align-items: center; }
  input {
    width: 100%;
    border: 1px solid #d0d5dd;
    border-radius: 0.75rem;
    padding: 0.85rem 1rem;
    font-size: 0.95rem;
  }
  button {
    border: none;
    background: #155eef;
    color: white;
    border-radius: 0.75rem;
    padding: 0.85rem 1.25rem;
    cursor: pointer;
  }
  .history-btn { background: #64748b; padding: 0.85rem 0.75rem; font-size: 1rem; }
  .history-panel {
    position: absolute; top: 100%; left: 0; right: 0; z-index: 50;
    margin-top: 0.25rem; background: white; border: 1px solid #e2e8f0;
    border-radius: 0.5rem; box-shadow: 0 4px 12px rgba(0,0,0,0.08);
    max-height: 320px; overflow-y: auto;
  }
  .history-header { display: flex; justify-content: space-between; align-items: center; padding: 0.5rem 0.75rem; border-bottom: 1px solid #f1f5f9; font-size: 0.85rem; color: #475569; }
  .clear-btn { background: transparent; color: #dc2626; font-size: 0.8rem; padding: 0.25rem 0.5rem; border: 1px solid #fecaca; border-radius: 0.25rem; }
  .history-empty { padding: 0.75rem; color: #94a3b8; font-size: 0.85rem; text-align: center; }
  .history-list { list-style: none; margin: 0; padding: 0; }
  .history-item { display: flex; justify-content: space-between; align-items: center; width: 100%; background: transparent; color: #0f172a; border: none; border-radius: 0; padding: 0.5rem 0.75rem; cursor: pointer; text-align: left; font: inherit; }
  .history-item:hover { background: #f8fafc; }
  .query { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .ts { flex-shrink: 0; margin-left: 0.75rem; font-size: 0.75rem; color: #94a3b8; }
</style>
