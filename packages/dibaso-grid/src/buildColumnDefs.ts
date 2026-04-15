import type { ColDef } from 'ag-grid-community';
import type { EntitySchema, ListViewSchema, UserViewPreferences } from '@dibaso/ui-contracts';
import { buildCellClassRules } from '@dibaso/formatting';

export function buildColumnDefs(
  entitySchema: EntitySchema,
  listViewSchema: ListViewSchema,
  userPrefs?: UserViewPreferences | null
): ColDef[] {
  const fieldMap = new Map(entitySchema.fields.map((f) => [f.key, f]));
  const hidden = new Set(userPrefs?.hiddenColumns ?? []);
  return listViewSchema.columns.map((col) => {
    const field = fieldMap.get(col.field);
    return {
      field: col.field,
      headerName: col.headerName,
      width: userPrefs?.columnWidths?.[col.field] ?? col.width,
      pinned: (userPrefs?.pinnedColumns?.[col.field] as 'left' | 'right' | null | undefined) ?? col.pinned,
      hide: hidden.has(col.field),
      editable: col.editable ?? field?.editable ?? false,
      sortable: field?.sortable ?? true,
      filter: field?.filterable ?? true,
      cellClassRules: buildCellClassRules(col.conditionalFormatting)
    } satisfies ColDef;
  });
}
