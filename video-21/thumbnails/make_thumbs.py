"""Video 21: thumbnails from the owner's own paintings (1280 x 720).
    python3 video-21/thumbnails/make_thumbs.py"""
import os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(H); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; W_, H_ = 1280, 720; WHITE, YEL = (255, 255, 255), (255, 210, 26)


def pic(n, x0, y0, w):
    a = cv2.imread(os.path.join(V, 'images', n + '.jpg')); h = w * H_ / W_; a = a[int(y0):int(y0 + h), int(x0):int(x0 + w)]; return cv2.resize(a, (W_, H_), interpolation=cv2.INTER_AREA if w > W_ else cv2.INTER_CUBIC).astype(np.float32)


def grade(a, gain=1.25, con=1.12, sat=1.22, sharp=.7):
    a = a / 255 * gain; g = a @ np.float32((.114, .587, .299)); a = g[..., None] + (a - g[..., None]) * sat; a = np.clip(a, 0, None); a = a / (1 + .28 * a ** 2); a = np.clip((a - .30) * con + .30, 0, 1) * 255; return np.clip(a + sharp * (a - cv2.GaussianBlur(a, (0, 0), 2)), 0, 255)


def glow(a, x, y, rx, ry, k, col=(1, 1, 1)):
    yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); m = np.exp(-(((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2)); return np.clip(a * (1 + k * m[..., None] * np.float32(col[::-1])), 0, 255)


def words(im, L, squeeze=.84):
    """L = [(text, x, y of the base line, size, colour)]: heavy letters, a little narrow, black edge and soft shadow."""
    for t, x, y, z, c in L:
        f = ImageFont.truetype(F, z); b = f.getbbox(t, anchor='ls'); w, h = b[2] - b[0] + 60, b[3] - b[1] + 60; q = Image.new('L', (w, h), 0); ImageDraw.Draw(q).text((30 - b[0], 30 - b[1]), t, font=f, fill=255, anchor='ls'); q = q.resize((int(w * squeeze), h), Image.LANCZOS); E = np.asarray(q).astype(np.float32) / 255; e = cv2.dilate(E, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))); X, Y = int(x - 30 * squeeze), int(y - 30 + b[1]); full = Image.new('L', im.size, 0); full.paste(Image.fromarray((e * 255).astype(np.uint8)), (X, Y)); sh = full.filter(ImageFilter.GaussianBlur(14)); im.paste((0, 0, 0), (0, 7), sh.point(lambda v: min(255, int(v * 1.0)))); im.paste((6, 10, 18), (0, 0), full); top = Image.new('L', im.size, 0); top.paste(q, (X, Y)); im.paste(c, (0, 0), top)
    return im


def tag(im, x=22, y=676): d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 19); w = d.textlength('ILLUSTRATION', font=f); d.rectangle((x - 9, y - 6, x + w + 9, y + 27), fill=(8, 14, 24)); d.text((x, y), 'ILLUSTRATION', font=f, fill=(255, 255, 255)); return im


def save(im, name): im.save(os.path.join(H, name), quality=93, subsampling=0); print(name, os.path.getsize(os.path.join(H, name)) // 1024, 'KB')


rgb = lambda a: Image.fromarray(cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))

if __name__ == '__main__':
    x0, y0, w = 330, 20, 2090; X = lambda px: W_ * (px * 2752 - x0) / w; Y = H_ * (.30 * 1536 - y0) / (w * H_ / W_)
    p = pic('001', x0, y0, w); p = glow(p, X(.600), Y - 30, 150, 130, -.42); a = grade(p, 1.70, 1.24, 1.32); a = glow(a, X(.410), Y, 74, 92, .80, (1.0, .93, .78)); yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); a *= (1 - .55 * np.clip((yy - 470) / 250, 0, 1))[..., None] * (1 - .30 * np.clip(np.abs(xx - 640) / 640 - .62, 0, 1) / .38)[..., None]
    save(tag(words(rgb(a), [('SINCE', 38, 640, 168, WHITE), ('1780', 768, 640, 212, YEL)]), 1108, 22), 'thumb-1-since-1780.jpg')
    b = grade(pic('060', 1130, 300, 1090), 1.34, 1.18, 1.22); b = glow(b, 640, 330, 380, 260, .34, (1.0, .92, .7)); save(tag(rgb(b)), 'thumb-2-do-not-touch.jpg')
