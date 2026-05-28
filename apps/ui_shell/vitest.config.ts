// Plan 120 P10 — vitest config so happy-dom-flagged tests resolve
// Svelte's browser entry (with mount()) instead of svelte/server.
//
// SSR smoke tests keep using svelte/server explicitly so they remain
// unaffected by the conditions switch.
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { defineConfig } from 'vitest/config';
import { fileURLToPath } from 'node:url';

export default defineConfig({
  plugins: [svelte({ hot: false })],
  resolve: {
    alias: {
      $lib: fileURLToPath(new URL('./src/lib', import.meta.url)),
      '$app/navigation': fileURLToPath(new URL('./tests/component/_stubs/app/navigation.ts', import.meta.url)),
    },
    conditions: ['browser'],
  },
  test: {
    include: ['tests/component/**/*.test.ts'],
    // Default node env; interactive tests opt into happy-dom via
    //   // @vitest-environment happy-dom  (vitest reads this directive).
    environment: 'node',
    server: { deps: { inline: ['svelte'] } },
  },
});
