import type { ColDef } from 'ag-grid-community';
import type { EntitySchema, ListViewSchema, RoleProfile, UserViewPreferences } from '@dibaso/ui-contracts';
import { buildCellClassRules } from '@dibaso/formatting';

/**
 * Reserved synthetic column key for the multi-select checkbox column
 * that every dibaso grid prepends automatically. Treated like any
 * other column for visibility purposes: include it in
 * `userPrefs.hiddenColumns` to hide it.
 *
 * The double-underscore prefix is reserved for runtime-synthetic
 * columns and MUST NOT collide with a real `EntitySchema.fields[].key`.
 */
export const SELECT_COLUMN_KEY = '__select';

const SELECT_COLUMN_WIDTH = 44;

function buildSelectColumn(hidden: boolean): ColDef {
  return {
    colId: SELECT_COLUMN_KEY,
    headerName: '',
    // AG Grid's checkboxSelection is independent of cell-edit mode —
    // the checkbox stays clickable whether the grid is in view or
    // edit mode, satisfying the "always editable" requirement.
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
    width: SELECT_COLUMN_WIDTH,
    minWidth: SELECT_COLUMN_WIDTH,
    maxWidth: SELECT_COLUMN_WIDTH,
    hide: hidden,
    cellClass: 'dibaso-grid-select-cell',
    headerClass: 'dibaso-grid-select-header'
  } satisfies ColDef;
}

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
  const gridEditable = options.editable === true;

  function isHidden(fieldKey: string): boolean {
    if (fieldKey === SELECT_COLUMN_KEY) return hidden.has(fieldKey);
    if (explicitHidden) return hidden.has(fieldKey);
    const field = fieldMap.get(fieldKey);
    if (roleVisible.size > 0) return !roleVisible.has(fieldKey);
    return field?.visibleByDefault === false;
  }

  function pinnedFor(fieldKey: string, schemaPinned?: 'left' | 'right'): 'left' | 'right' | null | undefined {
    const userPinned = userPrefs?.pinnedColumns?.[fieldKey];
    if (userPinned !== undefined) return userPinned;
    if (rolePinned.has(fieldKey)) return 'left';
    return schemaPinned;
  }

  const selectCol = buildSelectColumn(hidden.has(SELECT_COLUMN_KEY));

  const schemaCols = listViewSchema.columns.map((col) => {
    const field = fieldMap.get(col.field);
    const fieldEditable = col.editable ?? field?.editable ?? false;
    return {
      field: col.field,
      headerName: col.headerName,
      width: userPrefs?.columnWidths?.[col.field] ?? col.width,
      pinned: pinnedFor(col.field, col.pinned),
      hide: isHidden(col.field),
      // Cell is editable only if (a) the schema/view marks it editable AND
      // (b) the grid is currently in edit mode.
      editable: gridEditable && fieldEditable,
      sortable: field?.sortable ?? true,
      filter: field?.filterable ?? true,
      cellClassRules: buildCellClassRules(col.conditionalFormatting)
    } satisfies ColDef;
  });

  return [selectCol, ...schemaCols];
}
