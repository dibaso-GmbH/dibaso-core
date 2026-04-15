import type { RequestHandler } from './$types';
import { backendJson } from '$lib/server/backend';

export const GET: RequestHandler = async (event) => {
  try {
    const backendSession = await backendJson(event, '/v1/session');
    return new Response(
      JSON.stringify({
        authenticated: true,
        user: {
          principalId: backendSession.principal?.principalId,
          principalType: backendSession.principal?.principalType,
          tenantId: backendSession.tenancy?.tenantId,
          tenantGroupId: backendSession.tenancy?.tenantGroupId ?? null,
          roles: backendSession.roles ?? [],
          scopes: backendSession.scopes ?? []
        },
        session: backendSession
      }),
      { headers: { 'content-type': 'application/json' } }
    );
  } catch (error) {
    return new Response(
      JSON.stringify({
        authenticated: false,
        user: null,
        session: null
      }),
      { status: 401, headers: { 'content-type': 'application/json' } }
    );
  }
};
