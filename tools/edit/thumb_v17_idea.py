"""Video 17 thumbnail ideas (22 Dec 2026): the real note of 11 November 1975 from the Coast Guard's inspection file for the
Edmund Fitzgerald (National Archives at Chicago, NAID 580061499, PDF page 407; US federal record) over our own illustration
of the ship (video 3, Flow image). Nothing is written or stamped on the note itself. Usage: python3 thumb_v17_idea.py NOTE.jpg
NOTE.jpg = page 407 rendered at 200 dpi."""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1920, 1080
F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
V = '/home/user/YouTube-/video-03/images/'; OUT = '/home/user/YouTube-/research/video-17/look/'
src = Image.open(sys.argv[1]).convert('RGB'); nw, nh = src.size
box = (int(nw * .325), int(nh * .168), int(nw * .885), int(nh * .213))     # the two officers' names: blurred (channel rule 12)
src.paste(src.crop(box).filter(ImageFilter.GaussianBlur(nw / 150)), box[:2])
note = src.crop((int(nw * .02), int(nh * .005), int(nw * .93), int(nh * .335)))


def paper(width, ang):
    n = note.resize((width, int(width * note.size[1] / note.size[0])), Image.LANCZOS)
    return ImageEnhance.Contrast(n).enhance(1.12).convert('RGBA').rotate(ang, expand=True, resample=Image.BICUBIC)


def put(im, n, xy):
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste(Image.new('RGBA', n.size, (0, 0, 0, 215)), (xy[0] + 16, xy[1] + 24), n.split()[3])
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20))); im.paste(n, xy, n)


def words(im, txt, xy, size, col, stroke):
    f = ImageFont.truetype(F, size); lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((xy[0] + 8, xy[1] + 12), txt, font=f, fill=(0, 0, 0, 235), stroke_width=stroke, stroke_fill=(0, 0, 0, 235))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(9)))
    ImageDraw.Draw(im).text(xy, txt, font=f, fill=col, stroke_width=stroke, stroke_fill=(6, 10, 16))


def base(f, dy, bright):
    im = Image.open(V + f).convert('RGB'); im = im.resize((W, int(W * im.size[1] / im.size[0])), Image.LANCZOS)
    c = Image.new('RGB', (W, H), (5, 11, 18)); c.paste(im, (0, dy))
    c = ImageEnhance.Contrast(ImageEnhance.Brightness(c).enhance(bright)).enhance(1.1).convert('RGBA')
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).rectangle((0, int(H * .56), W, H), fill=230)
    c.paste(Image.new('RGBA', (W, H), (4, 10, 18, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(85))); return c


# Title and thumbnail tell the two halves: the title says what was found 10 days BEFORE, the picture what happened AFTER.
for name, f, dy, br, a, b in (('1-sealed-after-she-sank', '046.jpg', -70, 1.14, ('SEALED', 214, 10), ('AFTER SHE SANK', 88, 6)),
                              ('2-sealed-the-next-day', '046.jpg', -70, 1.14, ('SEALED', 214, 10), ('THE NEXT DAY', 104, 7))):
    im = base(f, dy, br); put(im, paper(1010, 3.2), (896, 505))
    words(im, a[0], (44, 580), a[1], (255, 255, 255), a[2]); words(im, b[0], (48, 580 + int(a[1] * 1.08)), b[1], (255, 212, 0), b[2])
    im.convert('RGB').save(OUT + 'thumb-idea-%s.jpg' % name, quality=91, optimize=True)
