import { test, expect } from '@playwright/test'
import { login } from './helpers'
 
test('ohne Anmeldung geht es zum Login', async ({ page }) => {
  await page.goto('/lernen')
  await expect(page).toHaveURL(/\/login$/)
})
 
test('Navigation zu Lernen', async ({ page }) => {
  await login(page)
  await page.getByRole('link', { name: 'Lernen', exact: true }).click()
  await expect(page).toHaveURL(/\/lernen$/)
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Lernen')
})
