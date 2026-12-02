import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  base: '/ecovision.ai/',
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    allowedHosts: [
      'localhost',
      '3f9408807fa240e48d5c0e1286ff7797.preview.quickuc.com',
      '.preview.quickuc.com',
    ],
    proxy: {
      '/api': 'http://localhost:5000'
    }
  }
})
