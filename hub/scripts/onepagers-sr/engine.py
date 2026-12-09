"""Serbian one-pagers from the English PDFs, without a rebuild.

1. strip every text object (BT ... ET) from the English page: artwork, photos, tiles, logo and QR stay as vectors
2. set the Serbian text as live text (Chrome, same fonts) at the positions of the English lines, read with pdfplumber
3. lay the text page over the stripped page (pikepdf)

A spec per document maps English line numbers (see `python3 engine.py lines <pdf>`) to Serbian text.
"""
import sys, html, pathlib, subprocess, pdfplumber, pikepdf
from fontTools.ttLib import TTFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
FONTS = ROOT / 'hub/scripts/assets/fonts'
FACES = {  # pdf font name fragment -> (css family, weight, woff2)
    'HostGroteskLight-Light': ('Host Grotesk', 300, 'HostGrotesk-Light.ttf'),
    'HostGroteskLight-Medium': ('Host Grotesk', 500, 'HostGrotesk-Medium.ttf'),
    'IBMPlexSans-Regular': ('IBM Plex Sans', 400, 'IBMPlexSans-Regular.woff2'),
    'IBMPlexSans-Medium': ('IBM Plex Sans', 500, 'IBMPlexSans-Medium.woff2'),
    'IBMPlexMono-Medium': ('IBM Plex Mono', 500, 'IBMPlexMono-Medium.woff2'),
    'IBM Plex Mono Medium': ('IBM Plex Mono', 500, 'IBMPlexMono-Medium.woff2'),
    'IBM Plex Sans Regular': ('IBM Plex Sans', 400, 'IBMPlexSans-Regular.woff2'),
    'Host Grotesk Light Medium': ('Host Grotesk', 500, 'HostGrotesk-Medium.ttf'),
    'Host Grotesk Light Light': ('Host Grotesk', 300, 'HostGrotesk-Light.ttf'),
}
def face(fontname):
    for k, v in FACES.items():
        if k in fontname: return v
    raise KeyError(fontname)

# ---------- 1. read lines ----------
def lines(pdf_path):
    pg = pdfplumber.open(pdf_path).pages[0]
    chars = sorted([c for c in pg.chars if c['text'].strip() or c['text'] == ' '], key=lambda c: (round(c['top'], 0), c['x0']))
    out = []
    for c in chars:
        key = (c['fontname'], round(c['size'], 2), tuple(round(v, 3) for v in (c.get('non_stroking_color') or ())))
        L = out[-1] if out else None
        if L and L['key'] == key and abs(L['top'] - c['top']) < 1 and c['x0'] - L['x1'] < c['size'] * 1.2:
            L['text'] += c['text']; L['x1'] = c['x1']; L['adv'].append(c['adv'] if 'adv' in c else c['x1'] - c['x0'])
        else:
            out.append(dict(key=key, font=c['fontname'], size=c['size'], color=key[2], top=c['top'], bottom=c['bottom'],
                            x0=c['x0'], x1=c['x1'], text=c['text'], adv=[c['x1'] - c['x0']]))
    return out

# natural width of a string in a font, to work out the letter-spacing the English line used
_tt = {}
def natural(text, fontname, size):
    fam, w, f = face(fontname)
    if f not in _tt:
        t = TTFont(str(FONTS / f)); _tt[f] = (t.getBestCmap(), t['hmtx'].metrics, t['head'].unitsPerEm)
    cmap, hmtx, upm = _tt[f]
    return sum(hmtx[cmap.get(ord(ch), cmap.get(ord('?')))][0] for ch in text) * size / upm

def style_tracking(lines_):
    """median letter-spacing per (font, size), from lines long enough to measure"""
    from statistics import median
    by = {}
    for L in lines_:
        if len(L['text']) >= 6: by.setdefault((face(L['font']), round(L['size'], 1)), []).append(tracking(L))
    return {k: round(median(v), 3) for k, v in by.items()}

def tracking(L):
    n = len(L['text'])
    if n < 2: return 0.0
    # pdfplumber x1 of the last glyph excludes its trailing letter-spacing
    return ((L['x1'] - L['x0']) - natural(L['text'], L['font'], L['size'])) / (n - 1)

# ---------- 2. overlay html ----------
def rgb(c):
    if len(c) == 3: return 'rgb(%d,%d,%d)' % tuple(round(v * 255) for v in c)
    if len(c) == 1: return 'rgb(%d,%d,%d)' % ((round(c[0] * 255),) * 3)
    if len(c) == 4:
        C, M, Y, K = c; return 'rgb(%d,%d,%d)' % tuple(round(255 * (1 - v) * (1 - K)) for v in (C, M, Y))
    return '#000'

