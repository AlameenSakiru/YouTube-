"""Video 13 thumbnails (1280x720).

thumb-1-storm-map.jpg   the channel's own data graphic: the 1958 storm rebuilt from ERA5 at 5:30 P.M., one red mark on the
                        Bradley's approximate area, a small boxed label (no big text: the format log's rotation)
thumb-2-photo-1927.jpg  a real 1927 photo of the Bradley (public domain), a small corner label
Run: python3 tools/edit/thumb_v13.py
"""
import os, sys, math
import numpy as np
import cairo
from PIL import Image, ImageEnhance

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'gfx'))
import video13 as K  # noqa: E402

OUT = os.path.join(ROOT, 'video-13', 'thumbnails'); os.makedirs(OUT, exist_ok=True)
W, H = K.W, K.H


def to_pil(s):
    a = np.ndarray((H, W, 4), np.uint8, s.get_data())
    return Image.fromarray(a[:, :, [2, 1, 0]].copy())


def label(cr, s, x, y, size=34, inv=False):
    K.font(cr, K.SANS, size, True); w = K.tw(cr, s, 3)
    cr.set_source_rgba(*(K.INK if inv else K.BG), 0.92); K.rrect(cr, x, y, w + 48, size + 34, 8); cr.fill()
    cr.set_source_rgba(*(K.BG if inv else K.INK), 1); K.text(cr, s, x + 24, y + size + 10, 3)


def storm_map():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    v = K.View(-86.4, 45.0, 2.0)
    h = 28.5
    K.basemap(cr, v, coast_a=1.0)
    p = K.particles_for('thumb', h, 0.0)
    for _ in range(40): p.step(h)
    p.draw(cr, v, 1.0)
    K.isobars(cr, v, h, 1.0, label_x=0.9)
    x, y = v.ll(*K.WRECK); r = 34
    cr.set_source_rgba(*K.RED, 0.22); cr.arc(x, y, r * 2.0, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*K.RED, 1); cr.set_line_width(6); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    label(cr, 'LAKE MICHIGAN  ·  18 NOV 1958', 70, H - 150)
    s.flush()
    im = to_pil(s)
    im = ImageEnhance.Contrast(im).enhance(1.25); im = ImageEnhance.Brightness(im).enhance(1.15)
    im.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, 'thumb-1-storm-map.jpg'), quality=92)


def photo():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    im = K.pil(os.path.join(K.V13, 'footage', 'photos', 'bradley-1927-07-unloading-buffington-marine-review.jpg'))
    K.kenburns(cr, im, 0, 1, 1.28, 1.28, 0.40, 0.48)
    K.vignette(cr, 0.55)
    label(cr, 'CARL D. BRADLEY  ·  1927', 70, H - 150)
    s.flush()
    out = to_pil(s)
    out = ImageEnhance.Contrast(out).enhance(1.2)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, 'thumb-2-photo-1927.jpg'), quality=92)


def flow_text():
    """Arm C, for the click-rate problem (Studio card, 16 Dec: 4 clicks per 100, popular videos up to 10): the Flow
    illustration of the Bradley along the shore, two short lines of text on the left, and a small ILLUSTRATION tag."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    im = K.pil(os.path.join(K.V13, 'images', '013.jpg'))
    K.kenburns(cr, im, 0, 1, 1.0, 1.0, 0.5, 0.5)
    g = cairo.LinearGradient(0, 0, 0, H * 0.55); g.add_color_stop_rgba(0, *K.BG, 0.85); g.add_color_stop_rgba(1, *K.BG, 0)
    cr.set_source(g); cr.paint()
    K.font(cr, K.SANS, 140, True); cr.set_source_rgba(1, 1, 1, 1); K.text(cr, '23 MEN', 90, 210, 4)
    K.font(cr, K.SANS, 104, True); cr.set_source_rgba(*K.hexc('#FFC83D'), 1); K.text(cr, 'ONE TOWN', 94, 330, 4)
    K.font(cr, K.SANS, 26, True); w = K.tw(cr, 'ILLUSTRATION', 2.4)
    cr.set_source_rgba(*K.BG, 0.85); K.rrect(cr, W - 90 - w - 24, H - 100, w + 24, 44, 6); cr.fill()
    cr.set_source_rgba(*K.INK, 1); K.text(cr, 'ILLUSTRATION', W - 90 - w - 12, H - 69, 2.4)
    s.flush(); out = to_pil(s)
    out.resize((1280, 720), Image.LANCZOS).save(os.path.join(OUT, 'thumb-3-flow-23-men.jpg'), quality=92)


if __name__ == '__main__':
    storm_map(); photo(); flow_text()
    print('wrote', sorted(os.listdir(OUT)))
