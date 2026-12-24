import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = ({ params }) =>
  apiGet(`/v1/workflow-runs/${encodeURIComponent(params.id)}`).catch((e) => ({ run: null, tasks: [], events: [], failed: e.status !== 404 }));
