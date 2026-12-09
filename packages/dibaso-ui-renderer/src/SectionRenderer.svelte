<script lang="ts">
  import type { EntitySchema, FieldSchema, SectionSchema } from '@dibaso/ui-contracts';
  import FieldRenderer from './FieldRenderer.svelte';
  import ComponentRenderer from './ComponentRenderer.svelte';
  import { resolveLabel, identityTranslator, type Translator } from './labelResolver';

  export let entitySchema: EntitySchema;
  export let section: SectionSchema;
  export let record: Record<string, unknown>;
  export let relations: Record<string, unknown> = {};
  export let t: Translator = identityTranslator;

  const fieldMap = new Map(entitySchema.fields.map((f) => [f.key, f]));
</script>

<section class="section">
  <h3>{resolveLabel(t, section.titleKey, section.title)}</h3>
  <div class="fields">
    {#each section.fields ?? [] as key (key)}
      {#if fieldMap.has(key)}
        <FieldRenderer field={fieldMap.get(key) as FieldSchema} value={record[key]} {t} />
      {/if}
    {/each}
  </div>
  {#if section.components}
    <div class="components">
      {#each section.components as component (component.key)}
        <ComponentRenderer {component} {relations} {t} />
      {/each}
    </div>
  {/if}
</section>

<style>
  .section { display: grid; gap: 0.8rem; }
  .fields { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0.8rem; }
  h3 { margin: 0; font-size: 1rem; }
</style>
