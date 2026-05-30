import { test, type Page } from '@playwright/test'

// Capture script — generates PNGs for the LaTeX report.
// Output folder: E:/yassou/Rapport/images/screens
// Run with: npx playwright test e2e/screenshots.spec.ts --project=chromium

const OUTDIR = 'E:/yassou/Rapport/images/screens'
const PWD = 'Demo@2026!'

const ACCOUNTS = {
  admin:   { email: 'BhBank@gmail.com',            password: PWD },
  advisor: { email: 'imen.benali@bhbank.tn',       password: PWD },
  client:  { email: 'amine.khalfaoui@bhbank.tn',   password: PWD },
}

const EMAIL_INPUT = 'input[type="email"]'
const PASSWORD_INPUT = 'input[autocomplete="current-password"]'

async function submitLogin(page: Page, email: string, password: string) {
  await page.goto('/login')
  await page.locator(EMAIL_INPUT).fill(email)
  await page.locator(PASSWORD_INPUT).fill(password)
  await page.getByRole('button', { name: /se connecter/i }).click()
}

async function shot(page: Page, name: string) {
  await page.waitForLoadState('networkidle', { timeout: 30_000 }).catch(() => {})
  await page.waitForTimeout(800)
  await page.screenshot({ path: `${OUTDIR}/${name}.png`, fullPage: true })
}

test.use({ viewport: { width: 1440, height: 900 } })

test.describe.configure({ mode: 'serial' })

test.describe('Screenshots for the report', () => {
  test('01 login page', async ({ page }) => {
    await page.goto('/login')
    await page.waitForLoadState('domcontentloaded')
    await shot(page, '01_login')
  })

  test('02 client dashboard (Top-5)', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.client.email, ACCOUNTS.client.password)
    await page.waitForURL(/\/(client\/dashboard|client\/questionnaire)/, { timeout: 20_000 }).catch(() => {})
    if (page.url().includes('/client/questionnaire')) {
      await shot(page, '02b_client_questionnaire')
      await page.goto('/client/dashboard').catch(() => {})
    }
    await shot(page, '02_client_dashboard')
  })

  test('03 client profile', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.client.email, ACCOUNTS.client.password)
    await page.waitForURL(/\/client/, { timeout: 20_000 }).catch(() => {})
    await page.goto('/client/profile').catch(() => {})
    await shot(page, '03_client_profile')
  })

  test('04 client questionnaire', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.client.email, ACCOUNTS.client.password)
    await page.waitForURL(/\/client/, { timeout: 20_000 }).catch(() => {})
    await page.goto('/client/questionnaire').catch(() => {})
    await shot(page, '04_client_questionnaire')
  })

  test('05 advisor portfolio', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.advisor.email, ACCOUNTS.advisor.password)
    await page.waitForURL(/\/advisor\/portfolio/, { timeout: 20_000 }).catch(() => {})
    await shot(page, '05_advisor_portfolio')
  })

  test('06 admin dashboard', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await page.waitForURL(/\/admin\/dashboard/, { timeout: 20_000 }).catch(() => {})
    await shot(page, '06_admin_dashboard')
  })

  test('07 admin users list', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await page.waitForURL(/\/admin/, { timeout: 20_000 }).catch(() => {})
    await page.goto('/admin/users').catch(() => {})
    await shot(page, '07_admin_users')
  })

  test('08 admin products', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await page.waitForURL(/\/admin/, { timeout: 20_000 }).catch(() => {})
    await page.goto('/admin/products').catch(() => {})
    await shot(page, '08_admin_products')
  })

  test('09 admin audit log', async ({ page }) => {
    await submitLogin(page, ACCOUNTS.admin.email, ACCOUNTS.admin.password)
    await page.waitForURL(/\/admin/, { timeout: 20_000 }).catch(() => {})
    await page.goto('/admin/audit-logs').catch(() => {})
    await shot(page, '09_admin_audit_logs')
  })

  test('10 api swagger docs', async ({ page }) => {
    await page.goto('http://127.0.0.1:8000/api/docs/')
    await page.waitForLoadState('networkidle').catch(() => {})
    await page.waitForTimeout(2000)
    await page.screenshot({ path: `${OUTDIR}/10_api_swagger.png`, fullPage: true })
  })
})
