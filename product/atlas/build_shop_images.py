"""Shop pictures, second set (24 December 2026): big words that can be read on a phone, real pages only.

    python3 build_all.py            # first, once: the pictures are made from the finished PDFs
    python3 build_shop_images.py    # -> store-images-v2/1-cover.jpg ... 5-what-you-get.jpg and post-square.jpg

Everything shown is a real page of the product. The frame, the wall and the tablet are drawings.
"""
import os
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, 'out', 'Great-Lakes-Shipwreck-Atlas')
OUT = os.path.join(HERE, 'store-images-v2')
F = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
WHITE, GOLD, PALE, NAVY = (255, 255, 255), (255, 206, 84), (196, 212, 224), (14, 30, 46)


def page(rel, n, width):
    pg = pdfium.PdfDocument(os.path.join(ROOT, rel))[n]
    return pg.render(scale=width / pg.get_size()[0]).to_pil().convert('RGB')


def font(w, s): return ImageFont.truetype(F % w, s)


def back(w, h, top=(26, 52, 76), low=(9, 20, 32)):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for i in range(h):
        t = i / h; d.line([(0, i), (w, i)], fill=tuple(int(a + (b - a) * t) for a, b in zip(top, low)))
    return im.convert('RGBA')


def put(c, im, x, y, angle=0, border=0, blur=26, off=(12, 20), dark=0.6, radius=0):
    if border:
        b = Image.new('RGB', (im.width + 2 * border, im.height + 2 * border), 'white'); b.paste(im, (border, border)); im = b
    im = im.convert('RGBA')
    if radius:
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=255); im.putalpha(m)
    im = im.rotate(angle, expand=True, resample=Image.BICUBIC); sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    k = Image.new('RGBA', im.size, (0, 0, 0, 255)); k.putalpha(im.split()[3].point(lambda v: int(v * dark))); sh.paste(k, (x + off[0], y + off[1]), k)
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); c.paste(im, (x, y), im)


def text(c, xy, t, f, fill, anchor='la'): ImageDraw.Draw(c).text(xy, t, font=f, fill=fill, anchor=anchor)


def save(c, name): c.convert('RGB').save(os.path.join(OUT, name), quality=92); print(name, c.size)


