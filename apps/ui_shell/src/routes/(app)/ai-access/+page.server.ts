import type { PageServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: PageServerLoad = async (event) => {
	try {
		return await backendJson(event, '/v1/ai/clearance/fields');
	} catch {
		return { fields: [], failed: true };
	}
};
