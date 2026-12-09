// @vitest-environment happy-dom
// Keyed {#each} card rendering, goto() through resolve() on the card and list pages, and the notification link to a workflow run.

import { afterEach, describe, expect, it, vi } from 'vitest';
import { flushSync, mount, tick } from 'svelte';

import CardPage from '../../src/routes/(app)/e/[entity]/[id]/+page.svelte';
import NotificationCenter from '#lib/components/NotificationCenter.svelte';
import ListPageWithClient from './_stubs/ListPageWithClient.svelte';

const goto = vi.hoisted(() => vi.fn(() => Promise.resolve()));
vi.mock('$app/navigation', () => ({ goto, beforeNavigate: () => {}, refreshAll: () => Promise.resolve() }));

const settle = async () => {
  for (let i = 0; i < 5; i++) {
    flushSync();
    await tick();
    await new Promise((r) => setTimeout(r, 0));
  }
};

const json = (body: unknown) => new Response(JSON.stringify(body), { headers: { 'content-type': 'application/json' } });

const cardData = (mode: string) => ({
  entity: 'customer',
  id: '42',
  mode,
  entitySchema: {
    title: 'Customer',
    fields: [
      { key: 'first_name', label: 'First name', type: 'string', editable: true },
      { key: 'city', label: 'City', type: 'string', editable: true }
    ]
  },
  cardViewSchema: {
    header: { titleField: 'first_name', subtitleFields: [] },
    tabs: [
      { key: 'general', title: 'General', sections: [{ key: 'contact', title: 'Contact', fields: ['first_name', 'city'] }] },
      {
        key: 'orders',
        title: 'Orders',
        sections: [],
        components: [
          { key: 'orders', kind: 'inline_grid', title: 'Orders' },
          { key: 'stats', kind: 'relation_summary', title: 'Stats' }
        ]
      }
    ]
  },
  payload: {
    record: { first_name: 'Ada', city: 'Berlin' },
    relations: { orders: [{ no: 'A1' }, { no: 'A2' }], stats: { total: 2, open: 1 } }
  }
});

const mountIn = (component: never, props: Record<string, unknown>) =>
  mount(component, { target: document.body.appendChild(document.createElement('div')), props: props as never });

afterEach(() => {
  vi.unstubAllGlobals();
  goto.mockClear();
  document.body.innerHTML = '';
});

describe('keyed card rendering and resolved navigation', () => {
  it('renders every tab, section, field, grid row and summary entry of the read-only card', async () => {
    mountIn(CardPage as never, { data: cardData('view') });
    await settle();
    expect([...document.querySelectorAll('section.tab h2')].map((h) => h.textContent)).toEqual(['General', 'Orders']);
    expect([...document.querySelectorAll('.field .label')].map((s) => s.textContent)).toEqual(['First name', 'City']);
    expect([...document.querySelectorAll('.inline-grid tbody td')].map((td) => td.textContent)).toEqual(['A1', 'A2']);
    expect([...document.querySelectorAll('.relation-summary dt')].map((dt) => dt.textContent)).toEqual(['total', 'open']);
  });

  it('toggles the card between view and edit through resolved paths', async () => {
    mountIn(CardPage as never, { data: cardData('view') });
    await settle();
    document.querySelector<HTMLButtonElement>('[data-testid="toggle-mode"]')!.click();
    expect(goto).toHaveBeenLastCalledWith('/e/customer/42?mode=edit', { refreshAll: true });

    document.body.innerHTML = '';
    mountIn(CardPage as never, { data: cardData('edit') });
    await settle();
    expect(document.querySelectorAll('[data-testid^="input-"]')).toHaveLength(2);
    document.querySelector<HTMLButtonElement>('[data-testid="toggle-mode"]')!.click();
    expect(goto).toHaveBeenLastCalledWith('/e/customer/42', { refreshAll: true });
  });

  it('navigates from the list page to edit mode and the create form', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => json({ rows: [], total: 0 })));
    mountIn(ListPageWithClient as never, {
      data: {
        entity: 'customer',
        mode: 'view',
        entitySchema: { entity: 'customer', title: 'Customer', primaryKey: 'id', fields: [] },
        listViewSchema: { entity: 'customer', viewKey: 'default', columns: [], defaultSort: [] },
        initialData: { rows: [], total: 0 }
      }
    });
    await settle();
    document.querySelector<HTMLButtonElement>('[data-testid="toggle-mode"]')!.click();
    expect(goto).toHaveBeenLastCalledWith('/e/customer/list?mode=edit', { refreshAll: true });
    document.querySelector<HTMLButtonElement>('[data-testid="create-new"]')!.click();
    expect(goto).toHaveBeenLastCalledWith('/e/customer/new');
  });

  it('links a workflow-run notification to its run page and shows no link for other resources', async () => {
    vi.stubGlobal('EventSource', class { close() {} });
    vi.stubGlobal('fetch', vi.fn(async () => json([
      { inbox_id: 'i1', event_id: 'e1', delivery_state: 'PENDING', event_type: 'workflow.failed', event_subject: 'Run failed', event_resource_urn: 'urn:dibaso:workflow:run:r-7', event_time: null, created_at: '' },
      { inbox_id: 'i2', event_id: 'e2', delivery_state: 'PENDING', event_type: 'entity.deleted', event_subject: 'Deleted', event_resource_urn: 'urn:dibaso:entity:42', event_time: null, created_at: '' }
    ])));
    mountIn(NotificationCenter as never, {});
    await settle();
    document.querySelector<HTMLButtonElement>('button.bell')!.click();
    await settle();
    expect(document.querySelectorAll('li')).toHaveLength(2);
    expect([...document.querySelectorAll('a.resource-link')].map((a) => a.getAttribute('href'))).toEqual(['/workflow-runs/r-7']);
  });
});
