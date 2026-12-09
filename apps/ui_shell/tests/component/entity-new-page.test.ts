// @vitest-environment happy-dom
// Create page: a rejected POST shows the backend message in data-testid="save-error" (saving/error are reactive state).

import { afterEach, describe, expect, it, vi } from 'vitest';
import { flushSync, mount, tick } from 'svelte';

import NewPage from '../../src/routes/(app)/e/[entity]/new/+page.svelte';

afterEach(() => {
  vi.unstubAllGlobals();
  document.body.innerHTML = '';
});

describe('entity create page', () => {
  it('renders the create error', async () => {
    vi.stubGlobal('fetch', vi.fn<typeof globalThis.fetch>(async () =>
      new Response(JSON.stringify({ error: { message: 'customer_no taken' } }), { status: 409, headers: { 'content-type': 'application/json' } })
    ));
    const target = document.body.appendChild(document.createElement('div'));
    mount(NewPage, { target, props: { data: { entity: 'customer', entitySchema: { title: 'Customer' } } } as never });
    target.querySelector('form')!.dispatchEvent(new Event('submit', { cancelable: true }));
    for (let i = 0; i < 5; i++) {
      flushSync();
      await tick();
      await new Promise((r) => setTimeout(r, 0));
    }
    expect(target.querySelector('[data-testid="save-error"]')?.textContent).toBe('customer_no taken');
  });
});
