import type { GridApi } from 'ag-grid-community';

export function extractGridState(api: GridApi) {
  return {
    columnState: api.getColumnState(),
    filterModel: api.getFilterModel(),
    sortModel: api.getColumnState().filter((c) => c.sort).map((c) => ({ field: c.colId, dir: c.sort }))
  };
}
