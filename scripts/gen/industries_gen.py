# Builds /industries/<slug>/ pages in EN, DE, ES, FR and wires them into menus, the industries
# overview, case pages and the old banks page (now a redirect). Re-runnable.
import re, os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from industries_content import UI, IND, BANKING_CASES, CASE_INDUSTRY

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PAGES = f'{REPO}/site/src/pages'
LANGS = ['en', 'de', 'es', 'fr', 'sr']
QUOTE = {'en': ('What clients say', 'Read the case →'), 'de': ('Was Kunden sagen', 'Zum Projekt →'),
         'es': ('Lo que dicen los clientes', 'Ver el caso →'), 'fr': ('Ce que disent nos clients', 'Lire le cas →'), 'sr': ('Šta kažu klijenti', 'Pročitajte primer →')}
NEWPATH = {d['anchor']: d['slug'] for d in IND}
CARD_ICON = {'product': True}

def P(l): return '' if l == 'en' else f'{l}/'
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)

def facts(l):
    pre = P(l)
    ind = rd(f'{PAGES}/{pre}industries/index.astro')
    names = {a: (t, d) for a, t, d in re.findall(r'<a class="card" id="([^"]+)"[^>]*><span class="card__num">\d+</span><h3>([^<]*)</h3><p>([^<]*)</p>', ind)}
    cta = re.search(r'<section class="cta-band">.*?<h2>([^<]*)</h2><p>([^<]*)</p></div> <a class="btn" href="[^"]*" data-book="call">([^<]*)</a>', ind, re.S).groups()
    more = re.search(r'<span class="card__more">([^<]*)</span>', ind).group(1)
    eyebrow = re.search(r'<p class="eyebrow">([^<]*)</p> <h1>', ind).group(1)
    hdr = rd(f'{REPO}/site/src/partials/header.{l}.html')
    svc = {}
    for href, span in re.findall(r'<a href="/(?:[a-z]{2}/)?(services/[a-z-]+/)"[^>]*>(?:<svg[\s\S]*?</svg>\s*)?(?:<script[\s\S]*?</script>)?<span>([^<]*)</span>', hdr):
        svc.setdefault(href, span)
    prod_idx = rd(f'{PAGES}/{pre}products/index.astro')
    prods = {sl: (n, t) for sl, n, t in re.findall(r'<a class="card" href="/(?:[a-z]{2}/)?products/([a-z-]+)/">[\s\S]*?<h3>([^<]*)</h3><p>([^<]*)</p>', prod_idx)}
    tr = rd(f'{PAGES}/{pre}track-record/index.astro')
    cases = {}
    for art in re.findall(r'<article class="card case case--link">[\s\S]*?</article>', tr):
        m = re.search(r'track-record/([a-z0-9-]+)/', art)
        if m: cases[m.group(1)] = art
    return dict(names=names, cta=cta, more=more, eyebrow=eyebrow, svc=svc, prods=prods, cases=cases)

F = {l: facts(l) for l in LANGS}
for l in LANGS:
    assert len(F[l]['names']) == 8, (l, F[l]['names'].keys())
    assert len(F[l]['cases']) == 6, (l, len(F[l]['cases']))

def name_of(l, slug):
    a = [d['anchor'] for d in IND if d['slug'] == slug][0]
    return F[l]['names'][a][0]

OTHERS_H2 = {'en': 'The same team, seven other industries.', 'de': 'Dasselbe Team, sieben weitere Branchen.',
             'es': 'El mismo equipo, siete sectores más.', 'fr': 'La même équipe, sept autres secteurs.', 'sr': 'Isti tim, još sedam industrija.'}
OTHERS_ALL = {'en': 'Eight industries, one way of working.', 'de': 'Acht Branchen, eine Arbeitsweise.',
              'es': 'Ocho sectores, una forma de trabajar.', 'fr': 'Huit secteurs, une seule façon de travailler.', 'sr': 'Osam industrija, jedan način rada.'}

def others_html(l, slug):
    # photo tiles for the other seven industries + a dark "All industries" tile (thumbs: /media/industries/<slug>-thumb.jpg)
    pre, u = P(l), UI[l]
    items = ''.join(f'<li><a class="ind-tile" href="/{pre}industries/{d["slug"]}/"><span class="ind-tile__img"><img src="/media/industries/{d["slug"]}-thumb.jpg" alt="" loading="lazy" width="640" height="360"></span>'
                    f'<span class="ind-tile__name">{name_of(l, d["slug"])}</span></a></li>' for d in IND if d['slug'] != slug)
    items += (f'<li><a class="ind-tile ind-tile--all" href="/{pre}industries/"><span class="ind-tile__all-sub">{OTHERS_ALL[l]}</span>'
              f'<span class="ind-tile__name">{u["all"].rstrip(" →")}</span></a></li>')
    return (f' <section class="section section--surface ind-others"> <div class="wrap"> <div class="ind-others__head"><p class="eyebrow">{u["others"]}</p><h2>{OTHERS_H2[l]}</h2></div>'
            f' <ul class="ind-others__grid">{items}</ul> </div> </section>')

