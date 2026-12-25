import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// base './' lets the built site run from any folder.
export default defineConfig({
  base: './',
  plugins: [react()],
  build: { chunkSizeWarningLimit: 1600 },
})
