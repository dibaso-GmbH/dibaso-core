// @vitest-environment happy-dom
// Plan 180 F3: only a real enterprise_core probe result shows the banner; a failed diagnostics fetch shows none.

import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { flushSync, mount, unmount } from 'svelte';

import { catalog } from './_catalog';
import ServiceAvailabilityBanner from '../../src/lib/components/ServiceAvailabilityBanner.svelte';
import { hydrateI18n } from '../../src/lib/stores/i18n';
import { fetchServiceAvailability, serviceAvailability } from '../../src/lib/stores/serviceAvailability';

beforeAll(() => hydrateI18n({ locale: 'en-US', bundle: catalog('en') }));

afterEach(() => {
  vi.unstubAllGlobals();
  serviceAvailability.set({});
  document.body.innerHTML = '';
});

function bannerText() {
  const target = document.body.appendChild(document.createElement('div'));
  const banner = mount(ServiceAvailabilityBanner, { target });
  flushSync();
  const text = target.querySelector('[role="alert"] .ec-banner-text')?.textContent ?? null;
  unmount(banner);
  return text;
}

describe('ServiceAvailabilityBanner', () => {
  it('reads service diagnostics through the proxy', async () => {
    const fetch = vi.fn<typeof globalThis.fetch>(async () => new Response('{"services":{}}', { headers: { 'content-type': 'application/json' } }));
    vi.stubGlobal('fetch', fetch);
    await fetchServiceAvailability();
    expect(fetch.mock.calls[0][0]).toBe('/api/backend/diagnostics/services');
  });

  it('shows nothing when the diagnostics fetch fails', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 502 })));
    await fetchServiceAvailability();
    expect(bannerText()).toBeNull();
  });

  it.each([
    [{ enabled: true, healthy: true }, null],
    [{ enabled: true, healthy: false }, 'banner.enterprise_core.unavailable'],
    [{ enabled: false, healthy: false }, 'banner.enterprise_core.disabled']
  ])('probe %o renders %s', (enterprise_core, key) => {
    serviceAvailability.set({ enterprise_core });
    expect(bannerText()).toBe(key && catalog('en')[key]);
  });
});
