import type { PageLoad } from './$types';
import { apiGet } from '#lib/api/client.ts';

export const load: PageLoad = async ({ params }) => {
  const { entity } = params;
  const [entitySchema, cardViewSchema] = await Promise.all([
    apiGet(`/v1/ui/entities/${entity}/schema`),
    apiGet(`/v1/ui/views/${entity}/default/card`)
  ]);
  return { entity, entitySchema, cardViewSchema };
};
