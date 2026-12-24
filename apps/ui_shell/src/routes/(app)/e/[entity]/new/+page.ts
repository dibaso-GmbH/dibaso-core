import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async ({ params }) => {
  const { entity } = params;
  const key = encodeURIComponent(entity);
  const [entitySchema, cardViewSchema] = await Promise.all([
    apiGet(`/v1/ui/entities/${key}/schema`),
    apiGet(`/v1/ui/views/${key}/default/card`)
  ]);
  return { entity, entitySchema, cardViewSchema };
};
