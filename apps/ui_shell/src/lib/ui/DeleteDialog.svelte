<!-- Delete dialog: one preview request (cascade impact, blockers), then a typed confirmation and a single or batch delete with the preview's ETags and token. -->
<script lang="ts">
  import type { DeletePreview } from '@dibaso/ui-contracts';
  import { apiPost, apiDelete } from '#lib/api/client.ts';
  import { t } from '#lib/stores/i18n.ts';

  let { entity, selectedRows, onClose, onDeleted }: {
    entity: string;
    selectedRows: Record<string, unknown>[];
    onClose: () => void;
    onDeleted: () => void;
  } = $props();

  const TOTALS = [
    ['cascade', 'autoDelete'],
    ['detach', 'detach'],
    ['blocker', 'blockers'],
    ['history_preserved', 'historyPreserved']
  ] as const;

  const pks = $derived(selectedRows.map((r) => String(r.party_id ?? r.pk ?? '')));
  let preview: DeletePreview | null = $state(null);
  let confirmText = $state('');
  let busy = $state(false);
  let error: string | null = $state(null);
  let previewAttempted = false;

  $effect(() => {
    if (previewAttempted || pks.length === 0) return;
    previewAttempted = true;
    busy = true;
    apiPost(`/v1/ui/data/${entity}/delete-preview`, { pk_values: pks })
      .then((p) => (preview = p))
      .catch((e) => (error = e.message))
      .finally(() => (busy = false));
  });

  async function commit() {
    busy = true;
    error = null;
    const body = {
      confirmation_text: confirmText,
      if_match: preview!.targetSummary.recordsResolved.map((r) => r.etag),
      preview_token: preview!.previewToken
    };
    try {
      if (pks.length === 1) await apiDelete(`/v1/ui/data/${entity}/${pks[0]}`, body);
      else await apiPost(`/v1/ui/data/${entity}/delete-batch`, { ...body, pk_values: pks });
      onDeleted();
    } catch (e) {
      error = (e as Error).message;
    } finally {
      busy = false;
    }
  }
</script>

<div class="overlay" role="dialog" aria-modal="true" data-testid="delete-dialog">
  <div class="panel">
    <h2>{pks.length === 1 ? $t('ui.delete.dialog.title') : $t('ui.delete.dialog.title_plural', { count: pks.length })}</h2>

    {#if busy && !preview}
      <p>{$t('common.loading')}</p>
    {:else if preview}
      <section class="targets">
        <h3>{$t('ui.delete.cascade.kind.cascade')}</h3>
        <ul>
          {#each preview.targetSummary.recordsResolved as r (r.pk)}
            <li data-testid="delete-target"><code>{r.pk}</code> — {r.label}</li>
          {/each}
        </ul>
      </section>

      <section class="cascade">
        <h3>{$t('ui.delete.dialog.cascade_intro')}</h3>
        {#if preview.cascadeRoots.length === 0}
          <p><em>{$t('ui.delete.no_related')}</em></p>
        {:else}
          <ul>
            {#each preview.cascadeRoots as n (n.tableName)}
              <li data-testid="cascade-node" data-kind={n.kind}>
                <strong>{n.tableName}</strong>
                — {$t('ui.delete.row_count', { count: n.rowCount })}
                <span class="kind kind-{n.kind}">{$t(`ui.delete.cascade.kind.${n.kind}`)}</span>
              </li>
            {/each}
          </ul>
        {/if}
        <p class="totals" data-testid="delete-totals">
          {TOTALS.map(([kind, total]) => `${$t(`ui.delete.cascade.kind.${kind}`)}: ${preview!.totalImpact[total]}`).join(' · ')}
        </p>
      </section>

      {#if preview.blocked}
        <p class="blocked" data-testid="delete-blocked">{$t('ui.delete.dialog.blocked_intro')}</p>
      {:else}
        <label class="confirm">
          {$t(preview.confirmationPrompt.messageKey, { required_text: preview.confirmationPrompt.requiredText })}
          <input type="text" data-testid="delete-confirm-input" bind:value={confirmText} disabled={busy} autocomplete="off" />
        </label>
      {/if}
    {/if}

    {#if error}
      <p class="error" data-testid="delete-error">{error}</p>
    {/if}

    <footer class="actions">
      <button type="button" data-testid="delete-cancel" onclick={onClose} disabled={busy}>{$t('common.action.cancel')}</button>
      <button
        type="button"
        data-testid="delete-commit"
        class="danger"
        onclick={commit}
        disabled={busy || !preview || preview.blocked || confirmText.trim() !== preview.confirmationPrompt.requiredText.trim()}
      >
        {$t('ui.delete.button.confirm')}
      </button>
    </footer>
  </div>
</div>

<style>
  .overlay {
    position: fixed; inset: 0;
    background: rgba(15, 23, 42, 0.55);
    display: flex; align-items: center; justify-content: center;
    z-index: 9999;
  }
  .panel {
    background: #fff;
    padding: 1.5rem;
    border-radius: 0.5rem;
    width: min(640px, 92vw);
    max-height: 88vh;
    overflow-y: auto;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
  }
  h2 { margin-top: 0; }
  h3 { margin-bottom: 0.4rem; }
  ul { margin: 0 0 1rem 1rem; padding: 0; }
  .kind { font-size: 0.75rem; padding: 0.1rem 0.4rem; border-radius: 0.25rem; margin-left: 0.5rem; }
  .kind-cascade { background: #fee2e2; color: #991b1b; }
  .kind-detach { background: #fef3c7; color: #92400e; }
  .kind-blocker { background: #fecaca; color: #7f1d1d; }
  .kind-history_preserved { background: #e0f2fe; color: #075985; }
  .totals { font-size: 0.8rem; color: #475569; }
  .blocked { color: #7f1d1d; font-weight: 600; }
  .confirm { display: flex; flex-direction: column; gap: 0.4rem; margin: 1rem 0; }
  .confirm input { padding: 0.5rem; border: 1px solid #94a3b8; border-radius: 0.25rem; font-family: monospace; }
  .error { color: #b91c1c; }
  .actions { display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 1rem; }
  button { padding: 0.5rem 1rem; border-radius: 0.25rem; border: 1px solid #cbd5e1; background: #fff; cursor: pointer; }
  button.danger { background: #dc2626; color: #fff; border-color: #b91c1c; }
  button:disabled { opacity: 0.6; cursor: not-allowed; }
</style>
