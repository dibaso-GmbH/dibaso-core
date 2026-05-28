<!--
  dirtyState — generic edit-form helper (plan 100 P4)

  Warns before navigation (or before a view-pref change that discards
  unsaved input) when the form has unsaved changes.

  Usage:
    import { useDirtyGuard } from '$lib/ui/dirty_state';
    const { dirty, markDirty, markClean } = useDirtyGuard();

    <input oninput={markDirty} ... />
    <button onclick={() => { save(); markClean(); }}>Save</button>

  Wires browser-level beforeunload + SvelteKit beforeNavigate.
  DOM hook: a hidden marker element with data-testid="dirty-state-marker"
  data-dirty="true|false" so Playwright tests can observe state changes.
-->
<script lang="ts" module>
  import { beforeNavigate } from '$app/navigation';
  import { onDestroy, onMount } from 'svelte';
  import { tSync } from '$lib/ui/i18n';

  export function useDirtyGuard() {
    let dirty = $state(false);

    function markDirty() { dirty = true; }
    function markClean() { dirty = false; }
    function isDirty() { return dirty; }

    const beforeUnload = (e: BeforeUnloadEvent) => {
      if (dirty) {
        e.preventDefault();
        // Modern browsers ignore the string but require returnValue to be set.
        e.returnValue = '';
      }
    };

    onMount(() => {
      window.addEventListener('beforeunload', beforeUnload);
      beforeNavigate(({ cancel }) => {
        // i18n-ignore: confirm() prompt — translated via tSync at module load when integrated
        if (dirty && !confirm(tSync('en', 'ui.dirty.discard_prompt'))) cancel();
      });
    });
    onDestroy(() => {
      try { window.removeEventListener('beforeunload', beforeUnload); } catch { /* SSR */ }
    });

    return { get dirty() { return dirty; }, markDirty, markClean, isDirty };
  }
</script>

<script lang="ts">
  let { dirty = false }: { dirty?: boolean } = $props();
</script>

<span data-testid="dirty-state-marker" data-dirty={String(dirty)} hidden></span>
