import { describe, expect, it } from 'vitest';
import { buildColumnDefs, SELECT_COLUMN_KEY } from '@dibaso/grid';
import type { EntitySchema, ListViewSchema, RoleProfile } from '@dibaso/ui-contracts';

const entitySchema: EntitySchema = {
  entity: 'demo',
  version: '1',
  title: 'Demo',
  primaryKey: 'id',
  fields: [
    { key: 'id', label: 'ID', type: 'string', nullable: false, editable: false, visibleByDefault: false, searchable: false, sortable: false, filterable: false },
    { key: 'name', label: 'Name', type: 'string', nullable: false, editable: true, visibleByDefault: true, searchable: true, sortable: true, filterable: true },
    { key: 'city', label: 'City', type: 'string', nullable: true, editable: false, visibleByDefault: true, searchable: true, sortable: true, filterable: true }
  ],
  relations: [],
  pkRenameEnabled: false,
  cardViewKey: 'default',
  deleteEnabled: false,
  deleteMode: 'hard'
};

const listViewSchema: ListViewSchema = {
  entity: 'demo',
  viewKey: 'default',
  projection: 'demo.list',
  columns: [
    { field: 'id', headerName: 'ID' },
    { field: 'name', headerName: 'Name' },
    { field: 'city', headerName: 'City' }
  ],
  defaultSort: [],
  quickFilterFields: [],
  toolbarActions: []
};

const roleProfile: RoleProfile = {
  roleKey: 'demo_user',
  entity: 'demo',
  viewKey: 'default',
  defaultVisibleColumns: ['name'],
  defaultPinnedColumns: ['name']
};

describe('buildColumnDefs', () => {
  it('uses role-profile visibility and pinning before user overrides exist', () => {
    const defs = buildColumnDefs(entitySchema, listViewSchema, null, { roleProfile });

    expect(defs.find((col) => col.field === 'name')).toMatchObject({ hide: false, pinned: 'left' });
    expect(defs.find((col) => col.field === 'id')).toMatchObject({ hide: true });
    expect(defs.find((col) => col.field === 'city')).toMatchObject({ hide: true });
  });

  it('keeps the synthetic select column menu-free on current AG Grid types', () => {
    const select = buildColumnDefs(entitySchema, listViewSchema)[0];

    expect(select.colId).toBe(SELECT_COLUMN_KEY);
    expect(select).toMatchObject({
      suppressHeaderMenuButton: true,
      suppressHeaderFilterButton: true,
      editable: false
    });
  });
});
