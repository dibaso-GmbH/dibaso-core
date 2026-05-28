<script lang="ts">
  let { label = 'probe' }: { label?: string } = $props();
</script>

<span data-testid="probe">{label}</span>
