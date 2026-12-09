// Vitest: browser export conditions so happy-dom tests can mount(); SSR tests import svelte/server directly; node env unless a file opts into happy-dom.
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { defineConfig } from 'vitest/config';
import { fileURLToPath } from 'node:url';

export default defineConfig({
  plugins: [svelte()],
  resolve: {
    alias: {
      '$app/navigation': fileURLToPath(new URL('./tests/component/_stubs/app/navigation.ts', import.meta.url)),
      '$app/paths': fileURLToPath(new URL('./tests/component/_stubs/app/paths.ts', import.meta.url)),
    },
    conditions: ['browser'],
  },
  test: {
    include: ['tests/component/**/*.test.ts'],
    environment: 'node',
    server: { deps: { inline: ['svelte'] } },
  },
});
