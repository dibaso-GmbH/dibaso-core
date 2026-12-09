// @vitest-environment happy-dom
// BUG-12: HITL and rename calls reach the backend routes that exist (agent-api HITL queue, core-api /v1/hitl, ui-runtime rename + captcha).

import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { flushSync, mount, tick, unmount } from 'svelte';

import { catalog } from './_catalog';
import ApprovalDrawer from '#lib/components/ApprovalDrawer.svelte';
import { hydrateI18n } from '#lib/stores/i18n.ts';
import RenameDialog from '#lib/ui/RenameDialog.svelte';
import TaskPage from '../../src/routes/(app)/tasks/[taskId]/+page.svelte';
import { GET as agentProxy } from '../../src/routes/api/backend/agent/[...path]/+server';

const json = (body: unknown) =>
  new Response(JSON.stringify(body), { headers: { 'content-type': 'application/json' } });

function stubFetch(route: (url: string) => unknown) {
  const fetch = vi.fn<typeof globalThis.fetch>(async (url) => json(route(String(url))));
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

async function settle() {
  for (let i = 0; i < 5; i++) {
    flushSync();
    await tick();
    await new Promise((r) => setTimeout(r, 0));
  }
}

function render<P extends Record<string, unknown>>(component: never, props: P) {
  const target = document.body.appendChild(document.createElement('div'));
  return { target, instance: mount(component, { target, props }) };
}

const posts = (fetch: ReturnType<typeof stubFetch>) =>
  fetch.mock.calls
    .filter(([, init]) => init?.method === 'POST')
    .map(([url, init]) => [url, JSON.parse(String(init?.body))]);

beforeAll(() => hydrateI18n({ locale: 'en-US', bundle: catalog('en') }));

afterEach(() => {
  vi.unstubAllGlobals();
  document.body.innerHTML = '';
});

describe('BUG-12 HITL routes', () => {
  it('agent proxy forwards to agent-api', async () => {
    const fetch = vi.fn<typeof globalThis.fetch>(async () => json([]));
    const url = new URL('http://ui.test/api/backend/agent/v1/examples/master-data/hitl/pending');
    await agentProxy({ fetch, url, params: { path: 'v1/examples/master-data/hitl/pending' }, request: new Request(url), locals: {} } as never);
    expect(fetch.mock.calls[0][0]).toMatch(/:8020\/v1\/examples\/master-data\/hitl\/pending$/);
  });

  it('ApprovalDrawer lists and approves through agent-api', async () => {
    const fetch = stubFetch((url) =>
      url.endsWith('/pending')
        ? [{ response_id: 'r1', status: 'PENDING', payload: { first_name: 'Ada' }, created_at: '2026-12-08T10:00:00Z' }]
        : { status: 'completed' }
    );
    const { target, instance } = render(ApprovalDrawer as never, {});
    await settle();
    expect(fetch.mock.calls[0][0]).toBe('/api/backend/agent/v1/examples/master-data/hitl/pending');
    expect(target.querySelectorAll('.hitl-card').length).toBe(1);
    target.querySelector<HTMLButtonElement>('.btn-approve')!.click();
    await settle();
    expect(posts(fetch)).toEqual([['/api/backend/agent/v1/examples/master-data/hitl/approve', { responseId: 'r1' }]]);
    expect(target.querySelectorAll('.hitl-card').length).toBe(0);
    unmount(instance);
  });

  it.each([
    ['approve', 'APPROVED'],
    ['reject', 'REJECTED']
  ])('task page %s posts to core-api /v1/hitl', async (action, status) => {
    const fetch = stubFetch(() => ({ responseId: 'r1', status }));
    const { target, instance } = render(TaskPage as never, { data: { taskId: 'r1' } });
    target.querySelector<HTMLButtonElement>(`[data-testid="task-${action}"]`)!.click();
    await settle();
    expect(posts(fetch)).toEqual([[`/api/backend/v1/hitl/${action}`, { responseId: 'r1' }]]);
    expect(target.querySelector('[data-testid="task-approve"]')).toBeNull();
    unmount(instance);
  });
});

describe('BUG-12 RenameDialog routes', () => {
  it.each([
    ['business', 'rename-business-key', { new_value: 'C-2', captcha: { challenge_id: 'c1', answer: 7 } }],
    ['pk', 'rename-pk', { new_pk: 'C-2', captcha_1: { challenge_id: 'c2', answer: 7 }, captcha_2: { challenge_id: 'c3', answer: 7 } }]
  ])('%s rename solves the captcha and posts to /v1/ui/data/{entity}/{pk}/%s', async (mode, route, body) => {
    let issued = 0;
    const fetch = stubFetch((url) =>
      url.endsWith('/captcha/math') ? { challenge_id: `c${++issued}`, question: '3 + 4' } : { ok: true }
    );
    const { target, instance } = render(RenameDialog as never, {
      entity: 'customer',
      pk: 'p1',
      currentBusinessKey: 'C-1',
      pkRenameEnabled: true,
      onClose: () => {},
      onRenamed: () => {}
    });
    await settle();
    if (mode === 'pk') {
      target.querySelector<HTMLInputElement>('[data-testid="rename-mode-pk"]')!.click();
      await settle();
    }
    const input = (sel: string, value: string) =>
      target.querySelectorAll<HTMLInputElement>(sel).forEach((el) => {
        el.value = value;
        el.dispatchEvent(new Event('input', { bubbles: true }));
      });
    input('[data-testid="rename-new-value"]', 'C-2');
    input('[data-testid="rename-captcha"]', '7');
    await settle();
    target.querySelector<HTMLButtonElement>('[data-testid="rename-commit"]')!.click();
    await settle();
    expect(posts(fetch)).toEqual([[`/api/backend/v1/ui/data/customer/p1/${route}`, body]]);
    unmount(instance);
  });
});
