import { test, expect, type Page } from '@playwright/test'
import * as path from 'path'
import * as fs from 'fs'

const OUT = path.join('e2e', 'screenshots')
fs.mkdirSync(OUT, { recursive: true })

async function shot(page: Page, name: string) {
  await page.waitForLoadState('networkidle', { timeout: 15_000 }).catch(() => {})
  await page.waitForTimeout(900)
  await page.screenshot({ path: path.join(OUT, `${name}.png`), fullPage: true })
}

async function login(page: Page, email: string, password = 'Demo@2026!') {
  await page.goto('/login')
  await page.waitForLoadState('domcontentloaded')
  await page.locator('input[type="email"]').fill(email)
  await page.locator('input[autocomplete="current-password"]').fill(password)
  await page.getByRole('button', { name: /se connecter/i }).click()
  await page.waitForURL(/\/(client|admin|advisor)/, { timeout: 15_000 })
}

test.use({ viewport: { width: 1440, height: 900 } })
test.describe.configure({ mode: 'serial' })

test.describe('Demo flow — client + société', () => {

  // ── CLIENT PARTICULIER ────────────────────────────────────────────
  test('01 – Client: dashboard avec recommandations', async ({ page }) => {
    await login(page, 'demo_client@bhbank.tn')
    await expect(page).toHaveURL(/\/client\/dashboard/, { timeout: 10_000 })
    await shot(page, '01_client_dashboard')
  })

  test('02 – Client: page profil financier', async ({ page }) => {
    await login(page, 'demo_client@bhbank.tn')
    await page.goto('/client/profile')
    await shot(page, '02_client_profil')
  })

  test('03 – Client: page questionnaire', async ({ page }) => {
    await login(page, 'demo_client@bhbank.tn')
    await page.goto('/client/questionnaire')
    await shot(page, '03_client_questionnaire')
  })

  // ── CLIENT SOCIÉTÉ ────────────────────────────────────────────────
  test('04 – Société: dashboard', async ({ page }) => {
    await login(page, 'demo_societe@bhbank.tn')
    await expect(page).toHaveURL(/\/client\/dashboard/, { timeout: 10_000 })
    await shot(page, '04_societe_dashboard')
  })

  test('05 – Société: offres de crédit (3 sections)', async ({ page }) => {
    await login(page, 'demo_societe@bhbank.tn')
    await page.goto('/client/credit-offers')
    // wait for offers to load
    await page.waitForSelector('text=Sélectionnées', { timeout: 12_000 }).catch(() => {})
    await shot(page, '05_societe_credit_offers')
  })

  test('06 – Société: simulation d\'une offre', async ({ page }) => {
    await login(page, 'demo_societe@bhbank.tn')
    await page.goto('/client/credit-offers')
    await page.waitForTimeout(2000)
    // click first "Simuler" button
    const simBtn = page.getByRole('button', { name: /simuler/i }).first()
    if (await simBtn.isVisible({ timeout: 5000 }).catch(() => false)) {
      await simBtn.click()
      await page.waitForTimeout(800)
    }
    await shot(page, '06_societe_simulation')
  })

  test('07 – Admin: tableau de bord avec KPIs crédit', async ({ page }) => {
    await login(page, 'admin@bankreco.com', 'Admin1234')
    await expect(page).toHaveURL(/\/admin\/dashboard/, { timeout: 10_000 })
    await shot(page, '07_admin_dashboard')
  })

  test('08 – Admin: demandes de crédit', async ({ page }) => {
    await login(page, 'admin@bankreco.com', 'Admin1234')
    await page.goto('/admin/credit-applications')
    await shot(page, '08_admin_credit_applications')
  })

})
