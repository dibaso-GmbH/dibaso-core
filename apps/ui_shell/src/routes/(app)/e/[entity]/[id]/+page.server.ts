import type { PageServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: PageServerLoad = async (event) => {
  const entity = event.params.entity;
  const id = event.params.id;
  const mode = (event.url.searchParams.get('mode') === 'edit') ? 'edit' : 'view';
  const [entitySchema, cardViewSchema, payload] = await Promise.all([
    backendJson(event, `/v1/ui/entities/${entity}/schema`),
    backendJson(event, `/v1/ui/views/${entity}/default/card`),
    backendJson(event, `/v1/ui/data/${entity}/${id}`)
  ]);
  return { entity, id, mode, entitySchema, cardViewSchema, payload };
};
