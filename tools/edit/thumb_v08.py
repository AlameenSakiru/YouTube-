"""Video 8, new thumbnail (25 Dec 2026): water falling into a salt mine (our illustration 062) and what that does: SALT DISSOLVES.
The old one ("2,000 FT BELOW") echoed video 4's "295 FT BELOW". No yellow block of letters here. Usage: python3 tools/edit/thumb_v08.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; W, H = 1920, 1080
BLACK, BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
im = Image.open(R + 'video-08/images/062.jpg').convert('RGB'); x0, cw = 112, 1152; ch = round(cw * 9 / 16); im = im.crop((x0, 4, x0 + cw, 4 + ch)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 80, 2))
im = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.42)).enhance(1.14)).enhance(1.35)
# the water and its pool a little bluer and brighter, so the eye goes there first
g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g); d.polygon([(1040, 150), (1130, 150), (1110, 520), (1130, 880), (840, 880), (900, 520)], fill=150); d.ellipse((640, 800, 1400, 1010), fill=130)
im = Image.composite(ImageEnhance.Brightness(Image.blend(im, Image.new('RGB', (W, H), (120, 205, 255)), .20)).enhance(1.22), im, g.filter(ImageFilter.GaussianBlur(34))).convert('RGBA')
s = Image.new('L', (W, H), 0); ImageDraw.Draw(s).rectangle((1190, 300, W, 800), fill=150); im.paste(Image.new('RGBA', (W, H), (4, 10, 18, 255)), (0, 0), s.filter(ImageFilter.GaussianBlur(110)))


def words(txt, x, base, width, col, stroke):
    k = 60
    while ImageDraw.Draw(im).textlength(txt, font=ImageFont.truetype(BLACK, k + 2)) <= width: k += 2
    f = ImageFont.truetype(BLACK, k); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((x + 7, base + 10), txt, font=f, fill=(0, 0, 0, 235), stroke_width=stroke, stroke_fill=(0, 0, 0, 235), anchor='ls')
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(im).text((x, base), txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(5, 10, 16), anchor='ls'); return k


print(words('SALT', 1160, 555, 640, (255, 255, 255), 12), words('DISSOLVES', 1164, 712, 716, (140, 222, 255), 10))
f = ImageFont.truetype(BOLD, 26); d = ImageDraw.Draw(im); tw = d.textlength('ILLUSTRATION', font=f); d.rounded_rectangle((34, 1008, 34 + tw + 28, 1052), 6, fill=(8, 12, 18, 225)); d.text((48, 1013), 'ILLUSTRATION', font=f, fill='white')
o = R + 'video-08/thumbnails/thumb-2-salt-dissolves.jpg'; im.convert('RGB').save(o, quality=90, optimize=True); print(o, os.path.getsize(o) // 1024, 'KB')
