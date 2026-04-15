import type { PageServerLoad } from './$types';
import { backendJson } from '$lib/server/backend';

export const load: PageServerLoad = async (event) => {
  const reportKey = event.params.reportKey;
  let job = null;
  try {
    job = await backendJson(event, `/v1/report-jobs/${reportKey}`);
  } catch (e) {
    job = { jobId: reportKey, status: 'UNKNOWN', artifact: null };
  }
  return { reportKey, job };
};
