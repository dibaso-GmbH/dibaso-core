<script lang="ts">
  export let evidence: Array<{ title: string; summary?: string }> = [];
</script>

<section>
  <h3>Evidence</h3>
  {#if evidence.length === 0}
    <p>No evidence selected.</p>
  {:else}
    <ul>
      {#each evidence as item}
        <li><strong>{item.title}</strong>{#if item.summary}<br />{item.summary}{/if}</li>
      {/each}
    </ul>
  {/if}
</section>
