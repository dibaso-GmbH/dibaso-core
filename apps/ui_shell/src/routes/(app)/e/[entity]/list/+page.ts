import type { PageLoad } from './$types';
import { apiGet, apiPost } from '#lib/api/client.ts';

export const load: PageLoad = async ({ params, url }) => {
  const { entity } = params;
  const mode = url.searchParams.get('mode') === 'edit' ? 'edit' : 'view';
  const [entitySchema, listViewSchema, roleProfile, userPrefs, initialData] = await Promise.all([
    apiGet(`/v1/ui/entities/${entity}/schema`),
    apiGet(`/v1/ui/views/${entity}/default/list`),
    apiGet(`/v1/ui/role-profiles/${entity}/default`),
    apiGet(`/v1/ui/preferences/${entity}/default`),
    apiPost(`/v1/ui/data/${entity}/list`, {
      viewKey: 'default',
      pagination: { offset: 0, limit: 50 },
      sort: [],
      filters: { logic: 'and', conditions: [] },
      quickFilter: ''
    })
  ]);
  return { entity, mode, entitySchema, listViewSchema, roleProfile, userPrefs, initialData };
};
