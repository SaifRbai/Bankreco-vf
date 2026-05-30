import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    // Le warning par défaut se déclenche à 500 kB ; on le remonte légèrement
    // une fois les dépendances lourdes isolées dans leurs propres chunks.
    chunkSizeWarningLimit: 700,
    rollupOptions: {
      output: {
        // Découpe les bibliothèques tierces volumineuses en chunks séparés
        // et durablement cachables : le bundle applicatif principal reste léger
        // et le navigateur ne re-télécharge que ce qui change réellement.
        manualChunks(id: string) {
          if (!id.includes('node_modules')) return
          if (id.includes('recharts') || id.includes('d3-') || id.includes('victory')) return 'charts'
          if (id.includes('framer-motion')) return 'motion'
          if (id.includes('react-router')) return 'router'
          if (id.includes('react') || id.includes('scheduler')) return 'react-vendor'
          return 'vendor'
        },
      },
    },
  },
})
