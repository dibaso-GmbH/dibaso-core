<script lang="ts">
  import { t } from '#lib/stores/i18n.ts';
  export let evidence: Array<{ title: string; summary?: string }> = [];
</script>

<section>
  <h3>{$t('panel.evidence.title')}</h3>
  {#if evidence.length === 0}
    <p>{$t('panel.evidence.empty')}</p>
  {:else}
    <ul>
      {#each evidence as item, i (i)}
        <li><strong>{item.title}</strong>{#if item.summary}<br />{item.summary}{/if}</li>
      {/each}
    </ul>
  {/if}
</section>
