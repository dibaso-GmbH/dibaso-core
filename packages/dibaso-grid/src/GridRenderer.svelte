<!-- Metadata-driven AG Grid (CSS theme, lazy browser-only import): checkbox-only multi-select, Enter/double-click opens a row, state changes reported to the host. -->
<script lang="ts">
  import { onMount } from 'svelte';
  import type { GridApi, GridOptions } from 'ag-grid-community';
  import type { EntitySchema, ListViewSchema, RoleProfile, UserViewPreferences } from '@dibaso/ui-contracts';
  import { buildColumnDefs, SELECT_COLUMN_KEY } from './buildColumnDefs';

  type Row = Record<string, unknown>;

  export let entitySchema: EntitySchema;
  export let listViewSchema: ListViewSchema;
  export let roleProfile: RoleProfile | null = null;
  export let userPrefs: UserViewPreferences | null = null;
  export let rowData: Row[] = [];
  export let quickFilterText = '';
  export let editable = false;
  export let onStateChange: ((state: { columnState: unknown; filterModel: unknown; sortModel: unknown }) => void) | undefined = undefined;
  export let onActivateRow: ((pk: string, row: Row) => void) | undefined = undefined;
  export let onSelectionChange: ((rows: Row[]) => void) | undefined = undefined;

  let host: HTMLDivElement;
  let api: GridApi | null = null;

  function activateRow(row: Row | undefined) {
    const pk = row?.[entitySchema.primaryKey];
    if (row && pk !== undefined && pk !== null && pk !== '') onActivateRow?.(String(pk), row);
  }

  const options = (): GridOptions => ({
    theme: 'legacy',
    columnDefs: buildColumnDefs(entitySchema, listViewSchema, userPrefs, { editable, roleProfile }),
    rowData,
    defaultColDef: { resizable: true, sortable: true, filter: true, minWidth: 120 },
    rowSelection: 'multiple',
    suppressRowClickSelection: true,
    onRowDoubleClicked: (event) => activateRow(event.data),
    onCellKeyDown: (event) => {
      const column = 'column' in event ? event.column : null;
      if ((event.event as KeyboardEvent | undefined)?.key === 'Enter' && column?.getColId() !== SELECT_COLUMN_KEY) activateRow(event.data);
    },
    onSelectionChanged: () => api && onSelectionChange?.(api.getSelectedRows()),
    onStateUpdated: () =>
      api &&
      onStateChange?.({
        columnState: api.getColumnState(),
        filterModel: api.getFilterModel(),
        sortModel: api.getColumnState().filter((c) => c.sort).map((c) => ({ field: c.colId, dir: c.sort }))
      })
  });

  onMount(() => {
    let cancelled = false;
    let localApi: GridApi | null = null;
    import('ag-grid-community').then((ag) => {
      ag.ModuleRegistry.registerModules([ag.AllCommunityModule]);
      if (cancelled) return;
      localApi = api = ag.createGrid(host, options());
      if (quickFilterText) localApi.setGridOption('quickFilterText', quickFilterText);
    });
    return () => {
      cancelled = true;
      localApi?.destroy();
    };
  });

  $: if (api) {
    api.setGridOption('rowData', rowData);
    api.setGridOption('quickFilterText', quickFilterText);
    api.setGridOption('columnDefs', buildColumnDefs(entitySchema, listViewSchema, userPrefs, { editable, roleProfile }));
  }
</script>

<div bind:this={host} class="ag-theme-quartz dibaso-grid" data-testid="grid" data-editable={editable}></div>

<style>
  .dibaso-grid {
    width: 100%;
    height: 560px;
    display: flex;
    flex-direction: column;
  }
</style>
