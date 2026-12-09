import type { PageServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: PageServerLoad = async (event) => {
  const entity = event.params.entity;
  const [entitySchema, cardViewSchema] = await Promise.all([
    backendJson(event, `/v1/ui/entities/${entity}/schema`),
    backendJson(event, `/v1/ui/views/${entity}/default/card`)
  ]);
  return { entity, entitySchema, cardViewSchema };
};
