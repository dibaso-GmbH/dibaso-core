import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async () => {
  try {
    return { settings: await apiGet('/v1/me/settings') };
  } catch (error) {
    return { settings: null, error: error instanceof Error ? error.message : 'Failed to load settings' };
  }
};