def overlay_html(L, spec, offsets):
    TR = style_tracking(L)
    css = ''.join(f"@font-face{{font-family:'{fam}';font-weight:{w};src:url('{(FONTS / f).as_uri()}')}}"
                  for fam, w, f in {face(x['font']) for x in L})
    divs = []
    for item in spec:
        idx = item['lines'] if isinstance(item['lines'], (list, tuple)) else [item['lines']]
        first = L[idx[0]]
        if 'style_from' in item:
            src = L[item['style_from']]; first = dict(first, font=src['font'], size=src['size'], color=src['color'])
        fam, w, _ = face(first['font']); s = item.get('size', first['size'])
        multi = len(idx) > 1 and 'spans' not in item   # spans: several colours on one line
        pitch = (L[idx[1]]['top'] - first['top']) if multi else item.get('pitch', s * 1.3)
        ls = item.get('ls', TR.get((face(first['font']), round(s, 1)), round(tracking(first), 3)))
        x0 = min(L[i]['x0'] for i in idx); x1 = max(L[i]['x1'] for i in idx)
        width = item.get('width', (x1 - x0) * 1.05 if multi else None)
        align = item.get('align', 'left')
        top = first['top'] + (first['size'] - s) * 0.8 + offsets.get(fam, 0) * s - (pitch - s) / 2
        style = [f"font-family:'{fam}'", f'font-weight:{w}', f'font-size:{s:.3f}pt', f'line-height:{pitch:.3f}pt',
                 f'letter-spacing:{ls:.3f}pt', f'color:{rgb(first["color"])}', f'top:{top:.3f}pt']
        if align == 'right': style += [f'right:{595.276 - x1:.3f}pt', 'text-align:right', 'white-space:nowrap']
        elif align == 'center':
            cx = (first['x0'] + first['x1']) / 2; half = min(cx, 595.276 - cx) - 1
            style += [f'left:{cx - half:.3f}pt', f'width:{2 * half:.3f}pt', 'text-align:center', 'white-space:nowrap']
        else:
            style.append(f'left:{x0:.3f}pt')
            style.append(f'width:{width:.3f}pt' if width else 'white-space:nowrap')
        if 'max' in item: limit = item['max']
        elif align == 'left' and not width:
            right = [o['x0'] for k, o in enumerate(L) if k not in idx and abs(o['top'] - first['top']) < 4 and o['x0'] > first['x1'] - 1]
            limit = (min(right) - 6) if right else (470 if 'spans' in item else 549)  # 470: left of the QR code; 549: card edge
        else: limit = 595
        below = [o['top'] for k, o in enumerate(L) if k not in idx and o['top'] > L[idx[-1]]['top'] + 1
                 and o['x0'] < x0 + (width or (x1 - x0)) and o['x1'] > x0]
        maxh = (min(below) - first['top'] - 1) if (below and width) else 9999
        if 'spans' in item:
            body = ''.join(f'<span style="color:{rgb(L[j]["color"])}">{html.escape(t)}</span>' for j, t in item['spans'])
        else: body = html.escape(item['sr'])
        divs.append(f'<div data-i="{idx[0]}" data-max="{limit:.2f}" data-maxh="{maxh:.2f}" style="{";".join(style)}">{body}</div>')
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>{css}
@page{{size:595.276pt 841.89pt;margin:0}}html,body{{margin:0;width:595.276pt;height:841.89pt;background:transparent;overflow:hidden;position:relative}}
div{{position:absolute;font-kerning:normal;text-rendering:geometricPrecision}}*{{-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style></head><body>{"".join(divs)}</body></html>'''

# ---------- 3. strip text and merge ----------
COLOUR_OPS = {'rg', 'RG', 'g', 'G', 'k', 'K', 'cs', 'CS', 'sc', 'SC', 'scn', 'SCN', 'gs'}

def strip_text(pdf):
    def clean(stream_owner):
        ops = pikepdf.parse_content_stream(stream_owner)
        keep, intext = [], False
        for operands, op in ops:
            o = str(op)
            if o == 'BT': intext = True; continue
            if o == 'ET': intext = False; continue
            # colours set inside a text object stay in force after it, and later shapes rely on them
            if not intext or o in COLOUR_OPS: keep.append((operands, op))
        return pikepdf.unparse_content_stream(keep)
    for page in pdf.pages:
        page.contents_coalesce()
        page.Contents.write(clean(page))
        res = page.Resources
        for name, xo in (res.get('/XObject') or {}).items():
            if xo.get('/Subtype') == '/Form': xo.write(clean(xo))

def render(html_text, out_pdf, tmpdir='/tmp/inda-sr'):
    from playwright.sync_api import sync_playwright
    t = pathlib.Path(tmpdir); t.mkdir(exist_ok=True); h = t / (pathlib.Path(out_pdf).stem + '.html'); h.write_text(html_text)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 794, 'height': 1123}); pg.goto(h.as_uri()); pg.wait_for_timeout(400)
        over = pg.evaluate('''[...document.querySelectorAll("div")].filter(d => {
            const r = document.createRange(); r.selectNodeContents(d); const right = r.getBoundingClientRect().right * 0.75;
            return (d.style.width && d.scrollWidth > d.clientWidth + 1) || right > +d.dataset.max || d.getBoundingClientRect().height * 0.75 > +d.dataset.maxh; }).map(d => d.dataset.i + ':' + d.textContent.slice(0, 30))''')
        pg.pdf(path=str(out_pdf), format='A4', prefer_css_page_size=True, print_background=False)
        b.close()
    return over

def build(en_pdf, spec, out_pdf, offsets):
    L = lines(en_pdf)
    text_pdf = pathlib.Path('/tmp/inda-sr') / (pathlib.Path(out_pdf).stem + '-text.pdf')
    pathlib.Path('/tmp/inda-sr').mkdir(exist_ok=True)
    over = render(overlay_html(L, spec, offsets), text_pdf)
    base = pikepdf.open(en_pdf)
    strip_text(base)
    with pikepdf.open(text_pdf) as t:
        base.pages[0].add_overlay(t.pages[0])
    base.save(out_pdf)
    return over

if __name__ == '__main__' and sys.argv[1] == 'lines':
    for i, L in enumerate(lines(sys.argv[2])):
        print(f"{i:3d} x{L['x0']:6.1f}-{L['x1']:6.1f} y{L['top']:6.1f} {L['font'].split('+')[-1][:22]:22s} {L['size']:5.2f} ls{tracking(L):+.2f} | {L['text']}")
