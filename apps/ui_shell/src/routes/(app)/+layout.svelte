<!-- App chrome: top nav, omnibar (resolve to an entity route, else execute as report/HITL/search) and the right-hand drawers. -->
<script lang="ts">
  import AppShell from '#lib/components/AppShell.svelte';
  import EvidenceDrawer from '#lib/components/EvidenceDrawer.svelte';
  import ApprovalDrawer from '#lib/components/ApprovalDrawer.svelte';
  import PushNotificationPanel from '#lib/components/PushNotificationPanel.svelte';
  import { Omnibar } from '@dibaso/chat';
  import { goto } from '$app/navigation';
  import { resolve } from '$app/paths';
  import { apiPost, apiGet } from '#lib/api/client.ts';
  import { locale, t } from '#lib/stores/i18n.ts';
  import type { OmnibarResolution } from '@dibaso/ui-contracts';

  let { children } = $props();

  let historyItems: Array<{ log_id: string; created_at: string; original_query: string }> = $state([]);
  let showHistory = $state(false);

  async function submit(event: CustomEvent<{ query: string }>) {
    const q = event.detail.query;
    showHistory = false;
    if (!q) return;
    const { intent, entity, targetId, mode }: OmnibarResolution = await apiPost('/v1/ui/omnibar/resolve', { query: q });
    const search = mode === 'edit' ? '?mode=edit' : '';
    if (entity && intent === 'navigate_create') return goto(resolve(`e/${entity}/new`));
    if (entity && intent === 'navigate_card' && targetId) return goto(resolve(`e/${entity}/${targetId}${search}`));
    if (entity && intent === 'navigate_list') return goto(resolve(`e/${entity}/list${search}`));
    const { mode: execMode, payload } = await apiPost('/v1/ui/omnibar/execute', { query: q, context: { currentRoute: window.location.pathname } });
    if (execMode === 'report' && payload?.reportKey) return goto(resolve(`reports/${(await apiPost('/v1/report-jobs', payload)).jobId}`));
    if (execMode === 'hitl' && payload?.responseId) return goto(resolve(`tasks/${payload.responseId}`));
    return goto(resolve(`search?q=${encodeURIComponent(q)}`));
  }

  async function toggleHistory() {
    showHistory = !showHistory;
    if (showHistory) historyItems = await apiGet('/v1/ui/omnibar/history?limit=30').then((res) => res.rows ?? [], () => []);
  }

  async function clearHistory() {
    await apiPost('/v1/ui/omnibar/history/clear', {});
    historyItems = [];
    showHistory = false;
  }
</script>

<AppShell>
  <div slot="top" class="topbar-shell">
    <nav class="topnav" aria-label={$t('nav.home')}>
      <a href={resolve('workflows')}>{$t('nav.workflows')}</a>
      <a href={resolve('ai-access')}>{$t('nav.ai_access')}</a>
      <a href={resolve('settings')}>{$t('nav.settings')}</a>
    </nav>
    <Omnibar
      on:submit={submit}
      on:toggleHistory={toggleHistory}
      on:clearHistory={clearHistory}
      on:selectHistory={submit}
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
