<script lang="ts">
  import { createQuery } from '@tanstack/svelte-query';
  import { GridRenderer } from '@dibaso/grid';
  import { apiPost } from '$lib/api/client';
  import { goto } from '$app/navigation';

  let { data } = $props();

  const listQuery = createQuery(() => ({
    queryKey: ['ui-list', data.entity, data.listViewSchema.viewKey],
    queryFn: async () =>
      apiPost(`/v1/ui/data/${data.entity}/list`, {
        viewKey: data.listViewSchema.viewKey,
        pagination: { offset: 0, limit: 50 },
        sort: data.listViewSchema.defaultSort,
        filters: { logic: 'and', conditions: [] },
        quickFilter: ''
      }),
    initialData: data.initialData
  }));

  // Hydration fallback: if the svelte-query store hasn't surfaced
  // initialData yet (or the query is still settling), fall back to
  // the SSR payload so the grid is never empty when rows exist.
  const rows = $derived(
    ($listQuery.data?.rows as Record<string, unknown>[] | undefined)
      ?? (data.initialData?.rows as Record<string, unknown>[] | undefined)
      ?? []
  );

  async function persistState(state: unknown) {
    await apiPost(`/v1/ui/preferences/${data.entity}/default`, {
      entity: data.entity,
      viewKey: 'default',
      filters: state && typeof state === 'object' ? (state as any).filterModel : undefined,
      sort: state && typeof state === 'object' ? (state as any).sortModel : undefined
    });
  }

  function toggleMode() {
    const next = data.mode === 'edit' ? 'view' : 'edit';
    const url = next === 'edit'
      ? `/e/${data.entity}/list?mode=edit`
      : `/e/${data.entity}/list`;
    goto(url, { invalidateAll: true });
  }

  function gotoCreate() {
    goto(`/e/${data.entity}/new`);
  }
</script>

<header class="page-header" data-testid="list-header">
  <h1>{data.entitySchema.title} — List</h1>
  <div class="actions">
    <span class="mode-badge" data-testid="mode-badge" data-mode={data.mode}>
      {data.mode === 'edit' ? 'Editing' : 'Viewing'}
    </span>
    <button type="button" data-testid="toggle-mode" onclick={toggleMode}>
      {data.mode === 'edit' ? 'Done editing' : 'Edit list'}
    </button>
    <button type="button" data-testid="create-new" onclick={gotoCreate}>+ New</button>
  </div>
</header>

<GridRenderer
  entitySchema={data.entitySchema}
  listViewSchema={data.listViewSchema}
  userPrefs={data.userPrefs}
  rowData={rows}
  editable={data.mode === 'edit'}
  onStateChange={persistState}
/>

<style>
  .page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
  .actions { display: flex; gap: 0.5rem; align-items: center; }
  .mode-badge { font-size: 0.85rem; padding: 0.2rem 0.5rem; border-radius: 0.25rem; background: #f1f5f9; color: #0f172a; }
  .mode-badge[data-mode='edit'] { background: #fef3c7; color: #92400e; }
  button { padding: 0.4rem 0.8rem; border-radius: 0.25rem; border: 1px solid #cbd5e1; background: #fff; cursor: pointer; }
  button:hover { background: #f8fafc; }
</style>
