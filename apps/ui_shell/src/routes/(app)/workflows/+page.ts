import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = () =>
  apiGet('/v1/workflows?page=1&page_size=50').then((workflows) => ({ workflows }), () => ({ workflows: [], failed: true }));
