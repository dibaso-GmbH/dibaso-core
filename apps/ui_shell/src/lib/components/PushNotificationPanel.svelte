<script lang="ts">
  import { onMount } from 'svelte';
  import { t } from '#lib/stores/i18n.ts';
  import {
    disablePushNotifications,
    enablePushNotifications,
    getPushStatus,
    sendPushTestNotification,
    syncExistingPushSubscription,
    type PushPermissionState,
    type PushStatus
  } from '#lib/pwa/push.ts';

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
        return $t('notification.push.permission.allowed');
      case 'denied':
        return $t('notification.push.permission.blocked');
      case 'default':
        return $t('notification.push.permission.not_decided');
      default:
        return $t('notification.push.permission.unsupported');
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
  <h3>{$t('notification.push.title')}</h3>
  <p class="intro">
    {$t('notification.push.intro')}
  </p>

  {#if !state.supported}
    <p class="muted">{$t('notification.push.unsupported')}</p>
  {:else if !state.configured}
    <p class="muted">{$t('notification.push.not_configured')}</p>
  {:else}
    <dl class="status-grid">
      <div>
        <dt>{$t('notification.push.field.permission')}</dt>
        <dd>{permissionLabel(state.permission)}</dd>
      </div>
      <div>
        <dt>{$t('notification.push.field.subscription')}</dt>
        <dd>{state.subscribed ? $t('notification.push.subscription.active') : $t('notification.push.subscription.inactive')}</dd>
      </div>
    </dl>

    <div class="actions">
      <button type="button" on:click={enable} disabled={state.busy || state.subscribed}>
        {$t('notification.push.action.enable')}
      </button>
      <button type="button" on:click={disable} disabled={state.busy || !state.subscribed}>
        {$t('notification.push.action.disable')}
      </button>
      <button type="button" on:click={sendTest} disabled={state.busy || !state.subscribed}>
        {$t('notification.push.action.send_test')}
      </button>
      <button type="button" on:click={() => refresh()} disabled={state.busy}>
        {$t('common.action.refresh')}
      </button>
    </div>
  {/if}

  {#if state.permission === 'denied'}
    <p class="hint">{$t('notification.push.blocked')}</p>
  {/if}

  <p class="hint">
    {$t('notification.push.install_hint')}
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
