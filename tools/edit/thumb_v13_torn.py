"""Video 13, new thumbnail (25 Dec 2026): the real 1927 photograph of the Carl D. Bradley, torn in two, and the owners' words.
No wreck, no robot, no words across the top: videos 10, 13 and 14 all had that. Film 14:59: "the company announced that she
lay on the bottom in one piece"; 15:52: "Two pieces. Just as the survivors had said."
Photo: Marine Review, May 1927 (public domain). Usage: python3 tools/edit/thumb_v13_torn.py"""
import os
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; W, H = 1920, 1080
BLACK, BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
rng = np.random.default_rng(1927)
# background: a dark red table top with a little grain and a vignette
yy, xx = np.mgrid[0:H, 0:W]; v = 1 - .55 * (((xx - W * .5) / (W * .62)) ** 2 + ((yy - H * .42) / (H * .75)) ** 2); v = np.clip(v, .28, 1)
g = rng.normal(0, 5, (H, W)); bg = np.stack([np.clip(c * v + g, 0, 255) for c in (158, 26, 22)], -1).astype('uint8'); im = Image.fromarray(bg).convert('RGBA')
# the photograph, cut out of the page
p = Image.open(R + 'video-13/footage/photos/bradley-1927-04-on-the-ways-lorain.jpg').convert('L').crop((118, 14, 2862, 1092))
p = ImageOps.autocontrast(p, cutoff=(1, 1)); p = Image.fromarray(cv2.bilateralFilter(cv2.medianBlur(np.array(p), 5), 11, 46, 9)).filter(ImageFilter.GaussianBlur(1.4))   # the printer's dots of 1927
pw = 1760; ph = round(pw * p.height / p.width); p = p.resize((pw, ph), Image.LANCZOS)
p = ImageEnhance.Contrast(p).enhance(1.28); p = ImageOps.colorize(p, (14, 13, 12), (246, 240, 226), mid=(120, 116, 108)); p = p.filter(ImageFilter.UnsharpMask(3, 95, 4))
m = 20; f = Image.new('RGB', (pw + 2 * m, ph + 2 * m), (243, 238, 226)); f.paste(p, (m, m)); FW, FH = f.size        # white border of an old print


def tear(x0, amp, seed):
    r = np.random.default_rng(seed); n = FH; a = np.zeros(n)
    for step, k in ((130, 1.0), (46, .5), (15, .24), (5, .12)): a += k * np.interp(np.arange(n), np.arange(0, n + step, step), r.normal(0, 1, len(np.arange(0, n + step, step))))
    return x0 + amp * a + np.linspace(46, -46, n)


line = tear(FW * .485, 24, 7); fib = 15 + 9 * np.abs(np.interp(np.arange(FH), np.arange(0, FH + 26, 26), np.random.default_rng(3).normal(0, 1, len(np.arange(0, FH + 26, 26)))))
X = np.arange(FW)[None, :]; L = X < line[:, None]; Rr = ~L


def half(mask, edge):                                                    # edge: the band of bare paper along the tear
    a = np.array(f); paper = np.random.default_rng(11).normal(236, 7, (FH, FW, 1)).clip(205, 252) * np.array([[[1, .985, .95]]]); a = np.where(edge[..., None], paper, a).astype('uint8')
    o = Image.fromarray(a).convert('RGBA'); o.putalpha(Image.fromarray((mask * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8))); return o


left = half(L, L & (X > (line - fib * .55)[:, None])); right = half(Rr, Rr & (X < (line + fib * 1.7)[:, None]))


def lay(o, box, cx, cy, ang):
    o = o.crop(box).rotate(ang, Image.BICUBIC, expand=True); x, y = round(cx - o.width / 2), round(cy - o.height / 2)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); s = Image.new('RGBA', o.size, (0, 0, 0, 235)); s.putalpha(ImageChops.multiply(o.getchannel('A'), Image.new('L', o.size, 215))); sh.alpha_composite(s, (max(0, x + 16), max(0, y + 24)) if x + 16 >= 0 else (0, max(0, y + 24)), (max(0, -(x + 16)), 0))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20))); im.alpha_composite(o, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


cut = int(line.mean()); lay(left, (0, 0, cut + 110, FH), 455, 334, 3.2); lay(right, (cut - 110, 0, FW, FH), 1446, 364, -4.2)
d = ImageDraw.Draw(im); fo = ImageFont.truetype(BLACK, 190); a, b = '\u201cONE PIECE,\u201d', 'THEY SAID'; fb = ImageFont.truetype(BLACK, 190); s1 = d.textlength(a, font=fo); s2 = d.textlength(b, font=fb)


def words(txt, x, base, font, col):
    lay2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay2).text((x + 6, base + 9), txt, font=font, fill=(0, 0, 0, 240), stroke_width=15, stroke_fill=(0, 0, 0, 240), anchor='ls')
    im.alpha_composite(lay2.filter(ImageFilter.GaussianBlur(8))); ImageDraw.Draw(im).text((x, base), txt, font=font, fill=col, stroke_width=13, stroke_fill=(16, 8, 8), anchor='ls')


k = 190
while True:
    fo = ImageFont.truetype(BLACK, k); s1, s2 = d.textlength(a, font=fo), d.textlength(b, font=fo)
    if s1 + s2 + .22 * k <= W - 150: break
    k -= 2
x = (W - s1 - s2 - .22 * k) / 2; words(a, x, 934, fo, (255, 255, 255)); words(b, x + s1 + .22 * k, 934, fo, (255, 214, 20)); print('font', k)
ft = ImageFont.truetype(BOLD, 27); t = 'REAL PHOTO, 1927'; tw = d.textlength(t, font=ft); d = ImageDraw.Draw(im); d.rounded_rectangle((34, 28, 34 + tw + 28, 74), 6, fill=(8, 12, 18, 235)); d.text((48, 34), t, font=ft, fill='white')
o = R + 'video-13/thumbnails/thumb-7-torn-photo.jpg'; im.convert('RGB').save(o, quality=91, optimize=True); print(o, os.path.getsize(o) // 1024, 'KB')
