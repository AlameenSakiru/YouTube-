"""Video 11 thumbnails (1280x720): a real photo full-frame with one small boxed label in a corner.
The format log rules out big text across the top (video 10), big text on the left (videos 3 to 8) and a split (video 9).

    python3 tools/edit/thumb_v11.py
"""
import os, sys
import numpy as np
import cairo
from PIL import Image, ImageEnhance, ImageOps, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
PH = os.path.join(ROOT, 'video-11/footage/photos')
OUT = os.path.join(ROOT, 'video-11/thumbnails')
W, H = 1280, 720


def to_cairo(im):
    a = np.asarray(im.convert('RGB'), np.uint8)
    bgra = np.dstack([a[..., 2], a[..., 1], a[..., 0], np.full(a.shape[:2], 255, np.uint8)]).copy()
    s = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, a.shape[1], a.shape[0])
    return s, bgra


def label(cr, lines, x, y, size=(46, 24), align='right'):
    """One small boxed label: a main line and a small line under it."""
    cr.select_font_face('Inter Display ExtraBold', 0, 0); cr.set_font_size(size[0]); w1 = cr.text_extents(lines[0]).x_advance
    cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(size[1]); w2 = cr.text_extents(lines[1]).x_advance
    w = max(w1, w2) + 48; h = size[0] + size[1] + 50
    x0 = x - w if align == 'right' else x
    cr.rectangle(x0, y - h, w, h); cr.set_source_rgba(0.03, 0.05, 0.075, 0.86); cr.fill()
    cr.rectangle(x0, y - h, 8, h); cr.set_source_rgba(0.94, 0.64, 0.23, 1); cr.fill()
    cr.select_font_face('Inter Display ExtraBold', 0, 0); cr.set_font_size(size[0]); cr.set_source_rgba(0.96, 0.95, 0.92, 1)
    cr.move_to(x0 + 28, y - h + 22 + size[0] * 0.8); cr.show_text(lines[0])
    cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(size[1]); cr.set_source_rgba(0.94, 0.64, 0.23, 1)
    cr.move_to(x0 + 28, y - 20); cr.show_text(lines[1])


def vignette(cr, a=0.45):
    g = cairo.RadialGradient(W / 2, H / 2, 200, W / 2, H / 2, W * 0.7)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a); cr.set_source(g); cr.paint()


def make(name, im, lines, out):
    s, buf = to_cairo(im)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    cr.set_source_surface(s, 0, 0); cr.paint(); vignette(cr)
    label(cr, lines, W - 40, H - 40)
    p = os.path.join(OUT, out); surf.write_to_png(p + '.png')
    Image.open(p + '.png').convert('RGB').save(p + '.jpg', quality=92); os.remove(p + '.png')
    print('wrote', p + '.jpg', os.path.getsize(p + '.jpg'))


# 1: her bow today, with her name on it (Buffalo, November 2024, WSRower, CC0)
im = Image.open(os.path.join(PH, 'arthur-m-anderson-in-buffalo-nov-2024.jpg')).convert('RGB')
im = im.crop((640, 300, 1840, 975)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.08)).enhance(1.08).filter(ImageFilter.UnsharpMask(2, 60, 2))
make('bow', im, ['"WE ARE HOLDING OUR OWN"', 'SHE HEARD IT · 10 NOV 1975'], 'thumb-1-bow')

# 2: the Anderson coming back into Duluth, November 1975 (Gary Todd, CC0), as a print
im = Image.open(os.path.join(PH, 'arthur-m-anderson-2.jpg')).convert('L')
im = ImageOps.autocontrast(im, cutoff=1)
w, h = im.size; ch = int(w * 9 / 16); y0 = int(h * 0.42 - ch / 2)
im = im.crop((0, max(0, y0), w, max(0, y0) + ch)).resize((W, H), Image.LANCZOS)
a = np.asarray(im, np.float32); rgb = np.stack([a, a * 0.97, a * 0.9], -1).clip(0, 255).astype(np.uint8)
make('1975', Image.fromarray(rgb), ['1975 · 2026', 'BACK FROM THAT NIGHT · NOW IN DRY DOCK'], 'thumb-2-1975')
