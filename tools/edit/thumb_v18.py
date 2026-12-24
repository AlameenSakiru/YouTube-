"""Video 18 thumbnails (24 Dec 2026). 1 SUNK ON PURPOSE: our illustration of the sinking (022), bright, the gunboat behind her.
2 OFF CHICAGO / split level: our illustration of the wreck (023), made bright, under a free photograph of the Chicago lakefront.
Both carry a small ILLUSTRATION label; the lower right corner stays free for YouTube's time. Usage: python3 thumb_v18.py"""
import os, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1920, 1080
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; O = R + 'video-18/thumbnails/'; F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
YEL, WHI = (255, 212, 0), (255, 255, 255); os.makedirs(O, exist_ok=True)


def cover(f, box, bright=1.0, contrast=1.08, sat=1.1):
    im = Image.open(f).convert('RGB'); a, b, c, d = box; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height))); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(3, 80, 2))
    return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(bright)).enhance(contrast)).enhance(sat).convert('RGBA')


def words(im, txt, xy, size, col, stroke=11):
    f = ImageFont.truetype(F, size); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((xy[0] + 8, xy[1] + 12), txt, font=f, fill=(0, 0, 0, 235), stroke_width=stroke, stroke_fill=(0, 0, 0, 235))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10))); ImageDraw.Draw(im).text(xy, txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(6, 10, 16))


def shade(im, box, a, blur=90):
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).rectangle(box, fill=a); im.paste(Image.new('RGBA', (W, H), (4, 12, 24, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(blur)))


def label(im, xy=(34, 28)):
    f = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', 26); d = ImageDraw.Draw(im); w = d.textlength('ILLUSTRATION', font=f); d.rounded_rectangle((xy[0], xy[1], xy[0] + w + 28, xy[1] + 44), 6, fill=(8, 14, 22, 215)); d.text((xy[0] + 14, xy[1] + 6), 'ILLUSTRATION', font=f, fill=(255, 255, 255))


def save(im, n):
    im.convert('RGB').save(O + n, quality=90, optimize=True); t = im.convert('RGB').resize((336, 189), Image.LANCZOS); t.save('/tmp/small-' + n); print(n, os.path.getsize(O + n) // 1024, 'KB')


# 1: bright blue lake, her stern in the air, the gunboat that did it
im = cover(sys.argv[1] if len(sys.argv) > 1 else R + 'video-18/images/022.jpg', (.115, .165, .835, .885), bright=1.10, contrast=1.16, sat=1.34); shade(im, (0, int(H * .66), int(W * .62), H), 150, 130)
words(im, 'SUNK', (46, 520), 262, WHI, 13); words(im, 'ON PURPOSE', (50, 806), 180, YEL, 12); label(im); save(im, 'thumb-1-sunk-on-purpose.jpg')
# 2: the whole boat, empty, in the mist
im = cover(R + 'video-18/images/003.jpg', (.075, .035, .925, .885), bright=1.16, contrast=1.24, sat=1.30); shade(im, (0, 0, W, int(H * .20)), 90, 110)
words(im, '1 YEAR', (52, 30), 226, WHI, 12); words(im, 'TO LIVE', (884, 30), 226, YEL, 12); label(im, (34, 1004)); save(im, 'thumb-2-one-year-to-live.jpg')
# 3: the wreck, made bright
a = cv2.imread(R + 'video-18/images/023.jpg').astype(np.float32) / 255; a = np.clip(a, 0, 1) ** .56; hsv = cv2.cvtColor((a * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 0] += 5; hsv[..., 1] = np.clip(hsv[..., 1] * 1.12, 0, 255); a = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
cv2.imwrite('/tmp/t18.png', a); im = cover('/tmp/t18.png', (.03, .045, .895, .91), bright=1.06, contrast=1.10, sat=1.12); shade(im, (0, 0, int(W * .60), int(H * .22)), 80, 140)
words(im, 'OFF', (52, 28), 196, WHI, 12); words(im, 'CHICAGO', (470, 28), 196, YEL, 12); label(im, (34, 1004)); save(im, 'thumb-3-off-chicago.jpg')
