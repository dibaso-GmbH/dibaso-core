<script lang="ts">
  import { createEventDispatcher } from 'svelte';
  export let placeholder = 'Search, command, or chat…';
  export let value = '';

  const dispatch = createEventDispatcher<{ submit: { query: string } }>();

  function onSubmit() {
    dispatch('submit', { query: value.trim() });
  }
</script>

<div class="omnibar">
  <input bind:value placeholder={placeholder} on:keydown={(e) => e.key === 'Enter' && onSubmit()} />
  <button on:click={onSubmit}>Go</button>
</div>

<style>
  .omnibar { display: grid; grid-template-columns: 1fr auto; gap: 0.75rem; align-items: center; }
  input {
    width: 100%;
    border: 1px solid #d0d5dd;
    border-radius: 0.75rem;
    padding: 0.85rem 1rem;
    font-size: 0.95rem;
  }
  button {
    border: none;
    background: #155eef;
    color: white;
    border-radius: 0.75rem;
    padding: 0.85rem 1.25rem;
    cursor: pointer;
  }
</style>
