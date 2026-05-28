<!--
  ColumnChooser — generic entity UI runtime (plan 100 P4)

  Renders a checkbox list of columns from the entity's list-view schema
  and persists per-user preferences via /v1/ui/preferences/{entity}/{view}.
  Reset uses DELETE on the same endpoint (sparse-override sentinel —
  empty payload is NOT a reset per docs/agents/skills/entity_ui_runtime_pattern.md).

  DOM assertions:
    [data-testid="column-chooser"]     wrapper
    [data-testid="col-{key}"]          one per column (input[type=checkbox])
    [data-testid="column-chooser-reset"] reset button
-->
<script lang="ts">
  import { apiPost } from '$lib/api/client';
  import { loadBundle, makeT, tSync, type T } from '$lib/ui/i18n';

  type Column = { key: string; label: string };
  let { entity, viewKey = 'default', columns, visible, locale = 'en', onChange }: {
    entity: string;
    viewKey?: string;
    columns: Column[];
    visible: string[];
    locale?: string;
    onChange: (visible: string[]) => void;
  } = $props();

  let busy = $state(false);
  let t: T = $state((k: string, p: Record<string, unknown> = {}) => tSync(locale, k, p));
  $effect(() => { loadBundle(locale).then((b) => { t = makeT(b); }); });

  async function persist(next: string[]) {
    busy = true;
    try {
      await apiPost(
        `/v1/ui/preferences/${entity}/${viewKey}`,
        { preferences: { visibleColumns: next } },
        'PUT'
      );
      onChange(next);
    } finally {
      busy = false;
    }
  }

  async function toggle(key: string) {
    const next = visible.includes(key)
      ? visible.filter((k) => k !== key)
      : [...visible, key];
    await persist(next);
  }

  async function reset() {
    busy = true;
    try {
      await fetch(`/api/backend/v1/ui/preferences/${entity}/${viewKey}`, {
        method: 'DELETE',
        credentials: 'include'
      });
      // The caller is responsible for reloading defaults from /role-profiles.
      onChange([]);
    } finally {
      busy = false;
    }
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
  <button
    type="button"
    data-testid="column-chooser-reset"
    onclick={reset}
    disabled={busy}
  >
    {t('ui.choose.reset')}
  </button>
</div>

<style>
  .column-chooser { padding: 0.5rem; }
  .column-chooser ul { list-style: none; padding: 0; margin: 0 0 0.5rem; }
  .column-chooser li { padding: 0.125rem 0; }
  .column-chooser label { display: flex; gap: 0.5rem; align-items: center; }
</style>
