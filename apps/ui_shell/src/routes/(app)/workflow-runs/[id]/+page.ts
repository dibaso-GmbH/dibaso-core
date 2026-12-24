import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async ({ params }) => {
  try {
    return await apiGet(`/v1/workflow-runs/${params.id}`);
  } catch (e) {
    return { run: null, tasks: [], events: [], failed: (e as { status?: number }).status !== 404 };
  }
};
