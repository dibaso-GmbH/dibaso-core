<script lang="ts">
  import type { ComponentSchema } from '@dibaso/ui-contracts';
  import { resolveLabel, identityTranslator, type Translator } from './labelResolver';

  export let component: ComponentSchema;
  export let relations: Record<string, unknown> = {};
  export let t: Translator = identityTranslator;

  $: relationKey = component.relationKey ?? component.key;
  $: data = (relations as Record<string, unknown>)[relationKey];
  $: rows = Array.isArray(data) ? (data as Record<string, unknown>[]) : [];
  $: summary =
    data && !Array.isArray(data) && typeof data === 'object'
      ? (data as Record<string, unknown>)
      : null;
  $: columns = rows.length > 0 ? Object.keys(rows[0]) : [];
</script>

<div class="component" data-component-kind={component.kind} data-relation-key={relationKey}>
  <h4>{resolveLabel(t, component.titleKey, component.title)}</h4>

  {#if component.kind === 'inline_grid'}
    {#if rows.length > 0}
      <table class="inline-grid">
        <thead>
          <tr>
            {#each columns as col (col)}
              <th>{col}</th>
            {/each}
          </tr>
        </thead>
        <tbody>
          {#each rows as row, i (i)}
            <tr>
              {#each columns as col (col)}
                <td>{row[col] ?? ''}</td>
              {/each}
            </tr>
          {/each}
        </tbody>
      </table>
    {:else}
      <p class="empty" data-testid="component-empty">
        {t('ui.component.empty')}
      </p>
    {/if}
  {:else if component.kind === 'relation_summary'}
    {#if summary}
      <dl class="relation-summary">
        {#each Object.entries(summary) as [key, value] (key)}
          <div>
            <dt>{key}</dt>
            <dd>{value ?? ''}</dd>
          </div>
        {/each}
      </dl>
    {:else}
      <p class="empty" data-testid="component-empty">
        {t('ui.component.empty')}
      </p>
    {/if}
  {:else}
    <p class="empty">{t('ui.component.empty')}</p>
  {/if}
</div>

<style>
  .component { display: grid; gap: 0.5rem; }
  h4 { margin: 0; font-size: 0.95rem; }
  table.inline-grid { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
  table.inline-grid th, table.inline-grid td { border: 1px solid #eaecf0; padding: 0.3rem 0.5rem; text-align: left; }
  .relation-summary { display: grid; gap: 0.25rem; margin: 0; }
  .relation-summary div { display: flex; gap: 0.5rem; }
  .relation-summary dt { color: #667085; min-width: 10rem; }
  .relation-summary dd { margin: 0; }
  .empty { color: #98a2b3; font-style: italic; margin: 0; }
</style>
