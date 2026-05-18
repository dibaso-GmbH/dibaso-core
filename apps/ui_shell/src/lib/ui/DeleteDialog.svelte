<script lang="ts">
  import { apiPost, apiDelete } from '$lib/api/client';

  let { entity, selectedRows, onClose, onDeleted }: {
    entity: string;
    selectedRows: Record<string, unknown>[];
    onClose: () => void;
    onDeleted: () => void;
  } = $props();

  // Pull pk + etag (etag fetched lazily from per-record GET).
  const pks = $derived(selectedRows.map((r) => String(r.party_id ?? r.pk ?? '')));

  let preview: any = $state(null);
  let confirmText = $state('');
  let busy = $state(false);
  let error: string | null = $state(null);

  async function loadPreview() {
    busy = true;
    error = null;
    try {
      preview = await apiPost(`/v1/ui/data/${entity}/delete-preview`, { pk_values: pks });
    } catch (e: any) {
      error = e?.message ?? String(e);
    } finally {
      busy = false;
    }
  }

  function etagsFromPreview(): string[] {
    // Use etags computed during preview — they are guaranteed to match what
    // the commit re-read will produce, avoiding spurious OPTIMISTIC_LOCK_CONFLICT
    // from divergent record-shape hashing between GET and the delete read path.
    return (preview?.targetSummary?.recordsResolved ?? []).map((r: any) => String(r.etag ?? ''));
  }

  async function commit() {
    if (!preview) return;
    if (preview.blocked) {
      error = 'Deletion is blocked by dependent records.';
      return;
    }
    if (confirmText.trim() !== preview.confirmationPrompt.requiredText.trim()) {
      error = `You must type: ${preview.confirmationPrompt.requiredText}`;
      return;
    }
    busy = true;
    error = null;
    try {
      const ifMatch = etagsFromPreview();
      const body = {
        confirmation_text: confirmText,
        if_match: ifMatch,
        preview_token: preview.previewToken
      };
      if (pks.length === 1) {
        await apiDelete(`/v1/ui/data/${entity}/${pks[0]}`, body);
      } else {
        // Batch path: pk_values in body alongside the commit fields.
        await apiPost(`/v1/ui/data/${entity}/delete-batch`, { ...body, pk_values: pks });
      }
      onDeleted();
    } catch (e: any) {
      error = e?.message ?? String(e);
    } finally {
      busy = false;
    }
  }

  // Auto-load preview on mount
  $effect(() => {
    if (pks.length > 0 && !preview && !busy) loadPreview();
  });
</script>

<div class="overlay" role="dialog" aria-modal="true" data-testid="delete-dialog">
  <div class="panel">
    <h2>Delete {pks.length} record{pks.length === 1 ? '' : 's'}</h2>

    {#if busy && !preview}
      <p>Computing impact…</p>
    {:else if preview}
      <section class="targets">
        <h3>Will be deleted</h3>
        <ul>
          {#each preview.targetSummary.recordsResolved as r}
            <li data-testid="delete-target"><code>{r.pk}</code> — {r.label}</li>
          {/each}
        </ul>
      </section>

      <section class="cascade">
        <h3>Cascade impact</h3>
        {#if preview.cascadeRoots.length === 0}
          <p><em>No related records.</em></p>
        {:else}
          <ul>
            {#each preview.cascadeRoots as n}
              <li data-testid="cascade-node" data-kind={n.kind}>
                <strong>{n.tableName}</strong>
                — {n.rowCount} row{n.rowCount === 1 ? '' : 's'}
                <span class="kind kind-{n.kind}">{n.kind}</span>
              </li>
            {/each}
          </ul>
        {/if}
        <p class="totals" data-testid="delete-totals">
          autoDelete={preview.totalImpact.autoDelete},
          detach={preview.totalImpact.detach},
          blockers={preview.totalImpact.blockers},
          historyPreserved={preview.totalImpact.historyPreserved}
        </p>
      </section>

      {#if preview.blocked}
        <p class="blocked" data-testid="delete-blocked">
          Deletion is blocked by {preview.totalImpact.blockers} dependent record(s).
        </p>
      {:else}
        <label class="confirm">
          Type <code>{preview.confirmationPrompt.requiredText}</code> to confirm:
          <input
            type="text"
            data-testid="delete-confirm-input"
            bind:value={confirmText}
            disabled={busy}
            autocomplete="off"
          />
        </label>
      {/if}
    {/if}

    {#if error}
      <p class="error" data-testid="delete-error">{error}</p>
    {/if}

    <footer class="actions">
      <button type="button" data-testid="delete-cancel" onclick={onClose} disabled={busy}>
        Cancel
      </button>
      <button
        type="button"
        data-testid="delete-commit"
        class="danger"
        onclick={commit}
        disabled={busy || !preview || preview.blocked || confirmText.trim() !== (preview?.confirmationPrompt?.requiredText ?? '').trim()}
      >
        Delete permanently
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
  .totals { font-family: monospace; font-size: 0.8rem; color: #475569; }
  .blocked { color: #7f1d1d; font-weight: 600; }
  .confirm { display: flex; flex-direction: column; gap: 0.4rem; margin: 1rem 0; }
  .confirm input { padding: 0.5rem; border: 1px solid #94a3b8; border-radius: 0.25rem; font-family: monospace; }
  .error { color: #b91c1c; }
  .actions { display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 1rem; }
  button { padding: 0.5rem 1rem; border-radius: 0.25rem; border: 1px solid #cbd5e1; background: #fff; cursor: pointer; }
  button.danger { background: #dc2626; color: #fff; border-color: #b91c1c; }
  button:disabled { opacity: 0.6; cursor: not-allowed; }
</style>
