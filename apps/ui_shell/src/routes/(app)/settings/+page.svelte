<script lang="ts">
  import { onMount } from 'svelte';
  import { apiGet, apiPost } from '$lib/api/client';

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
      if (!error) error = e instanceof Error ? e.message : 'Failed to load settings';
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
      message = 'Preferences saved.';
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to save preferences';
    } finally {
      saving = false;
    }
  }

  async function requestPasswordReset() {
    message = '';
    error = '';
    try {
      await apiPost('/v1/me/settings/password-reset', {});
      message = 'Password reset email sent. Please check your inbox.';
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to request password reset';
    }
  }

  async function requestEmailChange() {
    message = '';
    error = '';
    try {
      const result = await apiPost('/v1/me/settings/email-change', { new_email });
      const pending = result?.pending_email ?? new_email;
      message = `Verification email sent to ${pending}. Please confirm via the link in your inbox.`;
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to request email change';
    }
  }

  async function checkEmailStatus() {
    message = '';
    error = '';
    try {
      const result = await apiPost('/v1/me/settings/email-change/verify-status', {});
      message = `Email verification status: ${result?.status ?? 'unknown'}`;
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to check email status';
    }
  }
</script>

<h1>Settings</h1>

{#if error}
  <p class="error" data-testid="settings-error">{error}</p>
{/if}
{#if message}
  <p class="ok" data-testid="settings-message">{message}</p>
{/if}

{#if settings}
  <section data-testid="settings-profile">
    <h2>Profile</h2>
    <p><strong>Email:</strong> {settings.identity.email ?? 'Not available in token'}</p>
    <p><strong>Email verified:</strong> {settings.identity.email_verified ? 'Yes' : 'No'}</p>
    <p><strong>Pending email:</strong> {settings.email_change.pending_email ?? 'None'}</p>

    <label>
      New email
      <input type="email" data-testid="new-email" bind:value={new_email} placeholder="name@example.com" />
    </label>
    <div class="actions">
      <button type="button" data-testid="btn-request-email-change" on:click={requestEmailChange}>Request Email Update</button>
      <button type="button" data-testid="btn-check-email-status" on:click={checkEmailStatus}>Check Verification Status</button>
    </div>
  </section>

  <section data-testid="settings-security">
    <h2>Security</h2>
    <p>Password resets are delivered to your registered email address. We never expose direct identity-provider URLs.</p>
    <div class="actions">
      <button type="button" data-testid="btn-request-password-reset" on:click={requestPasswordReset}>Send Password Reset Email</button>
    </div>
  </section>

  <section>
    <h2>Preferences</h2>
    <label>
      Locale
      <select bind:value={locale_code}>
        <option value="en-US">English (US)</option>
        <option value="de-DE">Deutsch (DE)</option>
      </select>
    </label>

    <label>
      Timezone
      <input bind:value={timezone} placeholder="Europe/Berlin" />
    </label>

    <label>
      UI density
      <select bind:value={ui_density}>
        <option value="comfortable">Comfortable</option>
        <option value="compact">Compact</option>
      </select>
    </label>

    <label>
      Notification preferences (JSON)
      <textarea bind:value={notification_prefs} rows="8"></textarea>
    </label>

    <div class="actions">
      <button type="button" data-testid="btn-save-preferences" disabled={saving} on:click={savePreferences}>
        {saving ? 'Saving...' : 'Save Preferences'}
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
