import { defineConfig, devices } from '@playwright/test'

// Browser-Tests gegen Lucas Django (muss auf Port 8000 laufen, mit Testdaten)
export default defineConfig({
  testDir: './e2e/backend',
  use: { baseURL: 'http://localhost:5175' },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'], viewport: { width: 1440, height: 1024 } } },
  ],
  webServer: {
    command: 'npm run dev -- --port 5175',
    url: 'http://localhost:5175',
    reuseExistingServer: false,
    env: { VITE_USE_MOCKS: 'false', VITE_API_URL: '/api' },
  },
})