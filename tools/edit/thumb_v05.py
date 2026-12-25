"""Video 5, new thumbnail (25 Dec 2026): the captain of the Myron on the roof of his pilothouse (our illustration 030).
"20+": a report of 1919 gives 20 hours, the public library in Sault Ste. Marie 20 to almost 40.
It replaces the drained lake bed, which looked like video 4's thumbnail. Usage: python3 tools/edit/thumb_v05.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; W, H = 1920, 1080
BLACK, BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
im = Image.open(R + 'video-05/images/030.jpg').convert('RGB'); w, h = im.size; x0, y0, cw = int(.012 * w), int(.062 * h), int(.868 * w); ch = round(cw * 9 / 16)
im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 90, 2))
im = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.20)).enhance(1.16)).enhance(1.28).convert('RGBA')
g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).rectangle((0, int(H * .56), int(W * .47), H), fill=165); im.paste(Image.new('RGBA', (W, H), (3, 12, 24, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(120)))


def fit(txt, width):
    s = 60
    while ImageDraw.Draw(im).textlength(txt, font=ImageFont.truetype(BLACK, s + 2)) <= width: s += 2
    return ImageFont.truetype(BLACK, s)


def words(txt, x, base, width, col, stroke):
    f = fit(txt, width); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((x + 7, base + 10), txt, font=f, fill=(0, 0, 0, 235), stroke_width=stroke, stroke_fill=(0, 0, 0, 235), anchor='ls')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(im).text((x, base), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(6, 10, 16), anchor='ls'); return f.size


print(words('20+ HOURS', 44, 838, 800, (255, 212, 0), 12), words('ON THIS ROOF', 46, 1000, 800, (255, 255, 255), 10))
f = ImageFont.truetype(BOLD, 26); d = ImageDraw.Draw(im); tw = d.textlength('ILLUSTRATION', font=f); d.rounded_rectangle((34, 28, 34 + tw + 28, 72), 6, fill=(8, 12, 18, 225)); d.text((48, 33), 'ILLUSTRATION', font=f, fill='white')
o = R + 'video-05/thumbnails/thumb-3-20-plus-hours.jpg'; im.convert('RGB').save(o, quality=91, optimize=True); print(o, os.path.getsize(o) // 1024, 'KB')
