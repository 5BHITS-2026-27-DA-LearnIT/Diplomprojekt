import { test, expect } from '@playwright/test'
import { login } from './helpers'
 
test('Lernsitzung nur mit Tastatur', async ({ page }) => {
  await login(page)
  await page.goto('/lernen/sitzung')
  await expect(page.getByRole('button', { name: 'Antwort anzeigen' })).toBeFocused()
  await page.keyboard.press('Space')
  await expect(page.getByRole('heading', { name: 'ANTWORT' })).toBeFocused()
  await page.keyboard.press('3')
  await expect(page.getByText('Karte 2 von 3')).toBeVisible()
})
