<!-- App frame: top bar (host content + notification bell), main content and a right-hand panel slot. -->
<script lang="ts">
  import NotificationCenter from './NotificationCenter.svelte';
</script>

<div class="shell">
  <header class="topbar">
    <slot name="top" />
    <NotificationCenter />
  </header>
  <main class="content">
    <slot />
  </main>
  <aside class="right">
    <slot name="right" />
  </aside>
</div>

<style>
  .shell {
    min-height: 100vh;
    display: grid;
    grid-template-columns: 1fr minmax(0, 320px);
    grid-template-rows: auto 1fr;
    grid-template-areas: "top top" "content right";
    background: #f8fafc;
    color: #101828;
  }
  .topbar { grid-area: top; padding: 1rem; border-bottom: 1px solid #eaecf0; background: white; }
  .content { grid-area: content; padding: 1rem; overflow: auto; }
  .right { grid-area: right; padding: 1rem; border-left: 1px solid #eaecf0; background: #fff; }
  @media (max-width: 1100px) {
    .shell { grid-template-columns: 1fr; grid-template-areas: "top" "content" "right"; }
    .right { border-left: none; border-top: 1px solid #eaecf0; }
  }
</style>
