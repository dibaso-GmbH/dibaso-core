// Per request: correlation id, backend identity headers, request locale (cookie > Accept-Language > en-US) and <html lang dir> on the first paint.
import type { Handle } from '@sveltejs/kit/hooks';
import { randomUUID } from 'crypto';
import { resolveBackendAuthHeaders } from '#lib/server/backend.ts';

const RTL_LANGUAGES = new Set(['ar', 'he', 'fa', 'ur', 'ps', 'sd', 'yi', 'dv', 'ckb']);

export const handle: Handle = async ({ event, resolve }) => {
  if (!event.request.headers.has('x-request-id')) event.request.headers.set('x-request-id', randomUUID());
  event.locals.backendAuthHeaders = resolveBackendAuthHeaders(event.request.headers);
  event.locals.locale =
    event.cookies.get('dibaso_locale') || event.request.headers.get('accept-language')?.split(',')[0].trim() || 'en-US';
  const lang = event.locals.locale.split('-')[0].toLowerCase();
  const response = await resolve(event, {
    transformPageChunk: ({ html }) =>
      html.replace('%dibaso.lang%', lang).replace('%dibaso.dir%', RTL_LANGUAGES.has(lang) ? 'rtl' : 'ltr')
  });
  response.headers.set('x-request-id', event.request.headers.get('x-request-id')!);
  return response;
};
