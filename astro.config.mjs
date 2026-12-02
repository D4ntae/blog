import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import path from 'path';
import rehypeImageFigures from './src/lib/rehype-image-figures.mjs';
import { fileURLToPath } from 'url';

const __dirname = fileURLToPath(new URL('.', import.meta.url));

export default defineConfig({
  site: 'https://dantae.dev',

  markdown: {
    processor: unified({ rehypePlugins: [rehypeImageFigures] }),
    shikiConfig: {
      theme: 'vitesse-dark',
      wrap: false,
    },
  },

  integrations: [],

  vite: {
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src'),
      },
    },
  },
});