def cover(w, h, name):
    c = back(w, h); wall = page('1 Wall map/wall-map-36x24in.pdf', 0, 1240 if w > h else 940); g = page('3 Guidebook/guidebook.pdf', 0, 300 if w > h else 270)
    if w > h:
        put(c, wall, 700, 84, -4, 14); put(c, g, 1214, 566, 6, 8)
        x, y = 64, 210
        text(c, (x, y), '50', font('Black', 260), WHITE); text(c, (x, y + 262), 'SHIPWRECKS', font('Black', 88), WHITE); text(c, (x, y + 354), 'ONE MAP', font('Black', 88), GOLD)
        text(c, (x, y + 506), 'Wall map + 62-page guidebook', font('SemiBold', 40), WHITE); text(c, (x, y + 560), 'Instant download. Read it on', font('Medium', 34), PALE); text(c, (x, y + 602), 'screen, or print it.', font('Medium', 34), PALE)
    else:
        put(c, wall, 100, 338, -3, 12); put(c, g, 868, 700, 6, 8)
        text(c, (w // 2, 66), '50 SHIPWRECKS', font('Black', 128), WHITE, 'ma'); text(c, (w // 2, 200), 'ONE MAP', font('Black', 128), GOLD, 'ma')
        text(c, (w // 2, h - 74), 'Wall map + 62-page guidebook', font('SemiBold', 46), WHITE, 'ma')
    save(c, name)


def tablet():
    c = back(1600, 1000); p = page('3 Guidebook/guidebook.pdf', 6, 610); p = p.crop((0, 24, 610, 24 + 770))
    b = Image.new('RGB', (p.width + 56, p.height + 56), (16, 18, 22)); b.paste(p, (28, 28)); put(c, b, 860, 86, 0, 0, 34, (16, 26), .65, 34)
    x, y = 72, 190
    text(c, (x, y), 'NO PRINTER', font('Black', 108), WHITE); text(c, (x, y + 112), 'NEEDED', font('Black', 108), GOLD)
    for i, t in enumerate(('One page for every wreck:', 'the map, the facts, the story,', 'and how you can see it today.')): text(c, (x, y + 276 + i * 56), t, font('SemiBold', 44), WHITE)
    text(c, (x, y + 484), 'PDF: opens on a tablet, a computer', font('Medium', 34), PALE); text(c, (x, y + 526), 'or a phone.', font('Medium', 34), PALE)
    save(c, '2-no-printer-needed.jpg')


def wallpic():
    w, h = 1600, 1000; c = back(w, h, (66, 92, 98), (46, 66, 72)); glow = Image.new('L', (w, h), 0); ImageDraw.Draw(glow).ellipse((280, -260, 1320, 900), fill=120)
    c.paste((206, 214, 200, 255), (0, 0), glow.filter(ImageFilter.GaussianBlur(150))); d = ImageDraw.Draw(c)
    d.rectangle((0, 880, w, 900), fill=(38, 52, 57, 255)); d.rectangle((0, 900, w, h), fill=(92, 66, 46, 255))
    for i in range(0, w, 210): d.line([(i, 900), (i - 70, h)], fill=(74, 52, 36, 255), width=3)
    m = page('1 Wall map/wall-map-36x24in.pdf', 0, 900); fr = Image.new('RGB', (m.width + 92, m.height + 92), (58, 38, 25)); fd = ImageDraw.Draw(fr)
    fd.rectangle((8, 8, fr.width - 9, fr.height - 9), outline=(104, 72, 48), width=5); fd.rectangle((30, 30, fr.width - 31, fr.height - 31), fill=(247, 244, 236)); fr.paste(m, (46, 46))
    put(c, fr, 304, 172, 0, 0, 30, (10, 26), .62)
    text(c, (w // 2, 44), 'ON YOUR WALL', font('Black', 104), WHITE, 'ma'); text(c, (w // 2, 926), 'Print it at home or at any print shop, up to 36 x 24 in. Frame not included.', font('SemiBold', 34), WHITE, 'ma')
    save(c, '3-on-your-wall.jpg')


def closeup():
    c = back(1600, 1000); m = page('1 Wall map/wall-map-36x24in.pdf', 0, 5200)
    z = m.crop((2060, 760, 2060 + 1600, 760 + 830)); c.paste(z, (0, 170)); d = ImageDraw.Draw(c); d.rectangle((0, 0, 1600, 170), fill=NAVY + (255,)); d.rectangle((0, 164, 1600, 170), fill=GOLD + (255,))
    text(c, (56, 34), 'EVERY WRECK HAS A NUMBER AND A NAME', font('Black', 66), WHITE); save(c, '4-map-close-up.jpg')


def tiles():
    c = back(1600, 1000); text(c, (800, 44), 'WHAT YOU GET', font('Black', 96), WHITE, 'ma')
    items = [('1', 'wall map', '1 Wall map/wall-map-36x24in.pdf', 0), ('5', 'lake maps', '2 Lake maps/lake-maps-letter.pdf', 1), ('62', 'guidebook pages', '3 Guidebook/guidebook.pdf', 0), ('50', 'wreck cards', '4 Wreck cards/wreck-cards.pdf', 0)]
    for i, (n, t, f, k) in enumerate(items):
        x = 40 + i * 390; d = ImageDraw.Draw(c); d.rounded_rectangle((x, 190, x + 350, 880), 22, fill=(20, 42, 62, 255))
        im = page(f, k, 300); im.thumbnail((300, 330)); put(c, im, x + (350 - im.width) // 2, 222 + (330 - im.height) // 2, 0, 5, 14, (5, 9), .5)
        text(c, (x + 175, 590), n, font('Black', 150), GOLD, 'ma'); text(c, (x + 175, 770), t, font('SemiBold', 38), WHITE, 'ma')
    text(c, (800, 916), 'Instant download. PDF files: read them on screen, or print them.', font('SemiBold', 38), PALE, 'ma'); save(c, '5-what-you-get.jpg')


def thumb():
    """The square Gumroad thumbnail: it is shown very small, so only the five lakes, the numbered wrecks and four words."""
    n = 1200; pg = page('3 Guidebook/guidebook.pdf', 3, 1500); g = pg.convert('L'); w, h = g.size; px = g.load()
    dark = lambda y: sum(px[x, y] < 110 for x in range(int(w * .1), int(w * .9), 5)) > .8 * len(range(int(w * .1), int(w * .9), 5))
    rows = [y for y in range(int(h * .13), int(h * .75)) if dark(y)]; top, low = rows[0], rows[-1]          # the frame of the map
    cols = [x for x in range(w) if sum(px[x, y] < 110 for y in range(top, low, 7)) > .8 * len(range(top, low, 7))]
    m = pg.crop((cols[0] + 5, top + 5, cols[-1] - 4, low - 4)); m = m.resize((n, round(n * m.height / m.width)), Image.LANCZOS)
    c = back(n, n, (22, 46, 68), (14, 30, 46)); y = 330; c.paste(m.crop((0, max(0, m.height - (n - y)) // 2, n, max(0, m.height - (n - y)) // 2 + n - y)), (0, y))
    d = ImageDraw.Draw(c); d.rectangle((0, y - 10, n, y), fill=GOLD + (255,))
    text(c, (n // 2, 34), '50 SHIPWRECKS', font('Black', 131), WHITE, 'ma'); text(c, (n // 2, 168), 'ONE MAP', font('Black', 131), GOLD, 'ma')
    save(c, 'atlas-thumbnail-square.jpg')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    cover(1600, 1000, '1-cover.jpg'); tablet(); wallpic(); closeup(); tiles(); cover(1200, 1200, 'post-square.jpg'); thumb()
