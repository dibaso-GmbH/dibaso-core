/**
 * SSE client wrapper for the Collaboration Foundation event stream.
 *
 * Provides typed event handling, reconnection with exponential backoff,
 * and lifecycle management.
 */
import { API_BASE } from '$lib/api/client';

export interface CollabSSEEvent {
  type: string;
  data: Record<string, unknown>;
  id?: string;
}

export type CollabEventHandler = (event: CollabSSEEvent) => void;

const MAX_RETRY_MS = 30_000;
const BASE_RETRY_MS = 1_000;

/**
 * Connect to the collaboration event stream.
 * Returns a cleanup function to close the connection.
 */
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
        // Skip unparseable messages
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
