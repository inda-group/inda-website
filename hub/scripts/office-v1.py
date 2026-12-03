# Bring INDA's Word and PowerPoint files to the V1 brand: V2 colours in the XML -> V1, the gradient logo image ->
# the V1 logo, the blue tile strip -> the V1 strip. Usage (from hub/): python3 scripts/office-v1.py file.docx|pptx ...
import re, sys, os, zipfile, io, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v1images
from PIL import Image
COLOURS = {'0033FF': '0078AA', '0A52FF': '0078AA', '0A3DFF': '0078AA', '0029CC': '005E86', '00F0FF': '00AEEF', '00D8FF': '00AEEF',
           '00C8FF': '00AEEF', '1E5BFF': '0093CF', '3D7BFF': '33BDEB', '6FA0FF': '6CCDF2', 'A6FF00': 'A6CE38', 'F0EEE9': 'F2F4F4',
           'DAD7D0': 'DCE1E1', 'E9EDF7': 'EEF1F2', 'E8EDFF': 'E5F6FD', 'D3D9EC': 'D8DEE1'}
HEX = re.compile(r'(?<![0-9A-Fa-f])(' + '|'.join(COLOURS) + r')(?![0-9A-Fa-f])', re.I)
LOGO = 'public/brand/inda-logo-colour.png'
LOGO_DARK = 'public/brand/inda-logo-white.png'
SH = {'circle': '<circle cx="85" cy="85" r="85"/>', 'solid': '<rect width="170" height="170"/>', 'quarter': '<circle cx="0" cy="170" r="170"/>',
      'arch': '<path d="M0 85C0 38.06 38.06 0 85 0C131.94 0 170 38.06 170 85V170H0Z"/>', 'slant': '<path d="M105.4 0H170L64.6 170H0Z"/>'}
DC, CY, GR, OB, LG = '#0078AA', '#00AEEF', '#A6CE38', '#0D0E12', '#F2F4F4'
STRIP = [('circle', DC), ('slant', OB), ('arch', CY), ('quarter', GR), ('circle', OB), ('slant', DC), ('solid', LG), ('arch', GR),
         ('arch', LG), ('slant', OB), ('circle', DC), ('quarter', GR), ('slant', DC), ('circle', CY), ('arch', GR), ('circle', OB)]
def strip_png(w, h):
    n = max(1, round(w / h)); size = w / n; out = ''
    for i in range(n):
        shp, fill = STRIP[i % len(STRIP)]
        out += f'<svg x="{i*size}" y="0" width="{size}" height="{h}" viewBox="0 0 170 170" preserveAspectRatio="none" overflow="hidden"><g fill="{fill}">{SH[shp]}</g></svg>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{out}</svg>'
    return subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h)], input=svg.encode(), capture_output=True, check=True).stdout
def classify(data):
    try: im = Image.open(io.BytesIO(data))
    except Exception: return None
    w, h = im.size; a = np.asarray(im.convert('RGBA').resize((120, max(1, round(120 * h / w)))), np.float32)
    vis = a[..., 3] > 128; r, g, b = a[..., 0][vis], a[..., 1][vis], a[..., 2][vis]
    if not vis.any(): return None
    blue = ((b > 150) & (r < 70) & (g < 110)).mean()
    if 4.8 < w / h < 5.6 and blue > .005:                 # the INDA logo (mark + wordmark), 2400 x 457
        white = ((r > 230) & (g > 230) & (b > 230)).mean()
        return 'logo-dark' if white > .3 else 'logo'
    if w / h >= 10 and blue > .05: return 'strip'
    return None
def resized(path, size):
    im = Image.open(path).convert('RGBA').resize(size, Image.LANCZOS); buf = io.BytesIO(); im.save(buf, 'PNG'); return buf.getvalue()
for path in sys.argv[1:]:
    zin = zipfile.ZipFile(path); out = io.BytesIO(); zout = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED); log = []
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename.endswith('.xml') or item.filename.endswith('.rels'):
            text = data.decode('utf-8'); new = HEX.sub(lambda m: COLOURS[m.group(1).upper()], text)
            if new != text: log.append('colours ' + item.filename); data = new.encode('utf-8')
        elif '/media/' in item.filename:
            kind = classify(data)
            if kind == 'strip':
                w, h = Image.open(io.BytesIO(data)).size; data = strip_png(w, h); log.append('strip ' + item.filename)
            else:
                try: im = Image.open(io.BytesIO(data)); im.load()
                except Exception: im = None
                if im is not None:
                    new_im, k = v1images.convert(im)
                    if new_im is not None:
                        buf = io.BytesIO(); fmt = 'JPEG' if item.filename.lower().endswith(('.jpg', '.jpeg')) else 'PNG'
                        (new_im.convert('RGB') if fmt == 'JPEG' else new_im).save(buf, fmt, **({'quality': 90} if fmt == 'JPEG' else {}))
                        data = buf.getvalue(); log.append(k + ' ' + item.filename)
        zout.writestr(item, data)
    zout.close(); open(path, 'wb').write(out.getvalue())
    import collections; print(path, '|', dict(collections.Counter(l.split(' ')[0] for l in log)))
