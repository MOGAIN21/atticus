import { defineConfig } from 'vite'; import react from '@vitejs/plugin-react'; import { viteSingleFile } from 'vite-plugin-singlefile';
export default defineConfig({ root: 'src-food', plugins: [react(), viteSingleFile()], logLevel: 'warn', build: { target: 'es2020', outDir: '../dist-food', emptyOutDir: true, reportCompressedSize: false, rollupOptions: { input: 'src-food/atticus.html' } } });
