<script lang="ts">
  import { createQuery, useQueryClient } from '@tanstack/svelte-query';
  import { GridRenderer } from '@dibaso/grid';
  import { apiPost } from '$lib/api/client';
  import { goto } from '$app/navigation';
  import DeleteDialog from '$lib/ui/DeleteDialog.svelte';
  import { loadBundle, makeT, tSync, type T } from '$lib/ui/i18n';

  let { data } = $props();
  const locale: string = (data as any)?.locale ?? 'en';
  let t: T = $state((k: string, p: Record<string, unknown> = {}) => tSync(locale, k, p));
  $effect(() => { loadBundle(locale).then((b) => { t = makeT(b); }); });
  const queryClient = useQueryClient();

  type ListResponse = {
    rows: Record<string, unknown>[];
    total: number;
  };

  const initialData = data.initialData as ListResponse;

  const listQuery = createQuery<ListResponse>({
    queryKey: ['ui-list', data.entity, data.listViewSchema.viewKey],
    queryFn: async () =>
      apiPost(`/v1/ui/data/${data.entity}/list`, {
        viewKey: data.listViewSchema.viewKey,
        pagination: { offset: 0, limit: 50 },
        sort: data.listViewSchema.defaultSort,
        filters: { logic: 'and', conditions: [] },
        quickFilter: ''
      }) as Promise<ListResponse>,
    initialData
  });

  // Hydration fallback: if the svelte-query store hasn't surfaced
  // initialData yet (or the query is still settling), fall back to
  // the SSR payload so the grid is never empty when rows exist.
  const rows = $derived(
    $listQuery.data?.rows
      ?? initialData?.rows
      ?? []
  );

  let selectedRows: Record<string, unknown>[] = $state([]);
  let showDeleteDialog = $state(false);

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

  function gotoCard(pk: string) {
    goto(`/e/${data.entity}/${encodeURIComponent(pk)}`);
  }

  function openDelete() {
    if (selectedRows.length === 0) return;
    showDeleteDialog = true;
  }

  function onDeleted() {
    showDeleteDialog = false;
    selectedRows = [];
    queryClient.invalidateQueries({ queryKey: ['ui-list', data.entity] });
    // Hard reload to also refresh SSR fallback rows.
    goto(`/e/${data.entity}/list${data.mode === 'edit' ? '?mode=edit' : ''}`, { invalidateAll: true });
  }
</script>

<header class="page-header" data-testid="list-header">
  <h1>{t('ui.list.title', { name: t(`${data.entity}.entity.title_plural`) !== `${data.entity}.entity.title_plural` ? t(`${data.entity}.entity.title_plural`) : data.entitySchema.title })}</h1>
  <div class="actions">
    <span class="mode-badge" data-testid="mode-badge" data-mode={data.mode}>
      {data.mode === 'edit' ? t('ui.list.editing_viewing').split(' / ')[0] : t('ui.list.editing_viewing').split(' / ')[1]}
    </span>
    {#if selectedRows.length > 0}
      <span class="selection-badge" data-testid="selection-count">
        {selectedRows.length} {t('ui.list.selected')}
      </span>
      <button
        type="button"
        class="danger"
        data-testid="delete-selected"
        aria-label={t('ui.list.delete_selected_aria')}
        onclick={openDelete}
      >
        🗑 {t('ui.list.delete')}
      </button>
    {/if}
    <button type="button" data-testid="toggle-mode" onclick={toggleMode}>
      {data.mode === 'edit' ? t('ui.action.done_editing') : t('ui.action.edit_list')}
    </button>
    <button type="button" data-testid="create-new" onclick={gotoCreate}>{t('ui.action.new')}</button>
  </div>
</header>

<GridRenderer
  entitySchema={data.entitySchema}
  listViewSchema={data.listViewSchema}
  roleProfile={data.roleProfile}
  userPrefs={data.userPrefs}
  rowData={rows}
  editable={data.mode === 'edit'}
  onStateChange={persistState}
  onActivateRow={gotoCard}
  onSelectionChange={(r) => (selectedRows = r)}
/>

{#if showDeleteDialog}
  <DeleteDialog
    entity={data.entity}
    selectedRows={selectedRows}
    locale={locale}
    onClose={() => (showDeleteDialog = false)}
    onDeleted={onDeleted}
  />
{/if}

<style>
  .page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
  .actions { display: flex; gap: 0.5rem; align-items: center; }
  .mode-badge { font-size: 0.85rem; padding: 0.2rem 0.5rem; border-radius: 0.25rem; background: #f1f5f9; color: #0f172a; }
  .mode-badge[data-mode='edit'] { background: #fef3c7; color: #92400e; }
  .selection-badge { font-size: 0.85rem; padding: 0.2rem 0.5rem; border-radius: 0.25rem; background: #dbeafe; color: #1e3a8a; }
  button { padding: 0.4rem 0.8rem; border-radius: 0.25rem; border: 1px solid #cbd5e1; background: #fff; cursor: pointer; }
  button:hover { background: #f8fafc; }
  button.danger { background: #fee2e2; color: #7f1d1d; border-color: #fca5a5; }
  button.danger:hover { background: #fecaca; }
</style>
