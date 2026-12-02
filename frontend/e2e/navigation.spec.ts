import { test, expect } from '@playwright/test'
 
test('Navigation zu Lernen', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('link', { name: 'Lernen', exact: true }).click()
  await expect(page).toHaveURL(/\/lernen$/)
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Lernen')
})
