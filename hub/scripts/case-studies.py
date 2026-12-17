# Case study PDFs for the Hub, built from the case pages on the site (EN and SR), so text stays in one place.
# Usage (from repo root): python3 hub/scripts/case-studies.py
# Output: hub/public/case-studies/INDA_Case_<Name>_<LANG>.pdf + .jpg preview (first page)
import re, os, html, subprocess, pathlib
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
SITE = ROOT / 'site/src/pages'
OUT = ROOT / 'hub/public/case-studies'
BRAND = ROOT / 'hub/public/brand'
GLASS = ROOT / 'hub/scripts/assets/glass-header.jpg'
FONTS = ROOT / 'hub/scripts/assets/fonts'

import sys
LANGS = sys.argv[1:] or ['en', 'de', 'es', 'fr', 'it', 'sr']
CASES = {
    'private-bank-austria-transact-upgrade': 'Transact_Upgrade_Austria',
    'private-bank-luxembourg-temenos-data-hub': 'Temenos_Data_Hub_Luxembourg',
    'manufacturer-germany-s4hana-conversion': 'S4HANA_Conversion_Germany',
    'temenos-partner-switzerland-team-extension': 'Team_Extension_Switzerland',
}
T = {
    'en': dict(doc='Case study', contact='Want details on a similar project?', cta='Tell us the issue. We will come back with the people.',
               scan='Scan · inda-group.com', addr='Miloja Đaka 35, 11040 Belgrade', services='Services in this project', industry='Industry'),
    'sr': dict(doc='Studija slučaja', contact='Treba vam sličan projekat?', cta='Opišite nam problem. Vratićemo se sa ljudima.',
               scan='Skenirajte · inda-group.com', addr='Miloja Đaka 35, 11040 Beograd', services='Usluge u ovom projektu', industry='Industrija'),
    'de': dict(doc='Fallstudie', contact='Sie planen ein ähnliches Projekt?', cta='Schildern Sie uns die Aufgabe. Wir melden uns mit den passenden Leuten.',
               scan='Scannen · inda-group.com', addr='Miloja Đaka 35, 11040 Belgrad', services='Leistungen in diesem Projekt', industry='Branche'),
    'es': dict(doc='Caso de éxito', contact='¿Busca detalles sobre un proyecto similar?', cta='Cuéntenos el reto. Volveremos con las personas adecuadas.',
               scan='Escanee · inda-group.com', addr='Miloja Đaka 35, 11040 Belgrado', services='Servicios en este proyecto', industry='Sector'),
    'fr': dict(doc='Étude de cas', contact='Un projet similaire en vue ?', cta='Décrivez-nous l’enjeu. Nous revenons vers vous avec les bonnes personnes.',
               scan='Scannez · inda-group.com', addr='Miloja Đaka 35, 11040 Belgrade', services='Services dans ce projet', industry='Secteur'),
    'it': dict(doc='Caso di studio', contact='Avete in mente un progetto simile?', cta='Raccontateci la sfida. Torneremo da voi con le persone giuste.',
               scan='Scansionate · inda-group.com', addr='Miloja Đaka 35, 11040 Belgrado', services='Servizi in questo progetto', industry='Settore'),
}

def parse(path):
    # Case pages use the "case3" layout (since 9 Dec): hero, facts, result, situation, what we did, links.
    s = path.read_text()
    soup = BeautifulSoup(s[s.index('<main>'):], 'html.parser')
    hero = soup.select_one('.case3-hero')
    d = dict(eyebrow=hero.select_one('.eyebrow').get_text(strip=True), title=hero.h1.get_text(strip=True),
             lead=hero.select_one('.lead').get_text(strip=True))
    svg = soup.select_one('.case3-facts svg.rgn'); d['map'] = str(svg) if svg else ''
    d['stats'] = [(x.b.get_text(strip=True), x.span.get_text(strip=True)) for x in soup.select('.case3-result .case3-stat')]
    d['facts'] = [(x.dt.get_text(strip=True), x.dd.get_text(' ', strip=True)) for x in soup.select('.case3-facts__list > div')]
    def block(sel):
        b = soup.select_one(sel)
        head = b.select_one('.case3-split__head')
        steps = [(li.h3.get_text(strip=True), li.p.get_text(strip=True)) for li in b.select('ol.case3-tl > li')]
        body = b.select_one('.case3-split__body')
        paras = [p.get_text(strip=True) for p in body.find_all('p', recursive=False)] if body else []
        return dict(n=head.select_one('.eyebrow').get_text(strip=True), h=head.h2.get_text(strip=True), paras=paras, steps=steps)
    d['res'], d['sit'], d['did'] = block('.case3-result'), block('.case3-situation'), block('.case3-did')
    lists = soup.select('.case3-links .case3-chips')
    d['services'] = [a.get_text(strip=True).rstrip(' →') for a in lists[0].select('a')]
    d['industry'] = [a.get_text(strip=True).rstrip(' →') for a in lists[1].select('a')] if len(lists) > 1 else []
    d['note'] = soup.select_one('.case3-links__note').get_text(strip=True)
    return d

