<script lang="ts">
  import { apiPost } from '$lib/api/client';

  let { data } = $props();

  let saving = $state(false);
  let message = $state('');
  let error = $state(data.error ?? '');

  let locale_code = $state(data.settings?.preferences?.locale_code ?? 'en-US');
  let timezone = $state(data.settings?.preferences?.timezone ?? 'UTC');
  let ui_density = $state(data.settings?.preferences?.ui_density ?? 'comfortable');
  let notification_prefs = $state(JSON.stringify(data.settings?.preferences?.notification_prefs ?? {}, null, 2));
  let new_email = $state('');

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
      const result = await apiPost('/v1/me/settings/password-reset', {});
      if (result?.password_reset_url) {
        window.open(result.password_reset_url, '_blank', 'noopener,noreferrer');
      }
      message = 'Password reset flow opened in Keycloak account settings.';
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to request password reset';
    }
  }

  async function requestEmailChange() {
    message = '';
    error = '';
    try {
      const result = await apiPost('/v1/me/settings/email-change', { new_email });
      if (result?.email_update_url) {
        window.open(result.email_update_url, '_blank', 'noopener,noreferrer');
      }
      message = 'Email change requested. Complete the update in Keycloak.';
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
  <p class="error">{error}</p>
{/if}
{#if message}
  <p class="ok">{message}</p>
{/if}

{#if data.settings}
  <section>
    <h2>Profile</h2>
    <p><strong>Email:</strong> {data.settings.identity.email ?? 'Not available in token'}</p>
    <p><strong>Email verified:</strong> {data.settings.identity.email_verified ? 'Yes' : 'No'}</p>
    <p><strong>Pending email:</strong> {data.settings.email_change.pending_email ?? 'None'}</p>

    <label>
      New email
      <input type="email" bind:value={new_email} placeholder="name@example.com" />
    </label>
    <div class="actions">
      <button type="button" on:click={requestEmailChange}>Request Email Update</button>
      <button type="button" on:click={checkEmailStatus}>Check Verification Status</button>
    </div>
  </section>

  <section>
    <h2>Security</h2>
    <p>Password changes are managed by Keycloak for security compliance.</p>
    <div class="actions">
      <button type="button" on:click={requestPasswordReset}>Reset Password</button>
      <a href={data.settings.identity.keycloak_account_url} target="_blank" rel="noreferrer noopener">Open Keycloak Account</a>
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
      <button type="button" disabled={saving} on:click={savePreferences}>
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
