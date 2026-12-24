// @vitest-environment happy-dom
// BUG-11: workflow pages load and act through the /api/backend proxy; plan 180: a failed run load is not reported as not found.

import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { flushSync, mount, tick, unmount } from 'svelte';

import { catalog } from './_catalog';
import { hydrateI18n } from '../../src/lib/stores/i18n';
import { load as loadWorkflows } from '../../src/routes/(app)/workflows/+page';
import { load as loadRun } from '../../src/routes/(app)/workflow-runs/[id]/+page';
import RunPage from '../../src/routes/(app)/workflow-runs/[id]/+page.svelte';
import WorkflowsPage from '../../src/routes/(app)/workflows/+page.svelte';

const json = (body: unknown) =>
  new Response(JSON.stringify(body), { headers: { 'content-type': 'application/json' } });

function stubFetch(response: () => Response = () => json({ run: { run_id: 'r1' }, tasks: [], events: [] })) {
  const fetch = vi.fn<typeof globalThis.fetch>(async () => response());
  vi.stubGlobal('fetch', fetch);
  return fetch;
}

beforeAll(() => hydrateI18n({ locale: 'en-US', bundle: catalog('en') }));

afterEach(() => {
  vi.unstubAllGlobals();
  document.body.innerHTML = '';
});

describe('BUG-11 workflow pages', () => {
  it('list load calls /api/backend/v1/workflows', async () => {
    const fetch = stubFetch();
    await loadWorkflows({} as never);
    expect(fetch.mock.calls[0][0]).toBe('/api/backend/v1/workflows?page=1&page_size=50');
  });

  it('run load calls /api/backend/v1/workflow-runs/{id}', async () => {
    const fetch = stubFetch();
    const data = await loadRun({ params: { id: 'r1' } } as never);
    expect(fetch.mock.calls[0][0]).toBe('/api/backend/v1/workflow-runs/r1');
    expect(data).toMatchObject({ run: { run_id: 'r1' } });
  });

  it.each([
    [404, false, 'workflow.run.not_found'],
    [500, true, 'common.state.failed_to_load']
  ])('run load on HTTP %i sets failed=%s and the page shows %s', async (status, failed, key) => {
    stubFetch(() => new Response('', { status }));
    const data = await loadRun({ params: { id: 'r1' } } as never);
    expect(data).toMatchObject({ run: null, failed });
    const target = document.body.appendChild(document.createElement('div'));
    const page = mount(RunPage, { target, props: { data } as never });
    expect(target.textContent).toContain(catalog('en')[key]);
    unmount(page);
  });

  it('list page has no link to the non-existent runs route', () => {
    const target = document.body.appendChild(document.createElement('div'));
    const page = mount(WorkflowsPage, {
      target,
      props: { data: { workflows: [{ workflow_id: 'w1', slug: 'wf', version: '1', enabled: true, source_kind: 'CORE', created_at: '2026-12-08T10:00:00Z' }] } } as never
    });
    expect(target.querySelectorAll('tbody tr').length).toBe(1);
    expect(target.querySelector('a[href*="/runs"]')).toBeNull();
    unmount(page);
  });

  it.each([
    ['WAITING_APPROVAL', 'approve'],
    ['WAITING_INPUT', 'submit']
  ])('%s task posts JSON to /api/backend/v1/workflow-tasks/{id}/%s', async (status, action) => {
    const fetch = vi.fn<typeof globalThis.fetch>(async () => json({ status: 'COMPLETED' }));
    vi.stubGlobal('fetch', fetch);
    const target = document.body.appendChild(document.createElement('div'));
    const page = mount(RunPage, {
      target,
      props: {
        data: {
          run: { run_id: 'r1', slug: 'wf', version: '1', status: 'RUNNING' },
          tasks: [{ task_id: 'k1', node_key: 'review', status, actor_kind: 'HUMAN', attempt: 1 }],
          events: []
        }
      }
    });
    const button = target.querySelector<HTMLButtonElement>('[data-testid="task-action"]');
    expect(button).not.toBeNull();
    button!.click();
    flushSync();
    await tick();
    expect(fetch).toHaveBeenCalledWith(
      `/api/backend/v1/workflow-tasks/k1/${action}`,
      expect.objectContaining({ method: 'POST', body: '{}' })
    );
    unmount(page);
  });
});