def cases_html(l, slugs, similar):
    u = UI[l]
    arts = ''.join(F[l]['cases'][c] for c in slugs)
    h = u['proofh_similar'] if similar else u['proofh_direct']
    note = u['note_similar'] if similar else u['note_direct']
    grid = 'grid-3' if len(slugs) in (3, 5, 6) else 'grid-2'
    return (f' <section class="section section--surface" id="cases"> <div class="wrap"> <div class="head-row"> <div><p class="eyebrow">{u["proof"]}</p><h2>{h}</h2></div> <p class="lead">{note}</p> </div> '
            f'<div class="grid {grid} ind-cases">{arts}</div> </div> </section>')

BANKING_TECH = ['Temenos T24/Transact', 'Oracle Banking', 'IN2', 'Temenos Data Hub', 'FCM', 'TPH', 'Temenos SaaS', 'Azure']

def tech_html(l, slug, tech):
    u = UI[l]; tags = ''.join(f'<li>{x}</li>' for x in tech)
    return (f' <section class="section ind-tech"> <div class="wrap ind-tech__grid"> <figure class="ind-tech__photo"><img src="/media/industries/{slug}-detail.jpg" alt="" loading="lazy" width="1200" height="900"></figure>'
            f' <div><p class="eyebrow">{u["tech"]}</p><h2>{u["techh"]}</h2><ul class="tags mt-2">{tags}</ul></div> </div> </section>')

def quotes_tag(l, slug):
    e, c = QUOTE[l]
    return f' <Testimonials industry="{slug}" lang="{l}" eyebrow="{e}" caseLabel="{c}" />'

def card_html(l, k, card, cd):
    u, pre = UI[l], P(l)
    if isinstance(card, tuple):
        sl = card[1]; n, t = F[l]['prods'][sl]
        return (f'<a class="card ind-card ind-card--product" href="/{pre}products/{sl}/"><span class="card__num">{u["product"]}</span>'
                f'<h3>{n}</h3><p>{t}</p><span class="card__more">{F[l]["more"]}</span></a>')
    title = F[l]['svc'].get(card, card)
    return (f'<a class="card ind-card" href="/{pre}{card}"><span class="card__num">{k:02d}</span>'
            f'<h3>{title}</h3><p>{cd[card]}</p><span class="card__more">{F[l]["more"]}</span></a>')

def page(l, d):
    u, pre, t = UI[l], P(l), d[l]
    slug = d['slug']; nm = name_of(l, slug)
    ch = ''.join(f'<li><strong>{a}</strong><span>{b}</span></li>' for a, b in t['ch'])
    n = 0; cards = ''
    for c in d['cards']:
        if not isinstance(c, tuple): n += 1
        cards += card_html(l, n, c, t['cd'])
    tags = ''.join(f'<li>{x}</li>' for x in d['tech'])
    cta_h, cta_p, book = F[l]['cta']
    desc = html.unescape(t['lead']).replace('"', '&quot;')
    title = f'{html.unescape(nm)} — {html.unescape(t["h1"]).rstrip(".")} | INDA Group'.replace('"', '&quot;')
    return f'''---
import Layout from '../../../{'../' if l != 'en' else ''}layouts/Layout.astro';
import Testimonials from '../../../{'../' if l != 'en' else ''}components/Testimonials.astro';
// Generated by gen/industries_gen.py. Photos: Unsplash (see public/media/industries/CREDITS.txt).
---
<Layout lang="{l}" path="industries/{slug}/"
  title={{"{title}"}}
  description={{"{desc}"}}>
 <main> <section class="hero hero--dark ind-hero"> <div class="hero__media" aria-hidden="true"><img src="/media/industries/{slug}-hero.jpg" alt="" loading="eager" width="2000" height="1125"></div> <div class="wrap"> <div class="hero__inner"> <p class="eyebrow"><a href="/{pre}industries/">{F[l]["eyebrow"]}</a> · {nm}</p> <h1>{t["h1"]}</h1> <p class="lead">{t["lead"]}</p> <div class="btn-row"> <a class="btn" href="/{pre}contact/" data-book="call">{book}</a> <a class="btn btn--ghost" href="#help">{u["jump"]}</a> </div> </div> </div> </section>
 <section class="section section--surface"> <div class="wrap split"> <div><p class="eyebrow">{u["dealing"]}</p><h2>{u["obstacles"]}</h2></div> <ul class="ticks">{ch}</ul> </div> </section>
 <section class="section" id="help" style="scroll-margin-top:110px"> <div class="wrap"> <p class="eyebrow">{u["help"]}</p> <h2>{u["helph"]}</h2> <div class="grid grid-2 mt-3">{cards}</div> </div> </section>
{tech_html(l, slug, d["tech"])}
{cases_html(l, d["cases"], d["similar"])}
{quotes_tag(l, slug)}
{others_html(l, slug)}
 <section class="cta-band"> <div class="wrap"> <div><h2>{cta_h}</h2><p>{cta_p}</p></div> <a class="btn" href="/{pre}contact/" data-book="call">{book}</a> </div> </section> </main>
</Layout>
'''

