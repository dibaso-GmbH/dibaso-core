// SSR smoke tests for plan 100 P4 components — produces DOM-level evidence
// without needing a browser, by invoking Svelte 5's official `svelte/server`
// `render()` API and asserting on the produced HTML string.
//
// This is the canonical answer to docs/agents/skills/ui_rendering_verification.md
// for component-level claims: counting `data-testid` hooks in the rendered
// HTML is a real DOM observation — not a DB / API substitute.
//
// Limitations (called out honestly so future agents do not over-claim):
//   * `$effect` does not fire during SSR (Svelte 5 invariant). Any
//     behaviour that depends on an effect side-effect is NOT covered.
//   * Network calls (fetch) made in onMount / $effect are NOT exercised.
//   * Visual styling, scroll, focus, keyboard nav are NOT covered.
// For those use the Playwright suite at tests/e2e/ui/ui_smoke.spec.ts
// (requires a running dev-fast stack).

import { describe, expect, it } from 'vitest';
import { render } from 'svelte/server';

import ColumnChooser from '$lib/ui/ColumnChooser.svelte';
import SectionChooser from '$lib/ui/SectionChooser.svelte';
import RenameDialog from '$lib/ui/RenameDialog.svelte';
import DirtyStateGuard from '$lib/ui/DirtyStateGuard.svelte';
import DeleteDialog from '$lib/ui/DeleteDialog.svelte';

const noop = () => {};

describe('plan 100 P4 — SSR DOM smoke', () => {
  it('ColumnChooser renders one checkbox per column', () => {
    const { body } = render(ColumnChooser, {
      props: {
        entity: 'customer',
        viewKey: 'default',
        columns: [
          { key: 'customer_no', label: 'Customer #' },
          { key: 'first_name', label: 'First name' },
          { key: 'city', label: 'City' },
        ],
        visible: ['customer_no', 'first_name'],
        onChange: noop,
      },
    });
    expect(body).toContain('data-testid="column-chooser"');
    const colHits = (body.match(/data-testid="col-/g) ?? []).length;
    expect(colHits).toBe(3);
    expect(body).toContain('data-testid="column-chooser-reset"');
  });

  it('SectionChooser renders up/down buttons per section', () => {
    const { body } = render(SectionChooser, {
      props: {
        entity: 'customer',
        viewKey: 'default',
        sections: [
          { key: 'identity', label: 'Identity' },
          { key: 'addresses', label: 'Addresses' },
          { key: 'contacts', label: 'Contacts' },
        ],
        order: ['identity', 'addresses', 'contacts'],
        onChange: noop,
      },
    });
    expect(body).toContain('data-testid="section-chooser"');
    const ups = (body.match(/data-testid="section-up-/g) ?? []).length;
    const downs = (body.match(/data-testid="section-down-/g) ?? []).length;
    expect(ups).toBe(3);
    expect(downs).toBe(3);
  });

  it('RenameDialog renders mode toggle + input + commit', () => {
    const { body } = render(RenameDialog, {
      props: {
        entity: 'customer',
        pk: '00000000-0000-0000-0000-000000000001',
        currentBusinessKey: 'C-1001',
        onClose: noop,
        onRenamed: noop,
      },
    });
    expect(body).toContain('data-testid="rename-dialog"');
    expect(body).toContain('data-testid="rename-mode-business"');
    expect(body).toContain('data-testid="rename-mode-pk"');
    expect(body).toContain('data-testid="rename-new-value"');
    expect(body).toContain('data-testid="rename-commit"');
  });

  it('DirtyStateGuard renders the hidden state marker', () => {
    const { body } = render(DirtyStateGuard, { props: {} });
    expect(body).toContain('data-testid="dirty-state-marker"');
    expect(body).toMatch(/data-dirty="(true|false)"/);
  });

  it('DeleteDialog renders header + cancel + commit', () => {
    const { body } = render(DeleteDialog, {
      props: {
        entity: 'customer',
        selectedRows: [{ party_id: '00000000-0000-0000-0000-000000000099' }],
        locale: 'en',
        onClose: noop,
        onDeleted: noop,
      },
    });
    expect(body).toContain('data-testid="delete-dialog"');
    expect(body).toContain('data-testid="delete-cancel"');
    expect(body).toContain('data-testid="delete-commit"');
    expect(body).toContain('data-locale="en"');
  });

  it('DeleteDialog SSR honours German fallback bundle when locale=de', () => {
    const { body } = render(DeleteDialog, {
      props: {
        entity: 'customer',
        selectedRows: [{ party_id: '00000000-0000-0000-0000-000000000099' }],
        locale: 'de',
        onClose: noop,
        onDeleted: noop,
      },
    });
    expect(body).toContain('data-locale="de"');
    // German cancel label from i18n.ts FALLBACK_DE catalog.
    expect(body).toContain('Abbrechen');
  });
});
