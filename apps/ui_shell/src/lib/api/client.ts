// Browser JSON client for the same-origin /api/backend proxy; non-2xx responses throw with the backend error message and the HTTP status.

export const API_BASE = '/api/backend';

async function parse(res: Response) {
  if (res.status === 204) return null;
  return (res.headers.get('content-type') || '').includes('application/json') ? res.json() : res.text();
}

async function apiRequest(path: string, method = 'GET', body?: unknown) {
  const res = await fetch(`${API_BASE}${path}`, {
    method,
    credentials: 'same-origin',
    ...(body === undefined ? {} : { body: JSON.stringify(body), headers: { 'content-type': 'application/json' } })
  });
  if (!res.ok) {
    const detail = await parse(res).catch(() => null);
    const message = typeof detail === 'string' ? detail : (detail?.error?.message ?? `${res.status} ${res.statusText}`);
    throw Object.assign(new Error(message), { status: res.status });
  }
  return parse(res);
}

export const apiGet = (path: string) => apiRequest(path);
export const apiPost = (path: string, body: unknown, method: 'POST' | 'PUT' | 'PATCH' = 'POST') => apiRequest(path, method, body);
export const apiDelete = (path: string, body?: unknown) => apiRequest(path, 'DELETE', body);
