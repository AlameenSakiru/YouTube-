"""Second thumbnail for video 20's A/B test: the wreck on the dry floor with the tiny walker (the owner's painting 018)."""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; F2 = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
a = cv2.imread(os.path.join(R, 'video-20/images/018.jpg')); H, W = a.shape[:2]; x0, y0, w = .165, .038, .755
c = cv2.resize(a[int(y0 * H):int((y0 + w) * H), int(x0 * W):int((x0 + w) * W)], (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
y, x = np.mgrid[0:720, 0:1280].astype(np.float32); g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY); c = np.clip(c, 0, 1) ** .80; m = c.mean(2, keepdims=True); c = m + (c - m) * 1.34; c = np.clip((c - .5) * 1.20 + .53, 0, 1)
lx, ly = 416, 602; glow = np.exp(-((x - lx) ** 2 + (y - ly) ** 2) / (2 * 74 ** 2))[..., None]; c = np.clip(c + glow * np.float32((.05, .24, .42)) * (.35 + g[..., None] * 1.6), 0, 1); v = 1 - .42 * np.clip(np.hypot((x - 640) / 860, (y - 400) / 520) - .55, 0, 1); c = c * v[..., None]
im = Image.fromarray((cv2.cvtColor(c, cv2.COLOR_BGR2RGB) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.4, 85, 2)).convert('RGBA')
def words(im, L, x, y, size, gap=.92):
    f = ImageFont.truetype(F, size); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for i, (l, _) in enumerate(L): d.text((x + 5, y + i * size * gap + 7), l, font=f, fill=(0, 0, 0, 235), stroke_width=9, stroke_fill=(0, 0, 0, 235))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im)
    for i, (l, q) in enumerate(L): d.text((x, y + i * size * gap), l, font=f, fill=q, stroke_width=4, stroke_fill='#0B1016')
    return im
im = words(im, [('STILL', '#FFFFFF'), ('LOADED', '#FFC928')], 36, 8, 138); d = ImageDraw.Draw(im); f = ImageFont.truetype(F2, 17); d.rounded_rectangle((36, 678, 170, 706), 5, fill=(8, 10, 16, 215)); d.text((46, 682), 'ILLUSTRATION', font=f, fill='#FFFFFF')
im.convert('RGB').save(os.path.join(R, 'video-20/thumbnails/thumb-2-still-loaded.jpg'), quality=93)
