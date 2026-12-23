"""Video 17 thumbnails (23 Dec 2026), three clearly different ones for Test & Compare.
1 SEALED / AFTER SHE SANK   the real note of 11 Nov 1975 (page 407, names blurred) over our illustration of the ship
2 2 CRACKS                  our illustration of a cracked hatch beam (Flow image 004), one orange circle, the ship behind the words
3 HER LAST INSPECTION       the real form of 31 Oct 1975 (page 364), its own words "General condition satisfactory" highlighted
Nothing is written or stamped on the real pages except our orange highlight. Usage: python3 thumb_v17.py"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1920, 1080
R = '/home/user/YouTube-/'; O = R + 'video-17/thumbnails/'; F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
YEL, WHI, ORA = (255, 212, 0), (255, 255, 255), (255, 122, 20)


def cover(f, box=None, w=W, h=H, bright=1.0, contrast=1.08, sat=1.1):
    im = Image.open(f).convert('RGB')
    if box: a, b, c, d = box; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
    s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x, y = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x, y, x + w, y + h)).filter(ImageFilter.UnsharpMask(3, 70, 2))
    return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(bright)).enhance(contrast)).enhance(sat).convert('RGBA')


def words(im, txt, xy, size, col, stroke=9):
    f = ImageFont.truetype(F, size); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).text((xy[0] + 8, xy[1] + 12), txt, font=f, fill=(0, 0, 0, 235), stroke_width=stroke, stroke_fill=(0, 0, 0, 235))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10))); ImageDraw.Draw(im).text(xy, txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(6, 10, 16)); return f.getbbox(txt)


def shade(im, box, a, blur=90):
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).rectangle(box, fill=a); im.paste(Image.new('RGBA', (W, H), (5, 10, 16, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(blur)))


def paste(im, n, xy, sh=20):
    s = Image.new('RGBA', im.size, (0, 0, 0, 0)); s.paste(Image.new('RGBA', n.size, (0, 0, 0, 220)), (xy[0] + 16, xy[1] + 24), n.split()[3]); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(sh))); im.paste(n, xy, n)


def ring(im, box, w=16):
    S = 3; l = Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(l); b = [v * S for v in box]
    d.ellipse([b[0] + 8 * S, b[1] + 12 * S, b[2] + 8 * S, b[3] + 12 * S], outline=(0, 0, 0, 170), width=w * S); d.ellipse(b, outline=ORA + (255,), width=w * S); im.alpha_composite(l.resize((W, H), Image.LANCZOS))


def save(im, n): im.convert('RGB').save(O + n, quality=90, optimize=True); print(n)


# 1
im = cover(R + 'video-03/images/046.jpg', (0.015, 0.03, 0.985, 1.0), bright=1.18); shade(im, (0, int(H * .56), W, H), 225)
n = Image.open(R + 'video-17/pages/p407.jpg').convert('RGB'); n = n.crop((int(n.width * .01), int(n.height * .004), int(n.width * .985), int(n.height * .325))); n = n.resize((985, int(985 * n.height / n.width)), Image.LANCZOS)
n = ImageEnhance.Contrast(n).enhance(1.14).convert('RGBA').rotate(3.2, expand=True, resample=Image.BICUBIC); paste(im, n, (900, 512))
words(im, 'SEALED', (44, 590), 212, WHI, 10); words(im, 'AFTER SHE SANK', (48, 820), 88, YEL, 7); save(im, 'thumb-1-sealed.jpg')
# 2
im = cover(R + 'video-17/images/004.jpg', (0.31, 0.09, 0.93, 0.71), bright=1.24, contrast=1.16, sat=1.2); shade(im, (int(W * .50), 0, W, H), 135, 150)
ring(im, (400, 230, 690, 860), 20); words(im, '2', (1060, 40), 560, YEL, 14); words(im, 'CRACKS', (872, 630), 246, WHI, 11); save(im, 'thumb-2-two-cracks.jpg')
# 3
im = cover(R + 'video-03/images/052.jpg', bright=1.18, contrast=1.1); shade(im, (0, int(H * .60), W, H), 205)
p = Image.open(R + 'video-17/pages/p364.jpg').convert('RGB'); a = p.crop((int(p.width * .0), int(p.height * .500), int(p.width * .93), int(p.height * .735))); a = a.resize((1560, int(1560 * a.height / a.width)), Image.LANCZOS); a = ImageEnhance.Contrast(a).enhance(1.2)
hl = Image.new('RGBA', a.size, (0, 0, 0, 0)); fx = lambda x: int((x - 0) / .93 * a.width); fy = lambda y: int((y - .500) / .235 * a.height); ImageDraw.Draw(hl).rectangle((fx(.405), fy(.5205), fx(.912), fy(.5475)), fill=ORA + (120,)); a = Image.alpha_composite(a.convert('RGBA'), hl)
a = a.rotate(-2.4, expand=True, resample=Image.BICUBIC); paste(im, a, (330, 560)); words(im, 'HER LAST', (56, 40), 190, WHI, 10); words(im, 'INSPECTION', (56, 236), 190, YEL, 10); save(im, 'thumb-3-last-inspection.jpg')