def svgfile(name, fill=None):
    s = (BRAND / name).read_text(); s = s[s.index('<svg'):]
    return s

def qr_svg(url):
    import segno
    import io
    b = io.BytesIO(); segno.make(url, error='m').save(b, kind='svg', scale=1, border=0, dark='#0d0e12', xmldecl=False, svgns=True, nl=False, omitsize=True)
    return b.getvalue().decode()

CSS = '''
@font-face{font-family:"Host Grotesk";font-weight:300;src:url("FONTS/host-grotesk-latin-ext-300-normal.woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Host Grotesk";font-weight:300;src:url("FONTS/host-grotesk-latin-300-normal.woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"Host Grotesk";font-weight:500;src:url("FONTS/host-grotesk-latin-ext-500-normal.woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Host Grotesk";font-weight:500;src:url("FONTS/host-grotesk-latin-500-normal.woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
@font-face{font-family:"IBM Plex Sans";font-weight:400;src:url("FONTS/IBMPlexSans-Regular.woff2")}
@font-face{font-family:"IBM Plex Sans";font-weight:500;src:url("FONTS/IBMPlexSans-Medium.woff2")}
@font-face{font-family:"IBM Plex Mono";font-weight:500;src:url("FONTS/IBMPlexMono-Medium.woff2")}
@page{size:A4;margin:0}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:210mm}
body{font:400 8.4pt/1.48 "IBM Plex Sans";color:#0d0e12;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{width:210mm;height:297mm;position:relative;overflow:hidden;display:flex;flex-direction:column}
.mono{font:500 6.6pt/1.4 "IBM Plex Mono";letter-spacing:.14em;text-transform:uppercase}
.hero{position:relative;height:80mm;color:#fff;padding:12mm 14mm 0 14mm;background:#005e86 url("GLASS") center/cover}
.hero:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,40,60,.55),rgba(0,40,60,0) 70%)}
.hero>*{position:relative;z-index:1}
.top{display:flex;justify-content:space-between;align-items:center}
.top svg{height:6.2mm;width:auto}
.top .mono{opacity:.8}
.hero .grid{display:grid;grid-template-columns:1fr 46mm;gap:8mm;margin-top:9mm;align-items:start}
.hero .eb{color:#bfefff;margin-bottom:3.2mm}
h1{font:300 21pt/1.12 "Host Grotesk";letter-spacing:-.02em;max-width:122mm}
.hero .lead{font-size:9.4pt;line-height:1.5;margin-top:4mm;max-width:118mm;color:#e6f7ff}
.map svg{width:44mm;height:44mm;margin-top:-6mm;color:rgba(255,255,255,.45)}
.map svg .rgn__pin circle{fill:#a6ce38!important}
.facts{display:grid;grid-template-columns:auto 1fr;gap:9mm;padding:4.4mm 14mm 4mm;background:#f2f4f4}
.stats{display:flex;gap:5mm}
.stat b{display:block;font:300 19pt/1 "Host Grotesk";color:#0078aa;letter-spacing:-.02em}
.stat span{display:block;font-size:7pt;color:#565a63;margin-top:1.4mm;max-width:24mm;line-height:1.35}
dl{display:grid;grid-template-columns:1fr 1fr 1fr;gap:2.4mm 6mm;border-left:.3mm solid #cfd6d6;padding-left:8mm}
dt{font:500 6pt/1.3 "IBM Plex Mono";letter-spacing:.12em;text-transform:uppercase;color:#0078aa}
dd{font-size:7.8pt;line-height:1.35;margin-top:.8mm}
.body{display:grid;grid-template-columns:1fr 1fr;gap:3.4mm 9mm;padding:5mm 14mm 4mm;align-items:start}
.blk .n{color:#0078aa}
h2{font:300 13pt/1.2 "Host Grotesk";letter-spacing:-.01em;margin:.6mm 0 2mm}
.blk p{margin-bottom:2mm}
.steps{grid-column:1/-1}
.steps ol{list-style:none;display:grid;grid-template-columns:repeat(4,1fr);gap:4mm;counter-reset:s}
.steps li{border-top:.5mm solid #00aeef;padding-top:2.4mm;counter-increment:s}
.steps li:before{content:"0" counter(s);font:500 6.4pt "IBM Plex Mono";color:#0078aa;letter-spacing:.12em}
.steps h3{font:500 8.4pt/1.3 "IBM Plex Sans";margin:1.2mm 0 1.2mm}
.steps li p{font-size:7.5pt;line-height:1.45;color:#2b2e35}
.result{align-self:start;background:#0d0e12;color:#fff;padding:5mm 6mm;border-left:1.4mm solid #a6ce38}
.result .n{color:#a6ce38}
.side .lab{color:#0078aa;margin:0 0 1.6mm}
.side ul{list-style:none;display:flex;flex-wrap:wrap;gap:1mm 4mm;margin-bottom:2.4mm}
.side li{font-size:7.8pt}.side li+li:before{content:"·";margin-right:4mm;color:#0078aa}
.side .note{font-size:7.3pt;color:#565a63;line-height:1.45}
.foot{background:#0d0e12;color:#fff;padding:4.6mm 14mm 4.6mm;display:grid;grid-template-columns:1fr auto;gap:8mm;align-items:end;margin-top:auto}
.foot .cta{font:300 12pt/1.2 "Host Grotesk";margin-bottom:1mm}
.foot .cta2{font:300 9.6pt/1.3 "Host Grotesk";color:#00aeef;margin-bottom:3.6mm}
.foot .line{display:flex;align-items:center;gap:5mm;color:#a9adb8;white-space:nowrap}.foot .line .mono{font-size:5.9pt;letter-spacing:.1em}
.foot .line svg{height:4.6mm;width:auto}
.qr{text-align:center}
.qr .box{background:#fff;padding:1.6mm;display:inline-block}
.qr svg{width:13mm;height:13mm;display:block}
.qr .mono{color:#a9adb8;margin-top:1.4mm;font-size:5.4pt;white-space:nowrap}
'''

