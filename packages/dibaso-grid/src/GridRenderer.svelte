<script lang="ts">
  import { onMount } from 'svelte';
  import type { GridApi, GridOptions } from 'ag-grid-community';
  import type { EntitySchema, ListViewSchema, RoleProfile, UserViewPreferences } from '@dibaso/ui-contracts';
  import { buildColumnDefs, SELECT_COLUMN_KEY } from './buildColumnDefs';
  import { extractGridState } from './extractGridState';

  export let entitySchema: EntitySchema;
  export let listViewSchema: ListViewSchema;
  export let roleProfile: RoleProfile | null = null;
  export let userPrefs: UserViewPreferences | null = null;
  export let rowData: Record<string, unknown>[] = [];
  export let quickFilterText = '';
  export let editable = false;
  export let onStateChange: ((state: unknown) => void) | undefined = undefined;
  export let onActivateRow: ((pk: string, row: Record<string, unknown>) => void) | undefined = undefined;
  /**
   * Fires whenever the multi-select set changes. Receives the array
   * of currently-selected row objects. The select column itself is
   * always present and toggleable regardless of `editable`.
   */
  export let onSelectionChange: ((rows: Record<string, unknown>[]) => void) | undefined = undefined;

  let host: HTMLDivElement;
  let api: GridApi | null = null;

  function rowPk(row: Record<string, unknown> | undefined): string | null {
    if (!row) return null;
    const value = row[entitySchema.primaryKey];
    return value === undefined || value === null ? null : String(value);
  }

  function activateRow(row: Record<string, unknown> | undefined) {
    const pk = rowPk(row);
    if (pk && row && onActivateRow) onActivateRow(pk, row);
  }

  function buildOptions(themeMode: 'legacy' | unknown = 'legacy'): GridOptions {
    return {
      // AG Grid v33+ ships a JS Theming API that conflicts with the
      // CSS file themes the app already imports (`ag-grid.css` +
      // `ag-theme-quartz.css`). Opt back into the CSS-class theming
      // (theme: 'legacy') so the existing `ag-theme-quartz` class on
      // the host div drives the look (silences error #239).
      theme: themeMode as 'legacy',
      columnDefs: buildColumnDefs(entitySchema, listViewSchema, userPrefs, { editable, roleProfile }),
      rowData,
      defaultColDef: {
        resizable: true,
        sortable: true,
        filter: true,
        minWidth: 120
      },
      // Generic multi-select: the synthetic `__select` column owns
      // selection UX. Clicking a row's data cells must NOT toggle
      // selection — only the checkbox does — so behaviour is the same
      // in view mode and edit mode.
      rowSelection: 'multiple',
      suppressRowClickSelection: true,
      onRowDoubleClicked: (event) => activateRow(event.data as Record<string, unknown> | undefined),
      onCellKeyDown: (event) => {
        const keyboardEvent = event.event as KeyboardEvent | undefined;
        const column = 'column' in event ? event.column : null;
        if (keyboardEvent?.key === 'Enter' && column?.getColId() !== SELECT_COLUMN_KEY) {
          activateRow(event.data as Record<string, unknown> | undefined);
        }
      },
      onSelectionChanged: () => {
        if (api && onSelectionChange) {
          onSelectionChange(api.getSelectedRows() as Record<string, unknown>[]);
        }
      },
      onStateUpdated: () => {
        if (api && onStateChange) onStateChange(extractGridState(api));
      }
    };
  }

  onMount(() => {
    let cancelled = false;
    let localApi: GridApi | null = null;
    (async () => {
      // ag-grid-community is a browser-only library; load it lazily so
      // SSR bundles don't need it. v32+ also requires explicit module
      // registration or the grid mounts empty (error #272).
      const ag = await import('ag-grid-community');
      ag.ModuleRegistry.registerModules([ag.AllCommunityModule]);
      if (cancelled) return;
      localApi = ag.createGrid(host, buildOptions());
      api = localApi;
      if (quickFilterText) localApi.setGridOption('quickFilterText', quickFilterText);
    })();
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
  /*
   * AG Grid requires a *definite* height on its host so the internal
   * `.ag-root-wrapper` (height: 100%) → `.ag-root` (flex: 1) chain can
   * resolve. `min-height` alone leaves `.ag-root` / `.ag-body-viewport`
   * computed at 0px, which collapses the viewport and hides rows even
   * though the data and DOM are present. Use an explicit height +
   * flex column so percentage-height children resolve in every browser.
   */
  .dibaso-grid {
    width: 100%;
    height: 560px;
    display: flex;
    flex-direction: column;
  }
</style>
