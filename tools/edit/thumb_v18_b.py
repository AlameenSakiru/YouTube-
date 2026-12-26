"""Video 18, new thumbnails of 26 December 2026 (click rate 2.7% at 10 h 41 min, watch time 7:30): pictures that open the
question instead of answering it. A: the owner's picture, words SUNK IN 1921. B: the wreck on the lake bed, Chicago on the horizon.
Usage: python3 tools/edit/thumb_v18_b.py A|B"""
import math, os, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; W, H = 1920, 1080
BLACK, BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'


def words(im, txt, x, base, k, col, sw=16, anchor='ls'):
    f = ImageFont.truetype(BLACK, k); l = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((x + 8, base + 12), txt, font=f, fill=(0, 0, 0, 230), stroke_width=sw, stroke_fill=(0, 0, 0, 230), anchor=anchor)
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(im).text((x, base), txt, font=f, fill=col, stroke_width=sw, stroke_fill=(4, 8, 14), anchor=anchor); return ImageDraw.Draw(im).textlength(txt, font=f)


def label(im, x=34, y=None, txt='ILLUSTRATION'):
    f = ImageFont.truetype(BOLD, 27); d = ImageDraw.Draw(im); tw = d.textlength(txt, font=f); y = H - 78 if y is None else y
    d.rounded_rectangle((x, y, x + tw + 28, y + 46), 6, fill=(8, 12, 18, 235)); d.text((x + 14, y + 6), txt, font=f, fill='white')


def save(im, n):
    o = R + 'video-18/thumbnails/' + n; im.convert('RGB').save(o, quality=92, optimize=True); print(o, os.path.getsize(o) // 1024, 'KB')


def A():
    a = np.array(Image.open(R + 'video-18/thumbnails/thumb-0-sunk-on-purpose-owner.jpg').convert('RGB').resize((W, H), Image.LANCZOS)); hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV); box = np.zeros((H, W), np.uint8); box[548:812, 20:826] = 1; box[806:1040, 20:1216] = 1
    m = (((hsv[..., 1] < 70) & (hsv[..., 2] > 185)) | ((hsv[..., 0] > 18) & (hsv[..., 0] < 36) & (hsv[..., 1] > 130) & (hsv[..., 2] > 120))).astype(np.uint8) * box           # white and yellow letters
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8); keep = np.zeros_like(m)
    for i in range(1, n):
        if st[i, 4] > 2500: keep[lab == i] = 1
    keep = cv2.dilate(keep, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (63, 63)))                                         # letters with their black edge and shadow
    lim = np.zeros_like(keep); lim[520:840, 0:866] = 1; lim[790:1060, 0:1246] = 1; keep *= lim; water = a[330:560, 0:560]                                 # clean water from the same picture, left of the boat
    tile = np.concatenate([water, water[::-1]], 0); tile = np.concatenate([tile, tile[:, ::-1]], 1); ty, tx = tile.shape[:2]; t = tile[np.arange(H)[:, None] % ty, np.arange(W)[None] % tx].astype(float)
    known = keep == 0; low = cv2.inpaint(cv2.resize(a, (480, 270)), cv2.resize(keep, (480, 270), interpolation=cv2.INTER_NEAREST), 9, cv2.INPAINT_TELEA); low = cv2.resize(cv2.GaussianBlur(low, (0, 0), 7), (W, H)).astype(float)
    det = t - cv2.GaussianBlur(t, (0, 0), 28); al = cv2.GaussianBlur(keep.astype(float), (0, 0), 7)[..., None]; out = a * (1 - al) + np.clip(low + det * .5, 0, 255) * al
    im = Image.fromarray(np.clip(out, 0, 255).astype('uint8')).convert('RGBA'); words(im, 'SUNK', 48, 792, 262, (255, 255, 255)); words(im, 'IN 1921', 48, 1012, 236, (255, 214, 20)); return im


