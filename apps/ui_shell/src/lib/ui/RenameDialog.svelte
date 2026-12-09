<!-- Business-key or primary-key rename behind the ui-runtime math captcha (one challenge, two for a PK); the old identifier stays resolvable as an alias. -->
<script lang="ts">
  import { apiGet, apiPost } from '#lib/api/client.ts';
  import { t } from '#lib/stores/i18n.ts';

  let { entity, pk, currentBusinessKey, pkRenameEnabled = false, onClose, onRenamed }: {
    entity: string;
    pk: string;
    currentBusinessKey: string;
    pkRenameEnabled?: boolean;
    onClose: () => void;
    onRenamed: (newPk: string | null) => void;
  } = $props();

  type Captcha = { challenge_id: string; question: string; answer?: number };
  let mode: 'business' | 'pk' = $state('business');
  let newValue = $state('');
  let captchas: Captcha[] = $state([]);
  let busy = $state(false);
  let error: string | null = $state(null);
  let aliasNote: string | null = $state(null);

  async function issueCaptchas(count: number) {
    try {
      captchas = await Promise.all(Array.from({ length: count }, () => apiGet('/v1/ui/security/captcha/math')));
    } catch (e) {
      error = (e as Error).message;
    }
  }

  $effect(() => {
    issueCaptchas(mode === 'pk' ? 2 : 1);
  });

  async function commit() {
    busy = true;
    error = null;
    const value = newValue.trim();
    const [captcha_1, captcha_2] = captchas.map(({ challenge_id, answer }) => ({ challenge_id, answer: Number(answer) }));
    try {
      if (mode === 'business') {
        await apiPost(`/v1/ui/data/${entity}/${pk}/rename-business-key`, { new_value: value, captcha: captcha_1 });
        aliasNote = $t('ui.rename.alias_recorded', { old: currentBusinessKey });
        onRenamed(null);
      } else {
        await apiPost(`/v1/ui/data/${entity}/${pk}/rename-pk`, { new_pk: value, captcha_1, captcha_2 });
        aliasNote = $t('ui.rename.alias_recorded', { old: pk });
        onRenamed(value);
      }
    } catch (e) {
      error = (e as Error).message;
      issueCaptchas(captchas.length);
    } finally {
      busy = false;
    }
  }
</script>

<div class="overlay" role="dialog" aria-modal="true" data-testid="rename-dialog">
  <div class="panel">
    <h2>{$t('ui.rename.commit')}</h2>
    <fieldset class="mode">
      <label>
        <input type="radio" name="rename-mode" value="business" data-testid="rename-mode-business" bind:group={mode} />
        {$t('ui.rename.business_key')}
      </label>
      <label>
        <input type="radio" name="rename-mode" value="pk" data-testid="rename-mode-pk" bind:group={mode} disabled={!pkRenameEnabled} />
        {$t('ui.rename.primary_key')}
      </label>
    </fieldset>

    <label class="input-row">
      {$t('ui.rename.new_value')}:
      <input type="text" data-testid="rename-new-value" bind:value={newValue} disabled={busy} autocomplete="off" />
    </label>
    {#each captchas as captcha (captcha.challenge_id)}
      <label class="input-row">
        {$t('ui.rename.captcha', { question: captcha.question })}
        <input type="number" data-testid="rename-captcha" bind:value={captcha.answer} disabled={busy} />
      </label>
    {/each}

    {#if error}
      <p class="error" data-testid="rename-error">{error}</p>
    {/if}
    {#if aliasNote}
      <p class="alias-note" data-testid="rename-alias-note">{aliasNote}</p>
    {/if}

    <footer class="actions">
      <button type="button" data-testid="rename-cancel" onclick={onClose} disabled={busy}>{$t('common.action.cancel')}</button>
      <button
        type="button"
        data-testid="rename-commit"
        onclick={commit}
        disabled={busy || !newValue.trim() || captchas.some((c) => !c.answer)}
      >{$t('ui.rename.commit')}</button>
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
