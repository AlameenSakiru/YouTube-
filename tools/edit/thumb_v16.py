"""Video 16 thumbnails: WHICH WAY? over HAER's 2000 photo of the Mackinac Bridge (HAER MI-329-2, "Mackinac Bridge in sharp
perspective looking south from north shore", U.S. Government work, no known restrictions), with a cut-away of the water
under it: the warm top layer moving left, the cold deep layer moving right. Made 21 Dec 2026.

Directions are true to the photo: the camera looks south, so east (Lake Huron) is to the left and west (Lake Michigan) to
the right. The 1973 NOAA record averaged the top 20 m toward Lake Huron and the water below toward Lake Michigan, so the
warm arrow points left and the cold arrow points right. The streaks are drawn by us in the film's moving-water style.
(An earlier draft over NASA's 2018 space-station photo was dropped: from orbit the bridge is a hairline.)
"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

PIC = '/home/user/YouTube-/research/video-16-mackinac/pictures/loc-haer-mi-329-2-bridge-looking-south-2000.jpg'
OUT = '/home/user/YouTube-/video-16/thumbnails/'
BLACK = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf'
WARM = (242, 163, 58); COLD = (46, 182, 200); INK = (246, 244, 238)
W, H = 1280, 720
PV = 900          # crop boxes are given in the 900 px preview's coordinates


def photo(x0, y0, x1):
    """Crop (preview coords, 16:9 from x0..x1 and top y0) and tone the black-and-white photo: blue-steel duotone, darker sky."""
    src = Image.open(PIC).convert('L'); k = src.size[0] / PV
    cw = (x1 - x0) * k; ch = cw * H / W
    im = src.crop((int(x0 * k), int(y0 * k), int(x0 * k + cw), int(y0 * k + ch))).resize((W, H), Image.LANCZOS)
    g = np.asarray(ImageEnhance.Contrast(im).enhance(1.35)).astype(np.float32) / 255
    lo = np.array([6, 16, 24], np.float32); hi = np.array([214, 228, 234], np.float32)
    rgb = lo + (hi - lo) * g[..., None] ** 1.15
    yy = np.linspace(0, 1, H)[:, None, None]
    rgb *= 1 - 0.58 * np.clip(1 - yy / 0.55, 0, 1) ** 1.3          # darken the sky so the title reads
    return Image.fromarray(rgb.clip(0, 255).astype(np.uint8)).convert('RGBA')


def cutaway(im, top, thermo_frac=0.42, seed=3):
    """Below `top`: a section through the water. Warm upper layer, cold deep layer, streaks in the film's style."""
    rng = np.random.default_rng(seed)
    h = H - top; yt = top + int(h * thermo_frac)
    yy = np.arange(H)[:, None].repeat(W, 1).astype(np.float32)
    base = np.zeros((H, W, 3), np.float32)
    up = (yy >= top) & (yy < yt); dn = yy >= yt
    f_up = ((yy - top) / max(yt - top, 1))[..., None]; f_dn = ((yy - yt) / max(H - yt, 1))[..., None]
    base = np.where(up[..., None], np.array([40, 46, 44]) * (1 - f_up) + np.array([30, 34, 34]) * f_up, base)
    base = np.where(dn[..., None], np.array([10, 40, 52]) * (1 - f_dn) + np.array([4, 14, 22]) * f_dn, base)
    a = np.where(yy >= top, 0.93, 0.0)[..., None]
    cur = np.asarray(im).astype(np.float32)
    cur[..., :3] = cur[..., :3] * (1 - a) + base * a
    im = Image.fromarray(cur.clip(0, 255).astype(np.uint8))
    # streaks: short trails, brightest at the head; warm ones move left (head on the left), cold ones right
    S = 3
    L = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for layer, (y_a, y_b, col, dirn, n) in enumerate(((top + 10, yt - 8, WARM, -1, 110), (yt + 10, H - 8, COLD, 1, 170))):
        for _ in range(n):
            x = rng.uniform(-40, W + 40); y = rng.uniform(y_a, y_b); ln = rng.uniform(40, 130)
            wob = rng.uniform(-3, 3); al = rng.uniform(0.25, 0.75) * (0.7 if col == WARM else 1.0)
            segs = 10
            for s in range(segs):
                t0 = s / segs; t1 = (s + 1) / segs
                xa = x - dirn * ln * (1 - t0); xb = x - dirn * ln * (1 - t1)
                ya = y + wob * math.sin(t0 * 3); yb = y + wob * math.sin(t1 * 3)
                d.line([(xa * S, ya * S), (xb * S, yb * S)], fill=col + (int(255 * al * t1 ** 1.5),), width=int(2.2 * S))
    L = L.resize((W, H), Image.LANCZOS)
    im.alpha_composite(L)
    # surface edge and the boundary between the layers
    d = ImageDraw.Draw(im)
    d.line([(0, top), (W, top)], fill=(222, 232, 236, 235), width=3)
    for x in range(0, W, 26): d.line([(x, yt), (x + 13, yt)], fill=(190, 205, 212, 150), width=2)
    return im, yt


