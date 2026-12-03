import { expect, type Page } from '@playwright/test'
 
export async function login(page: Page) {
  await page.goto('/login')
  await page.getByLabel('Benutzername').fill('test')
  await page.getByLabel('Passwort').fill('test')
  await page.getByRole('button', { name: 'Anmelden' }).click()
  await expect(page).not.toHaveURL(/\/login$/)
}
