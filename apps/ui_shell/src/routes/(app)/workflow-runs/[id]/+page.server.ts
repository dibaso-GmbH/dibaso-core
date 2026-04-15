import type { PageServerLoad } from './$types';

export const load: PageServerLoad = async ({ params, fetch }) => {
	const res = await fetch(`/api/v1/workflow-runs/${params.id}`);
	if (!res.ok) {
		return { run: null, tasks: [], events: [], error: `Failed to load run: ${res.status}` };
	}
	const data = await res.json();
	return {
		run: data.run,
		tasks: data.tasks ?? [],
		events: data.events ?? [],
	};
};
