<!-- Column visibility checklist for a list view: saves the user's preference; reset deletes it so the role defaults apply again. -->
<script lang="ts">
  import { apiDelete, apiPost } from '#lib/api/client.ts';
  import { t } from '#lib/stores/i18n.ts';

  let { entity, columns, visible, onChange }: {
    entity: string;
    columns: { key: string; label: string }[];
    visible: string[];
    onChange: (visible: string[]) => void;
  } = $props();

  const path = $derived(`/v1/ui/preferences/${entity}/default`);
  let busy = $state(false);

  async function save(request: () => Promise<unknown>, next: string[]) {
    busy = true;
    try {
      await request();
      onChange(next);
    } finally {
      busy = false;
    }
  }

  function toggle(key: string) {
    const next = visible.includes(key) ? visible.filter((k) => k !== key) : [...visible, key];
    save(() => apiPost(path, { preferences: { visibleColumns: next } }, 'PUT'), next);
  }
</script>

<div class="column-chooser" data-testid="column-chooser">
  <ul>
    {#each columns as col (col.key)}
      <li>
        <label>
          <input
            type="checkbox"
            data-testid={`col-${col.key}`}
            checked={visible.includes(col.key)}
            disabled={busy}
            onchange={() => toggle(col.key)}
          />
          {col.label}
        </label>
      </li>
    {/each}
  </ul>
  <button type="button" data-testid="column-chooser-reset" onclick={() => save(() => apiDelete(path), [])} disabled={busy}>
    {$t('ui.choose.reset')}
  </button>
</div>

<style>
  .column-chooser { padding: 0.5rem; }
  .column-chooser ul { list-style: none; padding: 0; margin: 0 0 0.5rem; }
  .column-chooser li { padding: 0.125rem 0; }
  .column-chooser label { display: flex; gap: 0.5rem; align-items: center; }
</style>
