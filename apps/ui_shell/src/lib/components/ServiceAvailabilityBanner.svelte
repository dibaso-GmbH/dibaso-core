<script lang="ts">
  import { serviceAvailability } from '$lib/stores/serviceAvailability';

  const ec = $derived($serviceAvailability.services.enterprise_core);
  const ecEnabled = $derived(ec?.enabled ?? true);
</script>

{#if $serviceAvailability.loaded && !ec?.healthy}
  <div class="ec-banner" class:ec-banner-info={!ecEnabled} role="alert">
    <span class="ec-banner-icon">{ecEnabled ? '⚠' : 'ℹ'}</span>
    <span class="ec-banner-text">
      {#if !ecEnabled}
        Enterprise Core is disabled by configuration — features that depend on it are inactive.
      {:else}
        Enterprise Core is currently unavailable — some features may be limited.
      {/if}
    </span>
  </div>
{/if}

<style>
  .ec-banner {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    padding: 0.5rem 1rem;
    background: var(--color-warning-bg, #fef3cd);
    border-bottom: 1px solid var(--color-warning-border, #ffc107);
    color: var(--color-warning-text, #856404);
    font-size: 0.875rem;
  }
  .ec-banner-info {
    background: var(--color-info-bg, #d1ecf1);
    border-bottom-color: var(--color-info-border, #bee5eb);
    color: var(--color-info-text, #0c5460);
  }
  .ec-banner-icon {
    flex-shrink: 0;
  }
</style>
