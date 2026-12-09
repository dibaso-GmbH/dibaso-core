// @vitest-environment happy-dom
// DeleteDialog shows a failed delete-preview fetch in data-testid="delete-error"; happy-dom has its own window.fetch, so both globals are stubbed.

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { mount, tick, unmount } from 'svelte';

import DeleteDialog from '#lib/ui/DeleteDialog.svelte';

let host: HTMLDivElement;

beforeEach(() => {
  host = document.createElement('div');
  document.body.appendChild(host);
});

afterEach(() => {
  vi.unstubAllGlobals();
  host.remove();
});

describe('plan 120 P10 — DeleteDialog interactive failure path', () => {
  it('surfaces the network error in data-testid="delete-error"', async () => {
    const failingFetch = vi.fn(async () => {
      throw new Error('boom: backend unreachable');
    });
    vi.stubGlobal('fetch', failingFetch);
    (window as unknown as { fetch: typeof fetch }).fetch =
      failingFetch as unknown as typeof fetch;

    const instance = mount(DeleteDialog, {
      target: host,
      props: {
        entity: 'customer',
        selectedRows: [{ party_id: '00000000-0000-0000-0000-000000000001' }],
        onClose: () => {},
        onDeleted: () => {},
      },
    });

    for (let i = 0; i < 5; i++) {
      await tick();
      await new Promise((r) => setTimeout(r, 0));
    }

    expect(failingFetch).toHaveBeenCalled();
    const err = host.querySelector('[data-testid="delete-error"]');
    expect(err, 'delete-error testid present').not.toBeNull();
    expect(err?.textContent ?? '').toContain('boom');

    unmount(instance);
  });
});
