"""Thumbnails of video 22 from the owner's painting 058: the front of the 1925 car in the wreck, the words on the dark left side.
    python3 video-22/thumbnails/make_thumbs.py"""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; F2 = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
a = cv2.imread(os.path.join(D, '../images/058.jpg')); s = 1.36; x0, y0 = 268, 196
c = cv2.warpAffine(a, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (1280, 720), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
y, x = np.mgrid[0:720, 0:1280].astype(np.float32); T = lambda u, v: ((u - x0) * s, (v - y0) * s); g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY)[..., None]
bell = lambda cx, cy, rx, ry: np.exp(-(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2))[..., None]
cx, cy = T(900, 450); k = bell(cx, cy, 430, 330)                                                         # the strong light on the front of the car, warm
c = c * (1 - k) + np.clip((c - .05) * 1.95 + .03, 0, 1) * np.float32((.84, 1.0, 1.10)) * k
for u, v in ((905, 418), (1027, 413)):                                                                    # the two headlights
    lx, ly = T(u, v)
    for r, f in ((30, .55), (80, .22)): c = c + bell(lx, ly, r, r) * np.float32((.55, .88, 1.0)) * f * (.35 + g)
d = np.clip((760 - x) / 560, 0, 1)[..., None]; c = c * (1 - .80 * d ** .8) + np.float32((.10, .055, .02)) * d * .55      # the quiet side for the words
c = np.clip(c, 0, 1); im0 = Image.fromarray((cv2.cvtColor(c.astype(np.float32), cv2.COLOR_BGR2RGB) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.8, 60, 3)).convert('RGBA')
def make(out, L):
    im = im0.copy(); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); J = [(t, X, Y, ImageFont.truetype(F, z), q) for t, X, Y, z, q in L]
    for t, X, Y, f, q in J: d.text((X + 5, Y + 7), t, font=f, fill=(0, 0, 0, 235), stroke_width=9, stroke_fill=(0, 0, 0, 235))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im)
    for t, X, Y, f, q in J: d.text((X, Y), t, font=f, fill=q, stroke_width=4, stroke_fill='#0B1016')
    f = ImageFont.truetype(F2, 17); d.rounded_rectangle((24, 680, 158, 708), 5, fill=(8, 10, 16, 215)); d.text((34, 684), 'ILLUSTRATION', font=f, fill='#FFFFFF')
    im.convert('RGB').save(os.path.join(D, out), quality=94)
make('thumb-1-sunk-on-purpose.jpg', [('SUNK ON', 34, 62, 138, '#FFFFFF'), ('PURPOSE?', 34, 206, 138, '#FFC928')])
make('thumb-2-still-inside.jpg', [('STILL', 34, 60, 190, '#FFFFFF'), ('INSIDE', 34, 250, 190, '#FFC928')])
