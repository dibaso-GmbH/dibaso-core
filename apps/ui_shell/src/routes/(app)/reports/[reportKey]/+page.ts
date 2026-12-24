import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async ({ params }) => {
  const { reportKey } = params;
  const job = await apiGet(`/v1/report-jobs/${encodeURIComponent(reportKey)}`).catch(() => ({ jobId: reportKey, status: 'UNKNOWN', artifact: null }));
  return { reportKey, job };
};
