// @vitest-environment happy-dom
// Plan 199 C2: the AI access page lists each field with its level per zone and requests a release for a withheld one.

import { afterEach, beforeAll, expect, it, vi } from 'vitest';
import { flushSync, mount, unmount } from 'svelte';

import { catalog } from './_catalog';
import { hydrateI18n } from '../../src/lib/stores/i18n';
import { load } from '../../src/routes/(app)/ai-access/+page.server';
import Page from '../../src/routes/(app)/ai-access/+page.svelte';

const fields = [
  { column: 'mdm.party.party_id', classification: 'INTERNAL', local: 'CLEAR', external: 'CLEAR', released_until: null },
  { column: 'mdm.person.last_name', classification: 'PERSONAL', local: 'CLEAR', external: 'PLACEHOLDER', released_until: null },
  { column: 'mdm.bank_account.iban_normalized', classification: 'FINANCIAL_SENSITIVE', local: 'NONE', external: 'NONE', released_until: null }
];

beforeAll(() => hydrateI18n({ locale: 'en-US', bundle: catalog('en') }));

afterEach(() => {
  vi.unstubAllGlobals();
  document.body.innerHTML = '';
});

it('load reads the fields from core-api', async () => {
  const fetch = vi.fn<typeof globalThis.fetch>(async () => new Response(JSON.stringify({ fields }), { headers: { 'content-type': 'application/json' } }));
  const data = await load({ fetch, params: {}, locals: { backendAuthHeaders: {} } } as never);
  expect(fetch.mock.calls[0][0]).toMatch(/\/v1\/ai\/clearance\/fields$/);
  expect(data).toEqual({ fields });
});

it('shows each level and offers a release only for a field a release can open', async () => {
  const fetch = vi.fn(async () => new Response('{}', { status: 201, headers: { 'content-type': 'application/json' } }));
  vi.stubGlobal('fetch', fetch);
  const target = document.body.appendChild(document.createElement('div'));
  const page = mount(Page, { target, props: { data: { fields } } as never });

  const rows = [...target.querySelectorAll('tbody tr')];
  expect(rows.map((row) => row.querySelectorAll('td')[3].textContent)).toEqual(['Readable', 'Withheld', 'Withheld']);
  expect(rows.map((row) => row.querySelectorAll('button').length)).toEqual([0, 1, 0]);

  rows[1].querySelector('button')!.click();
  flushSync();
  const form = target.querySelector<HTMLFormElement>('[data-testid="ai-access-request"]')!;
  const [until, reason] = form.querySelectorAll('input');
  until.value = '2026-12-31';
  until.dispatchEvent(new Event('input'));
  reason.value = 'pilot';
  reason.dispatchEvent(new Event('input'));
  form.dispatchEvent(new Event('submit', { cancelable: true }));
  await vi.waitFor(() => expect(target.querySelector('[data-testid="ai-access-message"]')).not.toBeNull());

  const [url, init] = fetch.mock.calls[0] as unknown as [string, RequestInit];
  expect(url).toBe('/api/backend/v1/ai/clearance/releases');
  expect(JSON.parse(init.body as string)).toEqual({ column: 'mdm.person.last_name', until: '2026-12-31', reason: 'pilot' });
  expect(target.textContent).toContain(catalog('en')['page.ai_access.requested']);
  unmount(page);
});
