<!--
  SectionChooser — generic entity UI runtime (plan 100 P4)

  Re-orders card-view sections and persists the order via
  /v1/ui/preferences/{entity}/{view} (sparse-override storage).
  Drag-to-reorder is a future increment; this iteration ships
  Up/Down buttons for accessibility and deterministic Vitest assertions.

  DOM assertions:
    [data-testid="section-chooser"]            wrapper
    [data-testid="section-{key}"]              one per section row
    [data-testid="section-up-{key}"]           move-up button
    [data-testid="section-down-{key}"]         move-down button
    [data-testid="section-chooser-reset"]      reset button
-->
<script lang="ts">
  import { apiPost } from '$lib/api/client';
  import { loadBundle, makeT, tSync, type T } from '$lib/ui/i18n';

  type Section = { key: string; label: string };
  let { entity, viewKey = 'default', sections, order, locale = 'en', onChange }: {
    entity: string;
    viewKey?: string;
    sections: Section[];
    order: string[];
    locale?: string;
    onChange: (order: string[]) => void;
  } = $props();

  let busy = $state(false);
  let t: T = $state((k: string, p: Record<string, unknown> = {}) => tSync(locale, k, p));
  $effect(() => { loadBundle(locale).then((b) => { t = makeT(b); }); });

  function move(idx: number, delta: -1 | 1) {
    const next = [...order];
    const target = idx + delta;
    if (target < 0 || target >= next.length) return;
    [next[idx], next[target]] = [next[target], next[idx]];
    persist(next);
  }

  async function persist(next: string[]) {
    busy = true;
    try {
      await apiPost(
        `/v1/ui/preferences/${entity}/${viewKey}`,
        { preferences: { sectionOrder: next } },
        'PUT'
      );
      onChange(next);
    } finally {
      busy = false;
    }
  }

  async function reset() {
    busy = true;
    try {
      await fetch(`/api/backend/v1/ui/preferences/${entity}/${viewKey}`, {
        method: 'DELETE',
        credentials: 'include'
      });
      onChange([]);
    } finally {
      busy = false;
    }
  }

  const labelFor = (key: string) =>
    sections.find((s) => s.key === key)?.label ?? key;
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
          aria-label={t('ui.section.move_up', { label: labelFor(key) })}
        >↑</button>
        <button
          type="button"
          data-testid={`section-down-${key}`}
          onclick={() => move(idx, 1)}
          disabled={busy || idx === order.length - 1}
          aria-label={t('ui.section.move_down', { label: labelFor(key) })}
        >↓</button>
      </li>
    {/each}
  </ul>
  <button
    type="button"
    data-testid="section-chooser-reset"
    onclick={reset}
    disabled={busy}
  >{t('ui.choose.reset')}</button>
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
