import { test, expect, type Page } from '@playwright/test'

/**
 * Tests E2E — Authentification & redirection par rôle.
 *
 * Prérequis (voir e2e/README.md) :
 *  - Backend Django lancé sur le port 8000
 *  - Frontend Vite lancé sur le port 5173
 *  - Comptes de démonstration créés : `python manage.py seed_demo --reset`
 */

const ACCOUNTS = {
  admin:   { email: 'admin@bankreco.dz',      password: 'Admin@2026!' },
  client:  { email: 'mehdi@demo.bankreco.dz', password: 'Demo@2026!'  },
  advisor: { email: 'imen@bankreco.dz',       password: 'Demo@2026!'  },
}

const EMAIL_INPUT = 'input[type="email"]'
const PASSWORD_INPUT = 'input[autocomplete="current-password"]'

/** Remplit et soumet le formulaire de connexion. */
async function submitLogin(page: Page, email: string, password: string) {
  await page.goto('/login')
  await page.locator(EMAIL_INPUT).fill(email)
  await page.locator(PASSWORD_INPUT).fill(password)
  await page.getByRole('button', { name: /se connecter/i }).click()
}

test.describe('Authentification', () => {
  test('1. affiche le formulaire de connexion', async ({ page }) => {
    await page.goto('/login')
    await expect(page.locator(EMAIL_INPUT)).toBeVisible()
    await expect(page.locator(PASSWORD_INPUT)).toBeVisible()
    await expect(page.getByRole('button', { name: /se connecter/i })).toBeVisible()
  })

  test('2. refuse des identifiants invalides', async ({ page }) => {
    await submitLogin(page, 'inconnu@bankreco.dz', 'MauvaisMotDePasse!')
    await expect(page.getByText(/identifiants invalides/i)).toBeVisible()
    await expect(page).toHaveURL(/\/login/)
  })

  test('3. login client → redirige vers /client/dashboard', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.client.email, ACCOUNTS.client.password)
    await page.waitForURL('**/client/dashboard', { timeout: 15_000 })
    await expect(page).toHaveURL(/\/client\/dashboard/)
  })

  test('4. login admin → redirige vers /admin/dashboard', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await page.waitForURL('**/admin/dashboard', { timeout: 15_000 })
    await expect(page).toHaveURL(/\/admin\/dashboard/)
  })

  test('5. login conseiller → redirige vers /advisor/portfolio', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.advisor.email, ACCOUNTS.advisor.password)
    await page.waitForURL('**/advisor/portfolio', { timeout: 15_000 })
    await expect(page).toHaveURL(/\/advisor\/portfolio/)
  })

  test('6. dashboard client : rechargement sans erreur serveur (5xx)', async ({ page }) => {
    const serverErrors: string[] = []
    page.on('response', (res) => {
      if (res.status() >= 500) serverErrors.push(`${res.status()} ${res.url()}`)
    })

    await submitLogin(page, ACCOUNTS.client.email, ACCOUNTS.client.password)
    await page.waitForURL('**/client/dashboard', { timeout: 15_000 })

    await page.reload()
    await expect(page).toHaveURL(/\/client\/dashboard/)

    expect(
      serverErrors,
      `Erreurs serveur détectées : ${serverErrors.join(' | ')}`,
    ).toHaveLength(0)
  })
})
