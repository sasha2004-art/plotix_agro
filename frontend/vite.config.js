import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path' // <-- ДОБАВИТЬ ЭТУ СТРОКУ

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [vue()],
  // ДОБАВИТЬ ЭТОТ БЛОК ДЛЯ НАСТРОЙКИ ПСЕВДОНИМА '@'
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  // Dev-прокси: в режиме `npm run dev` относительные /api и /ws
  // уходят на backend, как это делает nginx в проде.
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      },
    },
  },
})