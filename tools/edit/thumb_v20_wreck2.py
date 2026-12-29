"""STILL LOADED, second version (29 December, after the owner's review): the wreck about a quarter larger, the cordwood in clear light, a stronger lantern, the words in one line over the ship.
    python3 tools/edit/thumb_v20_wreck2.py            painting 018 of the owner"""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; F2 = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
a = cv2.imread(os.path.join(R, 'video-20/images/018.jpg')); H, W = a.shape[:2]; k = .755 * W / 1280; ox, oy = .165 * W, .038 * H; P = lambda x, y: (ox + x * k, oy + y * k)      # P: a point of the first version in the painting
ZOOM = 1.24; w = .755 * W / ZOOM; h = w * 9 / 16; x0 = P(265, 0)[0] - 60 / (1280 / w); y0 = P(0, 690)[1] + 14 / (1280 / w) - h; s = 1280 / w; T = lambda x, y: ((P(x, y)[0] - x0) * s, (P(x, y)[1] - y0) * s)      # T: the same point in this version
M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]); c = cv2.warpAffine(a, M, (1280, 720), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
y, x = np.mgrid[0:720, 0:1280].astype(np.float32); sky = np.clip((250 - y) / 60, 0, 1)[..., None]; c = c * (1 - sky) + cv2.GaussianBlur(c, (0, 0), 1.6) * sky; g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); c = np.clip(c, 0, 1) ** .80; m = c.mean(2, keepdims=True); c = m + (c - m) * 1.34; c = np.clip((c - .5) * 1.20 + .53, 0, 1)
# the cordwood: only the pile (its outline in the first version), feathered; lighter, warmer, more contrast between the log ends and the gaps
pile = np.array([T(*p) for p in ((668, 498), (690, 462), (742, 436), (800, 424), (846, 424), (890, 452), (893, 466), (840, 492), (770, 528), (700, 562), (678, 540))], np.float32); mk = np.zeros((720, 1280), np.float32); cv2.fillPoly(mk, [pile.astype(np.int32)], 1.0); mk = cv2.GaussianBlur(mk, (0, 0), 7)[..., None]
pm = c.mean(2, keepdims=True); lit = pm + (c - pm) * .62; lit = np.clip((lit - .15) * 2.15 + .19, 0, 1) * np.float32((.84, 1.02, 1.12)); c = c * (1 - mk) + np.clip(lit, 0, 1) * mk
# the lantern
lx, ly = T(416, 602)
for r, f in ((58, .62), (150, .62), (300, .30)): c = np.clip(c + np.exp(-((x - lx) ** 2 + (y - ly) ** 2) / (2 * r ** 2))[..., None] * np.float32((.03, .27, .50)) * f * (.30 + g[..., None] * 2.1), 0, 1)
v = 1 - .40 * np.clip(np.hypot((x - 640) / 880, (y - 420) / 540) - .55, 0, 1); c = c * v[..., None]
im = Image.fromarray((cv2.cvtColor(c.astype(np.float32), cv2.COLOR_BGR2RGB) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 55, 4)).convert('RGBA')
f = ImageFont.truetype(F, 160); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh); tw = d.textlength('STILL ', font=f) + 6; X, Y = 40, -10
for t, dx in (('STILL', 0), ('LOADED', tw)): d.text((X + dx + 5, Y + 7), t, font=f, fill=(0, 0, 0, 235), stroke_width=9, stroke_fill=(0, 0, 0, 235))
im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im)
for t, dx, q in (('STILL', 0, '#FFFFFF'), ('LOADED', tw, '#FFC928')): d.text((X + dx, Y), t, font=f, fill=q, stroke_width=4, stroke_fill='#0B1016')
print('words end at', X + tw + d.textlength('LOADED', font=f), 'lantern at', lx, ly)
f = ImageFont.truetype(F2, 17); d.rounded_rectangle((24, 680, 158, 708), 5, fill=(8, 10, 16, 215)); d.text((34, 684), 'ILLUSTRATION', font=f, fill='#FFFFFF')
im.convert('RGB').save(os.path.join(R, 'video-20/thumbnails/thumb-3-still-loaded-closer.jpg'), quality=94)
