import {defineConfig} from 'vite';
export default defineConfig({base:'./',build:{outDir:'docs',rollupOptions:{output:{manualChunks:{charts:['echarts'],react:['react','react-dom']}}}}});
