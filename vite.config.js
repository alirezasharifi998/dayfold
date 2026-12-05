import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// base must match the GitHub Pages subpath (AGENTS.md §6)
export default defineConfig({
  base: '/dayfold/',
  plugins: [react(), tailwindcss()],
})
