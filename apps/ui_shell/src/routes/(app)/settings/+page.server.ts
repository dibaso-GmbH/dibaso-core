import type { PageServerLoad } from './$types';
import { backendJson } from '#lib/server/backend.ts';

export const load: PageServerLoad = async (event) => {
  try {
    const settings = await backendJson(event, '/v1/me/settings');
    return { settings };
  } catch (error) {
    return {
      settings: null,
      error: error instanceof Error ? error.message : 'Failed to load settings'
    };
  }
};
