<script lang="ts">
  import { apiPost, apiDelete } from '$lib/api/client';
  import { loadBundle, makeT, tSync, type T } from '$lib/ui/i18n';

  let { entity, selectedRows, locale = 'en', onClose, onDeleted }: {
    entity: string;
    selectedRows: Record<string, unknown>[];
    locale?: string;
    onClose: () => void;
    onDeleted: () => void;
  } = $props();

  // Pull pk + etag (etag fetched lazily from per-record GET).
  const pks = $derived(selectedRows.map((r) => String(r.party_id ?? r.pk ?? '')));

  let preview: any = $state(null);
  let confirmText = $state('');
  let busy = $state(false);
  let error: string | null = $state(null);
  // Guard against the $effect retry loop: once loadPreview() has been
  // attempted (success or failure) we must not re-trigger it from the
  // same prop set. Without this flag, a failed preview clears `busy`,
  // re-enters the effect, retries the fetch — forever.
  let previewAttempted = $state(false);
  let t: T = $state((k: string, p: Record<string, unknown> = {}) => tSync(locale, k, p));

  $effect(() => {
    loadBundle(locale).then((b) => { t = makeT(b); });
  });

  async function loadPreview() {
    busy = true;
    error = null;
    previewAttempted = true;
    try {
      preview = await apiPost(`/v1/ui/data/${entity}/delete-preview`, { pk_values: pks });
    } catch (e: any) {
      error = e?.message ?? String(e);
    } finally {
      busy = false;
    }
  }

  function etagsFromPreview(): string[] {
    return (preview?.targetSummary?.recordsResolved ?? []).map((r: any) => String(r.etag ?? ''));
  }

  async function commit() {
    if (!preview) return;
    if (preview.blocked) {
      error = t('ui.delete.blocked_by_dependents');
      return;
    }
    if (confirmText.trim() !== preview.confirmationPrompt.requiredText.trim()) {
      error = t('ui.delete.must_type', { text: preview.confirmationPrompt.requiredText });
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
        await apiPost(`/v1/ui/data/${entity}/delete-batch`, { ...body, pk_values: pks });
      }
      onDeleted();
    } catch (e: any) {
      error = e?.message ?? String(e);
    } finally {
      busy = false;
    }
  }

  // Auto-load preview on mount (single attempt). Retry is user-initiated
  // via the (future) retry button, never automatic — see previewAttempted.
  $effect(() => {
    if (pks.length > 0 && !preview && !busy && !previewAttempted) loadPreview();
  });
</script>

<div class="overlay" role="dialog" aria-modal="true" data-testid="delete-dialog" data-locale={locale}>
  <div class="panel">
    <h2>{pks.length === 1 ? t('ui.delete.title_one') : t('ui.delete.title_many', { count: pks.length })}</h2>

    {#if busy && !preview}
      <p>{t('ui.delete.computing')}</p>
    {:else if preview}
      <section class="targets">
        <h3>{t('ui.delete.will_be_deleted')}</h3>
        <ul>
          {#each preview.targetSummary.recordsResolved as r}
            <li data-testid="delete-target"><code>{r.pk}</code> — {r.label}</li>
          {/each}
        </ul>
      </section>

      <section class="cascade">
        <h3>{t('ui.delete.cascade')}</h3>
        {#if preview.cascadeRoots.length === 0}
          <p><em>{t('ui.delete.no_related')}</em></p>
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
          {t('ui.delete.blocked_by_n', { n: preview.totalImpact.blockers })}
        </p>
      {:else}
        <label class="confirm">
          {t('ui.delete.type_to_confirm', { text: preview.confirmationPrompt.requiredText })}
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
        {t('ui.action.cancel')}
      </button>
      <button
        type="button"
        data-testid="delete-commit"
        class="danger"
        onclick={commit}
        disabled={busy || !preview || preview.blocked || confirmText.trim() !== (preview?.confirmationPrompt?.requiredText ?? '').trim()}
      >
        {t('ui.action.delete_permanently')}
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
