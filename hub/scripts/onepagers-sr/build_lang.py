"""One-pagers in other languages, from the same specs as Serbian (positions, widths), with the text from i18n/<lang>.py.
Usage (from repo root): python3 hub/scripts/onepagers-sr/build_lang.py de [name ...]
Output: hub/public/documents/<name>_<LANG>.pdf + .jpg preview."""
import sys, pathlib, subprocess, importlib, copy
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import engine
from specs import SPECS, OFFSETS, FOOT
DOCS = engine.ROOT / 'hub/public/documents'
lang = sys.argv[1]; tr = importlib.import_module(f'i18n.{lang}')

def spec_for(name, L):
    out = []
    for k, it in enumerate(SPECS[name]):
        it = copy.deepcopy(it)
        if it['sr'].strip().isdigit() and 'spans' not in it: out.append(it); continue
        t = tr.T[name][k]
        if 'spans' in it: it['spans'] = [(j, s) for (j, _), s in zip(it['spans'], t)]
        else: it['sr'] = t
        it.update(tr.T.get(name + ':opts', {}).get(k, {}))
        out.append(it)
    used = {i for it in out for i in (it['lines'] if isinstance(it['lines'], list) else [it['lines']])}
    foot = {'INFO@INDA-GROUP.COM': 'INFO@INDA-GROUP.COM', '+381 11 2406 864': '+381 11 2406 864',
            'MILOJA ĐAKA 35, 11040 BELGRADE': tr.FOOT['addr'], 'SCAN · INDA-GROUP.COM': tr.FOOT['scan']}
    for en, _, align in FOOT:
        i = next(i for i, l in enumerate(L) if l['text'].strip() == en)
        if i not in used: out.append(dict(lines=i, sr=foot[en], align=align))
    return out

for name in sys.argv[2:] or SPECS:
    en = DOCS / f'{name}.pdf'; out = DOCS / f'{name}_{lang.upper()}.pdf'
    L = engine.lines(en)
    over = engine.build(en, spec_for(name, L), out, OFFSETS)
    subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=85', '-f', '1', '-l', '1', '-scale-to-x', '414', '-scale-to-y', '585',
                    '-singlefile', str(out), str(out)[:-4]], check=True)
    print(name, '| too wide:', over or 'none')
