// Server-side bridge from SvelteKit to core-api and agent-api, forwarding the caller's auth and correlation headers.
type BackendEvent = { fetch: typeof fetch; locals: Partial<App.Locals> };

const CORE_API = process.env.DIBASO_API_BASE_URL || process.env.VITE_DIBASO_API_BASE_URL || 'http://core-api:8010';
export const AGENT_API = process.env.DIBASO_AGENT_API_BASE_URL || 'http://agent-api:8020';

const FORWARDED_HEADER_NAMES = [
  'authorization',
  'x-dibaso-tenant-id',
  'x-dibaso-principal-id',
  'x-dibaso-principal-type',
  'x-dibaso-roles',
  'x-dibaso-scopes',
  'x-dibaso-tenant-group-id',
  'x-dibaso-tenant-ids',
  'x-request-id',
  'traceparent'
];

export function resolveBackendAuthHeaders(headers: Headers): Record<string, string> {
  return Object.fromEntries(FORWARDED_HEADER_NAMES.flatMap((name) => (headers.has(name) ? [[name, headers.get(name)!]] : [])));
}

function backendRequest(event: BackendEvent, path: string, init: RequestInit = {}, base = CORE_API): Promise<Response> {
  const headers = new Headers(event.locals.backendAuthHeaders);
  new Headers(init.headers).forEach((value, key) => headers.set(key, value));
  return event.fetch(`${base}${path}`, { ...init, headers });
}

export async function backendJson(event: BackendEvent, path: string, init: RequestInit = {}) {
  const response = await backendRequest(event, path, init);
  if (!response.ok) throw Object.assign(new Error(`${response.status} ${response.statusText}`), { status: response.status });
  return response.json();
}

export async function proxyBackend(event: BackendEvent & { request: Request }, path: string, base = CORE_API): Promise<Response> {
  const { method, headers } = event.request;
  const contentType = headers.get('content-type');
  const response = await backendRequest(
    event,
    path,
    {
      method,
      headers: contentType ? { 'content-type': contentType } : {},
      body: method === 'GET' || method === 'HEAD' ? undefined : await event.request.text()
    },
    base
  );
  const outgoing = new Headers({ 'content-type': response.headers.get('content-type') || 'application/json' });
  for (const name of ['x-request-id', 'traceparent']) {
    const value = response.headers.get(name);
    if (value) outgoing.set(name, value);
  }
  return new Response(response.body, { status: response.status, headers: outgoing });
}