def arrow(im, x0, x1, y, thick, color, head=1.9, glow=24):
    S = 4
    L = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    dirn = 1 if x1 > x0 else -1
    hl = thick * head * 1.1; hw = thick * head; xb = x1 - dirn * hl
    pts = [(x0, y - thick / 2), (xb, y - thick / 2), (xb, y - hw / 2), (x1, y), (xb, y + hw / 2), (xb, y + thick / 2), (x0, y + thick / 2)]
    d.polygon([(px * S, py * S) for px, py in pts], fill=color + (255,))
    L = L.resize((W, H), Image.LANCZOS)
    g = Image.new('RGBA', (W, H), color + (0,)); g.putalpha(L.split()[3].filter(ImageFilter.GaussianBlur(glow)).point(lambda v: int(v * 0.8)))
    e = Image.new('RGBA', (W, H), (0, 0, 0, 0)); e.putalpha(L.split()[3].filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.6)))
    im.alpha_composite(g); im.alpha_composite(e, (3, 6)); im.alpha_composite(L)


def text_img(txt, font, size, fill, squeeze=1.0, track=0):
    f = ImageFont.truetype(font, size)
    ws = [f.getbbox(c)[2] - f.getbbox(c)[0] if c != ' ' else size * 0.3 for c in txt] if track else None
    w = int((sum(ws) + track * len(txt)) if track else f.getbbox(txt)[2]) + 60
    L = Image.new('RGBA', (w, int(size * 1.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if track:
        x = 20
        for c, cw in zip(txt, ws):
            if c != ' ': d.text((x - f.getbbox(c)[0], 4), c, font=f, fill=fill)
            x += cw + track
    else:
        d.text((20, 4), txt, font=f, fill=fill)
    L = L.crop(L.getbbox())
    if squeeze != 1.0: L = L.resize((int(L.size[0] * squeeze), L.size[1]), Image.LANCZOS)
    return L


def put(im, L, x, y, shadow=0.85, blur=12, off=(5, 7)):
    if shadow:
        pad = blur * 3
        S = Image.new('RGBA', (L.size[0] + 2 * pad, L.size[1] + 2 * pad), (0, 0, 0, 0))
        sh = Image.new('RGBA', L.size, (0, 0, 0, 255)); sh.putalpha(L.split()[3].point(lambda v: int(v * shadow)))
        S.paste(sh, (pad, pad)); S = S.filter(ImageFilter.GaussianBlur(blur))
        im.alpha_composite(S, (x - pad + off[0], y - pad + off[1]))
    im.alpha_composite(L, (x, y))


def make(out, crop=(200, 238, 840), cut=432, title='WHICH WAY?', tsize=150, tx=44, ty=40, alen=(250, 1030), labels=True, lakes=True):
    im = photo(*crop)
    im, yt = cutaway(im, cut)
    ya = (cut + yt) // 2; yb = (yt + H) // 2
    arrow(im, alen[1], alen[0], ya, 52, WARM)       # top layer: toward Lake Huron (left, east)
    arrow(im, alen[0], alen[1], yb, 52, COLD)       # deep layer: toward Lake Michigan (right, west)
    if labels:
        lt = text_img('TOP', MONO, 28, (24, 20, 14), track=3); put(im, lt, alen[1] - 26 - lt.size[0], ya - lt.size[1] // 2, shadow=0)
        lb = text_img('BOTTOM', MONO, 28, (4, 26, 32), track=3); put(im, lb, alen[0] + 26, yb - lb.size[1] // 2, shadow=0)
    if lakes:
        a = text_img('LAKE HURON', MONO, 22, (236, 200, 150), track=2); put(im, a, 24, cut + 14, shadow=0.9, blur=6, off=(2, 3))
        b = text_img('LAKE MICHIGAN', MONO, 22, (170, 226, 234), track=2); put(im, b, W - 24 - b.size[0], H - 14 - b.size[1], shadow=0.9, blur=6, off=(2, 3))
    lines = title if isinstance(title, (list, tuple)) else [title]
    y = ty
    for k, line in enumerate(lines):
        t = text_img(line, BLACK, tsize, INK, squeeze=0.92)
        put(im, t, tx, y); y += int(tsize * 0.86)
    im = im.convert('RGB'); im.save(out, quality=93)
    return im


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.startswith('thumb-') and f.endswith('.jpg'): os.remove(os.path.join(OUT, f))
    a = make(OUT + 'thumb-1-which-way-stacked.jpg', title=('WHICH', 'WAY?'), tsize=150, tx=40, ty=26)
    b = make(OUT + 'thumb-2-which-way-one-line.jpg')
    c = make(OUT + 'thumb-3-which-way-stacked-clean.jpg', title=('WHICH', 'WAY?'), tsize=150, tx=40, ty=26, labels=False, lakes=False)
    s = Image.new('RGB', (1300, 520), (24, 24, 24))
    for k, im in enumerate((a, b, c)):
        s.paste(im.resize((420, 236), Image.LANCZOS), (10 + k * 430, 10)); s.paste(im.resize((246, 138), Image.LANCZOS), (10 + k * 430, 270))
        s.paste(im.resize((168, 94), Image.LANCZOS), (10 + k * 430, 420))
    s.save('/tmp/claude-0/s/729602691736/scratchpad/v16thumb/thumbs.jpg', quality=88)
