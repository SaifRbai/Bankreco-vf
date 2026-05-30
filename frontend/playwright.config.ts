import { defineConfig, devices } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  fullyParallel: false, // sequential to avoid concurrent DB issues
  retries: 0,
  workers: 1,
  reporter: [['list'], ['html', { open: 'never' }]],
  timeout: 30_000,
  expect: { timeout: 5_000 },

  use: {
    baseURL: 'http://localhost:5173',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },

  projects: [
    {
      name: 'chromium',
      use: {
        ...devices['Desktop Chrome'],
        // Force l'utilisation de Chromium plein (déjà installé) au lieu du
        // chrome-headless-shell séparé qui peut échouer à se télécharger.
        channel: undefined,
        launchOptions: {
          channel: undefined,
        },
      },
    },
  ],

  // Pas de webServer auto : on attend que l'utilisateur lance backend + frontend
  // (ou utilise `npm run dev` dans un terminal séparé).
})
