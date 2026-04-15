import type { Handle } from '@sveltejs/kit';
import { randomUUID } from 'crypto';
import { resolveBackendAuthHeaders } from '$lib/server/backend';

export const handle: Handle = async ({ event, resolve }) => {
  // Generate request_id at SSR boundary if missing from inbound request
  if (!event.request.headers.get('x-request-id')) {
    event.request.headers.set('x-request-id', randomUUID());
  }

  event.locals.backendAuthHeaders = resolveBackendAuthHeaders(event.request.headers);

  const response = await resolve(event);

  // Echo correlation headers to browser for debugging
  const requestId = event.request.headers.get('x-request-id');
  if (requestId) response.headers.set('x-request-id', requestId);

  return response;
};