def B():
    s = Image.open(R + 'video-18/images/023.jpg').convert('RGB'); k = W / s.width; s = s.resize((W, H), Image.LANCZOS); a = np.array(s).astype(float)
    a = 255 * (a / 255) ** .56; g = a.mean(2, keepdims=True); a = g + (a - g) * 1.35; a = a * np.array([.92, 1.05, 1.18]); a = np.clip((a - 118) * 1.30 + 118, 0, 255)       # a bright day under water
    a = cv2.bilateralFilter(a.astype('uint8'), 7, 26, 5).astype(float)
    lab = cv2.cvtColor(a.astype('uint8'), cv2.COLOR_RGB2LAB); lab[..., 0] = cv2.createCLAHE(1.5, (6, 4)).apply(lab[..., 0]); a = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).astype(float); g = a.mean(2, keepdims=True)
    a = a + np.clip((g - 128) / 127, 0, 1) * np.array([58, 34, -30]); a = np.clip(a + .45 * (a - cv2.GaussianBlur(a, (0, 0), 4)), 0, 255)                         # the hull warmer and crisper than the water
    wl = 318; im = np.zeros((H, W, 3)); sh = 86; b = np.roll(a, sh, 0); b[:sh] = b[sh]; im[:] = b
    yy, xx = np.mgrid[0:H, 0:W]; d = np.clip((yy - wl) / 330, 0, 1)[..., None]; top = np.array([92, 190, 205.]); im = im * (1 - (1 - d) ** 1.5 * .72) + top * ((1 - d) ** 1.5 * .72)
    ray = np.zeros((H, W))
    for x0, w_, q in ((260, 60, .20), (620, 90, .16), (1010, 50, .20), (1400, 100, .17), (1720, 60, .18)): ray += q * np.exp(-((xx - (x0 + (yy - wl) * .28)) / (w_ + (yy - wl).clip(0) * .12)) ** 2) * np.clip(1 - (yy - wl) / 640, 0, 1) * (yy > wl)
    im += ray[..., None] * np.array([150, 220, 215]); sky = np.array([96, 168, 226]) * (1 - np.clip(yy / wl, 0, 1))[..., None] + np.array([226, 238, 244]) * np.clip(yy / wl, 0, 1)[..., None]
    wave = wl + 7 * np.sin(xx / 47) + 4 * np.sin(xx / 19 + 1) + 3 * np.sin(xx / 11 + 2); im = np.where((yy < wave)[..., None], sky, im); im = Image.fromarray(np.clip(im, 0, 255).astype('uint8')).convert('RGBA')
    hz = 262; l = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); q = ImageDraw.Draw(l); rng = np.random.default_rng(3); c1, c2 = (88, 112, 136, 255), (62, 84, 108, 255)
    P = lambda *z: [v * 2 for v in z]
    for x in range(1010, 1890, 26): h_ = 22 + float(rng.uniform(0, 44)) * math.exp(-((x - 1470) / 330) ** 2) * 1.9; q.rectangle(P(x, hz - h_, x + 22, hz + 4), fill=c1)
    for x, w_, h_ in ((1330, 34, 104), (1385, 30, 84), (1548, 34, 112), (1600, 30, 92), (1655, 30, 76), (1290, 26, 70)): q.rectangle(P(x, hz - h_, x + w_, hz + 4), fill=c2)
    q.rectangle(P(1440, hz - 118, 1500, hz + 4), fill=c2); q.rectangle(P(1450, hz - 158, 1490, hz - 110), fill=c2); q.rectangle(P(1458, hz - 178, 1482, hz - 150), fill=c2); q.rectangle(P(1462, hz - 222, 1465, hz - 170), fill=c2); q.rectangle(P(1475, hz - 222, 1478, hz - 170), fill=c2)       # Willis Tower
    q.polygon(P(1222, hz + 4, 1232, hz - 134, 1262, hz - 134, 1272, hz + 4), fill=c2); q.rectangle(P(1238, hz - 176, 1241, hz - 130), fill=c2); q.rectangle(P(1253, hz - 176, 1256, hz - 130), fill=c2)                                    # 875 North Michigan
    l = l.resize((W, H), Image.LANCZOS); im.alpha_composite(l); f = Image.new('RGBA', im.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(f); fd.rectangle((0, hz, W, wl + 8), fill=(58, 128, 158, 255)); f = np.array(f); g = np.array(im); mk = (yy >= hz) & (yy < wave); sea = np.array([44, 112, 148]) * (np.clip((yy - hz) / (wl - hz), 0, 1))[..., None] + np.array([120, 172, 196]) * (1 - np.clip((yy - hz) / (wl - hz), 0, 1))[..., None]; sea += (8 * np.sin(xx / 23 + yy * 1.7) * np.sin(yy * .9))[..., None]
    g[..., :3] = np.where(mk[..., None], np.clip(sea, 0, 255), g[..., :3]).astype('uint8'); ln = np.exp(-((yy - wave) / 3.2) ** 2)[..., None] * .8; g[..., :3] = (g[..., :3] * (1 - ln) + np.array([226, 244, 248]) * ln).astype('uint8'); im = Image.fromarray(g)
    z = 6; b_ = Image.new('RGBA', (260 * z, 150 * z), (0, 0, 0, 0)); q = ImageDraw.Draw(b_); Q = lambda *p: [v * z for v in p]                                   # a small white work boat
    q.polygon(Q(18, 84, 236, 78, 218, 116, 44, 118), fill=(236, 240, 243)); q.polygon(Q(44, 118, 218, 116, 214, 124, 50, 125), fill=(150, 46, 40)); q.polygon(Q(18, 84, 236, 78, 234, 83, 21, 89), fill=(120, 134, 146))
    q.polygon(Q(92, 48, 168, 46, 176, 80, 92, 82), fill=(248, 250, 251)); q.polygon(Q(92, 48, 104, 48, 104, 82, 92, 82), fill=(206, 214, 221)); q.polygon(Q(112, 54, 164, 53, 169, 66, 112, 67), fill=(38, 58, 76)); q.line(Q(130, 47, 130, 12), fill=(70, 84, 98), width=2 * z); q.line(Q(52, 84, 52, 40), fill=(70, 84, 98), width=3 * z); q.line(Q(52, 42, 20, 66), fill=(70, 84, 98), width=2 * z)
    b_ = b_.resize((208, 120), Image.LANCZOS); im.alpha_composite(b_, (716, 196)); q = ImageDraw.Draw(im); q.line((763, 300, 763, 440), fill=(24, 52, 64), width=3)
    w_ = words(im, 'OFF', 44, 1020, 200, (255, 255, 255)); words(im, 'CHICAGO', 44 + w_ + 58, 1020, 200, (255, 214, 20)); return im


if __name__ == '__main__':
    im = globals()[sys.argv[1]](); label(im, 34, 28) if sys.argv[1] == 'A' else label(im, 34, 28); save(im, {'A': 'thumb-5-sunk-in-1921.jpg', 'B': 'thumb-4-off-chicago-skyline.jpg'}[sys.argv[1]])
