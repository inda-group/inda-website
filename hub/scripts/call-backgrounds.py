# Video-call backgrounds in the V1 brand (1920x1080): three tile stills, two glass stills, three glass loops.
# Run from hub/: python3 scripts/call-backgrounds.py   (needs numpy, Pillow, rsvg-convert, ffmpeg)
import io, re, subprocess, numpy as np
from PIL import Image
W, H = 1920, 1080
OUT = 'public/backgrounds/'
DC, CY, GR, OB, CH, LG, GY = '#0078AA', '#00AEEF', '#A6CE38', '#0D0E12', '#181B22', '#F2F4F4', '#6D6E70'
SH = {'circle': '<circle cx="85" cy="85" r="85"/>', 'solid': '<rect width="170" height="170"/>',
      'quarter': '<circle cx="0" cy="170" r="170"/>', 'arch': '<path d="M0 85C0 38.06 38.06 0 85 0C131.94 0 170 38.06 170 85V170H0Z"/>',
      'slant': '<path d="M105.4 0H170L64.6 170H0Z"/>'}
logo_src = open('../packages/ui/brand/classic-logo.svg').read()
P = re.findall(r'<path[^>]*d="([^"]+)"', logo_src)[:3]
WORD = re.search(r'<g class="inda-logo__word"[^>]*>(.*?)</g>', logo_src, re.S).group(1)
def logo(x, y, w, dark):
    s = w / 1582; mid, word = ('#FFFFFF', '#FFFFFF') if dark else (GY, OB)
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="{P[0]}" fill="{CY}"/><path d="{P[1]}" fill="{mid}"/>'
            f'<path d="{P[2]}" fill="{GR}"/><g fill="{word}">{WORD}</g></g>')
def svg_png(body, bg=None):
    rect = f'<rect width="{W}" height="{H}" fill="{bg}"/>' if bg else ''
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{rect}{body}</svg>'
    png = subprocess.run(['rsvg-convert', '-w', str(W), '-h', str(H)], input=svg.encode(), capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGBA')
def tiles(x0, y0, size, grid):
    out = ''
    for r, row in enumerate(grid):
        for c, (shape, fill) in enumerate(row):
            out += f'<svg x="{x0 + c*size}" y="{y0 + r*size}" width="{size}" height="{size}" viewBox="0 0 170 170" overflow="hidden"><g fill="{fill}">{SH[shape]}</g></svg>'
    return out
def save(img, name, bg):
    img = img.convert('RGB'); img.save(OUT + name + '.png', optimize=True); img.save(OUT + name + '.jpg', quality=90)
    img.resize((480, 270), Image.LANCZOS).save(OUT + 'thumb-' + name + '.jpg', quality=85)
# --- tile stills (same layouts as before, V1 colours, one green tile per group of four)
LOGO = (96, 86, 243)
save(svg_png(tiles(1480, 200, 220, [[('circle', DC), ('slant', OB)], [('quarter', CY), ('arch', GR)],
                                     [('solid', LG), ('circle', LG)], [('slant', DC), ('quarter', OB)]]) + logo(*LOGO, False), '#FFFFFF'), 'inda-call-light', '#FFFFFF')
save(svg_png(tiles(1503, 663, 160, [[('arch', DC), ('circle', CY)], [('slant', OB), ('quarter', GR)]]) + logo(*LOGO, False), LG), 'inda-call-cloud', LG)
save(svg_png(tiles(1480, 200, 220, [[('circle', DC), ('slant', CH)], [('quarter', CY), ('arch', GR)],
                                     [('solid', CH), ('circle', CH)], [('slant', DC), ('quarter', CY)]]) + logo(*LOGO, True), OB), 'inda-call-dark', OB)
# --- reeded glass: soft colour fields seen through vertical glass ribs
def rgb(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
RIB = 46
u = (xx % RIB) / RIB                      # position inside a rib, 0..1
lens = (xx - (u - .5) * RIB * .9)         # each rib samples a squeezed copy of the field behind it
shade = (1 + .38 * np.cos(u * np.pi * 2))[..., None]    # each rib brightens at its centre and darkens at its edges
def field(base, blobs, t):
    img = np.ones((H, W, 3), np.float32) * rgb(base)
    for (cx, cy, r, col, a, ox, oy) in blobs:
        px = cx + ox * np.cos(2*np.pi*t); py = cy + oy * np.sin(2*np.pi*t)
        g = np.exp(-(((lens - px*W)**2 + (yy - py*H)**2) / (2*(r*W)**2)))[..., None] * a
        img = img * (1 - g) + rgb(col) * g
    return img
def glass(base, blobs, t, ribs_from=0.0):
    b = rgb(base); img = field(base, blobs, t)
    img = b + (img - b) * shade          # the ribs modulate only the colour, so the plain ground stays clean
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
BLUE = ('#005E86', [(.82, .25, .17, CY, .95, .05, .04), (.30, .85, .22, '#004A6A', .8, .04, .05), (.62, .70, .16, '#33BDEB', .7, .05, .06), (.95, .90, .10, GR, .35, .03, .03)])
LIGHT = ('#FFFFFF', [(.88, .22, .16, DC, .85, .04, .05), (.80, .80, .17, CY, .9, .05, .04), (.98, .55, .08, GR, .45, .02, .04)])
DARK = (OB, [(.86, .25, .16, DC, .9, .04, .05), (.78, .78, .15, CY, .55, .05, .04), (.15, .95, .14, '#005E86', .5, .04, .03), (.97, .60, .07, GR, .35, .02, .04)])
def with_logo(img, dark): return Image.alpha_composite(img, svg_png(logo(*LOGO, dark)))
save(with_logo(glass(*BLUE, 0), True), 'inda-call-glass', None)
save(with_logo(glass(*LIGHT, 0, ribs_from=.45), False), 'inda-call-glass-light', None)
# --- 12-second seamless loops (blobs move on closed paths)
def loop(spec, dark, name, ribs_from=0.0, fps=30, sec=12):
    lg = svg_png(logo(*LOGO, dark))
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT + name + '.mp4'],
                         stdin=subprocess.PIPE)
    for i in range(fps * sec):
        f = Image.alpha_composite(glass(*spec, i / (fps * sec), ribs_from=ribs_from), lg).convert('RGB')
        p.stdin.write(f.tobytes())
        if i == 90: f.resize((480, 270), Image.LANCZOS).save(OUT + 'thumb-' + name + '.jpg', quality=85)
    p.stdin.close(); p.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT + name + '.mp4', '-vf', 'scale=640:-2', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '32', '-an', OUT + 'prev-' + name + '.mp4'], check=True)
loop(BLUE, True, 'inda-call-glass-motion')
loop(LIGHT, False, 'inda-call-glass-light-motion', ribs_from=.45)
loop(DARK, True, 'inda-call-glass-dark-motion')
print('done')
