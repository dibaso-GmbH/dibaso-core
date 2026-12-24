import type { PageLoad } from './$types';
import { apiGet, apiPost } from '#lib/api/client.ts';

export const load: PageLoad = async ({ params, url }) => {
  const { entity } = params;
  const key = encodeURIComponent(entity);
  const mode = url.searchParams.get('mode') === 'edit' ? 'edit' : 'view';
  const [entitySchema, listViewSchema, roleProfile, userPrefs, initialData] = await Promise.all([
    apiGet(`/v1/ui/entities/${key}/schema`),
    apiGet(`/v1/ui/views/${key}/default/list`),
    apiGet(`/v1/ui/role-profiles/${key}/default`),
    apiGet(`/v1/ui/preferences/${key}/default`),
    apiPost(`/v1/ui/data/${key}/list`, {
      viewKey: 'default',
      pagination: { offset: 0, limit: 50 },
      sort: [],
      filters: { logic: 'and', conditions: [] },
      quickFilter: ''
    })
  ]);
  return { entity, mode, entitySchema, listViewSchema, roleProfile, userPrefs, initialData };
};
