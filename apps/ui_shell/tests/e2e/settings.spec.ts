import { test, expect } from '@playwright/test';

/**
 * E2E coverage for /settings — verifies the user settings UI delegates all
 * identity-provider actions to the backend (no Keycloak URL handoff).
 *
 * These tests mock the backend API at the network boundary so they do not
 * require a running core_api instance or Keycloak.
 */

const SETTINGS_FIXTURE = {
  tenant_id: '00000000-0000-0000-0000-000000000001',
  principal_id: '00000000-0000-0000-0000-000000000010',
  identity: {
    email: 'user@example.com',
    email_verified: true,
    keycloak_account_url: 'https://example.test/realms/dibaso/account',
    password_reset_url: null,
    email_update_url: null,
  },
  preferences: {
    locale_code: 'en-US',
    timezone: 'UTC',
    ui_density: 'comfortable',
    notification_prefs: {},
  },
  email_change: { pending_email: null, requested_at: null, status: 'none' },
  password_reset: { requested_at: null },
  updated_at: '2026-05-28T12:00:00+00:00',
};

async function installApiMocks(
  page: import('@playwright/test').Page,
  overrides: Partial<{
    passwordResetStatus: number;
    passwordResetBody: object;
    emailChangeStatus: number;
    emailChangeBody: object;
  }> = {}
): Promise<{
  passwordResetCalls: number;
  emailChangeCalls: number;
  preferenceCalls: number;
}> {
  const state = { passwordResetCalls: 0, emailChangeCalls: 0, preferenceCalls: 0 };

  await page.route('**/api/backend/v1/me/settings', async (route) => {
    if (route.request().method() === 'GET') {
      await route.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(SETTINGS_FIXTURE) });
    } else {
      await route.continue();
    }
  });

  await page.route('**/api/backend/v1/me/settings/preferences', async (route) => {
    state.preferenceCalls += 1;
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'updated', preferences: SETTINGS_FIXTURE.preferences, updated_at: '2026-05-28T12:00:01+00:00' }),
    });
  });

  await page.route('**/api/backend/v1/me/settings/password-reset', async (route) => {
    state.passwordResetCalls += 1;
    const status = overrides.passwordResetStatus ?? 200;
    const body = overrides.passwordResetBody ?? {
      status: 'password_reset_requested',
      delivery: 'email',
      action: 'check_inbox',
      password_reset_url: null,
    };
    await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) });
  });

  await page.route('**/api/backend/v1/me/settings/email-change', async (route) => {
    state.emailChangeCalls += 1;
    const status = overrides.emailChangeStatus ?? 200;
    const body = overrides.emailChangeBody ?? {
      status: 'email_change_requested',
      pending_email: 'new@example.com',
      delivery: 'email',
      action: 'check_inbox',
      email_update_url: null,
    };
    await route.fulfill({ status, contentType: 'application/json', body: JSON.stringify(body) });
  });

  await page.route('**/api/backend/v1/me/settings/email-change/verify-status', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({ status: 'pending', current_email: 'user@example.com', email_verified: true, pending_email: 'new@example.com' }),
    });
  });

  return state;
}

test.describe('/settings — security-hardened identity flows', () => {
  test('does not render any Keycloak URL handoff', async ({ page }) => {
    await installApiMocks(page);
    await page.goto('/settings');

    // Wait for the profile section to render (covers slow first paint).
    await expect(page.getByTestId('settings-profile')).toBeVisible();
    await expect(page.getByTestId('settings-security')).toBeVisible();

    // No legacy "Open Keycloak Account" link and no popup-style targets.
    await expect(page.locator('a[target="_blank"]')).toHaveCount(0);
    const html = await page.content();
    expect(html).not.toContain('window.open');
    expect(html.toLowerCase()).not.toContain('open keycloak account');
  });

  test('password reset triggers backend, shows inbox message, no popup', async ({ page, context }) => {
    const state = await installApiMocks(page);
    await page.goto('/settings');

    const popupPromise = context.waitForEvent('page', { timeout: 1500 }).catch(() => null);
    await page.getByTestId('btn-request-password-reset').click();

    await expect(page.getByTestId('settings-message')).toContainText(/password reset email sent/i);
    expect(state.passwordResetCalls).toBe(1);

    const popup = await popupPromise;
    expect(popup).toBeNull();
  });

  test('email change posts to backend and surfaces verification copy', async ({ page }) => {
    const state = await installApiMocks(page);
    await page.goto('/settings');

    await page.getByTestId('new-email').fill('new@example.com');
    await page.getByTestId('btn-request-email-change').click();

    await expect(page.getByTestId('settings-message')).toContainText(/verification email sent to new@example.com/i);
    expect(state.emailChangeCalls).toBe(1);
  });

  test('save preferences round-trips a PATCH', async ({ page }) => {
    const state = await installApiMocks(page);
    await page.goto('/settings');

    await page.getByTestId('btn-save-preferences').click();
    await expect(page.getByTestId('settings-message')).toContainText(/preferences saved/i);
    expect(state.preferenceCalls).toBe(1);
  });

  test('backend 503 on password reset shows localized error', async ({ page }) => {
    await installApiMocks(page, {
      passwordResetStatus: 503,
      passwordResetBody: {
        error: { code: 'SETTINGS_KEYCLOAK_UNAVAILABLE', message: 'Identity provider is temporarily unavailable. Please try again shortly.' },
      },
    });
    await page.goto('/settings');

    await page.getByTestId('btn-request-password-reset').click();
    await expect(page.getByTestId('settings-error')).toBeVisible();
  });
});
