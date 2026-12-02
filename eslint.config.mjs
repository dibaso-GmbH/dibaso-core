// ESLint for apps/ui_shell and packages/* (plan 181 P0-S5): TypeScript + Svelte recommended rules, incl. svelte/no-at-html-tags.
import { defineConfig } from 'eslint/config';
import svelte from 'eslint-plugin-svelte';
import ts from 'typescript-eslint';

export default defineConfig(
  { ignores: ['**/build/', '**/dist/', '**/.svelte-kit/', '**/node_modules/', '**/test-results/'] },
  ts.configs.recommended,
  svelte.configs.recommended,
  { files: ['**/*.svelte', '**/*.svelte.ts'], languageOptions: { parserOptions: { parser: ts.parser } } }
);
