<!-- Discussion threads for one resource URN: list, open, reply and create threads. -->
<script lang="ts">
  import { onMount } from 'svelte';
  import { apiGet, apiPost } from '#lib/api/client.ts';
  import { formatDateTime } from '@dibaso/formatting';
  import { locale, t } from '#lib/stores/i18n.ts';

  export let resourceUrn: string;

  interface Thread {
    thread_id: string;
    resource_urn: string;
    thread_kind: string;
    visibility_scope: string;
    status: string;
    created_by: string | null;
    created_at: string;
  }

  interface Comment {
    comment_id: string;
    thread_id: string;
    parent_comment_id: string | null;
    author_principal_id: string;
    body_markdown: string;
    mentions_json: string[];
    is_system_generated: boolean;
    created_at: string;
  }

  let threads: Thread[] = [];
  let activeThread: Thread | null = null;
  let comments: Comment[] = [];
  let newComment = '';
  let loading = false;

  async function loadThreads() {
    loading = true;
    try {
      threads = (await apiGet(`/v1/collab/threads?resource_urn=${encodeURIComponent(resourceUrn)}`)) as Thread[];
      if (threads.length > 0) {
        await selectThread(threads[0]);
      }
    } finally {
      loading = false;
    }
  }

  async function selectThread(thread: Thread) {
    activeThread = thread;
    comments = (await apiGet(`/v1/collab/comments?thread_id=${thread.thread_id}`)) as Comment[];
  }

  async function createThread() {
    const thread = (await apiPost('/v1/collab/threads', { resource_urn: resourceUrn })) as Thread;
    threads = [thread, ...threads];
    await selectThread(thread);
  }

  async function postComment() {
    if (!activeThread || !newComment.trim()) return;
    const comment = (await apiPost('/v1/collab/comments', {
      thread_id: activeThread.thread_id,
      body_markdown: newComment.trim(),
    })) as Comment;
    comments = [...comments, comment];
    newComment = '';
  }

  onMount(() => {
    loadThreads();
  });
</script>

<section class="thread-panel">
  <div class="header">
    <h4>{$t('panel.thread.title')}</h4>
    <button type="button" on:click={createThread}>{$t('panel.thread.action.new')}</button>
  </div>

  {#if loading}
    <p class="muted">{$t('common.state.loading')}</p>
  {:else if threads.length === 0}
    <p class="muted">{$t('panel.thread.empty')}</p>
  {:else}
    <div class="thread-list">
      {#each threads as thread (thread.thread_id)}
        <button
          type="button"
          class="thread-tab"
          class:active={activeThread?.thread_id === thread.thread_id}
          on:click={() => selectThread(thread)}
        >
          {thread.thread_kind} · {thread.status}
        </button>
      {/each}
    </div>
  {/if}

  {#if activeThread}
    <div class="comment-list">
      {#each comments as comment (comment.comment_id)}
        <div class="comment" class:system={comment.is_system_generated}>
          <p class="body">{comment.body_markdown}</p>
          <span class="meta">{formatDateTime(comment.created_at, $locale)}</span>
        </div>
      {/each}
    </div>

    <form on:submit|preventDefault={postComment}>
      <textarea bind:value={newComment} placeholder={$t('panel.thread.comment_placeholder')} rows="3"></textarea>
      <button type="submit" disabled={!newComment.trim()}>{$t('panel.thread.action.post')}</button>
    </form>
  {/if}
</section>

<style>
  .thread-panel { display: flex; flex-direction: column; gap: 0.5rem; }
  .header { display: flex; justify-content: space-between; align-items: center; }
  h4 { margin: 0; }
  .thread-list { display: flex; gap: 0.25rem; flex-wrap: wrap; }
  .thread-tab {
    padding: 0.35rem 0.6rem; border: 1px solid #d0d5dd;
    border-radius: 8px; background: #fff; cursor: pointer; font-size: 0.85rem;
  }
  .thread-tab.active { background: #f4ebff; border-color: #7f56d9; }
  .comment-list { display: flex; flex-direction: column; gap: 0.5rem; max-height: 320px; overflow-y: auto; }
  .comment { padding: 0.5rem; border: 1px solid #f2f4f7; border-radius: 8px; background: #fff; }
  .comment.system { background: #f9fafb; font-style: italic; }
  .body { margin: 0 0 0.25rem 0; white-space: pre-wrap; }
  .meta { font-size: 0.75rem; color: #667085; }
  form { display: flex; gap: 0.5rem; }
  textarea { flex: 1; resize: vertical; border: 1px solid #d0d5dd; border-radius: 8px; padding: 0.5rem; font-family: inherit; }
  button { padding: 0.4rem 0.75rem; border: 1px solid #d0d5dd; border-radius: 8px; background: #fff; cursor: pointer; }
  button:disabled { opacity: 0.5; }
  .muted { color: #475467; font-size: 0.9rem; }
</style>
