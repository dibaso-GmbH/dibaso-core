// $app/paths stub for vitest: resolve() prefixes a relative pathname with '/', as SvelteKit does without a base path.

export const resolve = (pathname: string) => `/${pathname}`;
