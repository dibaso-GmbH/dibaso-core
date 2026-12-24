// Plan 209 A6, decision D5 a: the data-testid values that the HTTP probes read in server-rendered HTML, now in the DOM that the browser renders from the static ui-shell.

import { expect, test, type Page } from '@playwright/test';

const OMNIBAR = ['omnibar-input', 'omnibar-history-toggle', 'omnibar-go'];

async function expectTestIds(page: Page, path: string, ids: string[]) {
  await page.goto(path);
  for (const id of ids) await expect(page.getByTestId(id).first()).toBeVisible({ timeout: 15_000 });
}

async function expectMode(page: Page, mode: string, label: string) {
  await expect(page.getByTestId('mode-badge')).toHaveAttribute('data-mode', mode);
  await expect(page.getByTestId('mode-badge')).toContainText(label);
}

test('the root page goes to the workflows page', async ({ page }) => {
  await page.goto('/');
  await expect(page).toHaveURL(/\/workflows$/);
  await expect(page.locator('h1')).toBeVisible();
});

test('the login page shows its title', async ({ page }) => {
  await page.goto('/login');
  await expect(page.locator('h1')).toBeVisible();
});

test('the customer list shows its controls in view and in edit mode', async ({ page }) => {
  await expectTestIds(page, '/e/customer/list', ['list-header', 'toggle-mode', 'create-new', ...OMNIBAR]);
  await expectMode(page, 'view', 'Viewing');
  await expectTestIds(page, '/e/customer/list?mode=edit', ['list-header', 'toggle-mode']);
  await expectMode(page, 'edit', 'Editing');
});

test('a customer card shows the edit form only in edit mode', async ({ page }) => {
  const list = await page.request.post('/api/backend/v1/ui/data/customer/list', { data: { page: 1, pageSize: 1 } });
  const card = `/e/customer/${(await list.json()).rows[0].party_id}`;
  await page.goto(card);
  await expectMode(page, 'view', 'Viewing');
  await expect(page.getByTestId('edit-card')).toHaveCount(0);
  await expectTestIds(page, `${card}?mode=edit`, ['edit-card', 'save-button']);
  await expectMode(page, 'edit', 'Editing');
});

test('the new-customer page shows its form and the omnibar', async ({ page }) => {
  await expectTestIds(page, '/e/customer/new', [
    'new-form',
    'input-customer_no',
    'input-first_name',
    'input-last_name',
    'save-button',
    ...OMNIBAR,
  ]);
});
