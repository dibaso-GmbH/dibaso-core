import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async () => {
  try {
    return { workflows: await apiGet('/v1/workflows?page=1&page_size=50') };
  } catch {
    return { workflows: [], failed: true };
  }
};
