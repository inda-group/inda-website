# Recolour the one-pager PDFs (made in the blue V2 style) to the V1 brand, in place of a rebuild:
#  - fill/stroke colours: blue -> Deep Cyan, cyan -> INDA Cyan, warm greys -> cool Light Grey
#  - logo: the three gradient strokes become flat INDA Cyan / white / INDA Green (the logos sit on dark grounds)
#  - the blue reeded-glass header image is replaced by the cyan glass of the call backgrounds
# Text stays live, vectors stay vectors. Usage (from hub/): python3 scripts/onepagers-v1.py in.pdf out.pdf
import re, sys, os, io, zlib, numpy as np, pikepdf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v1images
from PIL import Image
V2 = {(0, .2, 1): (0, .4706, .6667), (.0392, .3216, 1): (0, .4706, .6667), (0, .9412, 1): (0, .6824, .9373),
      (0, .8471, 1): (0, .6824, .9373), (.9412, .9333, .9137): (.949, .9569, .9569), (.9333, .9451, 1): (.898, .9647, .9922),
      (.8353, .8235, .7922): (.8627, .8824, .8824), (.651, 1, 0): (.651, .8078, .2196)}
def near(c):
    for k, v in V2.items():
        if max(abs(a - b) for a, b in zip(c, k)) < .02: return v
    return None
NUM = rb'(-?\d*\.?\d+)'
TRIPLE = re.compile(NUM + rb'\s+' + NUM + rb'\s+' + NUM + rb'(\s+(?:rg|RG|sc|SC|scn|SCN)\b)')
def fmt(x): return (('%.4f' % x).rstrip('0').rstrip('.') or '0').encode()
def recolour_stream(data):
    def sub(m):
        c = tuple(float(m.group(i)) for i in (1, 2, 3)); v = near(c)
        return m.group(0) if v is None else b' '.join(fmt(x) for x in v) + m.group(4)
    return TRIPLE.sub(sub, data)
