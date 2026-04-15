import { afterEach, describe, expect, it } from 'vitest';
import { resolveBackendAuthHeaders } from '../../src/lib/server/backend';

const ORIGINAL_ENV = { ...process.env };

afterEach(() => {
  process.env = { ...ORIGINAL_ENV };
});

describe('resolveBackendAuthHeaders', () => {
  it('forwards incoming auth headers when present', () => {
    const headers = new Headers({
      authorization: 'Bearer real-token',
      'x-dibaso-tenant-id': 'tenant-1',
      'x-dibaso-principal-id': 'principal-1',
      'x-dibaso-roles': 'tenant_user,extension_admin'
    });

    const resolved = resolveBackendAuthHeaders(headers);

    expect(resolved.authorization).toBe('Bearer real-token');
    expect(resolved['x-dibaso-tenant-id']).toBe('tenant-1');
    expect(resolved['x-dibaso-principal-id']).toBe('principal-1');
    expect(resolved['x-dibaso-roles']).toBe('tenant_user,extension_admin');
  });

  it('falls back to configured dev headers when no auth is forwarded', () => {
    process.env.DIBASO_DEV_TENANT_ID = '00000000-0000-0000-0000-000000000001';
    process.env.DIBASO_DEV_PRINCIPAL_ID = '00000000-0000-0000-0000-000000000010';
    process.env.DIBASO_DEV_ROLES = 'tenant_user,extension_admin';
    process.env.DIBASO_DEV_SCOPES = 'openid profile dibaso:write';
    process.env.DIBASO_DEV_TENANT_GROUP_ID = '00000000-0000-0000-0000-000000000099';
    process.env.DIBASO_DEV_TENANT_IDS = '00000000-0000-0000-0000-000000000001,00000000-0000-0000-0000-000000000002';

    const resolved = resolveBackendAuthHeaders(new Headers());

    expect(resolved['x-dibaso-tenant-id']).toBe('00000000-0000-0000-0000-000000000001');
    expect(resolved['x-dibaso-principal-id']).toBe('00000000-0000-0000-0000-000000000010');
    expect(resolved['x-dibaso-roles']).toBe('tenant_user,extension_admin');
    expect(resolved['x-dibaso-scopes']).toBe('openid profile dibaso:write');
    expect(resolved['x-dibaso-tenant-group-id']).toBe('00000000-0000-0000-0000-000000000099');
    expect(resolved['x-dibaso-tenant-ids']).toContain('00000000-0000-0000-0000-000000000002');
  });
});
