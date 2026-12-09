// SSR DOM smoke for the entity UI runtime components (svelte/server render, no effects or network); DeleteDialog renders the hydrated German catalog.

import { describe, expect, it } from 'vitest';
import { render } from 'svelte/server';

import { catalog } from './_catalog';
import { hydrateI18n } from '#lib/stores/i18n.ts';
import ColumnChooser from '#lib/ui/ColumnChooser.svelte';
import SectionChooser from '#lib/ui/SectionChooser.svelte';
import RenameDialog from '#lib/ui/RenameDialog.svelte';
import DirtyStateGuard from '#lib/ui/DirtyStateGuard.svelte';
import DeleteDialog from '#lib/ui/DeleteDialog.svelte';

const noop = () => {};
const count = (body: string, testid: string) => (body.match(new RegExp(`data-testid="${testid}`, 'g')) ?? []).length;

describe('entity UI runtime SSR DOM smoke', () => {
  it('ColumnChooser renders one checkbox per column', () => {
    const { body } = render(ColumnChooser, {
      props: {
        entity: 'customer',
        columns: [
          { key: 'customer_no', label: 'Customer #' },
          { key: 'first_name', label: 'First name' },
          { key: 'city', label: 'City' }
        ],
        visible: ['customer_no', 'first_name'],
        onChange: noop
      }
    });
    expect(count(body, 'col-')).toBe(3);
    expect(body).toContain('data-testid="column-chooser-reset"');
  });

  it('SectionChooser renders up/down buttons per section', () => {
    const { body } = render(SectionChooser, {
      props: {
        entity: 'customer',
        sections: [
          { key: 'identity', label: 'Identity' },
          { key: 'addresses', label: 'Addresses' }
        ],
        order: ['identity', 'addresses'],
        onChange: noop
      }
    });
    expect(count(body, 'section-up-')).toBe(2);
    expect(count(body, 'section-down-')).toBe(2);
  });

  it('RenameDialog renders mode toggle + input + commit', () => {
    const { body } = render(RenameDialog, {
      props: { entity: 'customer', pk: 'p1', currentBusinessKey: 'C-1001', onClose: noop, onRenamed: noop }
    });
    for (const testid of ['rename-mode-business', 'rename-mode-pk', 'rename-new-value', 'rename-commit']) {
      expect(body).toContain(`data-testid="${testid}"`);
    }
  });

  it('DirtyStateGuard renders the hidden state marker', () => {
    const { body } = render(DirtyStateGuard, { props: {} });
    expect(body).toContain('data-testid="dirty-state-marker" data-dirty="false"');
  });

  it('DeleteDialog renders header + cancel + commit in German', () => {
    hydrateI18n({ locale: 'de-DE', bundle: catalog('de') });
    const { body } = render(DeleteDialog, {
      props: { entity: 'customer', selectedRows: [{ party_id: 'p1' }], onClose: noop, onDeleted: noop }
    });
    expect(body).toContain(catalog('de')['ui.delete.dialog.title']);
    expect(body).toContain(`>${catalog('de')['common.action.cancel']}<`);
    expect(body).toContain('data-testid="delete-commit"');
  });
});
