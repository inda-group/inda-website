// Checks the live build (out/live) for the agent-readiness pieces. Run after build-live:
//   node scripts/test-agentic.mjs        (exits 1 on the first failed check)
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import vm from 'node:vm';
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

// /.well-known: Agent Skills index (v0.2.0) and ARD ai-catalog
const idx = JSON.parse(read('.well-known/agent-skills/index.json'));
check('agent-skills: $schema 0.2.0', idx.$schema === 'https://schemas.agentskills.io/discovery/0.2.0/schema.json');
check('agent-skills: entries complete', idx.skills.length > 0 && idx.skills.every((k) => /^[a-z0-9]+(-[a-z0-9]+)*$/.test(k.name) && k.type === 'skill-md' && k.description && k.url && /^sha256:[0-9a-f]{64}$/.test(k.digest)));
for (const k of idx.skills) {
  const f = readFileSync(join(OUT, k.url));
  check(`agent-skills: ${k.name} digest matches SKILL.md bytes`, k.digest === 'sha256:' + createHash('sha256').update(f).digest('hex'));
  check(`agent-skills: ${k.name} frontmatter name/description match the index`, f.toString().startsWith(`---\nname: ${k.name}\ndescription: ${k.description}\n---\n`) && k.description.length <= 1024);
}
const cat = JSON.parse(read('.well-known/ai-catalog.json'));
check('ai-catalog: specVersion, host, entries', typeof cat.specVersion === 'string' && cat.specVersion && cat.host?.displayName && cat.host?.identifier && cat.entries.length > 0);
check('ai-catalog: entries well formed', cat.entries.every((e) => e.identifier.startsWith('urn:air:inda-group.com:') && e.displayName && /^[a-z]+\/[a-z0-9.+-]+$/.test(e.type) && (('url' in e) !== ('data' in e)) && e.representativeQueries.length >= 2 && e.representativeQueries.length <= 5));
check('ai-catalog: every url exists in the build', cat.entries.every((e) => existsSync(join(OUT, e.url.replace('https://inda-group.com/', '')))));
check('ai-catalog: no MCP server or API advertised', !/mcp|openapi/i.test(JSON.stringify(cat.entries.map((e) => e.type))));
check('.htaccess: CORS on discovery files', /ai-catalog\\\.json\|index\\\.json/.test(ht) && /Access-Control-Allow-Origin "\*"/.test(ht));
check('.htaccess: .json as application/json', /AddType "application\/json; charset=utf-8" \.json/.test(ht));
check('home: <link rel="ai-catalog">', /<link rel="ai-catalog" href="\/\.well-known\/ai-catalog\.json"/.test(html));

// WebMCP: run webmcp.js against a stub document.modelContext
{
  const reg = [];
  const fetched = [];
  const ctx = {
    document: { modelContext: { registerTool: (t, o) => { reg.push([t, o]); return Promise.resolve(); } } },
    navigator: {}, location: { pathname: '/de/services/', origin: 'https://inda-group.com', href: '' },
    AbortController, setTimeout: (f) => f(), addEventListener: () => {}, Promise,
    fetch: (u) => { fetched.push(u); return Promise.resolve({ ok: true, status: 200, text: () => Promise.resolve('# md') }); },
  };
  vm.runInNewContext(read('js/webmcp.js'), ctx);
  const names = reg.map(([t]) => t.name);
  check('webmcp: three tools registered with an AbortSignal', names.join() === 'get_inda_group_overview,get_inda_group_page,open_inda_group_contact_form' && reg.every(([t, o]) => t.description && t.inputSchema?.type === 'object' && typeof t.execute === 'function' && o.signal));
  check('webmcp: read tools marked readOnlyHint', reg.slice(0, 2).every(([t]) => t.annotations?.readOnlyHint === true));
  const page = await reg[1][0].execute({ path: '/services/sap-consulting/' });
  check('webmcp: page tool fetches index.md', fetched.includes('/services/sap-consulting/index.md') && page.markdown === '# md');
  let rejected = false; await reg[1][0].execute({ path: 'https://evil.example/' }).catch(() => { rejected = true; });
  check('webmcp: page tool rejects other origins', rejected);
  const opened = await reg[2][0].execute({});
  check('webmcp: contact tool opens the form in the page language', opened.opened === 'https://inda-group.com/de/contact/#book' && ctx.location.href === opened.opened);
  check('home: loads webmcp.js', /<script src="\/js\/webmcp\.js" defer><\/script>/.test(html));
}

if (failed) { console.error(`\n${failed} check(s) failed`); process.exit(1); }
console.log('\nAll agent-readiness checks passed.');
