<script lang="ts">
  import type { CardViewSchema, EntitySchema, FieldSchema, SectionSchema } from '@dibaso/ui-contracts';
  import FieldRenderer from './FieldRenderer.svelte';

  export let entitySchema: EntitySchema;
  export let section: SectionSchema;
  export let record: Record<string, unknown>;

  const fieldMap = new Map(entitySchema.fields.map((f) => [f.key, f]));
</script>

<section class="section">
  <h3>{section.title}</h3>
  <div class="fields">
    {#each section.fields ?? [] as key}
      {#if fieldMap.has(key)}
        <FieldRenderer field={fieldMap.get(key) as FieldSchema} value={record[key]} />
      {/if}
    {/each}
  </div>
</section>

<style>
  .section { display: grid; gap: 0.8rem; }
  .fields { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0.8rem; }
  h3 { margin: 0; font-size: 1rem; }
</style>
