<script lang="ts">
  import type { FieldSchema, FormattingRule } from '@dibaso/ui-contracts';
  import { matchingInlineStyle } from '@dibaso/formatting';
  import { resolveLabel, identityTranslator, type Translator } from './labelResolver';

  export let field: FieldSchema;
  export let value: unknown;
  export let formattingRules: FormattingRule[] = [];
  export let t: Translator = identityTranslator;
  const style = matchingInlineStyle(formattingRules, { [field.key]: value });
</script>

<div class="field" style={Object.entries(style).map(([k,v]) => `${k}:${v}`).join(';')}>
  <span class="label">{resolveLabel(t, field.labelKey, field.label)}</span>
  {#if field.type === 'url' && typeof value === 'string' && value}
    <a href={value} target="_blank" rel="noreferrer">{value}</a>
  {:else if field.type === 'boolean'}
    <span>{t(value ? 'common.yes' : 'common.no')}</span>
  {:else}
    <span>{value ?? '—'}</span>
  {/if}
</div>

<style>
  .field { display: grid; gap: 0.2rem; }
  .label { font-size: 0.8rem; color: #475467; }
  span, a { font-size: 0.95rem; color: #101828; }
</style>
