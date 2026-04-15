import type { RequestHandler } from './$types';
import { proxyBackend } from '$lib/server/backend';

const handler: RequestHandler = async (event) => {
  const path = `/${event.params.path}`;
  return proxyBackend(event, path);
};

export const GET = handler;
export const POST = handler;
export const PUT = handler;
export const PATCH = handler;
export const DELETE = handler;
