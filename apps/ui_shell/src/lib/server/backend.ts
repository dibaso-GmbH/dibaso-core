const BACKEND_BASE =
  process.env.DIBASO_API_BASE_URL || process.env.VITE_DIBASO_API_BASE_URL || 'http://core-api:8010';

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
] as const;

function devFallbackHeaders(): Record<string, string> {
  const tenantId = process.env.DIBASO_DEV_TENANT_ID || '00000000-0000-0000-0000-000000000001';
  const principalId = process.env.DIBASO_DEV_PRINCIPAL_ID || '00000000-0000-0000-0000-000000000010';
  const principalType = process.env.DIBASO_DEV_PRINCIPAL_TYPE || 'HUMAN';
  const headers: Record<string, string> = {
    'x-dibaso-tenant-id': tenantId,
    'x-dibaso-principal-id': principalId,
    'x-dibaso-principal-type': principalType,
    'x-dibaso-roles': process.env.DIBASO_DEV_ROLES || 'tenant_user',
    'x-dibaso-scopes': process.env.DIBASO_DEV_SCOPES || 'openid profile email'
  };
  if (process.env.DIBASO_DEV_TENANT_GROUP_ID) {
    headers['x-dibaso-tenant-group-id'] = process.env.DIBASO_DEV_TENANT_GROUP_ID;
  }
  if (process.env.DIBASO_DEV_TENANT_IDS) {
    headers['x-dibaso-tenant-ids'] = process.env.DIBASO_DEV_TENANT_IDS;
  }
  return headers;
}

function mergeHeaders(baseHeaders: Record<string, string>, requestHeaders: HeadersInit | undefined, originalRequestHeaders?: Headers): Headers {
  const headers = new Headers(baseHeaders);
  if (originalRequestHeaders) {
    const contentType = originalRequestHeaders.get('content-type');
    if (contentType) headers.set('content-type', contentType);
    const requestId = originalRequestHeaders.get('x-request-id');
    if (requestId) headers.set('x-request-id', requestId);
    const traceparent = originalRequestHeaders.get('traceparent');
    if (traceparent) headers.set('traceparent', traceparent);
  }
  if (requestHeaders) {
    const extra = new Headers(requestHeaders);
    extra.forEach((value, key) => headers.set(key, value));
  }
  return headers;
}

export function resolveBackendAuthHeaders(headers: Headers): Record<string, string> {
  const forwarded: Record<string, string> = {};
  for (const name of FORWARDED_HEADER_NAMES) {
    const value = headers.get(name);
    if (value) forwarded[name] = value;
  }
  if (Object.keys(forwarded).length > 0) return forwarded;
  return devFallbackHeaders();
}

async function rawBackendRequest(
  event: { fetch: typeof fetch; locals: { backendAuthHeaders?: Record<string, string> }; request?: Request },
  path: string,
  init: RequestInit = {}
): Promise<Response> {
  const url = `${BACKEND_BASE}${path}`;
  const method = init.method || event.request?.method || 'GET';
  const headers = mergeHeaders(event.locals.backendAuthHeaders || devFallbackHeaders(), init.headers, event.request?.headers);
  return event.fetch(url, { ...init, method, headers });
}

export async function backendJson(
  event: { fetch: typeof fetch; locals: { backendAuthHeaders?: Record<string, string> }; request?: Request },
  path: string,
  init: RequestInit = {}
): Promise<any> {
  const response = await rawBackendRequest(event, path, init);
  if (!response.ok) throw new Error(`${response.status} ${response.statusText}`);
  return response.json();
}

export async function proxyBackend(
  event: { fetch: typeof fetch; locals: { backendAuthHeaders?: Record<string, string> }; request: Request },
  path: string
): Promise<Response> {
  const method = event.request.method.toUpperCase();
  const body = method === 'GET' || method === 'HEAD' ? undefined : await event.request.text();
  const response = await rawBackendRequest(event, path, { method, body });
  const contentType = response.headers.get('content-type') || 'application/json';
  const outgoing = new Headers({ 'content-type': contentType });
  const requestId = response.headers.get('x-request-id');
  const traceparent = response.headers.get('traceparent');
  if (requestId) outgoing.set('x-request-id', requestId);
  if (traceparent) outgoing.set('traceparent', traceparent);
  return new Response(await response.text(), { status: response.status, headers: outgoing });
}
