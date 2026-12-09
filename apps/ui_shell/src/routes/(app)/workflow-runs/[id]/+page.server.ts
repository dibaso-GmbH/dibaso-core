import type { PageServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: PageServerLoad = async (event) => {
	try {
		return await backendJson(event, `/v1/workflow-runs/${event.params.id}`);
	} catch (e) {
		return { run: null, tasks: [], events: [], failed: (e as { status?: number }).status !== 404 };
	}
};