# 1. seven new industry pages
for d in IND[1:]:
    for l in LANGS:
        wr(f'{PAGES}/{P(l)}industries/{d["slug"]}/index.astro', page(l, d))

# 2. banking: the banks page moves to /industries/banking/ with cases, quotes and other industries
for l in LANGS:
    pre = P(l)
    src = f'{PAGES}/{pre}who-we-work-with/banks/index.astro'
    s = rd(src)
    if 'http-equiv="refresh"' in s:   # already converted: start from the generated banking page
        s = rd(f'{PAGES}/{pre}industries/banking/index.astro')
        s = re.sub(r' <section class="section ind-tech">[\s\S]*?(?= <section class="cta-band">)', ' ', s)
        s = re.sub(r' <section class="section section--surface" id="cases">[\s\S]*?(?= <section class="cta-band">)', ' ', s)
        s = s.replace("import Testimonials", "//import Testimonials")
    else:
        wr(f'/tmp/indus-backup/{pre}banks.astro', s)
    s = s.replace(f'path="who-we-work-with/banks/"', f'path="industries/banking/"')
    s = s.replace('/media/hero-banks.jpg', '/media/industries/banking-hero.jpg')
    s = re.sub(r"(import Layout from '[^']*';)\n(//)?import Testimonials from '[^']*';", r'\1', s)
    up = '../../../' + ('../' if l != 'en' else '')
    s = s.replace(f"import Layout from '{up}layouts/Layout.astro';", f"import Layout from '{up}layouts/Layout.astro';\nimport Testimonials from '{up}components/Testimonials.astro';")
    extra = tech_html(l, 'banking', BANKING_TECH) + '\n' + cases_html(l, BANKING_CASES, False) + '\n' + quotes_tag(l, 'banking') + '\n' + others_html(l, 'banking') + '\n'
    s = s.replace(' <section class="cta-band">', extra + ' <section class="cta-band">', 1)
    wr(f'{PAGES}/{pre}industries/banking/index.astro', s)
    # old address: redirect stub
    stub = f'''---
// Moved to /industries/banking/ (Dec 2026). Kept so old links and bookmarks still work.
const to = '../../industries/banking/'; // relative, so it also works under /dev/
---
<!doctype html>
<html lang="{l}"><head><meta charset="utf-8"><meta name="robots" content="noindex"><link rel="canonical" href={{to}}><meta http-equiv="refresh" content={{`0; url=${{to}}`}}><title>INDA Group</title></head>
<body><p><a href={{to}}>{name_of(l, 'banking')}</a></p></body></html>
'''
    wr(src, stub)

# 3. links everywhere: old banks page and #anchors -> new pages
def relink(s):
    s = re.sub(r'/((?:[a-z]{2}/)?)who-we-work-with/banks/', r'/\1industries/banking/', s)
    s = re.sub(r'/((?:[a-z]{2}/)?)industries/#(finance|shipping|retail|pharma|oil-gas|utilities|transport|airlines)"',
               lambda m: f'/{m.group(1)}industries/{NEWPATH[m.group(2)]}/"', s)
    return s
targets = []
for root, _, files in os.walk(f'{REPO}/site/src'):
    for f in files:
        if f.endswith(('.astro', '.html', '.ts', '.js', '.json', '.md')):
            targets.append(os.path.join(root, f))
changed = 0
for f in targets:
    if f.endswith('who-we-work-with/banks/index.astro'): continue
    s = rd(f); s2 = relink(s)
    if s2 != s: wr(f, s2); changed += 1
print('relinked files:', changed)

# 4. industries overview: every card goes to its own page
for l in LANGS:
    f = f'{PAGES}/{P(l)}industries/index.astro'; s = rd(f)
    s = re.sub(r'<a class="card" id="([a-z-]+)"([^>]*) href="[^"]*">',
               lambda m: f'<a class="card" id="{m.group(1)}"{m.group(2)} href="/{P(l)}industries/{NEWPATH[m.group(1)]}/">', s)
    wr(f, s)

# 5. case pages: industry link in the aside ("Services in this project")
for l in LANGS:
    u = UI[l]
    for c, ind in CASE_INDUSTRY.items():
        f = f'{PAGES}/{P(l)}track-record/{c}/index.astro'; s = rd(f)
        s = re.sub(r' <p class="case-body__label case-body__label--ind">[\s\S]*?</ul>', '', s)
        block = (f' <p class="case-body__label case-body__label--ind">{u["industry_label"]}</p> <ul class="case-body__services">'
                 f'<li><a href="/{P(l)}industries/{ind}/">{name_of(l, ind)} →</a></li></ul>')
        s = s.replace(' <p class="case-body__note">', block + ' <p class="case-body__note">', 1)
        wr(f, s)
print('done')
