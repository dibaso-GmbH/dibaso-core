import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = () =>
  apiGet('/v1/me/settings').then((settings) => ({ settings }), (error) => ({ settings: null, error: error.message }));
