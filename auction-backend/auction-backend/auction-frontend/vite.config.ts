// vite.config.ts
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 5173,
    proxy: {
      // 代理所有后端请求
      '/items': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      '/bids': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      },
      // 如果需要认证相关的代理
      '/auth': {
        target: 'http://localhost:8000',
        changeOrigin: true,
        secure: false
      }
    }
  }
})