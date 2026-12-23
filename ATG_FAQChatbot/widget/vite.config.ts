import { defineConfig } from 'vite'
import path from 'path'

export default defineConfig({
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  build: {
    outDir: 'dist',
    lib: {
      entry: path.resolve(__dirname, 'src/widget.ts'),
      name: 'ATG_FAQChatbotWidget',
      fileName: 'citefaq-widget',
      formats: ['iife'],
    },
    rollupOptions: {
      output: {
        entryFileNames: 'citefaq-widget.js',
      },
    },
    target: 'es2020',
    minify: 'esbuild',
  },
  define: {
    'process.env.NODE_ENV': '"production"',
  },
})