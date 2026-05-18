import { browser } from '$app/environment';
import { apiDelete, apiGet, apiPost } from '$lib/api/client';

export type PushPermissionState = NotificationPermission | 'unsupported';

export interface PushCapability {
  enabled: boolean;
  publicKey: string | null;
  icon?: string | null;
  badge?: string | null;
}

export interface PushStatus {
  supported: boolean;
  permission: PushPermissionState;
  subscribed: boolean;
  configured: boolean;
  serviceWorkerReady: boolean;
}

function base64UrlToUint8Array(value: string): Uint8Array<ArrayBuffer> {
  const padding = '='.repeat((4 - (value.length % 4)) % 4);
  const base64 = (value + padding).replace(/-/g, '+').replace(/_/g, '/');
  const raw = atob(base64);
  const output = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i += 1) {
    output[i] = raw.charCodeAt(i);
  }
  return output;
}

function currentPermission(): PushPermissionState {
  if (!browser || !('Notification' in globalThis)) return 'unsupported';
  return Notification.permission;
}

function pushSupported(): boolean {
  return (
    browser &&
    'serviceWorker' in navigator &&
    'PushManager' in globalThis &&
    'Notification' in globalThis
  );
}

async function getRegistration(): Promise<ServiceWorkerRegistration> {
  if (!pushSupported()) {
    throw new Error('This browser does not support Service Worker push notifications.');
  }
  return navigator.serviceWorker.ready;
}

async function getCapability(): Promise<PushCapability> {
  return apiGet('/v1/notifications/push/public-key');
}

function deviceInfo(scope: string | null) {
  const userAgentData = (navigator as typeof navigator & { userAgentData?: { platform?: string; mobile?: boolean } }).userAgentData;
  return {
    scope,
    userAgent: navigator.userAgent,
    language: navigator.language,
    platform: userAgentData?.platform ?? null,
    mobile: userAgentData?.mobile ?? null
  };
}

async function registerSubscriptionWithServer(
  subscription: PushSubscription,
  registration: ServiceWorkerRegistration
): Promise<void> {
  await apiPost('/v1/notifications/push/subscriptions', {
    ...subscription.toJSON(),
    device: deviceInfo(registration.scope)
  });
}

export async function getPushStatus(): Promise<PushStatus> {
  if (!pushSupported()) {
    return {
      supported: false,
      permission: 'unsupported',
      subscribed: false,
      configured: false,
      serviceWorkerReady: false
    };
  }

  const [registration, capability] = await Promise.all([getRegistration(), getCapability()]);
  const subscription = await registration.pushManager.getSubscription();

  return {
    supported: true,
    permission: currentPermission(),
    subscribed: Boolean(subscription),
    configured: Boolean(capability?.enabled && capability?.publicKey),
    serviceWorkerReady: true
  };
}

export async function syncExistingPushSubscription(): Promise<boolean> {
  if (!pushSupported()) return false;

  const [registration, capability] = await Promise.all([getRegistration(), getCapability()]);
  if (!capability?.enabled || !capability?.publicKey) return false;

  const subscription = await registration.pushManager.getSubscription();
  if (!subscription) return false;

  await registerSubscriptionWithServer(subscription, registration);
  return true;
}

export async function enablePushNotifications(): Promise<PushStatus> {
  if (!pushSupported()) {
    throw new Error('This browser does not support Service Worker push notifications.');
  }

  const capability = await getCapability();
  if (!capability?.enabled || !capability?.publicKey) {
    throw new Error('The dibaso backend is not configured with VAPID keys yet.');
  }

  const registration = await getRegistration();
  let permission = currentPermission();
  if (permission !== 'granted') {
    permission = await (Notification as typeof Notification & { requestPermission(): Promise<NotificationPermission> }).requestPermission();
  }
  if (permission !== 'granted') {
    throw new Error('Notification permission was not granted.');
  }

  let subscription = await registration.pushManager.getSubscription();
  if (!subscription) {
    subscription = await registration.pushManager.subscribe({
      userVisibleOnly: true,
      applicationServerKey: base64UrlToUint8Array(capability.publicKey)
    });
  }

  await registerSubscriptionWithServer(subscription, registration);
  return getPushStatus();
}

export async function disablePushNotifications(): Promise<PushStatus> {
  if (!pushSupported()) {
    return getPushStatus();
  }

  const registration = await getRegistration();
  const subscription = await registration.pushManager.getSubscription();
  if (subscription) {
    const endpoint = subscription.endpoint;
    await apiDelete(`/v1/notifications/push/subscriptions?endpoint=${encodeURIComponent(endpoint)}`);
    await subscription.unsubscribe();
  }

  return getPushStatus();
}

export async function sendPushTestNotification(): Promise<unknown> {
  return apiPost('/v1/notifications/push/test', {});
}
