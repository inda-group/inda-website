// Writes sitemap.xml after the build: every page with its live address (https://inda-group.com/…),
// whatever folder the copy is uploaded to. Skips the 404 page, test pages and forwarding pages.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const SITE = 'https://inda-group.com/';
export default function sitemap() {
  return {
    name: 'inda-sitemap',
    hooks: {
      'astro:build:done': ({ dir, pages }) => {
        const out = fileURLToPath(dir);
        const today = new Date().toISOString().slice(0, 10);
        const urls = pages
          .map((p) => p.pathname)
          .filter((p) => !/(^|\/)(404|index-2)\/?$/.test(p) && !p.startsWith('404') && !p.startsWith('card/'))
          .filter((p) => {
            try {
              const html = readFileSync(`${out}${p}index.html`, 'utf8');
              return !/http-equiv="refresh"/i.test(html) && !/name="robots" content="noindex[^"]*" data-always/.test(html);
            } catch { return false; }
          })
          .sort();
        const body = urls.map((p) => `  <url><loc>${SITE}${p}</loc><lastmod>${today}</lastmod></url>`).join('\n');
        writeFileSync(`${out}sitemap.xml`, `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${body}\n</urlset>\n`);
        console.log(`sitemap.xml: ${urls.length} pages`);
      },
    },
  };
}
