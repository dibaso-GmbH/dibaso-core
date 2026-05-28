<!--
  RenameDialog — generic entity UI runtime (plan 100 P4)

  Covers both business-key rename and PK rename, with alias-aware
  messaging: after a successful rename the dialog reports that historical
  references resolve via ui.entity_identifier_alias and that append-only
  history (audit.event_log / collab.notification_event) is preserved.

  Backed by:
    POST /v1/ui/rename/{entity}/{pk}/business-key
    POST /v1/ui/rename/{entity}/{pk}/pk

  DOM assertions:
    [data-testid="rename-dialog"]         wrapper
    [data-testid="rename-mode-business"]  radio
    [data-testid="rename-mode-pk"]        radio
    [data-testid="rename-new-value"]      input
    [data-testid="rename-commit"]         submit button
    [data-testid="rename-error"]          error message
    [data-testid="rename-alias-note"]     post-success alias note
-->
<script lang="ts">
  import { apiPost } from '$lib/api/client';
  import { loadBundle, makeT, tSync, type T } from '$lib/ui/i18n';

  let { entity, pk, currentBusinessKey, pkRenameEnabled = false, locale = 'en', onClose, onRenamed }: {
    entity: string;
    pk: string;
    currentBusinessKey: string;
    pkRenameEnabled?: boolean;
    locale?: string;
    onClose: () => void;
    onRenamed: (newPk: string | null) => void;
  } = $props();

  type Mode = 'business' | 'pk';
  let mode: Mode = $state('business');
  let newValue = $state('');
  let busy = $state(false);
  let error: string | null = $state(null);
  let aliasNote: string | null = $state(null);
  let t: T = $state((k: string, p: Record<string, unknown> = {}) => tSync(locale, k, p));
  $effect(() => { loadBundle(locale).then((b) => { t = makeT(b); }); });

  async function commit() {
    if (!newValue.trim()) {
      error = t('ui.rename.new_value');
      return;
    }
    busy = true;
    error = null;
    try {
      if (mode === 'business') {
        await apiPost(
          `/v1/ui/rename/${entity}/${pk}/business-key`,
          { new_value: newValue.trim() }
        );
        aliasNote = t('ui.rename.alias_recorded', { old: currentBusinessKey });
        onRenamed(null);
      } else {
        await apiPost(
          `/v1/ui/rename/${entity}/${pk}/pk`,
          { new_pk: newValue.trim() }
        );
        aliasNote = t('ui.rename.alias_recorded', { old: pk });
        onRenamed(newValue.trim());
      }
    } catch (e: any) {
      error = e?.message ?? String(e);
    } finally {
      busy = false;
    }
  }
</script>

<div class="overlay" role="dialog" aria-modal="true" data-testid="rename-dialog" data-locale={locale}>
  <div class="panel">
    <h2>{t('ui.rename.commit')}</h2>
    <fieldset class="mode">
      <label>
        <input
          type="radio"
          name="rename-mode"
          value="business"
          data-testid="rename-mode-business"
          bind:group={mode}
        />
        {t('ui.rename.business_key')}
      </label>
      <label>
        <input
          type="radio"
          name="rename-mode"
          value="pk"
          data-testid="rename-mode-pk"
          bind:group={mode}
          disabled={!pkRenameEnabled}
        />
        {t('ui.rename.primary_key')}
      </label>
    </fieldset>

    <label class="input-row">
      {t('ui.rename.new_value')}:
      <input
        type="text"
        data-testid="rename-new-value"
        bind:value={newValue}
        disabled={busy}
        autocomplete="off"
      />
    </label>

    {#if error}
      <p class="error" data-testid="rename-error">{error}</p>
    {/if}
    {#if aliasNote}
      <p class="alias-note" data-testid="rename-alias-note">{aliasNote}</p>
    {/if}

    <footer class="actions">
      <button
        type="button"
        data-testid="rename-cancel"
        onclick={onClose}
        disabled={busy}
      >{t('ui.action.cancel')}</button>
      <button
        type="button"
        data-testid="rename-commit"
        onclick={commit}
        disabled={busy || !newValue.trim()}
      >{t('ui.rename.commit')}</button>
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
    background: white; border-radius: 0.5rem;
    padding: 1.25rem; min-width: 28rem; max-width: 36rem;
  }
  .mode { display: flex; flex-direction: column; gap: 0.25rem; border: 0; padding: 0; margin: 0 0 0.75rem; }
  .input-row { display: flex; gap: 0.5rem; align-items: center; }
  .input-row input { flex: 1; padding: 0.25rem 0.5rem; }
  .actions { display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 0.75rem; }
  .error { color: #b91c1c; }
  .alias-note { color: #166534; font-size: 0.875rem; }
</style>
