import type { ColDef } from 'ag-grid-community';
import type { EntitySchema, ListViewSchema, UserViewPreferences } from '@dibaso/ui-contracts';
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
    suppressMenu: true,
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
  options: { editable?: boolean } = {}
): ColDef[] {
  const fieldMap = new Map(entitySchema.fields.map((f) => [f.key, f]));
  const hidden = new Set(userPrefs?.hiddenColumns ?? []);
  const gridEditable = options.editable === true;

  const selectCol = buildSelectColumn(hidden.has(SELECT_COLUMN_KEY));

  const schemaCols = listViewSchema.columns.map((col) => {
    const field = fieldMap.get(col.field);
    const fieldEditable = col.editable ?? field?.editable ?? false;
    return {
      field: col.field,
      headerName: col.headerName,
      width: userPrefs?.columnWidths?.[col.field] ?? col.width,
      pinned: (userPrefs?.pinnedColumns?.[col.field] as 'left' | 'right' | null | undefined) ?? col.pinned,
      hide: hidden.has(col.field),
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
