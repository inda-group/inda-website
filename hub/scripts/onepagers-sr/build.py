"""Build the Serbian one-pagers: python3 hub/scripts/onepagers-sr/build.py [name ...]
Output: hub/public/documents/<name>_SR.pdf + .jpg preview."""
import sys, pathlib, subprocess
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import engine
from specs import SPECS, OFFSETS, FOOT
DOCS = engine.ROOT / 'hub/public/documents'

def full_spec(name, L):
    spec = list(SPECS[name]); used = {i for it in spec for i in (it['lines'] if isinstance(it['lines'], list) else [it['lines']])}
    for en, sr, align in FOOT:
        i = next(i for i, l in enumerate(L) if l['text'].strip() == en)
        if i not in used: spec.append(dict(lines=i, sr=sr, align=align))
    missing = [f"{i}: {l['text']}" for i, l in enumerate(L) if i not in {j for it in spec for j in (it['lines'] if isinstance(it['lines'], list) else [it['lines']])}]
    return spec, missing

for name in sys.argv[1:] or SPECS:
    en = DOCS / f'{name}.pdf'; out = DOCS / f'{name}_SR.pdf'
    L = engine.lines(en); spec, missing = full_spec(name, L)
    over = engine.build(en, spec, out, OFFSETS)
    subprocess.run(['pdftoppm', '-jpeg', '-jpegopt', 'quality=85', '-f', '1', '-l', '1', '-scale-to-x', '414', '-scale-to-y', '585',
                    '-singlefile', str(out), str(out)[:-4]], check=True)
    print(name, '| not set:', missing or 'none', '| too wide:', over or 'none')
