// AG Grid column defs from entity + list-view metadata: a pinned `__select` checkbox column first, then schema columns with user/role visibility, pinning and edit-mode gating.

import type { ColDef } from 'ag-grid-community';
import type { EntitySchema, ListViewSchema, RoleProfile, UserViewPreferences } from '@dibaso/ui-contracts';
import { buildCellClassRules } from '@dibaso/formatting';

export const SELECT_COLUMN_KEY = '__select';

export function buildColumnDefs(
  entitySchema: EntitySchema,
  listViewSchema: ListViewSchema,
  userPrefs?: UserViewPreferences | null,
  options: { editable?: boolean; roleProfile?: RoleProfile | null } = {}
): ColDef[] {
  const fieldMap = new Map(entitySchema.fields.map((f) => [f.key, f]));
  const explicitHidden = userPrefs?.hiddenColumns;
  const hidden = new Set(explicitHidden ?? []);
  const roleVisible = new Set(options.roleProfile?.defaultVisibleColumns ?? []);
  const rolePinned = new Set(options.roleProfile?.defaultPinnedColumns ?? []);

  const isHidden = (key: string) =>
    explicitHidden ? hidden.has(key) : roleVisible.size > 0 ? !roleVisible.has(key) : fieldMap.get(key)?.visibleByDefault === false;
  const pinnedFor = (key: string, schemaPinned?: 'left' | 'right') =>
    userPrefs?.pinnedColumns?.[key] !== undefined ? userPrefs.pinnedColumns[key] : rolePinned.has(key) ? 'left' : schemaPinned;

  const width = 44;
  const select: ColDef = {
    colId: SELECT_COLUMN_KEY,
    headerName: '',
    checkboxSelection: true,
    headerCheckboxSelection: true,
    headerCheckboxSelectionFilteredOnly: true,
    pinned: 'left',
    lockPinned: true,
    lockPosition: 'left',
    suppressMovable: true,
    suppressHeaderMenuButton: true,
    suppressHeaderFilterButton: true,
    sortable: false,
    filter: false,
    resizable: false,
    editable: false,
    width,
    minWidth: width,
    maxWidth: width,
    hide: hidden.has(SELECT_COLUMN_KEY),
    cellClass: 'dibaso-grid-select-cell',
    headerClass: 'dibaso-grid-select-header'
  };

  return [
    select,
    ...listViewSchema.columns.map((col): ColDef => {
      const field = fieldMap.get(col.field);
      return {
        field: col.field,
        headerName: col.headerName,
        width: userPrefs?.columnWidths?.[col.field] ?? col.width,
        pinned: pinnedFor(col.field, col.pinned),
        hide: isHidden(col.field),
        editable: options.editable === true && (col.editable ?? field?.editable ?? false),
        sortable: field?.sortable ?? true,
        filter: field?.filterable ?? true,
        cellClassRules: buildCellClassRules(col.conditionalFormatting)
      };
    })
  ];
}
