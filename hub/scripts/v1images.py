# Shared: turn a V2-styled raster (logo, tile, service icon, blue glass) into its V1 version. Photos are left alone.
import io, glob, os, re, subprocess, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); PUB = os.path.join(HERE, '..', 'public')
V2 = np.array([[0, 51, 255], [10, 82, 255], [0, 240, 255], [0, 216, 255], [166, 255, 0], [240, 238, 233]], np.float32)
V1 = np.array([[0, 120, 170], [0, 120, 170], [0, 174, 239], [0, 174, 239], [166, 206, 56], [242, 244, 244]], np.float32)
def _rgba(im): return np.asarray(im.convert('RGBA'), np.float32)
def flat_remap(im, min_share=.25):
    """Recolour pixels that are (anti-aliased) V2 palette colours; refuse photos."""
    a = _rgba(im); rgb = a[..., :3]; vis = a[..., 3] > 8
    d = np.linalg.norm(rgb[..., None, :] - V2[None, None], axis=-1); k = d.argmin(-1); dmin = d.min(-1)
    hit = (dmin < 70) & vis
    if hit.sum() < min_share * max(1, vis.sum()): return None
    # every pixel is read as a blend of two palette colours (anti-aliased edges sit between two shapes) and is
    # rebuilt from the same blend of their V1 counterparts; colours outside the palette stay as they are
    FIX = np.array([[255, 255, 255], [13, 14, 18], [24, 27, 34], [0, 0, 0]], np.float32)
    P2 = np.concatenate([V2, FIX]); P1 = np.concatenate([V1, FIX])
    flat = rgb.reshape(-1, 3); best = np.full(len(flat), 1e9, np.float32); out = flat.copy()
    for i in range(len(P2)):
        for j in range(i, len(P2)):
            a0, b0 = P2[i], P2[j]; d = b0 - a0; dd = float((d * d).sum())
            t = np.zeros(len(flat), np.float32) if dd == 0 else np.clip(((flat - a0) @ d) / dd, 0, 1)
            res = np.linalg.norm(flat - (a0 + t[:, None] * d), axis=1)
            better = res < best; best[better] = res[better]
            out[better] = P1[i] + t[better, None] * (P1[j] - P1[i])
    keep = best > 28
    out[keep] = flat[keep]
    a[..., :3] = np.clip(out.reshape(rgb.shape), 0, 255)
    return Image.fromarray(a.astype(np.uint8), 'RGBA').convert(im.mode if im.mode in ('RGB', 'RGBA') else 'RGBA')
_ICONS = None
def _icons():
    global _ICONS
    if _ICONS is None:
        _ICONS = []
        for f in sorted(glob.glob('/tmp/v2icons/icon-*.png')):
            v1 = os.path.join(PUB, 'brand', os.path.basename(f))
            if os.path.exists(v1):
                _ICONS.append((np.asarray(Image.open(f).convert('RGBA').resize((48, 48)), np.float32), v1))
    return _ICONS
def icon_match(im):
    if abs(im.width - im.height) > 2: return None
    a = np.asarray(im.convert('RGBA').resize((48, 48)), np.float32)
    best = min(((np.abs(a - ref).mean(), v1) for ref, v1 in _icons()), default=(999, None))
    return best[1] if best[0] < 12 else None
def logo_kind(im):
    w, h = im.size
    if not (4.8 < w / h < 5.6): return None
    a = _rgba(im.resize((240, max(1, round(240 * h / w))))); vis = a[..., 3] > 128
    r, g, b = a[..., 0][vis], a[..., 1][vis], a[..., 2][vis]
    if not vis.any() or ((b > 150) & (r < 70) & (g < 110)).mean() < .005: return None
    return 'dark' if ((r > 230) & (g > 230) & (b > 230)).mean() > .3 else 'light'
def glass_tone(im):
    if im.width < 1200: return None
    a = np.asarray(im.convert('RGB').resize((64, 36)), np.float32); r, g, b = (a[..., i].mean() for i in range(3))
    if not (b > 40 and b > 1.5 * g and r < 40): return None
    return 'bright' if b > 150 else 'mid' if b > 90 else 'dark'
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
def convert(im):
    """Return (new image, kind) or (None, None)."""
    k = logo_kind(im)
    if k:
        src = os.path.join(PUB, 'brand', 'inda-logo-white.png' if k == 'dark' else 'inda-logo-colour.png')
        return Image.open(src).convert('RGBA').resize(im.size, Image.LANCZOS), 'logo'
    t = glass_tone(im)
    if t: return glass_image(im.width, im.height, t), 'glass'
    ic = icon_match(im)
    if ic: return Image.open(ic).convert('RGBA').resize(im.size, Image.LANCZOS), 'icon'
    f = flat_remap(im)
    if f is not None: return f, 'tile'
    return None, None
