<!-- Unsaved-changes guard: useDirtyGuard() asks before navigation and page unload while a form is dirty; the component renders a hidden data-dirty marker for tests. -->
<script lang="ts" module>
  import { onMount } from 'svelte';
  import { get } from 'svelte/store';
  import { beforeNavigate } from '$app/navigation';
  import { t } from '#lib/stores/i18n.ts';

  export function useDirtyGuard() {
    let dirty = $state(false);
    beforeNavigate(({ cancel }) => {
      if (dirty && !confirm(get(t)('ui.dirty.discard_prompt'))) cancel();
    });
    onMount(() => {
      const onBeforeUnload = (e: BeforeUnloadEvent) => dirty && e.preventDefault();
      window.addEventListener('beforeunload', onBeforeUnload);
      return () => window.removeEventListener('beforeunload', onBeforeUnload);
    });
    return {
      get dirty() {
        return dirty;
      },
      markDirty: () => (dirty = true),
      markClean: () => (dirty = false)
    };
  }
</script>

<script lang="ts">
  let { dirty = false }: { dirty?: boolean } = $props();
</script>

<span data-testid="dirty-state-marker" data-dirty={String(dirty)} hidden></span>
