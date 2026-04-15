import type { LayoutServerLoad } from './$types';

export const load: LayoutServerLoad = async () => {
  return { appName: 'dibaso Framework UI' };
};
