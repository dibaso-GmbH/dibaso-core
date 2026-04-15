<script lang="ts">
  import type { FieldSchema } from '@dibaso/ui-contracts';
  import { matchingInlineStyle } from '@dibaso/formatting';

  export let field: FieldSchema;
  export let value: unknown;
  export let formattingRules = [];
  const style = matchingInlineStyle(formattingRules as any, { [field.key]: value });
</script>

<div class="field" style={Object.entries(style).map(([k,v]) => `${k}:${v}`).join(';')}>
  <label>{field.label}</label>
  {#if field.type === 'url' && typeof value === 'string' && value}
    <a href={value} target="_blank" rel="noreferrer">{value}</a>
  {:else if field.type === 'boolean'}
    <span>{value ? 'Yes' : 'No'}</span>
  {:else}
    <span>{value ?? '—'}</span>
  {/if}
</div>

<style>
  .field { display: grid; gap: 0.2rem; }
  label { font-size: 0.8rem; color: #475467; }
  span, a { font-size: 0.95rem; color: #101828; }
</style>
