// Astro integration: brand variants of the same site.
//   BRAND unset   → the site as written (blue palette, upright INDA wordmark)
//   BRAND=classic → INDA's current logo (mark + "inda group") and colours
//                   (#0078AA, #00AEEF, #A6CE38), applied to the built HTML and CSS.
// Everything else (pages, texts, menus) is identical, so both variants always match.
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const walk = (d) => readdirSync(d).flatMap((f) => { const p = join(d, f); return statSync(p).isDirectory() ? walk(p) : [p]; });

// blue palette → INDA classic palette
const COLOURS = [
  ['0033ff', '0078aa'], ['03f', '0078aa'], ['0a52ff', '0078aa'], ['0a3dff', '0078aa'], ['0029cc', '005e86'],
  ['00f0ff', '00aeef'], ['00d8ff', '00aeef'], ['00c8ff', '00aeef'], ['00e0ff', '00aeef'], ['00b8ff', '00aeef'], ['00a8ff', '00aeef'], ['6b8aff', '00aeef'],
  ['1e5bff', '0093cf'], ['3d7bff', '33bdeb'], ['6fa0ff', '6ccdf2'], ['aebdf2', 'a9ddf2'],
  ['a6ff00', 'a6ce38'],
  ['f0eee9', 'f2f4f4'], ['dad7d0', 'dce1e1'], ['e9edf7', 'eef1f2'], ['e8edff', 'e5f6fd'], ['d3d9ec', 'd8dee1'],
];
const recolour = (s) => {
  for (const [a, b] of COLOURS) s = s.replace(new RegExp(`#${a}(?![0-9a-f])|#${a}(?=[0-9a-f]{2}(?![0-9a-f]))`, 'gi'), `#${b}`);
  return s.replace(/rgba\(\s*240\s*,\s*238\s*,\s*233\s*,/g, 'rgba(242,244,244,')
          .replace(/rgba\(\s*0\s*,\s*51\s*,\s*255\s*,/g, 'rgba(0,120,170,');
};

export default function brand() {
  const variant = process.env.BRAND || '';
  return {
    name: 'inda-brand',
    hooks: {
      'astro:build:done': ({ dir }) => {
        if (variant !== 'classic') return;
        const logo = readFileSync(join(here, 'brand', 'classic-logo.svg'), 'utf8').trim();
        const root = fileURLToPath(dir);
        for (const file of walk(root)) {
          if (file.endsWith('.css')) writeFileSync(file, recolour(readFileSync(file, 'utf8')));
          if (!file.endsWith('.html')) continue;
          let html = readFileSync(file, 'utf8');
          // the INDA wordmark logo (header, mobile menu, footer)
          html = html.replace(/<svg[^>]*aria-label="INDA Group"[^>]*>[\s\S]*?<\/svg>/g, logo);
          // INDA's logo has three colours (blue, cyan, green). The shape grids carry blue and cyan
          // already, so in Classic their cyan cells take the green: hero grids, product marks.
          html = html.replace(/--fill:#00F0FF/gi, '--fill:#A6CE38')
                     .replace(/(<svg class="glyph glyph--product"[\s\S]*?<\/svg>)/g, (g) => g.replace(/fill="#00F0FF"/gi, 'fill="#A6CE38"'))
                     .replace(/(<b class="pt__mark">[\s\S]*?<\/b>)/, (g) => g.replace(/fill="#00F0FF"/gi, 'fill="#A6CE38"'));
          html = recolour(html);
          writeFileSync(file, html);
        }
      },
    },
  };
}
