import type { Handle } from '@sveltejs/kit';
import { randomUUID } from 'crypto';
import { resolveBackendAuthHeaders } from '$lib/server/backend';

// Languages written right-to-left (BCP-47 primary subtag).
const RTL_LANGUAGES = new Set(['ar', 'he', 'fa', 'ur', 'ps', 'sd', 'yi', 'dv', 'ckb']);

/** Resolve the active locale at the SSR boundary (cookie > Accept-Language > en-US). */
function resolveLocale(event: Parameters<Handle>[0]['event']): string {
  const cookieLocale = event.cookies.get('dibaso_locale');
  if (cookieLocale) return cookieLocale;
  const accept = event.request.headers.get('accept-language') ?? '';
  const first = accept.split(',')[0]?.trim();
  return first || 'en-US';
}

function langOf(locale: string): string {
  return (locale.split('-')[0] || 'en').toLowerCase();
}

function dirOf(locale: string): 'ltr' | 'rtl' {
  return RTL_LANGUAGES.has(langOf(locale)) ? 'rtl' : 'ltr';
}

export const handle: Handle = async ({ event, resolve }) => {
  // Generate request_id at SSR boundary if missing from inbound request
  if (!event.request.headers.get('x-request-id')) {
    event.request.headers.set('x-request-id', randomUUID());
  }

  event.locals.backendAuthHeaders = resolveBackendAuthHeaders(event.request.headers);

  // Plan 165 D1: emit <html lang dir> matching the resolved locale so the
  // first SSR paint declares the correct language/direction (no en flash).
  const locale = resolveLocale(event);
  const lang = langOf(locale);
  const dir = dirOf(locale);

  const response = await resolve(event, {
    transformPageChunk: ({ html }) =>
      html.replace('%dibaso.lang%', lang).replace('%dibaso.dir%', dir)
  });

  // Echo correlation headers to browser for debugging
  const requestId = event.request.headers.get('x-request-id');
  if (requestId) response.headers.set('x-request-id', requestId);

  return response;
};
