// BUG-21: every literal framework label key in ui_shell and packages exists in the en/de catalogs, and the workflow run page renders no raw English or raw status.

import { readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { render } from 'svelte/server';

import { catalog } from './_catalog';
import { hydrateI18n } from '#lib/stores/i18n.ts';
import RunPage from '../../src/routes/(app)/workflow-runs/[id]/+page.svelte';

const repo = fileURLToPath(new URL('../../../../', import.meta.url));
const owners = [...new Set(Object.keys(catalog('en')).map((k) => k.split('.')[0]))].join('|');
const keyLiteral = new RegExp(`['"\`]((?:${owners})\\.[\\w.]*\\w)['"\`]`, 'g');

const sources = ['apps/ui_shell/src', ...readdirSync(`${repo}packages`).map((p) => `packages/${p}/src`)].flatMap((dir) =>
  readdirSync(`${repo}${dir}`, { recursive: true, encoding: 'utf-8' })
    .filter((f) => /\.(svelte|ts)$/.test(f))
    .map((f) => `${dir}/${f}`)
);

describe('BUG-21 framework label keys', () => {
  it.each(['en', 'de'] as const)('every literal key used in the UI is in %s.json', (lang) => {
    const keys = new Set(Object.keys(catalog(lang)));
    const missing = sources.flatMap((file) =>
      [...readFileSync(`${repo}${file}`, 'utf-8').matchAll(keyLiteral)].map((m) => m[1]).filter((k) => !keys.has(k)).map((k) => `${file}: ${k}`)
    );
    expect(missing).toEqual([]);
  });

  it('workflow run page renders German labels, statuses and dates', () => {
    hydrateI18n({ locale: 'de-DE', bundle: catalog('de') });
    const { body } = render(RunPage, {
      props: {
        data: {
          run: { run_id: 'r1', slug: 'wf', version: '1', status: 'RUNNING', started_at: '2026-12-08T12:00:00Z', ended_at: null },
          tasks: [{ task_id: 'k1', node_key: 'review', status: 'WAITING_APPROVAL', actor_kind: 'HUMAN', attempt: 1, started_at: '2026-12-08T12:00:00Z' }],
          events: [{ event_id: 'e1', event_type: 'TASK_CREATED', from_status: 'QUEUED', to_status: 'WAITING_APPROVAL', actor: 'u1', created_at: '2026-12-08T12:00:00Z' }]
        }
      }
    });
    expect(body).toContain(catalog('de')['workflow.run.tasks.col.node']);
    expect(body).toContain(catalog('de')['ui.workflow.status.WAITING_APPROVAL']);
    expect(body).toContain('08.12.2026');
    expect(body).not.toMatch(/>(Node|WAITING_APPROVAL|RUNNING)</);
    expect(body).not.toMatch(/\bby u1\b/);
  });
});