LOGO = {(0, 150, 190, 150): (0, .6824, .9373), (268, 1, 268, 301): (1, 1, 1), (347, 114, 478, 114): (.651, .8078, .2196)}
def glass_image(w, h, tone='bright'):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); rib = max(8, round(w / 54))
    u = (xx % rib) / rib; lens = xx - (u - .5) * rib * .9; shade = (1 + .38 * np.cos(u * np.pi * 2))[..., None]
    rgb = lambda s: np.array([int(s[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
    SPEC = {'bright': ('#005E86', [(.80, .25, .20, '#00AEEF', .95), (.25, .90, .25, '#004A6A', .8), (.58, .75, .18, '#33BDEB', .7), (.97, .95, .10, '#A6CE38', .3)]),
            'mid': ('#06283A', [(.82, .30, .20, '#0078AA', .9), (.62, .80, .16, '#00AEEF', .55), (.20, .85, .22, '#004A6A', .6), (.97, .95, .09, '#A6CE38', .25)]),
            'dark': ('#0D0E12', [(.84, .28, .18, '#0078AA', .75), (.70, .85, .14, '#00AEEF', .35), (.15, .90, .20, '#004A6A', .45), (.97, .95, .08, '#A6CE38', .25)])}
    base, blobs = SPEC[tone]; base = rgb(base); img = np.ones((h, w, 3), np.float32) * base
    for cx, cy, r, col, a in blobs:
        g = np.exp(-(((lens - cx*w)**2 + ((yy - cy*h) * w / h * .4)**2) / (2*(r*w)**2)))[..., None] * a
        img = img * (1 - g) + rgb(col) * g
    img = base + (img - base) * shade
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
def is_glass(im):
    # the header glass: wide 2.5:1 strip, blue dominant; returns its tone or None
    if im.width < 1200 or not (2.3 < im.width / im.height < 2.7): return None
    a = np.asarray(im.convert('RGB').resize((64, 32)), np.float32)
    r, g, b = a[..., 0].mean(), a[..., 1].mean(), a[..., 2].mean()
    if not (b > 40 and b > 1.5 * g and r < 40): return None
    return 'bright' if b > 150 else 'mid' if b > 90 else 'dark'

# Blue legibility overlays behind the header text are PostScript (type 4) functions holding a premultiplied
# colour and its linear fade: "{pop 0 G B A 0}" ... "dup L le" ... "dup -rG mul G add exch dup -rB mul B add".
OVERLAY = (0, .22, .33)      # deep cyan shadow instead of navy
def recolour_overlay(code):
    m = re.search(r'\{pop 0 ([\d.]+) ([\d.]+) ([\d.]+) 0\}', code)
    if not m: return code
    g, b, a = (float(x) for x in m.groups())
    if not (b > 2 * g and a > 0): return code          # only the blue ones; dark grey overlays stay
    lims = [float(x) for x in re.findall(r'dup ([\d.]+) le \{', code) if float(x) > 0]
    lim = lims[0] if lims else 1.0
    ng, nb = OVERLAY[1] * a, OVERLAY[2] * a
    code = code.replace(m.group(0), '{pop 0 %.4f %.4f %s 0}' % (ng, nb, m.group(3)))
    code = re.sub(r'dup (-[\d.]+) mul ' + re.escape(m.group(1)) + r' add exch dup (-[\d.]+) mul ' + re.escape(m.group(2)) + r' add',
                  'dup %.6f mul %.4f add exch dup %.6f mul %.4f add' % (-ng / lim, ng, -nb / lim, nb), code)
    return code

src, dst = sys.argv[1], sys.argv[2]
pdf = pikepdf.open(src)
MASKS = {o.SMask.objgen for o in pdf.objects if isinstance(o, pikepdf.Stream) and '/SMask' in o and isinstance(o.SMask, pikepdf.Stream)}
for obj in pdf.objects:
    if not isinstance(obj, pikepdf.Stream): continue
    st = obj.get('/Subtype')
    if st == '/Image':
        if obj.objgen in MASKS: continue             # a transparency mask, handled with its image
        try: im = pikepdf.PdfImage(obj).as_pil_image()
        except Exception: continue
        tone = is_glass(im)
        if tone: new, kind = glass_image(im.width, im.height, tone), 'glass'
        else:
            smask = obj.get('/SMask')
            if smask is not None:                     # bring the alpha back so tiles and icons are judged as drawn
                try:
                    al = pikepdf.PdfImage(smask).as_pil_image().convert('L').resize(im.size)
                    im = im.convert('RGB'); im.putalpha(al)
                except Exception: pass
            new, kind = v1images.convert(im)
        if new is not None:
            rgb = new.convert('RGBA'); alpha = rgb.getchannel('A'); rgb = rgb.convert('RGB')
            buf = io.BytesIO()
            if kind == 'glass': rgb.save(buf, 'JPEG', quality=88); obj.write(buf.getvalue(), filter=pikepdf.Name.DCTDecode)
            else: obj.write(zlib.compress(rgb.tobytes()), filter=pikepdf.Name.FlateDecode)
            obj.ColorSpace = pikepdf.Name.DeviceRGB; obj.BitsPerComponent = 8; obj.Width = rgb.width; obj.Height = rgb.height
            for k in ('/DecodeParms', '/Decode'):
                if k in obj: del obj[k]
            if '/SMask' in obj:
                if kind == 'glass': del obj['/SMask']
                else:
                    sm = obj.SMask; sm.write(zlib.compress(alpha.tobytes()), filter=pikepdf.Name.FlateDecode); sm.Width = rgb.width; sm.Height = rgb.height
                    sm.ColorSpace = pikepdf.Name.DeviceGray; sm.BitsPerComponent = 8
                    for k in ('/DecodeParms', '/Decode'):
                        if k in sm: del sm[k]
            print('image', kind, im.size)
        continue
    try: data = obj.read_bytes()
    except Exception: continue
    if obj.get('/FunctionType') == 4:
        new = recolour_overlay(data.decode('latin-1')).encode('latin-1')
        if new != data: obj.write(new); print('overlay recoloured')
        continue
    if st == '/Form' or '/Type' not in obj or obj.get('/PatternType') == 1 or obj.get('/Type') == '/Pattern':
        new = recolour_stream(data)
        if new != data: obj.write(new)
for page in pdf.pages:
    page.contents_coalesce()
    page.Contents.write(recolour_stream(page.Contents.read_bytes()))
    pats = page.Resources.get('/Pattern', {})
    for k, p in pats.items():
        if int(p.get('/PatternType', 0)) != 2: continue
        sh = p.Shading; key = tuple(round(float(c)) for c in sh.Coords)
        fn = sh.Function
        if key in LOGO:
            col = pikepdf.Array([float(x) for x in LOGO[key]]); fn.C0 = col; fn.C1 = pikepdf.Array(list(col))
        elif '/C0' in fn:
            for side in ('/C0', '/C1'):
                v = near(tuple(float(x) for x in fn[side]))
                if v: fn[side] = pikepdf.Array(list(v))
pdf.save(dst)
