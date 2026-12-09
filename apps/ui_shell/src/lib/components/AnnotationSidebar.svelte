<!-- Annotation sidebar for one resource URN: lists annotations and adds whole-resource, quote or position annotations. -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { formatDateTime } from '@dibaso/formatting';
  import { locale, t } from '#lib/stores/i18n.ts';
  import {
    createAnnotation,
    getAnnotations,
    buildSelector,
    type AnnotationResponse,
    type AnnotationRequest,
  } from '#lib/collaboration/annotations.ts';

  export let resourceUrn: string;

  let annotations: AnnotationResponse[] = [];
  let loading = false;
  let newBody = '';
  let selectorType: 'WHOLE_RESOURCE' | 'TEXT_QUOTE' | 'TEXT_POSITION' = 'WHOLE_RESOURCE';
  let selectorExact = '';

  async function load() {
    loading = true;
    try {
      annotations = await getAnnotations(resourceUrn);
    } finally {
      loading = false;
    }
  }

  async function addAnnotation() {
    const sel = selectorType === 'TEXT_QUOTE'
      ? buildSelector('TEXT_QUOTE', { exact: selectorExact })
      : buildSelector(selectorType);

    const request: AnnotationRequest = {
      resource_urn: resourceUrn,
      ...sel,
      body_markdown: newBody || null,
    };
    const created = await createAnnotation(request);
    annotations = [created, ...annotations];
    newBody = '';
    selectorExact = '';
  }

  onMount(() => {
    load();
  });
</script>

<section class="annotation-sidebar">
  <h4>{$t('annotation.title')}</h4>

  {#if loading}
    <p class="muted">{$t('common.state.loading')}</p>
  {:else if annotations.length === 0}
    <p class="muted">{$t('annotation.empty')}</p>
  {:else}
    <ul>
      {#each annotations as ann (ann.annotation_id)}
        <li>
          <span class="selector-badge">{ann.selector_type}</span>
          {#if ann.body_markdown}
            <p class="body">{ann.body_markdown}</p>
          {/if}
          <span class="meta">{formatDateTime(ann.created_at, $locale)}</span>
        </li>
      {/each}
    </ul>
  {/if}

  <form on:submit|preventDefault={addAnnotation}>
    <select bind:value={selectorType}>
      <option value="WHOLE_RESOURCE">{$t('annotation.target.whole_resource')}</option>
      <option value="TEXT_QUOTE">{$t('annotation.target.text_quote')}</option>
      <option value="TEXT_POSITION">{$t('annotation.target.text_position')}</option>
    </select>

    {#if selectorType === 'TEXT_QUOTE'}
      <input type="text" bind:value={selectorExact} placeholder={$t('annotation.placeholder.quoted_text')} />
    {/if}

    <textarea bind:value={newBody} placeholder={$t('annotation.placeholder.note')} rows="2"></textarea>
    <button type="submit">{$t('annotation.action.add')}</button>
  </form>
</section>

<style>
  .annotation-sidebar { display: flex; flex-direction: column; gap: 0.5rem; }
  h4 { margin: 0; }
  ul { list-style: none; padding: 0; margin: 0; }
  li {
    padding: 0.5rem; border: 1px solid #f2f4f7;
    border-radius: 8px; margin-bottom: 0.5rem; background: #fff;
  }
  .selector-badge {
    display: inline-block; font-size: 0.7rem; padding: 0.1rem 0.4rem;
    border-radius: 999px; background: #f4ebff; color: #6941c6; font-weight: 600;
  }
  .body { margin: 0.25rem 0 0; white-space: pre-wrap; }
  .meta { font-size: 0.75rem; color: #667085; }

  form { display: flex; flex-direction: column; gap: 0.5rem; }
  select, input, textarea {
    border: 1px solid #d0d5dd; border-radius: 8px; padding: 0.4rem 0.6rem;
    font-family: inherit; font-size: 0.9rem;
  }
  textarea { resize: vertical; }
  button {
    align-self: flex-start; padding: 0.4rem 0.75rem;
    border: 1px solid #d0d5dd; border-radius: 8px;
    background: #fff; cursor: pointer;
  }
  .muted { color: #475467; font-size: 0.9rem; }
</style>
