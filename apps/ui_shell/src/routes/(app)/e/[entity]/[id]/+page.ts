import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async ({ params, url }) => {
  const { entity, id } = params;
  const key = encodeURIComponent(entity);
  const mode = url.searchParams.get('mode') === 'edit' ? 'edit' : 'view';
  const [entitySchema, cardViewSchema, payload] = await Promise.all([
    apiGet(`/v1/ui/entities/${key}/schema`),
    apiGet(`/v1/ui/views/${key}/default/card`),
    apiGet(`/v1/ui/data/${key}/${encodeURIComponent(id)}`)
  ]);
  return { entity, id, mode, entitySchema, cardViewSchema, payload };
};
