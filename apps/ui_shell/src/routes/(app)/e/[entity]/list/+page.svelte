<script lang="ts">
  import { createQuery } from '@tanstack/svelte-query';
  import { GridRenderer } from '@dibaso/grid';
  import { apiPost } from '$lib/api/client';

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

  async function persistState(state: unknown) {
    await apiPost(`/v1/ui/preferences/${data.entity}/default`, {
      entity: data.entity,
      viewKey: 'default',
      filters: state && typeof state === 'object' ? (state as any).filterModel : undefined,
      sort: state && typeof state === 'object' ? (state as any).sortModel : undefined
    });
  }
</script>

<h1>{data.entitySchema.title} — List</h1>
<GridRenderer
  entitySchema={data.entitySchema}
  listViewSchema={data.listViewSchema}
  userPrefs={data.userPrefs}
  rowData={$listQuery.data?.rows ?? []}
  onStateChange={persistState}
/>
