import { test, expect } from '@playwright/test'

// Zugangsdaten nicht ins Repo schreiben, sondern vor dem Start setzen (siehe unten)
const USER = process.env.E2E_USER ?? ''
const PASSWORD = process.env.E2E_PASSWORD ?? ''

test.beforeEach(async ({ page }) => {
  test.skip(!USER || !PASSWORD, 'E2E_USER und E2E_PASSWORD setzen')
  await page.goto('/login')
  await page.getByLabel('Benutzername').fill(USER)
  await page.getByLabel('Passwort').fill(PASSWORD)
  await page.getByRole('button', { name: 'Anmelden' }).click()
  await expect(page).not.toHaveURL(/\/login$/)
})

test('Themen kommen aus dem Backend', async ({ page }) => {
  await page.goto('/lernen')
  await expect(page.getByRole('list').getByRole('link').first()).toBeVisible()
})

test('Bewertung wird im Backend gespeichert', async ({ page }) => {
  await page.goto('/lernen/sitzung')
  const antwort = page.getByRole('button', { name: 'Antwort anzeigen' })
  const leer = page.getByRole('heading', { name: 'Heute alles gelernt!' })
  await expect(antwort.or(leer)).toBeVisible()
  test.skip(await leer.isVisible(), 'Keine fälligen Karten mehr: Luca nach dem Zurücksetzen der Testdaten fragen')

  await antwort.click()
  const gespeichert = page.waitForResponse(
    (r) => r.url().includes('/api/flashcards/') && r.url().endsWith('/review/') && r.request().method() === 'POST',
  )
  await page.getByRole('button', { name: /^Gut/ }).click()
  expect((await gespeichert).status()).toBe(201)
})