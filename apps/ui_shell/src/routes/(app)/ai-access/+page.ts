import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async () => {
  try {
    return await apiGet('/v1/ai/clearance/fields');
  } catch {
    return { fields: [], failed: true };
  }
};
