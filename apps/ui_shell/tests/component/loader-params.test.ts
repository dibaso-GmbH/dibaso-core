// @vitest-environment happy-dom
// Plan 209 A2: a route param with '../' or '?' stays inside its own segment of each API path that a loader calls.

import { afterEach, expect, it, vi } from 'vitest';

import { load as loadCard } from '../../src/routes/(app)/e/[entity]/[id]/+page';
import { load as loadList } from '../../src/routes/(app)/e/[entity]/list/+page';
import { load as loadNew } from '../../src/routes/(app)/e/[entity]/new/+page';
import { load as loadReport } from '../../src/routes/(app)/reports/[reportKey]/+page';
import { load as loadRun } from '../../src/routes/(app)/workflow-runs/[id]/+page';

const crafted = '../../workflow-tasks/t1/approve?';

afterEach(() => vi.unstubAllGlobals());

it.each([
  ['list', loadList, { entity: crafted }],
  ['card entity', loadCard, { entity: crafted, id: '1' }],
  ['card id', loadCard, { entity: 'customer', id: crafted }],
  ['new', loadNew, { entity: crafted }],
  ['report', loadReport, { reportKey: crafted }],
  ['run', loadRun, { id: crafted }]
])('the %s loader keeps a crafted param inside its path segment', async (_, load, params) => {
  const fetch = vi.fn<typeof globalThis.fetch>(
    async () => new Response('{}', { headers: { 'content-type': 'application/json' } })
  );
  vi.stubGlobal('fetch', fetch);
  await load({ params, url: new URL('http://ui/') } as never);
  expect(fetch).toHaveBeenCalled();
  for (const [url] of fetch.mock.calls) expect(new URL(String(url), 'http://ui').pathname).toBe(String(url));
});
