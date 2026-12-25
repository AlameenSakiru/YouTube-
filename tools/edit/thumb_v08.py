"""Video 8, new thumbnail (25 Dec 2026): salt pillars standing in still water (our illustration 042), SALT DISSOLVES.
No jet of water and no hole in the lake bed: nobody knows yet where the water comes from. The old one ("2,000 FT BELOW")
echoed video 4's "295 FT BELOW". Usage: python3 tools/edit/thumb_v08.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; W, H = 1920, 1080
BLACK, BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
im = Image.open(R + 'video-08/images/042.jpg').convert('RGB'); w, h = im.size; x0, y0, cw = int(.10 * w), int(.045 * h), int(.80 * w); ch = round(cw * 9 / 16); y0 = min(y0, h - ch - 14)
im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 80, 2))
im = Image.eval(im, lambda v: int(255 * (v / 255) ** .62)); im = ImageEnhance.Contrast(im).enhance(1.16)
t = ImageOps.colorize(ImageOps.grayscale(im), (6, 16, 26), (226, 240, 246), mid=(74, 112, 128)); im = Image.blend(im, t, .55); im = ImageEnhance.Color(im).enhance(1.25).convert('RGBA')
s = Image.new('L', (W, H), 0); ImageDraw.Draw(s).rectangle((0, 700, 1560, H), fill=150); im.paste(Image.new('RGBA', (W, H), (4, 10, 18, 255)), (0, 0), s.filter(ImageFilter.GaussianBlur(110)))


def words(txt, x, base, k, col, stroke):
    f = ImageFont.truetype(BLACK, k); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((x + 7, base + 10), txt, font=f, fill=(0, 0, 0, 235), stroke_width=stroke, stroke_fill=(0, 0, 0, 235), anchor='ls')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(im).text((x, base), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(5, 10, 16), anchor='ls'); return ImageDraw.Draw(im).textlength(txt, font=f)


a = words('SALT', 52, 1000, 186, (255, 255, 255), 12); print(a, words('DISSOLVES', 52 + a + 46, 1000, 186, (140, 222, 255), 12))
f = ImageFont.truetype(BOLD, 26); d = ImageDraw.Draw(im); tw = d.textlength('ILLUSTRATION', font=f); d.rounded_rectangle((34, 28, 34 + tw + 28, 72), 6, fill=(8, 12, 18, 225)); d.text((48, 33), 'ILLUSTRATION', font=f, fill='white')
o = R + 'video-08/thumbnails/thumb-3-salt-dissolves.jpg'; im.convert('RGB').save(o, quality=90, optimize=True); print(o, os.path.getsize(o) // 1024, 'KB')
