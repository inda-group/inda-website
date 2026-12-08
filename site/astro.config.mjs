import { defineConfig } from 'astro/config';
import baseLinks from '@inda/ui/base-links.mjs';
import brand from '@inda/ui/brand.mjs';
import sitemap from '@inda/ui/sitemap.mjs';
import markdown from '@inda/ui/markdown.mjs';

// SITE_BASE is the folder the site is uploaded to: "/dev/" for the review copy, "/" at launch.
export default defineConfig({
  site: 'https://inda-group.com',
  base: process.env.SITE_BASE || '/',
  trailingSlash: 'always',
  build: { format: 'directory', assets: 'assets' },
  integrations: [brand(), baseLinks(), sitemap(), markdown()],
});
