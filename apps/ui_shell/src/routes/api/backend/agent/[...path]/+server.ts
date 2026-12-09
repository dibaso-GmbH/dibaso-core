import type { RequestHandler } from './$types';
import { AGENT_API, proxyBackend } from '#lib/server/backend.ts';

const handler: RequestHandler = (event) => proxyBackend(event, `/${event.params.path}${event.url.search}`, AGENT_API);

export const GET = handler;
export const POST = handler;
