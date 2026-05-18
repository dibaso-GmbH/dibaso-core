export const API_BASE = '/api/backend';

async function parseResponse(res: Response) {
  if (res.status === 204) return null;
  const contentType = res.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    return res.json();
  }
  return res.text();
}

async function apiRequest(path: string, init: RequestInit = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    credentials: 'same-origin',
    ...init,
    headers: {
      ...(init.body ? { 'content-type': 'application/json' } : {}),
      ...(init.headers || {})
    }
  });
  if (!res.ok) {
    const detail = await parseResponse(res).catch(() => null);
    const message =
      typeof detail === 'string'
        ? detail
        : detail && typeof detail === 'object' && 'error' in detail && detail.error && typeof detail.error === 'object' && 'message' in detail.error
          ? String(detail.error.message)
          : `${res.status} ${res.statusText}`;
    throw new Error(message);
  }
  return parseResponse(res);
}

export async function apiGet(path: string) {
  return apiRequest(path);
}

export async function apiPost(path: string, body: unknown, method: 'POST' | 'PUT' | 'PATCH' = 'POST') {
  return apiRequest(path, {
    method,
    body: JSON.stringify(body)
  });
}

export async function apiDelete(path: string, body?: unknown) {
  if (body === undefined) {
    return apiRequest(path, { method: 'DELETE' });
  }
  return apiRequest(path, { method: 'DELETE', body: JSON.stringify(body) });
}
