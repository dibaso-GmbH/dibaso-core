import type { PageServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: PageServerLoad = async (event) => {
	try {
		return { workflows: await backendJson(event, '/v1/workflows?page=1&page_size=50') };
	} catch {
		return { workflows: [], failed: true };
	}
};
