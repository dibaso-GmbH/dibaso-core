// Playwright config for UI rendering verification (plan 110 P6).
//
// Probes DOM-level invariants on the dev-fast UI shell. Required-evidence
// suite per docs/agents/skills/ui_rendering_verification.md — captures
// rendered DOM and screenshots so "renders correctly" claims have
// observable backing.

import { defineConfig, devices } from '@playwright/test';

const BASE_URL = process.env.DIBASO_UI_BASE_URL ?? 'http://127.0.0.1:4173';

export default defineConfig({
  testDir: './tests/e2e/ui',
  globalSetup: './tests/e2e/ui/global-setup.ts',
  timeout: 30_000,
  expect: { timeout: 5_000 },
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: 1,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  use: {
    baseURL: BASE_URL,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
        // Use the Playwright-managed Chromium by default. To run against
        // the system Google Chrome (e.g. when offline and unable to
        // `playwright install`), set DIBASO_PW_CHANNEL=chrome.
        channel: process.env.DIBASO_PW_CHANNEL || undefined,
      },
    },
  ],
  outputDir: 'tests/e2e/ui/.playwright-artifacts',
});
