import type { PageServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: PageServerLoad = async (event) => {
  const entity = event.params.entity;
  const mode = (event.url.searchParams.get('mode') === 'edit') ? 'edit' : 'view';
  const [entitySchema, listViewSchema, roleProfile, userPrefs, initialData] = await Promise.all([
    backendJson(event, `/v1/ui/entities/${entity}/schema`),
    backendJson(event, `/v1/ui/views/${entity}/default/list`),
    backendJson(event, `/v1/ui/role-profiles/${entity}/default`),
    backendJson(event, `/v1/ui/preferences/${entity}/default`),
    backendJson(event, `/v1/ui/data/${entity}/list`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({
        viewKey: 'default',
        pagination: { offset: 0, limit: 50 },
        sort: [],
        filters: { logic: 'and', conditions: [] },
        quickFilter: ''
      })
    })
  ]);
  return { entity, mode, entitySchema, listViewSchema, roleProfile, userPrefs, initialData };
};
