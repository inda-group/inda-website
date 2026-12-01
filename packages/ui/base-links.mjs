// Astro integration: after the build, put the deploy folder in front of every
// root-relative link (href, src, poster, action) in the generated HTML.
// Pages are written with links from the site root ("/about/"); with base "/dev/"
// they become "/dev/about/", with base "/" nothing changes.
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const walk = (d) => readdirSync(d).flatMap((f) => {
  const p = join(d, f);
  return statSync(p).isDirectory() ? walk(p) : [p];
});

export default function baseLinks(extra = {}) {
  let base = '/';
  return {
    name: 'inda-base-links',
    hooks: {
      'astro:config:done': ({ config }) => { base = config.base.endsWith('/') ? config.base : config.base + '/'; },
      'astro:build:done': ({ dir }) => {
        const root = fileURLToPath(dir);
        for (const file of walk(root).filter((f) => f.endsWith('.html'))) {
          let html = readFileSync(file, 'utf8');
          const out = html.replace(/((?:href|src|poster|action)=")(~\w+\/|\/)(?!\/)/g, (m, a, start, off, s) => {
            // ~name/ → another site's base, e.g. ~site/ from the hub to the public site
            if (start.startsWith('~')) {
              const key = start.slice(1, -1);
              return extra[key] ? a + extra[key] : m;
            }
            if (base === '/' || s.startsWith(base, off + a.length)) return m;
            return a + base;
          });
          if (out !== html) writeFileSync(file, out);
        }
      },
    },
  };
}
