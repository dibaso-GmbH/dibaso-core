<script lang="ts">
  import { CardRenderer, EditableCardRenderer } from '@dibaso/ui-renderer';
  import { apiPost } from '$lib/api/client';
  import { goto, invalidateAll } from '$app/navigation';
  import { t } from '$lib/stores/i18n';

  let { data } = $props();

  function toggleMode() {
    const next = data.mode === 'edit' ? 'view' : 'edit';
    const url = next === 'edit'
      ? `/e/${data.entity}/${data.id}?mode=edit`
      : `/e/${data.entity}/${data.id}`;
    goto(url, { invalidateAll: true });
  }

  async function onSave(patch: Record<string, unknown>) {
    await apiPost(`/v1/ui/data/${data.entity}/${data.id}`, patch, 'PATCH');
    await goto(`/e/${data.entity}/${data.id}`, { invalidateAll: true });
  }
</script>

<header class="page-header" data-testid="card-header">
  <h1 data-testid="card-title">
    {data.payload.record[data.cardViewSchema.header.titleField] ?? (data.entitySchema.titleKey ? $t(data.entitySchema.titleKey) : data.entitySchema.title)}
  </h1>
  <div class="actions">
    <span class="mode-badge" data-testid="mode-badge" data-mode={data.mode}>
      {data.mode === 'edit' ? $t('entity.mode.editing') : $t('entity.mode.viewing')}
    </span>
    <button type="button" data-testid="toggle-mode" onclick={toggleMode}>
      {data.mode === 'edit' ? $t('common.action.cancel') : $t('common.action.edit')}
    </button>
  </div>
</header>

{#if data.mode === 'edit'}
  <EditableCardRenderer
    entitySchema={data.entitySchema}
    cardViewSchema={data.cardViewSchema}
    record={data.payload.record}
    onSave={onSave}
    t={$t}
  />
{:else}
  <CardRenderer
    entitySchema={data.entitySchema}
    cardViewSchema={data.cardViewSchema}
    record={data.payload.record}
    relations={data.payload.relations}
    roleProfile={data.roleProfile}
    userPrefs={data.userPrefs}
    t={$t}
  />
{/if}

<style>
  .page-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem; }
  .actions { display: flex; gap: 0.5rem; align-items: center; }
  .mode-badge { font-size: 0.85rem; padding: 0.2rem 0.5rem; border-radius: 0.25rem; background: #f1f5f9; color: #0f172a; }
  .mode-badge[data-mode='edit'] { background: #fef3c7; color: #92400e; }
  button { padding: 0.4rem 0.8rem; border-radius: 0.25rem; border: 1px solid #cbd5e1; background: #fff; cursor: pointer; }
  button:hover { background: #f8fafc; }
</style>
