// Checks the live build (out/live) for the agent-readiness pieces. Run after build-live:
//   node scripts/test-agentic.mjs        (exits 1 on the first failed check)
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { htmlToMarkdown } from '../packages/ui/markdown.mjs';

const OUT = 'out/live';
let failed = 0;
const check = (name, ok) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}`); if (!ok) failed++; };
const read = (f) => readFileSync(join(OUT, f), 'utf8');

// converter unit checks
check('converter: heading, link, list', htmlToMarkdown('<h2>Hi</h2><p>See <a href="/x/">X</a></p><ul><li>a</li></ul>') === '## Hi\n\nSee [X](https://inda-group.com/x/)\n\n- a');
check('converter: drops svg and scripts', !/svg|alert/.test(htmlToMarkdown('<svg><path/></svg><script>alert(1)</script><p>t</p>')));

// every page has a Markdown twin
const pages = [];
const walk = (d) => readdirSync(d).forEach((f) => { const p = join(d, f); if (statSync(p).isDirectory()) { if (!/^(hub|assets|media)$/.test(f)) walk(p); } else if (f === 'index.html') pages.push(d); });
walk(OUT);
const missing = pages.filter((d) => !existsSync(join(d, 'index.md')) || readFileSync(join(d, 'index.md'), 'utf8').length < 200);
check(`index.md next to all ${pages.length} pages (≥200 chars)`, missing.length === 0);
const home = read('index.md');
check('home index.md starts with description and source', home.startsWith('> ') && home.includes('Source: https://inda-group.com/'));
check('home index.md has the H1', /^# Specialised technology/m.test(home));
check('404.md has ≥20 chars and links llms.txt and sitemap', read('404.md').length > 20 && /llms\.txt/.test(read('404.md')) && /sitemap\.xml/.test(read('404.md')));
check('404.php sends 404 and Markdown for Accept: text/markdown', /http_response_code\(404\)/.test(read('404.php')) && /text\/markdown/.test(read('404.php')));

// .htaccess
const ht = read('.htaccess');
check('.htaccess: ErrorDocument 404 → 404.php', /ErrorDocument 404 \/404\.php/.test(ht));
check('.htaccess: Markdown negotiation rule', /HTTP_ACCEPT\} text\/markdown/.test(ht) && /index\.md \[L\]/.test(ht));
check('.htaccess: Markdown when text/markdown is listed first (HTML as fallback)', /HTTP_ACCEPT\} \^text\/markdown \[NC\]/.test(ht) && /!\^text\/markdown\\s\*;\\s\*q=0/.test(ht));
check('.htaccess: .md served as text/markdown', /AddType "text\/markdown; charset=utf-8" \.md/.test(ht));
check('.htaccess: Vary Accept', /Header merge Vary Accept/.test(ht));
check('.htaccess: Link headers on the home page', /rel="describedby"/.test(ht) && /llms\.txt/.test(ht));
check('.htaccess: portal keeps index.php', /DirectoryIndex index\.html index\.php/.test(ht));

// 404.php content negotiation, run through PHP when it is installed
if (spawnSync('php', ['-v']).status === 0) {
  const neg = (accept) => {
    const r = spawnSync('php', ['-r', `$_SERVER['HTTP_ACCEPT']=${JSON.stringify(accept)}; ob_start(); include 'out/live/404.php'; echo substr(ob_get_clean(), 0, 30);`]);
    return /^# Page not found/.test(r.stdout.toString()) ? 'md' : 'html';
  };
  for (const [accept, want] of [
    ['text/markdown', 'md'],
    ['text/markdown, */*;q=0.1', 'md'],
    ['text/markdown, text/html;q=0.5', 'md'],
    ['text/html;q=0.5, text/markdown', 'md'],
    ['text/html, text/markdown', 'html'],
    ['text/markdown;q=0.2, text/html', 'html'],
    ['text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8', 'html'],
    ['', 'html'],
  ]) check(`404.php: Accept "${accept}" → ${want}`, neg(accept) === want);
} else console.log('skip 404.php negotiation (no php)');

// llms.txt (llmstxt.org): H1, blockquote, H2 sections, when-to-use
const llms = read('llms.txt');
check('llms.txt: H1 + summary blockquote', /^# INDA Group\n\n> /.test(llms));
check('llms.txt: "When to use" section', /^## When to use INDA Group$/m.test(llms));
check('llms.txt: links are absolute and on inda-group.com', [...llms.matchAll(/\]\((https?:[^)]+)\)/g)].every((m) => /^https:\/\/(inda-group\.com|www\.linkedin\.com)\//.test(m[1])));

// robots.txt
const robots = read('robots.txt');
check('robots.txt: Content-Signal', /^Content-Signal: search=yes, ai-input=yes, ai-train=no$/m.test(robots));
check('robots.txt: sitemap', /^Sitemap: https:\/\/inda-group\.com\/sitemap\.xml$/m.test(robots));

// HTML
const html = read('index.html');
check('home: Organization JSON-LD has a description', /"@type":"Organization","name":"INDA Group","description":"[^"]{20,}"/.test(html));
check('home: <link rel="alternate" type="text/markdown">', /<link rel="alternate" type="text\/markdown" href="\/index\.md"/.test(html));
check('contact: WebMCP declarative form', /toolname="contact_inda_group"/.test(read('contact/index.html')));

// Brevo config, when present, must not be reachable from the web
if (existsSync(join(OUT, '_private/brevo-config.php'))) {
  check('_private/ denied to the web', /Require all denied/.test(read('_private/.htaccess')));
  check('brevo-config.php returns an array with api_key', /'api_key' => '[^']+'/.test(read('_private/brevo-config.php')));
}

// Digital business cards
for (const c of JSON.parse(readFileSync('site/src/data/cards.json', 'utf8'))) {
  const v = existsSync(join(OUT, `card/${c.slug}/contact.vcf`)) ? read(`card/${c.slug}/contact.vcf`) : '';
  check(`card ${c.slug}: page noindex + vCard`, /noindex/.test(read(`card/${c.slug}/index.html`)) && /^BEGIN:VCARD\r\nVERSION:3\.0/.test(v) && /END:VCARD/.test(v));
}
check('cards not in the sitemap', !/\/card\//.test(read('sitemap.xml')));
check('contact.php sends a thank-you email', /Thank you for contacting INDA Group/.test(read('contact.php')));

if (failed) { console.error(`\n${failed} check(s) failed`); process.exit(1); }
console.log('\nAll agent-readiness checks passed.');
