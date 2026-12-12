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
    for clean in (False, True):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
        cr.set_source_surface(s, 0, 0); cr.paint(); vignette(cr)
        if not clean: label(cr, lines, W - 40, H - 40)
        p = os.path.join(OUT, out + ('-no-text' if clean else '')); surf.write_to_png(p + '.png')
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


# 3: the Anderson's radar at 7:10 pm, one green dot: the Fitzgerald, 9 miles ahead (distance from the Coast Guard report)
import math
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
cr.set_source_rgb(0.01, 0.02, 0.02); cr.paint()
PH_ = (0.45, 1.0, 0.62); cx, cy, R = 560, 400, 420
g = cairo.RadialGradient(cx, cy, 0, cx, cy, R); g.add_color_stop_rgba(0, 0.03, 0.12, 0.07, 1); g.add_color_stop_rgba(1, 0.0, 0.03, 0.02, 1)
cr.new_sub_path(); cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source(g); cr.fill()
cr.set_line_width(2)
for k in range(1, 5):
    cr.new_sub_path(); cr.arc(cx, cy, R * k / 4, 0, 2 * math.pi); cr.set_source_rgba(*PH_, 0.22); cr.stroke()
cr.move_to(cx, cy); cr.line_to(cx, cy - R); cr.set_source_rgba(*PH_, 0.5); cr.stroke()
sweep = -0.35
for k in range(60):
    a0 = sweep - k * 0.018
    cr.move_to(cx, cy); cr.new_sub_path(); cr.arc(cx, cy, R, a0 - math.pi / 2 - 0.02, a0 - math.pi / 2); cr.close_path()
    cr.set_source_rgba(*PH_, 0.13 * (1 - k / 60)); cr.fill()
rng = np.random.default_rng(11)
for (u, v, z) in rng.random((700, 3)):
    r = R * (0.08 + 0.85 * u) ** 1.4; ang = v * 2 * math.pi
    cr.new_sub_path(); cr.arc(cx + r * math.cos(ang), cy + r * math.sin(ang), 1.2 + 1.8 * z, 0, 2 * math.pi)
    cr.set_source_rgba(*PH_, 0.20 * (0.3 + z) * (1 - u * 0.6)); cr.fill()
bx, by = cx + 1.2 / 24 * R, cy - 9 / 24 * R
for rr, aa in ((34, 0.10), (20, 0.25), (11, 1.0)):
    cr.new_sub_path(); cr.arc(bx, by, rr, 0, 2 * math.pi); cr.set_source_rgba(*PH_, aa); cr.fill()
cr.new_sub_path(); cr.arc(cx, cy, 8, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.95); cr.fill()
pc = os.path.join(OUT, 'thumb-3-radar-no-text'); surf.write_to_png(pc + '.png')
Image.open(pc + '.png').convert('RGB').save(pc + '.jpg', quality=92); os.remove(pc + '.png'); print('wrote', pc + '.jpg')
cr.select_font_face('Inter Display ExtraBold', 0, 0); cr.set_font_size(54); cr.set_source_rgba(*PH_, 1)
cr.move_to(bx + 34, by + 18); cr.show_text('FITZGERALD')
cr.select_font_face('JetBrains Mono', 0, 1); cr.set_font_size(26); cr.set_source_rgba(*PH_, 0.85)
cr.move_to(bx + 36, by + 56); cr.show_text('9 MILES AHEAD')
cr.select_font_face('Inter', 0, 1); cr.set_font_size(24); cr.set_source_rgba(0.95, 0.95, 0.95, 0.9)
cr.move_to(cx + 16, cy + 34); cr.show_text('ANDERSON')
label(cr, ['7:10 PM', '10 NOV 1975 · THE ANDERSON\'S RADAR'], W - 40, H - 40)
p = os.path.join(OUT, 'thumb-3-radar'); surf.write_to_png(p + '.png')
Image.open(p + '.png').convert('RGB').save(p + '.jpg', quality=92); os.remove(p + '.png')
print('wrote', p + '.jpg', os.path.getsize(p + '.jpg'))