def render(d, lang):
    t = T[lang]; e = html.escape
    logo = svgfile('inda-logo-white.svg')
    sit, did, res = d['sit'], d['did'], d['res']
    steps = ''.join(f'<li><h3>{e(h)}</h3><p>{e(p)}</p></li>' for h, p in did['steps'])
    side = f'<p class="mono lab">{e(t["services"])}</p><ul>' + ''.join(f'<li>{e(x)}</li>' for x in d['services']) + '</ul>'
    if d['industry']: side += f'<p class="mono lab">{e(t["industry"])}</p><ul>' + ''.join(f'<li>{e(x)}</li>' for x in d['industry']) + '</ul>'
    side += f'<p class="note">{e(d["note"])}</p>'
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>INDA — {e(d["title"])}</title><style>{CSS}</style></head><body><div class="page">
<section class="hero"><div class="top">{logo}<span class="mono">{e(t["doc"])}</span></div>
<div class="grid"><div><p class="mono eb">{e(d["eyebrow"])}</p><h1>{e(d["title"])}</h1><p class="lead">{e(d["lead"])}</p></div><div class="map">{d["map"]}</div></div></section>
<section class="facts"><div class="stats">{"".join(f"<div class='stat'><b>{e(a)}</b><span>{e(b)}</span></div>" for a, b in d["stats"])}</div>
<dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in d["facts"])}</dl></section>
<section class="body">
<div class="blk"><p class="mono n">01</p><h2>{e(sit["h"])}</h2>{"".join(f"<p>{e(p)}</p>" for p in sit["paras"])}</div>
<div class="blk result"><p class="mono n">02</p><h2>{e(res["h"])}</h2>{"".join(f"<p>{e(p)}</p>" for p in res["paras"])}</div>
<div class="blk steps"><p class="mono n">03</p><h2>{e(did["h"])}</h2><ol>{steps}</ol></div>
<div class="side" style="grid-column:1/-1;border-top:.2mm solid #dfe4e4;padding-top:3mm">{side}</div>
</section>
<section class="foot"><div><p class="cta">{e(t["contact"])}</p><p class="cta2">{e(t["cta"])}</p>
<div class="line">{logo}<span class="mono">info@inda-group.com</span><span class="mono">+381 11 2406 864</span><span class="mono">{e(t["addr"])}</span></div></div>
<div class="qr"><div class="box">{qr_svg("https://inda-group.com/" + ("" if lang == "en" else lang + "/") + "track-record/")}</div><p class="mono">{e(t["scan"])}</p></div></section>
</div></body></html>'''.replace('GLASS', GLASS.as_uri()).replace('FONTS/', FONTS.as_uri() + '/')

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = pathlib.Path('/tmp/inda-cases'); tmp.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page()
        for slug, name in CASES.items():
            for lang in LANGS:
                src = SITE / ('' if lang == 'en' else lang + '/') / 'track-record' / slug / 'index.astro'
                d = parse(src); h = tmp / f'{name}_{lang}.html'; h.write_text(render(d, lang))
                pg.goto(h.as_uri()); pg.wait_for_timeout(300)
                over = pg.evaluate('document.querySelector(".page").scrollHeight > document.querySelector(".page").clientHeight || [...document.querySelectorAll(".body")].some(x=>x.scrollHeight>x.clientHeight)')
                out = OUT / f'INDA_Case_{name}_{lang.upper()}.pdf'
                pg.pdf(path=str(out), format='A4', print_background=True, prefer_css_page_size=True)
                subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=85', '-f', '1', '-l', '1', '-scale-to-x', '414', '-scale-to-y', '585', '-singlefile', str(out), str(out)[:-4]], check=True)
                print(out.name, 'OVERFLOW' if over else 'ok')
        b.close()

if __name__ == '__main__':
    main()
