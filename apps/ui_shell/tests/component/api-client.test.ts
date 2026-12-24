// @vitest-environment happy-dom
// Plan 209: an error of the ui-shell proxy with an empty body gives the HTTP status as the error message.

import { afterEach, expect, it, vi } from 'vitest';

import { apiGet } from '../../src/lib/api/client';

afterEach(() => vi.unstubAllGlobals());

it('an empty 502 body gives the status as the message', async () => {
  vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 502, statusText: 'Bad Gateway' })));
  await expect(apiGet('/v1/x')).rejects.toMatchObject({ message: '502 Bad Gateway', status: 502 });
});
