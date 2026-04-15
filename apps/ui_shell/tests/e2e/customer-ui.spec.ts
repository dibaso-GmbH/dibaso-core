import { test, expect } from '@playwright/test';

test.describe('dibaso UI shell', () => {
  test('renders customer list route shell', async ({ page }) => {
    await page.goto('/e/customer/list');
    await expect(page.getByText(/Customers/i)).toBeVisible();
  });

  test('omnibar accepts input', async ({ page }) => {
    await page.goto('/e/customer/list');
    await page.getByPlaceholder(/Search, command, or chat/i).fill('customer meyer genf');
    await expect(page.getByRole('button', { name: /Go/i })).toBeVisible();
  });
});
