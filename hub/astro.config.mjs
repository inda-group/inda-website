import { defineConfig } from 'astro/config';
import baseLinks from '@inda/ui/base-links.mjs';
import brand from '@inda/ui/brand.mjs';

// HUB_BASE: where the hub is uploaded ("/dev/hub/" for now, "/hub/" later).
// SITE_BASE: where the public site is, for links from the hub to the site.
export default defineConfig({
  base: process.env.HUB_BASE || '/',
  trailingSlash: 'always',
  build: { format: 'directory', assets: 'assets' },
  integrations: [brand(), baseLinks({ site: process.env.SITE_BASE || '/' })],
});
