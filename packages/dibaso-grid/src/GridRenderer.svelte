<script lang="ts">
  import { onMount } from 'svelte';
  import { createGrid, type GridApi, type GridOptions } from 'ag-grid-community';
  import type { EntitySchema, ListViewSchema, UserViewPreferences } from '@dibaso/ui-contracts';
  import { buildColumnDefs } from './buildColumnDefs';
  import { extractGridState } from './extractGridState';

  export let entitySchema: EntitySchema;
  export let listViewSchema: ListViewSchema;
  export let userPrefs: UserViewPreferences | null = null;
  export let rowData: Record<string, unknown>[] = [];
  export let quickFilterText = '';
  export let onStateChange: ((state: unknown) => void) | undefined = undefined;

  let host: HTMLDivElement;
  let api: GridApi | null = null;

  function buildOptions(): GridOptions {
    return {
      columnDefs: buildColumnDefs(entitySchema, listViewSchema, userPrefs),
      rowData,
      defaultColDef: {
        resizable: true,
        sortable: true,
        filter: true,
        minWidth: 120
      },
      onStateUpdated: () => {
        if (api && onStateChange) onStateChange(extractGridState(api));
      }
    };
  }

  onMount(() => {
    api = createGrid(host, buildOptions());
    if (quickFilterText) api.setGridOption('quickFilterText', quickFilterText);
    return () => api?.destroy();
  });

  $: if (api) {
    api.setGridOption('rowData', rowData);
    api.setGridOption('quickFilterText', quickFilterText);
  }
</script>

<div bind:this={host} class="ag-theme-quartz dibaso-grid"></div>

<style>
  .dibaso-grid {
    width: 100%;
    min-height: 560px;
  }
</style>
