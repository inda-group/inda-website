// Markdown for agents: after the build, writes index.md next to every index.html.
// The live .htaccess serves it for requests with "Accept: text/markdown" (and Vary: Accept),
// browsers keep getting HTML. No dependencies: the site's own markup is simple and known.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const SITE = 'https://inda-group.com/';
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', ndash: '–', mdash: '—', rarr: '→', larr: '←', middot: '·', hellip: '…', rsquo: '’', lsquo: '‘', rdquo: '”', ldquo: '“' };
const decode = (s) =>
  s.replace(/&(#x?[0-9a-f]+|\w+);/gi, (m, e) =>
    e[0] === '#' ? String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : +e.slice(1)) : ENT[e.toLowerCase()] ?? m);

const abs = (href, page) => {
  if (!href || /^(mailto:|tel:|https?:)/i.test(href)) return href;
  if (href.startsWith('#')) return SITE + page + href;
  return SITE + href.replace(/^\/+/, '');
};

export function htmlToMarkdown(html, page = '') {
  let s = html;
  // drop what is not content
  s = s.replace(/<(script|style|svg|noscript|template|form|button|select|video|picture|iframe)\b[\s\S]*?<\/\1>/gi, '');
  s = s.replace(/<(nav|aside)\b[^>]*aria-hidden="true"[\s\S]*?<\/\1>/gi, '');
  s = s.replace(/<[^>]+aria-hidden="true"[^>]*>[\s\S]*?<\/(span|li|div|p)>/gi, '');
  s = s.replace(/<!--[\s\S]*?-->/g, '');
  // inline
  s = s.replace(/<a\b[^>]*href="([^"]*)"[^>]*>([\s\S]*?)<\/a>/gi, (m, h, t) => {
    const text = t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
    return text ? `[${text}](${abs(decode(h), page)})` : '';
  });
  s = s.replace(/<(b|strong)\b[^>]*>([\s\S]*?)<\/\1>/gi, (m, t, x) => (x.trim() ? `**${x.trim()}**` : ''));
  s = s.replace(/<(i|em)\b[^>]*>([\s\S]*?)<\/\1>/gi, (m, t, x) => (x.trim() ? `*${x.trim()}*` : ''));
  s = s.replace(/<img\b[^>]*alt="([^"]+)"[^>]*>/gi, '');
  s = s.replace(/<br\s*\/?>/gi, '\n');
  // blocks
  s = s.replace(/<h([1-6])\b[^>]*>([\s\S]*?)<\/h\1>/gi, (m, n, t) => `\n\n${'#'.repeat(+n)} ${t.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim()}\n\n`);
  s = s.replace(/<li\b[^>]*>([\s\S]*?)<\/li>/gi, (m, t) => `\n- ${t.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim()}`);
  s = s.replace(/<(dt)\b[^>]*>([\s\S]*?)<\/dt>/gi, (m, t, x) => `\n- **${x.replace(/<[^>]+>/g, '').trim()}:** `);
  s = s.replace(/<dd\b[^>]*>([\s\S]*?)<\/dd>/gi, (m, x) => x.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim());
  s = s.replace(/<(p|blockquote|figcaption|tr)\b[^>]*>([\s\S]*?)<\/\1>/gi, (m, t, x) => `\n\n${x.replace(/<[^>]+>/g, ' ').replace(/[ \t]+/g, ' ').trim()}\n\n`);
  s = s.replace(/<\/(div|section|article|ul|ol|dl|table|header|footer)>/gi, '\n');
  s = s.replace(/<[^>]+>/g, ' ');
  s = decode(s);
  s = s.split('\n').map((l) => l.replace(/[ \t]+/g, ' ').trim()).join('\n');
  s = s.split('\n').filter((l) => l !== '-' && l !== '**').join('\n');
  s = s.replace(/\n{3,}/g, '\n\n').trim();
  return s;
}

export function pageMarkdown(html, page) {
  const title = decode((html.match(/<title>([\s\S]*?)<\/title>/i) || [])[1] || '').trim();
  const desc = decode((html.match(/<meta name="description" content="([^"]*)"/i) || [])[1] || '').trim();
  const main = (html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i) || [])[1] || '';
  let body = htmlToMarkdown(main, page);
  if (!/^# /m.test(body) && title) body = `# ${title}\n\n${body}`;
  const head = [desc && `> ${desc}`, `Source: ${SITE}${page}`].filter(Boolean).join('\n\n');
  return `${head}\n\n${body}\n\n---\n\nINDA Group · ${SITE} · Site guide for agents: ${SITE}llms.txt · All pages: ${SITE}sitemap.xml\n`;
}

export default function markdown() {
  return {
    name: 'inda-markdown',
    hooks: {
      'astro:build:done': ({ dir, pages }) => {
        const out = fileURLToPath(dir);
        let n = 0;
        for (const { pathname } of pages) {
          const f = `${out}${pathname}index.html`;
          if (!existsSync(f)) continue;
          writeFileSync(`${out}${pathname}index.md`, pageMarkdown(readFileSync(f, 'utf8'), pathname));
          n++;
        }
        if (existsSync(`${out}404.html`)) {
          writeFileSync(`${out}404.md`, `# Page not found (404)\n\nThere is no page at this address on inda-group.com. It may have moved when the site was renewed in December 2026.\n\n- Home: ${SITE}\n- Site guide for agents: ${SITE}llms.txt\n- All pages: ${SITE}sitemap.xml\n- Contact: ${SITE}contact/\n`);
        }
        console.log(`markdown: ${n} pages`);
      },
    },
  };
}
