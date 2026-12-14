"""Thumbnails for video 12, made from the real photos (no big text: the format log asks video 12 to avoid it).

    python3 -I tools/edit/thumb_v12.py      -> video-12/thumbnails/thumb-*.jpg (1280 x 720)
"""
import os, sys
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont, ImageOps
import numpy as np
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
P = os.path.join(ROOT, 'video-12/footage/photos/')
OUT = os.path.join(ROOT, 'video-12/thumbnails/')
TW, TH = 1280, 720
FONT = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
TYPEF = None
for cand in ('/usr/share/fonts/X11/Type1/c0419bt_.pfb', '/usr/share/fonts/truetype/courier/cour.ttf'):
    if os.path.exists(cand): TYPEF = cand


def tone(im, contrast=1.15, soften=0.0):
    g = im.convert('L')
    if soften: g = g.filter(ImageFilter.GaussianBlur(soften))
    g = ImageOps.autocontrast(g, cutoff=0.5); g = ImageEnhance.Contrast(g).enhance(contrast)
    a = np.asarray(g, np.float32) / 255.0
    lo = np.array((22, 20, 17), np.float32); hi = np.array((250, 240, 220), np.float32)
    rgb = lo + a[..., None] * (hi - lo)
    return Image.fromarray(rgb.clip(0, 255).astype(np.uint8))


def crop_to(im, box, size=(TW, TH)):
    return im.crop(box).resize(size, Image.LANCZOS)


def vignette(im, k=0.45):
    a = np.asarray(im, np.float32); h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    v = 1 - k * (((xx - w / 2) / w) ** 2 + ((yy - h / 2) / h) ** 2) * 2.2
    return Image.fromarray((a * v[..., None]).clip(0, 255).astype(np.uint8))


def slip(im, text, xy, size=30):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype(FONT, size)
    except Exception: f = ImageFont.load_default()
    x, y = xy; bb = d.textbbox((0, 0), text, font=f); w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle((x + 4, y + 5, x + w + 34, y + h + 29), fill=(0, 0, 0))
    d.rectangle((x, y, x + w + 30, y + h + 24), fill=(242, 236, 220))
    d.text((x + 15, y + 9), text, font=f, fill=(150, 25, 18))


def save(im, name):
    im.convert('RGB').save(OUT + name, quality=92); print('wrote', name, im.size)


# 1. The 1927 wire photo: a new car coming down the ramp from the ice-locked ship.
w = Image.open(P + 'bangor-ice-locked-wirephoto-1927.jpg')
w2 = w.resize((w.width * 2, w.height * 2), Image.LANCZOS)
t1 = tone(w2, 1.1, soften=2.2).filter(ImageFilter.UnsharpMask(3, 70, 2))
W2, H2 = t1.size
bw_ = W2 - 60; box = (20, 20, 20 + bw_, 20 + int(bw_ * 9 / 16))
im1 = vignette(crop_to(t1, box), 0.5)
slip(im1, '1927', (40, 36), 40)
save(im1, 'thumb-1-car-on-the-ramp.jpg')

# 2. The 1927 postcard: the saved Chryslers lined up in the snow at Copper Harbor.
pc = Image.open(P + 'chryslers-copper-harbor-1927-postcard.jpg')
t2 = tone(pc, 1.12)
pw, ph = t2.size
box = (int(pw * 0.015), int(ph * 0.18), int(pw * 0.015) + int(ph * 0.80 * 16 / 9), int(ph * 0.98))
im2 = vignette(crop_to(t2, box), 0.45)
slip(im2, 'COPPER HARBOR · 1927', (40, 36), 34)
save(im2, 'thumb-2-cars-in-the-snow.jpg')

# 3. Split: the ship about 1900 | one of her cars coming off the ice in 1927.
b = Image.open(P + 'city-of-bangor-loc-det-4a22094.jpg')
tb = tone(b, 1.1); bw, bh = tb.size
ch_ = int(bh * 0.50); cw_ = int(ch_ * 0.889); cx_ = int(bw * 0.66); cy_ = int(bh * 0.56)
left = tb.crop((cx_ - cw_ // 2, cy_ - ch_ // 2, cx_ + cw_ // 2, cy_ + ch_ // 2)).resize((TW // 2, TH), Image.LANCZOS)
right = t1.crop((int(W2 * 0.33), int(H2 * 0.0), int(W2 * 0.33) + int(H2 * 0.98 * 0.889), int(H2 * 0.98))).resize((TW // 2, TH), Image.LANCZOS)
im3 = Image.new('RGB', (TW, TH)); im3.paste(left, (0, 0)); im3.paste(right, (TW // 2, 0))
im3 = vignette(im3, 0.35)
d = ImageDraw.Draw(im3); d.rectangle((TW // 2 - 4, 0, TW // 2 + 4, TH), fill=(242, 236, 220))
slip(im3, 'CITY OF BANGOR', (34, 34), 32); slip(im3, '1927', (TW // 2 + 34, 34), 36)
save(im3, 'thumb-3-ship-and-car.jpg')
