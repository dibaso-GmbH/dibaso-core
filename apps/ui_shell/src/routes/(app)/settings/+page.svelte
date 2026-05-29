<script lang="ts">
  import { onMount } from 'svelte';
  import { apiGet, apiPost } from '$lib/api/client';
  import { t, setLocale } from '$lib/stores/i18n';

  let { data } = $props();

  let settings = $state(data.settings);
  let saving = $state(false);
  let message = $state('');
  let error = $state(data.error ?? '');

  let locale_code = $state(settings?.preferences?.locale_code ?? 'en-US');
  let timezone = $state(settings?.preferences?.timezone ?? 'UTC');
  let ui_density = $state(settings?.preferences?.ui_density ?? 'comfortable');
  let notification_prefs = $state(JSON.stringify(settings?.preferences?.notification_prefs ?? {}, null, 2));
  let new_email = $state('');

  onMount(async () => {
    if (settings) return;
    try {
      const fresh = await apiGet('/v1/me/settings');
      if (fresh && typeof fresh === 'object') {
        settings = fresh as typeof settings;
        locale_code = settings?.preferences?.locale_code ?? locale_code;
        timezone = settings?.preferences?.timezone ?? timezone;
        ui_density = settings?.preferences?.ui_density ?? ui_density;
        notification_prefs = JSON.stringify(settings?.preferences?.notification_prefs ?? {}, null, 2);
        error = '';
      }
    } catch (e) {
      if (!error) error = e instanceof Error ? e.message : $t('page.settings.error.load');
    }
  });

  async function savePreferences() {
    saving = true;
    message = '';
    error = '';
    try {
      const prefs = JSON.parse(notification_prefs || '{}');
      await apiPost('/v1/me/settings/preferences', {
        locale_code,
        timezone,
        ui_density,
        notification_prefs: prefs
      }, 'PATCH');
      // Persist the chosen locale to a cookie so SSR can pick it up on
      // the next request, and switch the bundle immediately for this
      // session.
      try {
        document.cookie = `dibaso_locale=${encodeURIComponent(locale_code)}; path=/; max-age=31536000; SameSite=Lax`;
      } catch {
        /* document may be undefined in tests */
      }
      await setLocale(locale_code);
      message = $t('page.settings.toast.preferences_saved');
    } catch (e) {
      error = e instanceof Error ? e.message : $t('page.settings.error.save_preferences');
    } finally {
      saving = false;
    }
  }

  async function requestPasswordReset() {
    message = '';
    error = '';
    try {
      await apiPost('/v1/me/settings/password-reset', {});
      message = $t('page.settings.toast.password_reset_sent');
    } catch (e) {
      error = e instanceof Error ? e.message : $t('page.settings.error.password_reset');
    }
  }

  async function requestEmailChange() {
    message = '';
    error = '';
    try {
      const result = await apiPost('/v1/me/settings/email-change', { new_email });
      const pending = result?.pending_email ?? new_email;
      message = $t('page.settings.toast.email_verification_sent', { email: pending });
    } catch (e) {
      error = e instanceof Error ? e.message : $t('page.settings.error.email_change');
    }
  }

  async function checkEmailStatus() {
    message = '';
    error = '';
    try {
      const result = await apiPost('/v1/me/settings/email-change/verify-status', {});
      const status = result?.status ?? $t('common.unknown');
      message = $t('page.settings.toast.email_status', { status });
    } catch (e) {
      error = e instanceof Error ? e.message : $t('page.settings.error.email_status');
    }
  }
</script>

<h1>{$t('page.settings.title')}</h1>

{#if error}
  <p class="error" data-testid="settings-error">{error}</p>
{/if}
{#if message}
  <p class="ok" data-testid="settings-message">{message}</p>
{/if}

{#if settings}
  <section data-testid="settings-profile">
    <h2>{$t('page.settings.section.profile')}</h2>
    <p><strong>{$t('page.settings.field.email')}:</strong> {settings.identity.email ?? $t('page.settings.email.not_in_token')}</p>
    <p><strong>{$t('page.settings.field.email_verified')}:</strong> {settings.identity.email_verified ? $t('common.yes') : $t('common.no')}</p>
    <p><strong>{$t('page.settings.field.pending_email')}:</strong> {settings.email_change.pending_email ?? $t('common.none')}</p>

    <label>
      {$t('page.settings.field.new_email')}
      <input type="email" data-testid="new-email" bind:value={new_email} placeholder={$t('page.settings.placeholder.new_email')} />
    </label>
    <div class="actions">
      <button type="button" data-testid="btn-request-email-change" on:click={requestEmailChange}>{$t('page.settings.action.request_email_update')}</button>
      <button type="button" data-testid="btn-check-email-status" on:click={checkEmailStatus}>{$t('page.settings.action.check_verification')}</button>
    </div>
  </section>

  <section data-testid="settings-security">
    <h2>{$t('page.settings.section.security')}</h2>
    <p>{$t('page.settings.security.notice')}</p>
    <div class="actions">
      <button type="button" data-testid="btn-request-password-reset" on:click={requestPasswordReset}>{$t('page.settings.action.send_password_reset')}</button>
    </div>
  </section>

  <section>
    <h2>{$t('page.settings.section.preferences')}</h2>
    <label>
      {$t('page.settings.field.locale')}
      <select bind:value={locale_code}>
        <option value="en-US">English (US)</option>
        <option value="de-DE">Deutsch (DE)</option>
        <!-- Plan 165 F0: QA-only pseudo-locale for i18n coverage / layout overflow. -->
        <option value="en-XA">Pseudo (en-XA, QA)</option>
      </select>
    </label>

    <label>
      {$t('page.settings.field.timezone')}
      <input bind:value={timezone} placeholder={$t('page.settings.placeholder.timezone')} />
    </label>

    <label>
      {$t('page.settings.field.ui_density')}
      <select bind:value={ui_density}>
        <option value="comfortable">{$t('page.settings.density.comfortable')}</option>
        <option value="compact">{$t('page.settings.density.compact')}</option>
      </select>
    </label>

    <label>
      {$t('page.settings.field.notification_prefs')}
      <textarea bind:value={notification_prefs} rows="8"></textarea>
    </label>

    <div class="actions">
      <button type="button" data-testid="btn-save-preferences" disabled={saving} on:click={savePreferences}>
        {saving ? $t('page.settings.action.saving') : $t('page.settings.action.save_preferences')}
      </button>
    </div>
  </section>
{/if}

<style>
  section {
    background: #fff;
    border: 1px solid #e5e7eb;
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 1rem;
  }
  label {
    display: grid;
    gap: 0.25rem;
    margin-bottom: 0.75rem;
  }
  input, select, textarea {
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 0.55rem 0.65rem;
    font: inherit;
  }
  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
  }
  button {
    border: 1px solid #0f766e;
    background: #14b8a6;
    color: #062b27;
    border-radius: 8px;
    padding: 0.55rem 0.8rem;
    font: inherit;
    font-weight: 600;
  }
  a {
    display: inline-flex;
    align-items: center;
    border: 1px solid #94a3b8;
    border-radius: 8px;
    padding: 0.55rem 0.8rem;
    color: #0f172a;
    text-decoration: none;
    background: #f8fafc;
  }
  .error { color: #b42318; }
  .ok { color: #047857; }
</style>
