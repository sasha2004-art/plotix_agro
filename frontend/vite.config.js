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
})