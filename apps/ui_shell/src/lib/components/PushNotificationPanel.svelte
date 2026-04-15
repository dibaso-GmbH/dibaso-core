<script lang="ts">
  import { onMount } from 'svelte';
  import {
    disablePushNotifications,
    enablePushNotifications,
    getPushStatus,
    sendPushTestNotification,
    syncExistingPushSubscription,
    type PushPermissionState,
    type PushStatus
  } from '$lib/pwa/push';

  type ViewState = PushStatus & {
    busy: boolean;
    error: string | null;
    message: string | null;
  };

  let state: ViewState = {
    supported: false,
    permission: 'unsupported',
    subscribed: false,
    configured: false,
    serviceWorkerReady: false,
    busy: false,
    error: null,
    message: null
  };

  function permissionLabel(permission: PushPermissionState): string {
    switch (permission) {
      case 'granted':
        return 'allowed';
      case 'denied':
        return 'blocked';
      case 'default':
        return 'not decided';
      default:
        return 'unsupported';
    }
  }

  async function refresh({ sync = false }: { sync?: boolean } = {}) {
    state = { ...state, busy: true, error: null };
    try {
      const next = await getPushStatus();
      state = { ...state, ...next, busy: false, error: null };
      if (sync && next.supported && next.subscribed && next.configured) {
        await syncExistingPushSubscription();
      }
    } catch (error) {
      state = {
        ...state,
        busy: false,
        error: error instanceof Error ? error.message : 'Failed to load push notification status.'
      };
    }
  }

  async function enable() {
    state = { ...state, busy: true, error: null, message: null };
    try {
      const next = await enablePushNotifications();
      state = {
        ...state,
        ...next,
        busy: false,
        message: 'Push notifications are now enabled on this device.'
      };
    } catch (error) {
      state = {
        ...state,
        busy: false,
        error: error instanceof Error ? error.message : 'Failed to enable push notifications.'
      };
    }
  }

  async function disable() {
    state = { ...state, busy: true, error: null, message: null };
    try {
      const next = await disablePushNotifications();
      state = {
        ...state,
        ...next,
        busy: false,
        message: 'Push notifications were removed from this device.'
      };
    } catch (error) {
      state = {
        ...state,
        busy: false,
        error: error instanceof Error ? error.message : 'Failed to disable push notifications.'
      };
    }
  }

  async function sendTest() {
    state = { ...state, busy: true, error: null, message: null };
    try {
      const result = (await sendPushTestNotification()) as {
        delivered?: number;
        expired?: number;
        failed?: number;
      } | null;
      const delivered = result?.delivered ?? 0;
      const expired = result?.expired ?? 0;
      const failed = result?.failed ?? 0;
      state = {
        ...state,
        busy: false,
        message: `Test sent. Delivered: ${delivered}, expired subscriptions: ${expired}, failures: ${failed}.`
      };
      await refresh();
    } catch (error) {
      state = {
        ...state,
        busy: false,
        error: error instanceof Error ? error.message : 'Failed to send a test push notification.'
      };
    }
  }

  onMount(() => {
    const onSubscriptionChanged = () => {
      refresh({ sync: true });
    };
    window.addEventListener('dibaso:push-subscription-changed', onSubscriptionChanged);
    refresh({ sync: true });

    return () => {
      window.removeEventListener('dibaso:push-subscription-changed', onSubscriptionChanged);
    };
  });
</script>

<section class="card">
  <h3>Push notifications</h3>
  <p class="intro">
    Enable browser and smartphone notifications for approvals, mentions, comments, and future
    collaboration events.
  </p>

  {#if !state.supported}
    <p class="muted">This browser does not expose the Service Worker + Push APIs required for web push.</p>
  {:else if !state.configured}
    <p class="muted">The dibaso backend has not been configured with VAPID keys yet.</p>
  {:else}
    <dl class="status-grid">
      <div>
        <dt>Permission</dt>
        <dd>{permissionLabel(state.permission)}</dd>
      </div>
      <div>
        <dt>Subscription</dt>
        <dd>{state.subscribed ? 'active' : 'not active'}</dd>
      </div>
    </dl>

    <div class="actions">
      <button type="button" on:click={enable} disabled={state.busy || state.subscribed}>
        Enable
      </button>
      <button type="button" on:click={disable} disabled={state.busy || !state.subscribed}>
        Disable
      </button>
      <button type="button" on:click={sendTest} disabled={state.busy || !state.subscribed}>
        Send test
      </button>
      <button type="button" on:click={() => refresh()} disabled={state.busy}>
        Refresh
      </button>
    </div>
  {/if}

  {#if state.permission === 'denied'}
    <p class="hint">Notifications are blocked in the browser. Re-enable them in the site settings.</p>
  {/if}

  <p class="hint">
    Some mobile browsers require the app to be installed to the home screen before push delivery is
    available.
  </p>

  {#if state.message}
    <p class="message success">{state.message}</p>
  {/if}
  {#if state.error}
    <p class="message error">{state.error}</p>
  {/if}
</section>

<style>
  .card {
    border: 1px solid #eaecf0;
    border-radius: 12px;
    padding: 1rem;
    background: white;
    margin-bottom: 1rem;
  }

  h3 {
    margin: 0 0 0.5rem 0;
  }

  .intro,
  .muted,
  .hint,
  .message {
    margin: 0.5rem 0 0;
    font-size: 0.95rem;
  }

  .muted,
  .hint {
    color: #475467;
  }

  .status-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.75rem;
    margin: 0.75rem 0 0;
  }

  dt {
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #667085;
  }

  dd {
    margin: 0.125rem 0 0;
    font-weight: 600;
  }

  .actions {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 0.75rem;
  }

  button {
    border: 1px solid #d0d5dd;
    background: #fff;
    border-radius: 10px;
    padding: 0.55rem 0.85rem;
    cursor: pointer;
  }

  button:disabled {
    cursor: not-allowed;
    opacity: 0.6;
  }

  .message {
    border-radius: 10px;
    padding: 0.75rem;
  }

  .success {
    background: #ecfdf3;
    color: #027a48;
  }

  .error {
    background: #fef3f2;
    color: #b42318;
  }
</style>
