# New hero shapes for two one-pagers (9 Dec): Company profile (new photo + shape) and Data migration (new shape).
# Removes the old hero shape blocks from the page content and draws new vector shapes; the photo sits in a clip path.
# Run once on the files as they were on 9 Dec (block indices below); text stays live. Usage (from repo root): python3 hub/scripts/onepager-heroes.py
import io, os, pikepdf
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
CYAN, DEEP, GREEN, INK = '0 .6824 .9373', '0 .4706 .6667', '.651 .8078 .2196', '.051 .0549 .0706'
K = 0.5523  # bezier circle constant

def circle(cx, cy, r):
    k = r * K
    return (f'{cx+r} {cy} m {cx+r} {cy+k} {cx+k} {cy+r} {cx} {cy+r} c {cx-k} {cy+r} {cx-r} {cy+k} {cx-r} {cy} c '
            f'{cx-r} {cy-k} {cx-k} {cy-r} {cx} {cy-r} c {cx+k} {cy-r} {cx+r} {cy-k} {cx+r} {cy} c h')
def poly(pts):
    return ' '.join(f'{x} {y} {"m" if i == 0 else "l"}' for i, (x, y) in enumerate(pts)) + ' h'
def stadium(x0, y0, x1, y1):
    r = (y1 - y0) / 2; k = r * K; cy = y0 + r
    return (f'{x0+r} {y0} m {x1-r} {y0} l {x1-r+k} {y0} {x1} {cy-k} {x1} {cy} c {x1} {cy+k} {x1-r+k} {y1} {x1-r} {y1} c '
            f'{x0+r} {y1} l {x0+r-k} {y1} {x0} {cy+k} {x0} {cy} c {x0} {cy-k} {x0+r-k} {y0} {x0+r} {y0} c h')
FRAME = 'q 0.24 0 0 -0.24 0 841.92 cm 0 0 2480 990.625 re W n '
def fill(path, col): return f'{FRAME}/G3 gs {col} rg {path} f Q\n'
def photo(path, name, x, y, w, h):
    # image drawn top-down into the y-down frame: flip the unit square
    return f'{FRAME}{path} W n q {w} 0 0 {-h} {x} {y+h} cm /G3 gs /{name} Do Q Q\n'

def rebuild(fname, start, end, ops_text, image=None, img_name='HeroPhoto'):
    pdf = pikepdf.open(fname, allow_overwriting_input=True); page = pdf.pages[0]
    ops = pikepdf.parse_content_stream(page)
    assert str(ops[start].operator) == 'q' and str(ops[end].operator) == 'Q', (fname, ops[start], ops[end])
    if image is not None:
        buf = io.BytesIO(); image.save(buf, 'JPEG', quality=88, optimize=True)
        im = pikepdf.Stream(pdf, buf.getvalue()); im.Type = pikepdf.Name.XObject; im.Subtype = pikepdf.Name.Image
        im.Width, im.Height = image.size; im.ColorSpace = pikepdf.Name.DeviceRGB; im.BitsPerComponent = 8; im.Filter = pikepdf.Name.DCTDecode
        page.Resources.XObject[pikepdf.Name('/' + img_name)] = pdf.make_indirect(im)
    tmp = pdf.make_stream(ops_text.encode())
    new = list(pikepdf.parse_content_stream(tmp))
    ops[start:end + 1] = new
    page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(ops))
    pdf.remove_unreferenced_resources(); pdf.save(fname)

def crop(path, aspect, cx=.5, cy=.5, maxw=1400):
    im = Image.open(path).convert('RGB'); W, H = im.size
    if W / H > aspect: w, h = int(H * aspect), H
    else: w, h = W, int(W / aspect)
    x = min(max(0, int(cx * W - w / 2)), W - w); y = min(max(0, int(cy * H - h / 2)), H - h)
    im = im.crop((x, y, x + w, y + h))
    if im.width > maxw: im = im.resize((maxw, int(maxw / aspect)), Image.LANCZOS)
    return im

def company_profile(f):
    # photo in a slanted stroke (the INDA mark's angle), an INDA Green stroke beside it, an INDA Cyan dot
    P = [(1580, 920), (2010, 920), (2270, 220), (1840, 220)]
    G = [(2080, 920), (2170, 920), (2300, 570), (2210, 570)]
    img = crop(f'{ROOT}/site/public/media/industries/banking-hero.jpg', 690 / 700, cx=.74)
    ops = fill(poly(G), GREEN) + photo(poly(P), 'HeroPhoto', 1580, 220, 690, 700) + fill(circle(1700, 340, 55), CYAN)
    rebuild(f, *BLOCKS['INDA_Company_Profile'], ops, img)

def data_migration(f):
    # corridor photo in a wide stadium, INDA Cyan dot on its edge, short INDA Green stroke above
    x0, y0, x1, y1 = 1430, 330, 2280, 730
    ops = (fill(poly([(1450, 285), (1525, 285), (1600, 85), (1525, 85)]), GREEN)
           + photo(stadium(x0, y0, x1, y1), 'Im2', 1390, 330, 928, 400) + fill(circle(2245, 715, 72), CYAN))
    rebuild(f, *BLOCKS['INDA_Data_Migration'], ops)

BLOCKS = {'INDA_Company_Profile': (4897, 5103), 'INDA_Data_Migration': (5498, 5733)}
if __name__ == '__main__':
    for folder in ('documents', 'one-pagers'):
        company_profile(f'{ROOT}/hub/public/{folder}/INDA_Company_Profile.pdf')
        data_migration(f'{ROOT}/hub/public/{folder}/INDA_Data_Migration.pdf')
    print('done')
