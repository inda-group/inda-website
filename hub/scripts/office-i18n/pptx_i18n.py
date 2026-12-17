"""Translate the Hub decks paragraph by paragraph, keeping each run's formatting; then export a PDF with LibreOffice.
  python3 pptx_i18n.py dump              -> pptx_src.json
  python3 pptx_i18n.py de [es fr it sr]  -> hub/public/presentations/<name>_<LANG>.pptx + .pdf + .jpg, text from pptx_<lang>.py"""
import re, sys, json, zipfile, pathlib, importlib, html, subprocess, shutil
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; DIR = ROOT / 'hub/public/presentations'
DECKS = ['INDA_Company_Profile', 'INDA_Capabilities_Banks', 'INDA_Presentation_Template']
PART = re.compile(r'ppt/(slides/slide|notesSlides/notesSlide|slideLayouts/slideLayout|slideMasters/slideMaster)(\d+)\.xml$')
PARA = re.compile(r'<a:p>.*?</a:p>|<a:p .*?</a:p>', re.S)
RUN = re.compile(r'<a:r>.*?</a:r>', re.S)
AT = re.compile(r'(<a:t>)([^<]*)(</a:t>)')
LANG = {'de': 'de-DE', 'es': 'es-ES', 'fr': 'fr-FR', 'it': 'it-IT', 'sr': 'sr-Latn-RS'}

def groups(p):
    out = []
    for m in RUN.finditer(p):
        r = m.group(0); t = ''.join(x[1] for x in AT.findall(r))
        rpr = re.search(r'<a:rPr.*?(?:/>|</a:rPr>)', r, re.S); rpr = rpr.group(0) if rpr else ''
        if out and out[-1]['rpr'] == rpr: out[-1]['text'] += t; out[-1]['runs'].append(m.span())
        else: out.append(dict(text=t, rpr=rpr, runs=[m.span()]))
    return out

def parts(z):
    return sorted([n for n in z.namelist() if PART.match(n)], key=lambda n: (PART.match(n).group(1), int(PART.match(n).group(2))))

def translate_para(p, segs, lang):
    g = groups(p)
    if len(g) == 1 and len(segs) > 1: segs = [''.join(segs)]
    if len(g) != len(segs): raise ValueError(f'{len(g)} != {len(segs)}: {[x["text"] for x in g]}')
    edits = []
    for grp, new in zip(g, segs):
        new_x = html.escape(new, quote=False)
        for k, (a, b) in enumerate(grp['runs']):
            r = p[a:b]
            r = AT.sub(lambda m: m.group(1) + (new_x if k == 0 else '') + m.group(3), r, count=1)
            r = re.sub(r'(<a:rPr[^>]*?\blang=")[^"]*(")', lambda m: m.group(1) + LANG[lang] + m.group(2), r)
            edits.append((a, b, r))
    for a, b, r in sorted(edits, reverse=True): p = p[:a] + r + p[b:]
    return p

def dump():
    seen = {}
    for d in DECKS:
        z = zipfile.ZipFile(DIR / f'{d}.pptx')
        for n in parts(z):
            for m in PARA.finditer(z.read(n).decode()):
                g = groups(m.group(0)); full = ''.join(x['text'] for x in g)
                if full.strip() and full not in seen: seen[full] = dict(doc=d, part=n.split('/')[-1], segs=[x['text'] for x in g])
    json.dump(list(seen.values()), open(HERE / 'pptx_src.json', 'w'), ensure_ascii=False, indent=0)
    print(len(seen), 'paragraphs')

def build(lang):
    tr = importlib.import_module(f'pptx_{lang}'); src = json.load(open(HERE / 'pptx_src.json'))
    index = {''.join(s['segs']): i for i, s in enumerate(src)}
    for d in DECKS:
        zin = zipfile.ZipFile(DIR / f'{d}.pptx'); out = DIR / f'{d}_{lang.upper()}.pptx'
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if PART.match(item.filename):
                    x = data.decode(); res = []; last = 0
                    for m in PARA.finditer(x):
                        p = m.group(0); full = ''.join(g['text'] for g in groups(p)); i = index.get(full)
                        if i is not None and i in tr.T:
                            t = tr.T[i]; p = translate_para(p, t if isinstance(t, list) else [t], lang)
                        res += [x[last:m.start()], p]; last = m.end()
                    res.append(x[last:]); data = ''.join(res).encode()
                elif item.filename == 'docProps/core.xml':
                    data = re.sub(r'(<dc:title>)[^<]*(</dc:title>)', lambda m: m.group(1) + html.escape(tr.TITLE[d]) + m.group(2), data.decode()).encode()
                zout.writestr(item, data)
        tmp = pathlib.Path('/tmp/pptx-pdf'); tmp.mkdir(exist_ok=True)
        subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', str(tmp), str(out)], check=True, capture_output=True)
        shutil.move(tmp / f'{out.stem}.pdf', DIR / f'{out.stem}.pdf')
        subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=85', '-f', '1', '-l', '1', '-scale-to-x', '534', '-scale-to-y', '-1',
                        '-singlefile', str(DIR / f'{out.stem}.pdf'), str(DIR / out.stem)], check=True)
        missing = [''.join(src[i]['segs'])[:28] for i, s in enumerate(src) if s['doc'] == d and i not in tr.T]
        print(out.name, '| kept:', ', '.join(missing) or 'none')

if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    if sys.argv[1] == 'dump': dump()
    else:
        for l in sys.argv[1:]: build(l)
