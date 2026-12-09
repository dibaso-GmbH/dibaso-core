// @vitest-environment happy-dom
// List page: the svelte-query list query posts the view request through the /api/backend proxy and renders the grid.

import { afterEach, describe, expect, it, vi } from 'vitest';
import { flushSync, mount, tick } from 'svelte';

import ListPageWithClient from './_stubs/ListPageWithClient.svelte';

afterEach(() => {
  vi.unstubAllGlobals();
  document.body.innerHTML = '';
});

describe('entity list page', () => {
  it('fetches the list view through the proxy', async () => {
    const fetch = vi.fn<typeof globalThis.fetch>(async () =>
      new Response(JSON.stringify({ rows: [{ id: '1' }], total: 1 }), { headers: { 'content-type': 'application/json' } })
    );
    vi.stubGlobal('fetch', fetch);
    const target = document.body.appendChild(document.createElement('div'));
    const data = {
      entity: 'customer',
      mode: 'view',
      entitySchema: { entity: 'customer', title: 'Customer', primaryKey: 'id', fields: [] },
      listViewSchema: { entity: 'customer', viewKey: 'default', columns: [], defaultSort: [] },
      initialData: { rows: [], total: 0 }
    };
    mount(ListPageWithClient, { target, props: { data } as never });
    for (let i = 0; i < 5; i++) {
      flushSync();
      await tick();
      await new Promise((r) => setTimeout(r, 0));
    }
    const [url, init] = fetch.mock.calls[0] as unknown as [string, RequestInit];
    expect(url).toBe('/api/backend/v1/ui/data/customer/list');
    expect(JSON.parse(String(init.body))).toMatchObject({ viewKey: 'default', pagination: { offset: 0, limit: 50 } });
    expect(target.querySelector('[data-testid="grid"]')).not.toBeNull();
  });
});
