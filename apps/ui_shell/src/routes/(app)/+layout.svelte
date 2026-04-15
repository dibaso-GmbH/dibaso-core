<script lang="ts">
  import AppShell from '$lib/components/AppShell.svelte';
  import EvidenceDrawer from '$lib/components/EvidenceDrawer.svelte';
  import ApprovalDrawer from '$lib/components/ApprovalDrawer.svelte';
  import PushNotificationPanel from '$lib/components/PushNotificationPanel.svelte';
  import { Omnibar } from '@dibaso/chat';
  import { goto } from '$app/navigation';
  import { apiPost } from '$lib/api/client';
  import { toRoute } from '$lib/utils/routeResolver';

  let { children } = $props();

  async function onOmnibarSubmit(event: CustomEvent<{ query: string }>) {
    const q = event.detail.query;
    if (!q) return;

    const resolution = await apiPost('/v1/ui/omnibar/resolve', { query: q });
    const route = toRoute(resolution);
    if (route) {
      await goto(route);
      return;
    }

    const execution = await apiPost('/v1/ui/omnibar/execute', {
      query: q,
      context: { currentRoute: window.location.pathname }
    });

    if (execution.mode === 'report' && execution.payload?.reportKey) {
      const job = await apiPost('/v1/report-jobs', execution.payload);
      await goto(`/reports/${job.jobId}`);
      return;
    }

    if (execution.mode === 'hitl' && execution.payload?.responseId) {
      // In the boilerplate we navigate to a task-like approval screen.
      await goto(`/tasks/${execution.payload.responseId}`);
      return;
    }

    if (execution.mode === 'chat') {
      await goto(`/search?q=${encodeURIComponent(q)}`);
      return;
    }

    await goto(`/search?q=${encodeURIComponent(q)}`);
  }
</script>

<AppShell>
  <div slot="top" class="topbar-shell">
    <nav class="topnav" aria-label="Primary">
      <a href="/workflows">Workflows</a>
      <a href="/settings">Settings</a>
    </nav>
    <Omnibar on:submit={onOmnibarSubmit} />
  </div>
  {@render children()}
  <svelte:fragment slot="right">
    <PushNotificationPanel />
    <EvidenceDrawer />
    <ApprovalDrawer />
  </svelte:fragment>
</AppShell>

<style>
  .topbar-shell {
    display: grid;
    gap: 0.75rem;
  }
  .topnav {
    display: flex;
    gap: 0.75rem;
    align-items: center;
  }
  .topnav a {
    color: #0f172a;
    text-decoration: none;
    font-weight: 600;
    border-bottom: 2px solid transparent;
    padding-bottom: 2px;
  }
  .topnav a:hover {
    border-color: #0f766e;
  }
</style>
