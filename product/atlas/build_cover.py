"""The store cover image: the wall map, two guidebook pages and three cards on a dark table. Run after build_all.py.

    python3 build_cover.py            ->  out/cover.jpg (1600 x 1000) and out/cover-square.jpg (1200 x 1200)
"""
import os
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from build_map import HERE

ROOT = os.path.join(HERE, 'out', 'Great-Lakes-Shipwreck-Atlas')
SERIF = '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf'


def page(path, n, width):
    pg = pdfium.PdfDocument(path)[n]; w, h = pg.get_size()
    return pg.render(scale=width / w).to_pil().convert('RGB')


def drop(canvas, im, x, y, angle=0, border=0, blur=22, off=(10, 16)):
    if border:
        b = Image.new('RGB', (im.width + 2 * border, im.height + 2 * border), 'white'); b.paste(im, (border, border)); im = b
    im = im.convert('RGBA').rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: int(v * 0.55)); blk = Image.new('RGBA', im.size, (0, 0, 0, 255)); blk.putalpha(a)
    sh.paste(blk, (x + off[0], y + off[1]), blk); sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh); canvas.alpha_composite(im, (x, y))


def table(w, h):
    im = Image.new('RGBA', (w, h), (18, 34, 52, 255)); d = ImageDraw.Draw(im)
    for i in range(h):
        t = i / h; d.line([(0, i), (w, i)], fill=(int(24 - 10 * t), int(44 - 16 * t), int(66 - 22 * t), 255))
    return im


def build():
    wall = page(os.path.join(ROOT, '1 Wall map', 'wall-map-36x24in.pdf'), 0, 1500)
    g1 = page(os.path.join(ROOT, '3 Guidebook', 'guidebook.pdf'), 0, 520); g2 = page(os.path.join(ROOT, '3 Guidebook', 'guidebook.pdf'), 6, 520)
    cards = page(os.path.join(ROOT, '4 Wreck cards', 'wreck-cards.pdf'), 0, 1700)       # 200 px to the inch
    def card(i):
        x0, y0 = int((8.5 - 7.5) / 2 * 200), int((11 - 10.5) / 2 * 200)
        return cards.crop((x0 + (i % 3) * 500, y0 + (i // 3) * 700, x0 + (i % 3) * 500 + 500, y0 + (i // 3) * 700 + 700))
    sans = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
    for name, (W, H) in (('cover.jpg', (1600, 1000)), ('cover-square.jpg', (1200, 1200))):
        c = table(W, H); sq = W == H
        mw = 1040 if not sq else 1010; m = wall.resize((mw, int(mw * wall.height / wall.width)), Image.LANCZOS)
        drop(c, m, 46 if not sq else 60, 60 if not sq else 70, angle=2.2, border=14)
        gw = 300 if not sq else 290
        a = g1.resize((gw, int(gw * g1.height / g1.width)), Image.LANCZOS); b = g2.resize((gw, int(gw * g2.height / g2.width)), Image.LANCZOS)
        if not sq:
            drop(c, b, 1232, 250, angle=-7, border=0); drop(c, a, 1060, 200, angle=4)
            for i, (k, x, y, ang) in enumerate(((1, 1030, 700, 9), (4, 1180, 712, 1), (5, 1330, 700, -8))):
                cd = card(k).resize((178, 249), Image.LANCZOS); drop(c, cd, x, y, angle=ang, blur=12, off=(6, 9))
        else:
            drop(c, b, 620, 690, angle=-6); drop(c, a, 420, 660, angle=4)
            for i, (k, x, y, ang) in enumerate(((1, 60, 800, 8), (4, 190, 815, 0), (5, 320, 800, -8))):
                cd = card(k).resize((178, 249), Image.LANCZOS); drop(c, cd, x, y, angle=ang, blur=12, off=(6, 9))
        d = ImageDraw.Draw(c); f = ImageFont.truetype(sans, 30 if not sq else 27); f2 = ImageFont.truetype(sans, 21)
        t = 'Wall map  ·  5 lake maps  ·  62-page guidebook  ·  50 wreck cards'
        if not sq:
            d.text((60, H - 96), t, font=f, fill=(244, 238, 224)); d.text((60, H - 52), 'PRINTABLE DIGITAL DOWNLOAD', font=f2, fill=(160, 190, 200))
        else:
            d.text((W - 60, 796), 'Wall map', font=f, fill=(244, 238, 224), anchor='ra'); d.text((W - 60, 838), '5 lake maps', font=f, fill=(244, 238, 224), anchor='ra')
            d.text((W - 60, 880), '62-page guidebook', font=f, fill=(244, 238, 224), anchor='ra'); d.text((W - 60, 922), '50 wreck cards', font=f, fill=(244, 238, 224), anchor='ra')
            d.text((W - 60, 1010), 'PRINTABLE DIGITAL DOWNLOAD', font=f2, fill=(160, 190, 200), anchor='ra')
        c.convert('RGB').save(os.path.join(HERE, 'out', name), quality=92); print(name, c.size)


if __name__ == '__main__':
    build()
