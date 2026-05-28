// Playwright global setup — guarantees dev-fast is healthy before
// any spec runs. Calls scripts/ensure_dev_fast.sh which is idempotent
// (no-op when stack is already up).
//
// Set DIBASO_SKIP_ENSURE=1 to bypass (e.g. when targeting a remote
// preview deployment via DIBASO_UI_BASE_URL).

import { spawnSync } from 'node:child_process';
import { resolve } from 'node:path';

export default async function globalSetup(): Promise<void> {
  if (process.env.DIBASO_SKIP_ENSURE === '1') {
    console.log('[playwright] DIBASO_SKIP_ENSURE=1 — skipping dev-fast bring-up');
    return;
  }
  const script = resolve(__dirname, '..', '..', 'scripts', 'ensure_dev_fast.sh');
  const budget = process.env.DIBASO_DEV_FAST_BUDGET ?? '240';
  const r = spawnSync('bash', [script, '--budget', budget], {
    stdio: 'inherit',
    env: process.env,
  });
  if (r.status !== 0) {
    throw new Error(`ensure_dev_fast.sh exited with code ${r.status}`);
  }
}
