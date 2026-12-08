import { describe, expect, it, vi } from 'vitest';
import { resolveBackendAuthHeaders } from '../../src/lib/server/backend';
import { GET as proxyGet } from '../../src/routes/api/backend/[...path]/+server';
import { fetchServiceAvailability } from '../../src/lib/stores/serviceAvailability';

describe('resolveBackendAuthHeaders', () => {
  it('forwards identity and correlation headers only', () => {
    const resolved = resolveBackendAuthHeaders(
      new Headers({
        authorization: 'Bearer real-token',
        'x-dibaso-tenant-id': 'tenant-1',
        'x-request-id': 'req-1',
        cookie: 'session=secret'
      })
    );
    expect(resolved).toEqual({ authorization: 'Bearer real-token', 'x-dibaso-tenant-id': 'tenant-1', 'x-request-id': 'req-1' });
  });
});

describe('/api/backend proxy', () => {
  it('forwards the query string to core-api', async () => {
    const fetch = vi.fn<typeof globalThis.fetch>(async () => new Response('[]', { headers: { 'content-type': 'application/json' } }));
    const url = new URL('http://ui.test/api/backend/v1/collab/comments?thread_id=t1');
    await proxyGet({ fetch, url, params: { path: 'v1/collab/comments' }, request: new Request(url), locals: {} } as never);
    expect(fetch.mock.calls[0][0]).toMatch(/\/v1\/collab\/comments\?thread_id=t1$/);
  });

  it('passes a 204 No Content response through', async () => {
    const fetch = vi.fn<typeof globalThis.fetch>(async () => new Response(null, { status: 204 }));
    const url = new URL('http://ui.test/api/backend/v1/ui/preferences/customer/default');
    const res = await proxyGet({ fetch, url, params: { path: 'v1/ui/preferences/customer/default' }, request: new Request(url, { method: 'DELETE' }), locals: {} } as never);
    expect(res.status).toBe(204);
  });

  it('serves service diagnostics to the browser through the proxy', async () => {
    const fetch = vi.fn<typeof globalThis.fetch>(async () => new Response('{"services":{}}', { headers: { 'content-type': 'application/json' } }));
    vi.stubGlobal('fetch', fetch);
    await fetchServiceAvailability();
    vi.unstubAllGlobals();
    expect(fetch.mock.calls[0][0]).toBe('/api/backend/diagnostics/services');
  });
});
