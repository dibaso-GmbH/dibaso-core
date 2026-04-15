/// <reference no-default-lib="true" />
/// <reference lib="esnext" />
/// <reference lib="webworker" />
import { base, build, files, prerendered, version } from '$service-worker';

const self = globalThis as unknown as ServiceWorkerGlobalScope;
const CACHE = `dibaso-ui-${version}`;
const PRECACHE_ASSETS = [...build, ...files, ...prerendered];
const PRECACHE_LOOKUP = new Set<string>([
  ...PRECACHE_ASSETS,
  ...PRECACHE_ASSETS.map((asset) => `${base}${asset}`)
]);

function isSameOrigin(request: Request): boolean {
  const url = new URL(request.url);
  return url.origin === self.location.origin;
}

function isApiRequest(request: Request): boolean {
  const pathname = new URL(request.url).pathname;
  return pathname.startsWith('/api/');
}

function isPrecachedPath(pathname: string): boolean {
  return PRECACHE_LOOKUP.has(pathname) || PRECACHE_LOOKUP.has(pathname.replace(base, ''));
}

self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const cache = await caches.open(CACHE);
      await cache.addAll(PRECACHE_ASSETS);
      await self.skipWaiting();
    })()
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      for (const key of await caches.keys()) {
        if (key !== CACHE) {
          await caches.delete(key);
        }
      }
      await self.clients.claim();
    })()
  );
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  if (request.method !== 'GET' || !isSameOrigin(request) || isApiRequest(request)) {
    return;
  }

  const url = new URL(request.url);

  if (request.mode === 'navigate') {
    event.respondWith(
      (async () => {
        try {
          const response = await fetch(request);
          const cache = await caches.open(CACHE);
          await cache.put(request, response.clone());
          return response;
        } catch {
          const cached = await caches.match(request);
          const fallback = await caches.match('/');
          return cached || fallback || Response.error();
        }
      })()
    );
    return;
  }

  if (!isPrecachedPath(url.pathname)) {
    return;
  }

  event.respondWith(
    (async () => {
      const cached = await caches.match(request);
      if (cached) return cached;
      const response = await fetch(request);
      const cache = await caches.open(CACHE);
      await cache.put(request, response.clone());
      return response;
    })()
  );
});

function parsePushPayload(event: PushEvent): {
  title: string;
  body: string;
  icon?: string;
  badge?: string;
  tag?: string;
  url?: string;
  data?: Record<string, unknown>;
  requireInteraction?: boolean;
} {
  if (!event.data) {
    return {
      title: 'dibaso notification',
      body: 'You have a new dibaso notification.',
      url: '/'
    };
  }

  try {
    const payload = event.data.json();
    return {
      title: payload.title || 'dibaso notification',
      body: payload.body || 'You have a new dibaso notification.',
      icon: payload.icon,
      badge: payload.badge,
      tag: payload.tag,
      url: payload.url,
      data: payload.data,
      requireInteraction: Boolean(payload.requireInteraction)
    };
  } catch {
    return {
      title: 'dibaso notification',
      body: event.data.text(),
      url: '/'
    };
  }
}

self.addEventListener('push', (event) => {
  const payload = parsePushPayload(event);
  const targetUrl = payload.url || (typeof payload.data?.url === 'string' ? payload.data.url : '/');

  event.waitUntil(
    self.registration.showNotification(payload.title, {
      body: payload.body,
      icon: payload.icon || '/icons/pwa-192x192.png',
      badge: payload.badge || '/icons/badge-72x72.png',
      tag: payload.tag,
      data: {
        ...(payload.data || {}),
        url: targetUrl
      },
      requireInteraction: payload.requireInteraction
    })
  );
});

self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  const targetUrl = new URL(String(event.notification.data?.url || '/'), self.location.origin).toString();

  event.waitUntil(
    (async () => {
      const clients = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
      for (const client of clients) {
        if ('focus' in client) {
          const windowClient = client as WindowClient;
          if (windowClient.url === targetUrl) {
            await windowClient.focus();
            return;
          }
        }
      }
      await self.clients.openWindow(targetUrl);
    })()
  );
});

self.addEventListener('pushsubscriptionchange', (event) => {
  const extendableEvent = event as Event & { waitUntil(promise: Promise<unknown>): void };
  extendableEvent.waitUntil(
    (async () => {
      const clients = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
      for (const client of clients) {
        client.postMessage({ type: 'dibaso.push.subscription_changed' });
      }
    })()
  );
});
