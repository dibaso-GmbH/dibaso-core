<script lang="ts">
  import AppShell from '$lib/components/AppShell.svelte';
  import EvidenceDrawer from '$lib/components/EvidenceDrawer.svelte';
  import ApprovalDrawer from '$lib/components/ApprovalDrawer.svelte';
  import PushNotificationPanel from '$lib/components/PushNotificationPanel.svelte';
  import { Omnibar } from '@dibaso/chat';
  import { goto } from '$app/navigation';
  import { apiPost, apiGet } from '$lib/api/client';
  import { toRoute } from '$lib/utils/routeResolver';
  import { locale, t } from '$lib/stores/i18n';

  let { children } = $props();

  let historyItems: Array<{ log_id: string; created_at: string; original_query: string }> = $state([]);
  let showHistory = $state(false);

  async function loadHistory() {
    try {
      const res = await apiGet('/v1/ui/omnibar/history?limit=30');
      historyItems = res.rows ?? [];
    } catch {
      historyItems = [];
    }
  }

  async function onOmnibarSubmit(event: CustomEvent<{ query: string }>) {
    const q = event.detail.query;
    if (!q) return;
    showHistory = false;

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
      await goto(`/tasks/${execution.payload.responseId}`);
      return;
    }

    if (execution.mode === 'chat') {
      await goto(`/search?q=${encodeURIComponent(q)}`);
      return;
    }

    await goto(`/search?q=${encodeURIComponent(q)}`);
  }

  async function onToggleHistory() {
    showHistory = !showHistory;
    if (showHistory) {
      await loadHistory();
    }
  }

  async function onClearHistory() {
    await apiPost('/v1/ui/omnibar/history/clear', {});
    historyItems = [];
    showHistory = false;
  }

  async function onSelectHistory(event: CustomEvent<{ query: string }>) {
    showHistory = false;
    const q = event.detail?.query;
    if (!q) return;
    // Auto-submit the selected history query through the normal resolve flow.
    const resolution = await apiPost('/v1/ui/omnibar/resolve', { query: q });
    const route = toRoute(resolution);
    if (route) {
      await goto(route);
    }
  }
</script>

<AppShell>
  <div slot="top" class="topbar-shell">
    <nav class="topnav" aria-label={$t('nav.home')}>
      <a href="/workflows">{$t('nav.workflows')}</a>
      <a href="/settings">{$t('nav.settings')}</a>
    </nav>
    <Omnibar
      on:submit={onOmnibarSubmit}
      on:toggleHistory={onToggleHistory}
      on:clearHistory={onClearHistory}
      on:selectHistory={onSelectHistory}
      placeholder={$t('omnibar.placeholder')}
      goLabel={$t('omnibar.go')}
      historyTitle={$t('omnibar.history.title')}
      recentLabel={$t('omnibar.history.recent')}
      clearLabel={$t('omnibar.history.clear')}
      emptyLabel={$t('omnibar.history.empty')}
      {historyItems}
      {showHistory}
      locale={$locale}
    />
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
