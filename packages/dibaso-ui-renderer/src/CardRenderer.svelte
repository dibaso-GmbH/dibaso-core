<script lang="ts">
  import type { CardViewSchema, EntitySchema, RoleProfile, UserViewPreferences } from '@dibaso/ui-contracts';
  import SectionRenderer from './SectionRenderer.svelte';
  import ComponentRenderer from './ComponentRenderer.svelte';
  import { resolveLabel, identityTranslator, type Translator } from './labelResolver';

  export let entitySchema: EntitySchema;
  export let cardViewSchema: CardViewSchema;
  export let record: Record<string, unknown>;
  export let relations: Record<string, unknown> = {};
  export let roleProfile: RoleProfile | null = null;
  export let userPrefs: UserViewPreferences | null = null;
  export let t: Translator = identityTranslator;
</script>

<div class="card">
  <header>
    <h1>{record[cardViewSchema.header.titleField] ?? resolveLabel(t, entitySchema.titleKey, entitySchema.title)}</h1>
    <p>{cardViewSchema.header.subtitleFields.map((f) => record[f]).filter(Boolean).join(' · ')}</p>
  </header>
  <div class="tabs">
    {#each cardViewSchema.tabs as tab}
      <section class="tab">
        <h2>{resolveLabel(t, tab.titleKey, tab.title)}</h2>
        <div class="sections">
          {#each tab.sections ?? [] as section}
            <SectionRenderer {entitySchema} {section} {record} {relations} {t} />
          {/each}
        </div>
        {#if tab.components}
          <div class="components">
            {#each tab.components as component}
              <ComponentRenderer {component} {relations} {t} />
            {/each}
          </div>
        {/if}
      </section>
    {/each}
  </div>
</div>

<style>
  .card { display: grid; gap: 1rem; }
  header { display: grid; gap: 0.25rem; border-bottom: 1px solid #eaecf0; padding-bottom: 1rem; }
  h1 { margin: 0; font-size: 1.5rem; }
  h2 { margin: 0 0 0.5rem 0; font-size: 1.1rem; }
  p { margin: 0; color: #667085; }
  .tabs, .sections { display: grid; gap: 1rem; }
  .components { display: grid; gap: 1rem; margin-top: 1rem; }
</style>
