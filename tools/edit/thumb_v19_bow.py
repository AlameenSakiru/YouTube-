"""Second thumbnail for video 19: her bow in the dark, lit by the robot (the owner's painting 016), 200 FEET MISSING."""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; F2 = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
a = cv2.imread(os.path.join(R, 'video-19/images/016.jpg')); H, W = a.shape[:2]; x0, y0, w = .035, .0, .895
c = cv2.resize(a[int(y0 * H):int((y0 + w) * H), int(x0 * W):int((x0 + w) * W)], (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32)[..., ::-1] / 255
y, x = np.mgrid[0:720, 0:1280].astype(np.float32); hsv = cv2.cvtColor(c, cv2.COLOR_RGB2HSV); hue = hsv[..., 0]; water = np.clip((hsv[..., 1] - .18) / .22, 0, 1) * ((hue > 165) & (hue < 205)); water = cv2.GaussianBlur(water.astype(np.float32), (0, 0), 1.6)
hull = 1 - water; hull = cv2.GaussianBlur(hull, (0, 0), 1.0)
lx, ly = 868, 598                                                                                   # the robot's lamps; the beam goes left onto the bow
dx, dy = lx - x, y - ly; ang = np.arctan2(dy + dx * .34, np.maximum(dx, 1)); beam = np.exp(-(ang / .40) ** 2) * (dx > 0) * np.exp(-np.maximum(dx, 0) / 560); near = np.exp(-((x - lx) ** 2 + (y - ly) ** 2) / (2 * 95 ** 2)); beam = cv2.GaussianBlur(beam.astype(np.float32), (0, 0), 5)
deep = np.stack([.012 + .030 * (1 - y / 720), .085 + .165 * (1 - y / 720) * np.exp(-((x - 700) / 760) ** 2), .150 + .235 * (1 - y / 720) * np.exp(-((x - 700) / 760) ** 2)], -1)
g = c.mean(2, keepdims=True); ship = np.clip(g + (c - g) * 1.5, 0, 1) ** 1.10; ship = ship * (np.float32((.54, .62, .70)) + beam[..., None] * np.float32((1.95, 1.60, 1.12)) + .16 * np.clip(1 - y / 420, 0, 1)[..., None])
sea = deep + .20 * (c - cv2.GaussianBlur(c, (0, 0), 12)) + beam[..., None] * np.float32((.30, .36, .30)) * .85
o = sea * (1 - hull[..., None]) + ship * hull[..., None]; o = o + near[..., None] * np.float32((.50, .46, .30)) * .75
r = np.random.default_rng(19)
for _ in range(260):
    px, py = r.uniform(560, 1279), r.uniform(120, 700)
    if hull[int(py), int(px)] > .25: continue
    k = float(beam[int(py), int(px)]) + .10; s = r.uniform(.8, 2.0); cv2.circle(o, (int(px), int(py)), max(1, int(s)), tuple(float(q) for q in np.clip(o[int(py), int(px)] + k * .75, 0, 1)), -1, cv2.LINE_AA)      # what floats in the light
v = 1 - .40 * np.clip(np.hypot((x - 620) / 900, (y - 380) / 520) - .55, 0, 1); o = np.clip(o * v[..., None], 0, 1)
im = Image.fromarray((o * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.5, 80, 2)).convert('RGBA'); d = ImageDraw.Draw(im)
def right(im, L, xr, y, size, gap=.93):
    f = ImageFont.truetype(F, size); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); X = [xr - d.textlength(l, font=f) for l, _ in L]
    for i, (l, _) in enumerate(L): d.text((X[i] + 5, y + i * size * gap + 7), l, font=f, fill=(0, 0, 0, 235), stroke_width=9, stroke_fill=(0, 0, 0, 235))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im)
    for i, (l, q) in enumerate(L): d.text((X[i], y + i * size * gap), l, font=f, fill=q, stroke_width=4, stroke_fill='#0B1016')
    return im
im = right(im, [('200 FEET', '#FFD21F'), ('MISSING', '#FFFFFF')], 1250, 8, 119); d = ImageDraw.Draw(im); f = ImageFont.truetype(F2, 17); d.rounded_rectangle((24, 678, 158, 706), 5, fill=(8, 10, 16, 215)); d.text((34, 682), 'ILLUSTRATION', font=f, fill='#FFFFFF')
im.convert('RGB').save(os.path.join(R, 'video-19/thumbnails/thumb-3-200-feet-missing.jpg'), quality=93)
