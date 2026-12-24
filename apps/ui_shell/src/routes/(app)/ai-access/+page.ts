import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = () => apiGet('/v1/ai/clearance/fields').catch(() => ({ fields: [], failed: true }));
