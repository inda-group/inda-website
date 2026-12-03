# Deck covers (slide 1): the cyan tile becomes INDA Green, the Deep Cyan tile is filled with cyan glass.
# Same change in the PPTX media and in the matching images of the deck PDFs. Run from hub/.
import io, re, sys, zipfile, numpy as np, pikepdf, zlib
from PIL import Image
DC, CY, GR = np.array([0, 120, 170]), np.array([0, 174, 239]), np.array([166, 206, 56])
def glass_tile(n):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); rib = n / 9
    u = (xx % rib) / rib; lens = xx - (u - .5) * rib * .9; shade = (1 + .34 * np.cos(u * np.pi * 2))[..., None]
    c = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32) / 255
    base = c('#005E86'); img = np.ones((n, n, 3), np.float32) * base
    for cx, cy, r, col, a in [(.78, .22, .34, '#00AEEF', .95), (.20, .85, .40, '#004A6A', .8), (.55, .70, .26, '#33BDEB', .6), (.95, .95, .16, '#A6CE38', .45)]:
        g = np.exp(-(((lens - cx*n)**2 + (yy - cy*n)**2) / (2*(r*n)**2)))[..., None] * a
        img = img * (1 - g) + c(col) * g
    img = base + (img - base) * shade
    return (np.clip(img, 0, 1) * 255).astype(np.float32)
def restyle(im):
    """im: RGBA tile with one flat colour. Returns new RGBA or None if the tile is neither cyan nor Deep Cyan."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32); vis = a[..., 3] > 200
    if not vis.any(): return None
    col = np.median(a[..., :3][vis], axis=0)
    if np.abs(col - CY).max() < 20: a[..., :3] = GR; return Image.fromarray(a.astype(np.uint8), 'RGBA'), 'green'
    if np.abs(col - DC).max() < 20: a[..., :3] = glass_tile(a.shape[0]); return Image.fromarray(a.astype(np.uint8), 'RGBA'), 'glass'
    return None
def png(im): b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()
changed = {}
for name in ['INDA_Company_Profile', 'INDA_Capabilities_Banks', 'INDA_Presentation_Template']:
    path = f'public/presentations/{name}.pptx'; z = zipfile.ZipFile(path)
    rels = z.read('ppt/slides/_rels/slide1.xml.rels').decode()
    targets = {'ppt/media/' + t for t in re.findall(r'Target="\.\./media/([^"]+)"', rels)}
    out = io.BytesIO(); zo = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED); pairs = []
    for it in z.infolist():
        d = z.read(it.filename)
        if it.filename in targets:
            im = Image.open(io.BytesIO(d))
            if im.size == (400, 400):
                r = restyle(im)
                if r: pairs.append((np.asarray(im.convert('RGBA').resize((48, 48)), np.float32), r[0], r[1])); d = png(r[0]); print(name, it.filename, r[1])
        zo.writestr(it, d)
    zo.close(); open(path, 'wb').write(out.getvalue())
    # the PDF: same tiles, matched by look (they may be stored at another size)
    pdf = pikepdf.open(f'public/presentations/{name}.pdf', allow_overwriting_input=True)
    masks = {o.SMask.objgen for o in pdf.objects if isinstance(o, pikepdf.Stream) and '/SMask' in o and isinstance(o.SMask, pikepdf.Stream)}
    for o in pdf.objects:
        if not (isinstance(o, pikepdf.Stream) and o.get('/Subtype') == '/Image') or o.objgen in masks: continue
        try: im = pikepdf.PdfImage(o).as_pil_image().convert('RGB')
        except Exception: continue
        if abs(im.width - im.height) > 2 or '/SMask' not in o: continue
        al = pikepdf.PdfImage(o.SMask).as_pil_image().convert('L').resize(im.size); im.putalpha(al)
        sm = np.asarray(im.resize((48, 48)), np.float32)
        for ref, new, kind in pairs:
            if np.abs(sm - ref).mean() < 6:
                n = new.resize(im.size, Image.LANCZOS); rgb = n.convert('RGB'); alpha = n.getchannel('A')
                o.write(zlib.compress(rgb.tobytes()), filter=pikepdf.Name.FlateDecode)
                o.SMask.write(zlib.compress(alpha.tobytes()), filter=pikepdf.Name.FlateDecode)
                print('  pdf', im.size, kind); break
    pdf.save(f'public/presentations/{name}.pdf')
