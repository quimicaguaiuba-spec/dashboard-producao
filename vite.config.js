import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(),tailwindcss()],
  publicDir: 'public',
  assetsInclude: ['**/*.json'],
  server: {
    host: true,
    port: 5174,
    strictPort: true,
    hmr: {
      port: 5174
    },
    allowedHosts: [
      "5174-i79tbv8wojfvq0t8v0702-9fbcd6e1.manus.computer"
    ]
  },
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
})
