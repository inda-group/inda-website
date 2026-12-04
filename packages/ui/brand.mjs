// Astro integration: brand variants of the same site.
//   BRAND unset   → the site as written (blue palette, upright INDA wordmark)
//   BRAND=classic → V1: INDA's colours with the refreshed mark (solid, no gradient) and INDA beside it
//                   (#0078AA, #00AEEF, #A6CE38), applied to the built HTML and CSS.
// Everything else (pages, texts, menus) is identical, so both variants always match.
import { readdirSync, readFileSync, writeFileSync, statSync, copyFileSync } from 'node:fs';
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
          .replace(/rgba\(\s*0\s*,\s*51\s*,\s*255\s*,/g, 'rgba(0,120,170,')
          // bare RGB triples in custom properties (the globe's --g-* colours)
          .replace(/(--g-[a-z-]+:\s*)0\s*,\s*51\s*,\s*255(?=\s*[;}])/g, '$10,120,170')
          .replace(/(--g-[a-z-]+:\s*)107\s*,\s*138\s*,\s*255(?=\s*[;}])/g, '$10,174,239')
          .replace(/(--g-[a-z-]+:\s*)0\s*,\s*240\s*,\s*255(?=\s*[;}])/g, '$10,174,239')
          .replace(/(--g-[a-z-]+:\s*)170\s*,\s*205\s*,\s*255(?=\s*[;}])/g, '$1108,205,242');
};

export default function brand() {
  // V1 is the chosen brand (3 Dec 2026): applied to every build, site and hub. BRAND=none builds the raw source.
  const variant = process.env.BRAND || 'classic';
  return {
    name: 'inda-brand',
    hooks: {
      'astro:build:done': ({ dir }) => {
        if (variant !== 'classic') return;
        const logo = readFileSync(join(here, 'brand', 'classic-logo.svg'), 'utf8').trim();
        const tiles = readFileSync(join(here, 'brand', 'classic-tiles.js'), 'utf8');
        const root = fileURLToPath(dir);
        // favicons and app icons: the INDA mark in V1 colours on white
        for (const f of readdirSync(join(here, 'brand', 'classic-icons'))) {
          copyFileSync(join(here, 'brand', 'classic-icons', f), join(root, f));
        }
        for (const file of walk(root)) {
          if (file.endsWith('.css')) writeFileSync(file, recolour(readFileSync(file, 'utf8')));
          if (!file.endsWith('.html')) continue;
          let html = readFileSync(file, 'utf8');
          // the INDA wordmark logo (header, mobile menu, footer)
          html = html.replace(/<svg[^>]*aria-label="INDA Group"[^>]*>[\s\S]*?<\/svg>/g, logo);
          // Green, as agreed for Classic (logo colours: cyan, green, ink). Before the general recolour:
          //  - service icons: the soft, blurred tile turns green
          //  - hero and product shape grids: the blue cells turn green, cyan stays cyan
          //  - product icons and the transition mark follow the same rule
          //  - footer shape strips: INDA's agreed generator (one green tile in every group of four)
          html = html
            .replace(/(<g class="glyph__c" style="--c:\d"> <g transform="[^"]*" )fill="[^"]*"( filter="url\([^)]*\)" opacity="\.85">[\s\S]*?clip-path="url\(#[^)]*-h\)" )fill="[^"]*"/g, '$1fill="#A6CE38"$2fill="#A6CE38"')
            .replace(/(class="pc__cell[^"]*" style="--k:\d;)--fill:#0033FF/gi, '$1--fill:#A6CE38')
            .replace(/<svg class="glyph glyph--product"[\s\S]*?<\/svg>/g, (g) => g.replace(/fill="#0033FF"/gi, 'fill="#A6CE38"'))
            .replace(/(<script[^>]*>)const \w=\{circle:[\s\S]*?(<\/script>)/g, (m, a, b) => a + tiles + b);
          html = recolour(html);
          writeFileSync(file, html);
        }
      },
    },
  };
}
