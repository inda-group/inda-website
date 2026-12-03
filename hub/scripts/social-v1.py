# Bring the social set (composed PNGs) to V1: the logo mark is found by template matching and redrawn in V1
# colours; the remaining V2 blues/cyans move to the V1 cyans, lime to INDA Green, warm grey to Light Grey.
# Photos keep their skin tones (only strongly blue pixels move). Usage (from hub/): python3 scripts/social-v1.py files...
import sys, subprocess, io, re, cv2, numpy as np
from PIL import Image
V2MARK = open('/tmp/v2mark.svg').read()
P = re.findall(r'<path d="([^"]+)"', V2MARK)[:3]
def mark_svg(cols): return ('<svg xmlns="http://www.w3.org/2000/svg" width="478" height="301" viewBox="0 0 478 301">'
                            + ''.join(f'<path d="{d}" fill="{c}"/>' for d, c in zip(P, cols)) + '</svg>')
def render(svg, w):
    png = subprocess.run(['rsvg-convert', '-w', str(w)], input=svg.encode(), capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(png)).convert('RGBA'))
TEMPLATE = render(V2MARK, 478)
def find_mark(rgb):
    best = (-1, None)
    H, W = rgb.shape[:2]
    for w in list(range(40, 160, 4)) + list(range(160, int(min(W, 900)), 12)):
        t = cv2.resize(TEMPLATE, (w, round(w * 301 / 478)), interpolation=cv2.INTER_AREA)
        if t.shape[0] >= H or t.shape[1] >= W: break
        tm = t[..., :3].astype(np.float32); mk = (t[..., 3] > 200).astype(np.float32)
        r = cv2.matchTemplate(rgb.astype(np.float32), tm, cv2.TM_CCORR_NORMED, mask=mk)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if mx > best[0]: best = (mx, (loc, w))
    return best
def hue_map(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV).astype(np.float32)   # H 0..180, S,V 0..255
    h, s, v = hsv[..., 0], hsv[..., 1] / 255, hsv[..., 2] / 255
    blue = (h >= 84) & (h <= 132) & (s > .35)
    k = np.clip((h - 92) / (116 - 92), 0, 1)                        # 0 = cyan, 1 = V2 blue
    h2 = np.where(blue, 98.5 + 1.5 * k, h)
    v2 = np.where(blue, v * (0.94 - 0.27 * k), v)
    lime = (h >= 34) & (h <= 46) & (s > .6) & (v > .6)
    v2 = np.where(lime, v2 * .81, v2); s2 = np.where(lime, s * .73, s)
    out = cv2.cvtColor(np.dstack([h2, s2 * 255, v2 * 255]).clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)
    warm = np.linalg.norm(rgb.astype(np.float32) - [240, 238, 233], axis=-1) < 7
    out[warm] = [242, 244, 244]
    return out
for path in sys.argv[1:]:
    im = Image.open(path).convert('RGBA'); a = np.asarray(im).copy(); rgb = a[..., :3].copy()
    score, hit = find_mark(rgb)
    out = hue_map(rgb)
    if '-profile-picture' in path and score < .995:
        # the glass profile picture shows the mark in white: same place and size as in the other profile pictures
        W = im.width; w = round(W * 244 / 400); hit = ((round(W * 78 / 400), round(W * 123 / 400)), w); score = 1.0
    if score >= .995 and hit:
        (x, y), w = hit; hgt = round(w * 301 / 478)
        around = rgb[max(0, y - 10):y + hgt + 10, max(0, x - 10):x + w + 10].astype(np.float32)
        dark = np.median(around.reshape(-1, 3).mean(1)) < 110 or '-glass-' in path
        m = render(mark_svg(['#00AEEF', '#FFFFFF' if dark else '#6D6E70', '#A6CE38']), w * 4)
        m = cv2.resize(m, (w, hgt), interpolation=cv2.INTER_AREA).astype(np.float32)
        al = m[..., 3:4] / 255; reg = out[y:y + hgt, x:x + w].astype(np.float32)
        # the old mark is fully covered: same geometry; its anti-aliased rim is blended with the new colours
        out[y:y + hgt, x:x + w] = (reg * (1 - al) + m[..., :3] * al).astype(np.uint8)
        note = f'mark {w}px at {x},{y} ({"dark" if dark else "light"}, {score:.3f})'
    else: note = f'no mark ({score:.3f})'
    a[..., :3] = out; Image.fromarray(a, 'RGBA').save(path)
    print(path, note)
