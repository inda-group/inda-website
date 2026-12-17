"""Translate the Word templates paragraph by paragraph, keeping every run's formatting, the locked parts and the fill-in fields.
  python3 docx_i18n.py dump              -> docx_src.json (English paragraphs, split where the formatting changes)
  python3 docx_i18n.py de [es fr it sr]  -> hub/public/templates/<name>_<LANG>.docx, text from docx_<lang>.py
Run from anywhere; paths are relative to the repo."""
import re, sys, json, zipfile, pathlib, importlib, html
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; TPL = ROOT / 'hub/public/templates'
DOCS = ['INDA_Company_CV', 'INDA_Company_Profile', 'INDA_Consultant_CV', 'INDA_Letter', 'INDA_Memo', 'INDA_Offer_Proposal']
PART = re.compile(r'word/(document|header\d*|footer\d*|footnotes)\.xml$')
RUN = re.compile(r'<w:r(?=[ >])(?:(?!<w:r[ >]).)*?</w:r>', re.S)
WT = re.compile(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)')

def groups(p):
    """runs of a paragraph grouped as the extraction does: consecutive runs with the same rPr; a tab-only run is its own group"""
    out = []
    for m in RUN.finditer(p):
        r = m.group(0); t = ''.join(x[1] for x in WT.findall(r)); tab = '<w:tab/>' in r
        if not (t or tab): continue
        rpr = re.search(r'<w:rPr>.*?</w:rPr>', r, re.S); rpr = rpr.group(0) if rpr else ''
        if out and out[-1]['rpr'] == rpr and not tab: out[-1]['text'] += t; out[-1]['runs'].append(m.span())
        else: out.append(dict(text=t + ('\t' if tab and not t else ''), rpr=rpr, runs=[m.span()], tab=tab and not t))
    return out

def paragraphs(x):
    return list(re.finditer(r'<w:p[ >].*?</w:p>', x, re.S))

def translate_para(p, segs):
    g = groups(p)
    if len(g) == 1 and len(segs) > 1: segs = [''.join(segs)]   # same text, set in one run in this file
    if len(g) != len(segs): raise ValueError(f'segments {len(g)} != {len(segs)}: {[x["text"] for x in g]}')
    edits = []   # (start, end, new_run_xml) on p
    for grp, new in zip(g, segs):
        if grp['tab']: continue
        new_x = html.escape(new, quote=False)
        for k, (a, b) in enumerate(grp['runs']):
            r = p[a:b]; first = [True]
            def sub(m):
                if first[0] and k == 0:
                    first[0] = False; tag = m.group(1)
                    if 'xml:space' not in tag: tag = tag[:-1] + ' xml:space="preserve">'
                    return tag + new_x + m.group(3)
                return m.group(1) + m.group(3)
            edits.append((a, b, WT.sub(sub, r)))
    for a, b, r in sorted(edits, reverse=True): p = p[:a] + r + p[b:]
    return p

def dump():
    seen = {}
    for d in DOCS:
        z = zipfile.ZipFile(TPL / f'{d}.docx')
        for n in z.namelist():
            if not PART.match(n): continue
            for m in paragraphs(z.read(n).decode()):
                g = groups(m.group(0)); full = ''.join(x['text'] for x in g)
                if full.strip() and full not in seen: seen[full] = dict(doc=d, segs=[x['text'] for x in g])
    json.dump(list(seen.values()), open(HERE / 'docx_src.json', 'w'), ensure_ascii=False, indent=0)
    print(len(seen), 'paragraphs')

def build(lang):
    tr = importlib.import_module(f'docx_{lang}'); src = json.load(open(HERE / 'docx_src.json'))
    index = {''.join(s['segs']): i for i, s in enumerate(src)}
    for d in DOCS:
        zin = zipfile.ZipFile(TPL / f'{d}.docx'); out = TPL / f'{d}_{lang.upper()}.docx'
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if PART.match(item.filename):
                    x = data.decode(); parts = []; last = 0
                    for m in paragraphs(x):
                        p = m.group(0); full = ''.join(g['text'] for g in groups(p))
                        i = index.get(full)
                        if i is not None and i in tr.T:
                            t = tr.T[i]; segs = t if isinstance(t, list) else [t]
                            if len(segs) != len(src[i]['segs']): raise ValueError(f'{lang} {i}: {len(segs)} segments, need {len(src[i]["segs"])}')
                            p = translate_para(p, segs)
                        parts.append(x[last:m.start()]); parts.append(p); last = m.end()
                    parts.append(x[last:]); data = ''.join(parts).encode()
                elif item.filename == 'docProps/core.xml':
                    data = re.sub(r'(<dc:title>)[^<]*(</dc:title>)', lambda m: m.group(1) + html.escape(tr.TITLE[d]) + m.group(2), data.decode()).encode()
                    data = re.sub(rb'<dc:language>[^<]*</dc:language>', b'', data)
                elif item.filename == 'word/styles.xml' or item.filename == 'word/settings.xml':
                    data = re.sub(rb'(<w:lang [^>]*w:val=")en-[A-Z]{2}(")', lambda m: m.group(1) + LANG_TAG[lang].encode() + m.group(2), data)
                zout.writestr(item, data)
        missing = [i for i, s in enumerate(src) if s['doc'] == d and i not in tr.T]
        print(out.name, '| kept as in English:', ', '.join(''.join(src[i]['segs'])[:24] for i in missing) or 'none')

LANG_TAG = {'de': 'de-DE', 'es': 'es-ES', 'fr': 'fr-FR', 'it': 'it-IT', 'sr': 'sr-Latn-RS'}
if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    if sys.argv[1] == 'dump': dump()
    else:
        for l in sys.argv[1:]: build(l)
