<!-- Card section order with up/down buttons: saves the user's preference; reset deletes it so the role defaults apply again. -->
<script lang="ts">
  import { apiDelete, apiPost } from '#lib/api/client.ts';
  import { t } from '#lib/stores/i18n.ts';

  let { entity, sections, order, onChange }: {
    entity: string;
    sections: { key: string; label: string }[];
    order: string[];
    onChange: (order: string[]) => void;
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

  function move(idx: number, delta: -1 | 1) {
    const next = [...order];
    [next[idx], next[idx + delta]] = [next[idx + delta], next[idx]];
    save(() => apiPost(path, { preferences: { sectionOrder: next } }, 'PUT'), next);
  }

  const labelFor = (key: string) => sections.find((s) => s.key === key)?.label ?? key;
</script>

<div class="section-chooser" data-testid="section-chooser">
  <ul>
    {#each order as key, idx (key)}
      <li data-testid={`section-${key}`}>
        <span class="label">{labelFor(key)}</span>
        <button
          type="button"
          data-testid={`section-up-${key}`}
          onclick={() => move(idx, -1)}
          disabled={busy || idx === 0}
          aria-label={$t('ui.section.move_up', { label: labelFor(key) })}
        >↑</button>
        <button
          type="button"
          data-testid={`section-down-${key}`}
          onclick={() => move(idx, 1)}
          disabled={busy || idx === order.length - 1}
          aria-label={$t('ui.section.move_down', { label: labelFor(key) })}
        >↓</button>
      </li>
    {/each}
  </ul>
  <button type="button" data-testid="section-chooser-reset" onclick={() => save(() => apiDelete(path), [])} disabled={busy}>
    {$t('ui.choose.reset')}
  </button>
</div>

<style>
  .section-chooser { padding: 0.5rem; }
  .section-chooser ul { list-style: none; padding: 0; margin: 0 0 0.5rem; }
  .section-chooser li {
    display: flex; gap: 0.5rem; align-items: center;
    padding: 0.25rem 0;
  }
  .section-chooser .label { flex: 1; }
</style>
