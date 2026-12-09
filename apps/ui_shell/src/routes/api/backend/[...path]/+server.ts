import type { RequestHandler } from './$types';
import { proxyBackend } from '#lib/server/backend.ts';

const handler: RequestHandler = (event) => proxyBackend(event, `/${event.params.path}${event.url.search}`);

export const GET = handler;
export const POST = handler;
export const PUT = handler;
export const PATCH = handler;
export const DELETE = handler;
