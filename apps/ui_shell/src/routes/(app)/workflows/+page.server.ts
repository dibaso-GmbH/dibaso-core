import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ fetch }) => {
	const res = await fetch('/api/v1/workflows?page=1&page_size=50');
	if (!res.ok) {
		return { workflows: [], error: `Failed to load workflows: ${res.status}` };
	}
	const workflows = await res.json();
	return { workflows };
};
