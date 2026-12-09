// Collaboration SSE stream through the backend proxy: typed events, exponential-backoff reconnect (1 s to 30 s), returns a close function.

import { API_BASE } from '#lib/api/client.ts';

export interface CollabSSEEvent {
  type: string;
  data: Record<string, unknown>;
  id?: string;
}

export type CollabEventHandler = (event: CollabSSEEvent) => void;

const MAX_RETRY_MS = 30_000;
const BASE_RETRY_MS = 1_000;

export function connectCollabStream(onEvent: CollabEventHandler): () => void {
  let eventSource: EventSource | null = null;
  let retryCount = 0;
  let closed = false;

  function connect() {
    if (closed) return;

    eventSource = new EventSource(`${API_BASE}/v1/collab/stream`, {
      withCredentials: true,
    });

    eventSource.onopen = () => {
      retryCount = 0;
    };

    eventSource.onmessage = (msg) => {
      try {
        const data = JSON.parse(msg.data);
        onEvent({ type: data.type ?? 'unknown', data, id: msg.lastEventId });
      } catch {
        return;
      }
    };

    eventSource.onerror = () => {
      eventSource?.close();
      eventSource = null;
      if (closed) return;

      const delay = Math.min(BASE_RETRY_MS * 2 ** retryCount, MAX_RETRY_MS);
      retryCount++;
      setTimeout(connect, delay);
    };
  }

  connect();

  return () => {
    closed = true;
    eventSource?.close();
    eventSource = null;
  };
}
