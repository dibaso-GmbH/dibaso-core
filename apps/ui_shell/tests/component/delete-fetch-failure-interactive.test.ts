// @vitest-environment happy-dom
//
// Plan 120 P10 — interactive (browser-DOM) component test for
// DeleteDialog's fetch failure path. Validates that when the
// /v1/ui/data/{entity}/delete-preview endpoint rejects, the dialog
// surfaces the error in the `data-testid="delete-error"` slot rather
// than silently swallowing the failure.
//
// Implementation note (resolves TODO #LLN-002):
// happy-dom 15 ships its own `window.fetch` (uses Node's `http` under
// the hood). Setting `globalThis.fetch = vi.fn(...)` does **not** stub
// happy-dom's window.fetch — the dialog would then attempt a real TCP
// connect to API_BASE and the test would hang. Use
// `vi.stubGlobal('fetch', …)` which replaces the binding on the
// happy-dom window object.

import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { mount, tick, unmount } from 'svelte';

import DeleteDialog from '$lib/ui/DeleteDialog.svelte';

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
    // happy-dom's Window has its own `fetch` instance property. We must
    // override BOTH globalThis.fetch (used by Node bindings) and
    // window.fetch (used by code resolved through the browser global).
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

    // Allow the $effect → loadPreview() → fetch chain to settle.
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
