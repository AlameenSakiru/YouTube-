"""Video 16 graphics: "the instrument log" (Straits of Mackinac currents). Clean, bright and data-first.

A new look for the channel: no paper cards, no typewriter, no film grain, no misty grade.
  paper     a cool near-white ground with a faint chart grid: every diagram sits on it
  spine     THE cross-section of the Straits (Lake Michigan left, Lake Huron right) that comes back in every chapter:
            warm layer on top (amber arrow), cold layer below (teal arrow); modes for summer, fall, mixed, storm
  card      an instrument card that opens each chapter: part number, year, instrument, title
  photo     a real photograph, natural colour, with a clean white source tag
  map       the USGS Landsat mosaic of the Straits (county lines removed), with clean labels
  model     NOAA GLERL's modelled currents, surface to bottom, hour by hour (arrows read from GLERL's animation)
  big       a big number with comparison bars
Every frame carries a source tag: PHOTO, RECORD, DATA, MODEL, DIAGRAM or ILLUSTRATION.
Spec: "background; key=value; ...".
"""
import os, json, math
import numpy as np
import cairo
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V16 = os.path.join(ROOT, 'video-16')
PICS = os.path.join(ROOT, 'research', 'video-16-mackinac', 'pictures')
W, H = 1920, 1080
G = {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


PAPER = hexc('#F2F5F6'); GRID = hexc('#E1E8EB'); INK = hexc('#0F2A3A'); INK2 = hexc('#5B7383'); INK3 = hexc('#9AAEB9')
WARM = hexc('#EE9B2F'); WARM_F = hexc('#FBE6C6'); COLD = hexc('#1597AA'); COLD_F = hexc('#CBEAEE'); MIXED_F = hexc('#DCEBEF')
BED = hexc('#C3CDD2'); BED_D = hexc('#94A3AB'); WHITE = (1, 1, 1); NIGHT = hexc('#0B1A24')
SANS, DISP, MONO = 'Inter', 'Inter Display', 'JetBrains Mono'


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)


def spec(desc):
    parts = [p.strip() for p in desc.split(';')]
    kv = {}
    for p in parts[1:]:
        if '=' in p:
            k, v = p.split('=', 1); kv[k.strip()] = v.strip()
    return parts[0], kv


# ---------------------------------------------------------------- text
def font(cr, fam, size, weight='normal'):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if weight == 'bold' else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def tw(cr, s, ls=0):
    return sum(cr.text_extents(ch).x_advance for ch in s) + ls * max(0, len(s) - 1) if ls else cr.text_extents(s).x_advance


def text(cr, s, x, y, ls=0):
    if not ls:
        cr.move_to(x, y); cr.show_text(s); return
    for ch in s:
        cr.move_to(x, y); cr.show_text(ch); x += cr.text_extents(ch).x_advance + ls


def ctext(cr, s, cx, y, ls=0):
    text(cr, s, cx - tw(cr, s, ls) / 2, y, ls)


def rtext(cr, s, rx, y, ls=0):
    text(cr, s, rx - tw(cr, s, ls), y, ls)


def wrap(cr, s, width, ls=0):
    out, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if tw(cr, t, ls) > width and line:
            out.append(line); line = w
        else:
            line = t
    if line: out.append(line)
    return out


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); cr.close_path()


# ---------------------------------------------------------------- grounds and tags
def paper(cr, grid=True):
    cr.set_source_rgb(*PAPER); cr.paint()
    if grid:
        cr.set_source_rgba(*GRID, 0.9); cr.set_line_width(1)
        for x in range(0, W + 1, 80): cr.move_to(x + 0.5, 0); cr.line_to(x + 0.5, H)
        for y in range(0, H + 1, 80): cr.move_to(0, y + 0.5); cr.line_to(W, y + 0.5)
        cr.stroke()


def tag(cr, kind, line, a=1.0, on_photo=False):
    """Source tag, bottom left. On photos: a white pill. On paper: plain ink."""
    if a <= 0: return
    x, y = 56, H - 78
    font(cr, MONO, 15, 'bold'); kw = tw(cr, kind, 1.5)
    font(cr, SANS, 15); lw = tw(cr, line, 0.6) if line else 0
    if on_photo:
        cr.set_source_rgba(1, 1, 1, 0.92 * a); rrect(cr, x - 10, y - 22, kw + lw + 54, 34, 17); cr.fill()
    cr.set_source_rgba(*INK, a); font(cr, MONO, 15, 'bold'); text(cr, kind, x + 6, y, 1.5)
    cr.set_source_rgba(*(INK2 if not on_photo else INK), a); font(cr, SANS, 15); text(cr, line, x + kw + 26, y, 0.6)


def brand(cr, a=1.0, light=False):
    """Small channel mark, bottom right."""
    font(cr, MONO, 14, 'bold'); cr.set_source_rgba(*((1, 1, 1) if light else INK3), 0.85 * a)
    rtext(cr, 'GREAT LAKES FILES', W - 56, H - 78, 2.5)


# ---------------------------------------------------------------- pictures
_IMG = {}


def surf_from_pil(im):
    im = im.convert('RGB'); a = np.asarray(im)
    bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)])
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)


def load(path, crop=None):
    key = (path, crop)
    if key not in _IMG:
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(path).convert('RGB')
        if crop:
            a, b, c, d = crop; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
        _IMG[key] = im
    return _IMG[key]


def kenburns(cr, im, t, d, z0, z1, fx, fy):
    f = ease(t / d) * 0.6 + (t / d) * 0.4 if d > 0 else 0
    z = z0 + (z1 - z0) * f
    iw, ih = im.size
    s = max(W / iw, H / ih) * z
    cw, ch = W / s, H / s
    cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    crop = im.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC)
    cr.set_source_surface(surf_from_pil(crop), 0, 0); cr.paint()
    return (cx - cw / 2, cy - ch / 2, s)   # image-to-screen mapping for labels


def bottom_shade(cr, k=0.45):
    g = cairo.LinearGradient(0, H - 260, 0, H); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, k)
    cr.set_source(g); cr.rectangle(0, H - 260, W, 260); cr.fill()


# ---------------------------------------------------------------- arrows
def arrow(cr, x0, x1, y, thick, col, a=1.0, head=None):
    """A flat, clean arrow from x0 to x1 (either direction)."""
    if a <= 0 or abs(x1 - x0) < 2: return
    d = 1 if x1 > x0 else -1
    hd = head or thick * 1.9
    hl = min(abs(x1 - x0) * 0.6, thick * 1.6)
    cr.set_source_rgba(*col, a)
    cr.move_to(x0, y - thick / 2); cr.line_to(x1 - d * hl, y - thick / 2); cr.line_to(x1 - d * hl, y - hd / 2)
    cr.line_to(x1, y); cr.line_to(x1 - d * hl, y + hd / 2); cr.line_to(x1 - d * hl, y + thick / 2); cr.line_to(x0, y + thick / 2)
    cr.close_path(); cr.fill()


# ---------------------------------------------------------------- the spine: a cross-section of the Straits
def spine(cr, t, d, kv):
    """Side view along the Straits: Lake Michigan (west) left, Lake Huron (east) right. Not to scale."""
    paper(cr)
    mode = kv.get('mode', 'summer')
    X0, X1 = 120, W - 120; YS, YB = 330, 900          # water surface and the bed at the lake ends
    a = ease(seg(t, 0.1, 0.8))
    # titles
    font(cr, MONO, 18, 'bold'); cr.set_source_rgba(*INK2, a)
    text(cr, 'WEST', X0, 220, 3); rtext(cr, 'EAST', X1, 220, 3)
    font(cr, DISP, 40, 'bold'); cr.set_source_rgba(*INK, a)
    text(cr, 'Lake Michigan', X0, 268); rtext(cr, 'Lake Huron', X1, 268)
    head = kv.get('head', '')
    if head:
        font(cr, MONO, 18, 'bold'); cr.set_source_rgba(*INK2, a); ctext(cr, head, W / 2, 140, 3)
    # the bed: the Straits are a shallower passage (a sill) between two deep basins
    def bed_y(x):
        u = (x - X0) / (X1 - X0)
        return 760 + (YB + 60 - 760) * (abs(u - 0.5) * 2) ** 2.4
    # water layers
    tl = 540 if mode in ('summer', 'model', 'storm_layer') else None     # thermocline depth (screen y)
    cr.save()
    cr.move_to(X0, YS); cr.line_to(X1, YS)
    xs = np.linspace(X1, X0, 80)
    for x in xs: cr.line_to(x, bed_y(x))
    cr.close_path(); cr.clip()
    if tl:
        cr.set_source_rgb(*WARM_F); cr.rectangle(X0, YS, X1 - X0, tl - YS); cr.fill()
        cr.set_source_rgb(*COLD_F); cr.rectangle(X0, tl, X1 - X0, YB - tl + 10); cr.fill()
        cr.set_source_rgba(*INK2, 0.55); cr.set_line_width(2); cr.set_dash([10, 8]); cr.move_to(X0, tl); cr.line_to(X1, tl); cr.stroke(); cr.set_dash([])
    else:
        cr.set_source_rgb(*MIXED_F); cr.paint()
    cr.restore()
    # bed fill and outline
    cr.move_to(X0, H);
    for x in np.linspace(X0, X1, 80): cr.line_to(x, bed_y(x))
    cr.line_to(X1, H); cr.close_path(); cr.set_source_rgb(*BED); cr.fill()
    for x in np.linspace(X0, X1, 80): cr.line_to(x, bed_y(x))
    cr.set_source_rgb(*BED_D); cr.set_line_width(3); cr.stroke()
    # surface line
    cr.set_source_rgb(*INK); cr.set_line_width(3); cr.move_to(X0 - 40, YS); cr.line_to(X1 + 40, YS); cr.stroke()
    # layer labels
    if tl:
        font(cr, MONO, 17, 'bold'); cr.set_source_rgba(*INK2, a)
        text(cr, 'WARMER UPPER LAYER', X0 + 70, YS + 44, 2); text(cr, 'COOLER DEEP LAYER', X0 + 70, tl + 48, 2)
        font(cr, MONO, 15); cr.set_source_rgba(*INK2, 0.8 * a); rtext(cr, 'THERMOCLINE', X1 - 70, tl - 12, 2)
    font(cr, MONO, 15, 'bold'); cr.set_source_rgba(*INK2, 0.8 * a); ctext(cr, 'THE STRAITS', W / 2, 800, 3)
    # arrows
    cx = W / 2
    up = ease(seg(t, 0.5, 1.3)); dn = ease(seg(t, 1.1, 1.9))
    if mode == 'summer':
        arrow(cr, cx - 300, cx - 300 + 600 * up, (YS + tl) / 2 + 10, 34, WARM, up)
        arrow(cr, cx + 300, cx + 300 - 600 * dn, (tl + 740) / 2 + 6, 34, COLD, dn)
    elif mode == 'fall':
        arrow(cr, cx + 300, cx + 300 - 600 * up, 430, 34, COLD, up)
        arrow(cr, cx + 300, cx + 300 - 600 * dn, 620, 34, COLD, dn)
    elif mode == 'net':
        arrow(cr, cx - 300, cx - 300 + 600 * up, 520, 34, INK, up)
    note = kv.get('src', 'DIRECTION ONLY  ·  NOT TO SCALE')
    tag(cr, kv.get('kind', 'DIAGRAM'), note, ease(seg(t, 0.3, 0.9)))
    brand(cr)


# ---------------------------------------------------------------- instrument card (chapter opener)
def card(cr, t, d, kv):
    paper(cr)
    a = ease(seg(t, 0.15, 0.75)); b = ease(seg(t, 0.45, 1.05))
    part = kv.get('part', ''); year = kv.get('year', ''); instr = kv.get('instr', ''); title = kv.get('title', '')
    font(cr, MONO, 20, 'bold'); cr.set_source_rgba(*COLD, a); text(cr, part, 170, 300, 4)
    font(cr, DISP, 210, 'bold'); cr.set_source_rgba(*INK, a); text(cr, year, 160, 500)
    cr.set_source_rgba(*WARM, b); cr.rectangle(170, 548, 140 * b, 8); cr.fill()
    font(cr, DISP, 76, 'bold'); cr.set_source_rgba(*INK, b); text(cr, title, 170, 660)
    font(cr, MONO, 22); cr.set_source_rgba(*INK2, b); text(cr, instr, 172, 716, 2.5)
    # the two-arrow mark, top right
    arrow(cr, W - 420, W - 180, 300, 20, WARM, a); arrow(cr, W - 180, W - 420, 350, 20, COLD, a)
    font(cr, MONO, 15, 'bold'); cr.set_source_rgba(*INK3, a); rtext(cr, 'THE INSTRUMENT LOG', W - 180, 410, 3)
    brand(cr)


# ---------------------------------------------------------------- big number with comparison bars
def big(cr, t, d, kv):
    paper(cr)
    a = ease(seg(t, 0.1, 0.7))
    font(cr, MONO, 20, 'bold'); cr.set_source_rgba(*INK2, a); text(cr, kv.get('head', ''), 170, 220, 3)
    font(cr, DISP, 150, 'bold'); cr.set_source_rgba(*INK, a); text(cr, kv.get('num', ''), 160, 380)
    font(cr, SANS, 30); cr.set_source_rgba(*INK2, a); text(cr, kv.get('unit', ''), 172, 440)
    bars = [b.split(':') for b in kv.get('bars', '').split('|') if b]
    if bars:
        vmax = max(float(v) for _, v, *_ in bars)
        for i, (lab, v, *col) in enumerate(bars):
            k = ease(seg(t, 0.8 + i * 0.4, 1.6 + i * 0.4)); y = 560 + i * 110
            w = (W - 340 - 170) * float(v) / vmax * k
            c = WARM if (col and col[0] == 'warm') else (COLD if (col and col[0] == 'cold') else INK3)
            cr.set_source_rgba(*c, 1); rrect(cr, 170, y, max(w, 6), 54, 6); cr.fill()
            font(cr, SANS, 24, 'bold'); cr.set_source_rgba(*INK, ease(seg(t, 0.8 + i * 0.4, 1.2 + i * 0.4)))
            text(cr, lab, 170, y - 14)
            font(cr, MONO, 22, 'bold'); cr.set_source_rgba(*INK2, k); text(cr, '{:,}'.format(int(float(v))), 170 + max(w, 6) + 18, y + 36)
    tag(cr, kv.get('kind', 'DATA'), kv.get('src', ''), ease(seg(t, 0.3, 0.9)))
    brand(cr)


# ---------------------------------------------------------------- photographs
PHOTOS = {
    'iss2018': ('iss055e018833.jpg', None, 'PHOTO', 'THE MACKINAC BRIDGE AND DRIFTING ICE FROM THE SPACE STATION, 10 APRIL 2018  ·  NASA'),
    'iss2005': ('iss010e20813.jpg', (0.0, 0.0, 1.0, 0.96), 'PHOTO', 'THE ICEBOUND STRAITS AND ICEBREAKER LANES, 22 MARCH 2005  ·  NASA (SPACE STATION CREW)'),
    'uscg1944': ('nara-26-g-47-35-uscg-1944.jpg', (0.155, 0.14, 0.85, 0.82), 'RECORD', 'TWO COAST GUARD CUTTERS AND THE FERRY SAINTE MARIE IN ICE, 12 MAY 1944  ·  U.S. COAST GUARD, NATIONAL ARCHIVES'),
    'ferry1900': ('loc-det-4a04931-car-ferry-sainte-marie-c1900.jpg', (0.03, 0.03, 0.97, 0.90), 'PHOTO', 'THE CAR FERRY SAINTE MARIE IN THE STRAITS, ABOUT 1900  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
}


def photo(cr, t, d, kv):
    f, crop, kind, line = PHOTOS[kv['file']]
    im = load(os.path.join(PICS, f), crop)
    z0, z1 = [float(v) for v in kv.get('z', '1.0>1.06').split('>')]
    kenburns(cr, im, t, d, z0, z1, float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)))
    bottom_shade(cr, 0.35)
    tag(cr, kind, line, ease(seg(t, 0.3, 0.9)), on_photo=True)
    brand(cr, light=True)


# ---------------------------------------------------------------- map: Landsat mosaic of the Straits
MAP = ('usgs-landsat-michigan-straits.jpg', 'PHOTO', 'LANDSAT 8 STATE MOSAIC (2013 TO 2019), CROPPED  ·  USGS EROS')
# label positions in the cropped mosaic (pixels), west to east
PLACES = {'Lake Michigan': (760, 840, 'water'), 'Lake Huron': (2150, 700, 'water'), 'St. Ignace': (1560, 520, 'town'),
          'Mackinaw City': (1572, 625, 'town'), 'Mackinac Island': (1655, 505, 'isle')}


def map_(cr, t, d, kv):
    im = load(os.path.join(PICS, MAP[0]))
    z0, z1 = [float(v) for v in kv.get('z', '1.0>1.08').split('>')]
    ox, oy, s = kenburns(cr, im, t, d, z0, z1, float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)))
    want = kv.get('labels', 'Lake Michigan|Lake Huron|St. Ignace|Mackinaw City').split('|')
    for i, name in enumerate(want):
        if name not in PLACES: continue
        px, py, kind = PLACES[name]; x = (px - ox) * s; y = (py - oy) * s
        a = ease(seg(t, 0.6 + i * 0.25, 1.1 + i * 0.25))
        if kind == 'water':
            font(cr, DISP, 44, 'bold'); cr.set_source_rgba(1, 1, 1, 0.92 * a); ctext(cr, name, x, y, 1)
        else:
            cr.set_source_rgba(1, 1, 1, a); cr.arc(x, y, 7, 0, 2 * math.pi); cr.fill()
            font(cr, SANS, 26, 'bold'); w = tw(cr, name)
            lx = x + 18 if name != 'St. Ignace' else x - 18 - w
            ly = y + 9 if name != 'Mackinaw City' else y + 34
            cr.set_source_rgba(0, 0, 0, 0.45 * a); rrect(cr, lx - 10, ly - 28, w + 20, 38, 8); cr.fill()
            cr.set_source_rgba(1, 1, 1, a); text(cr, name, lx, ly)
    bottom_shade(cr, 0.35)
    tag(cr, MAP[1], MAP[2], ease(seg(t, 0.3, 0.9)), on_photo=True)
    brand(cr, light=True)


# ---------------------------------------------------------------- NOAA GLERL model: surface to bottom
_MODEL = None


def model(cr, t, d, kv):
    global _MODEL
    if _MODEL is None:
        _MODEL = json.load(open(os.path.join(PICS, 'glerl-model-profile.json')))['data']
    paper(cr)
    a = ease(seg(t, 0.1, 0.7))
    f0, f1 = [int(v) for v in kv.get('frames', '100>160').split('>')]
    k = f0 + (f1 - f0) * min(1, t / max(d - 0.3, 0.1)); i0 = int(k); fr = k - i0; i1 = min(i0 + 1, len(_MODEL) - 1)
    prof = [(1 - fr) * p + fr * q for p, q in zip(_MODEL[i0], _MODEL[i1])]
    CX = W / 2 + 60; Y0, Y1 = 300, 880; SC = 1100 / 0.6      # px per m/s
    font(cr, MONO, 18, 'bold'); cr.set_source_rgba(*INK2, a)
    text(cr, 'WEST  ·  TOWARD LAKE MICHIGAN', 170, 250, 2); rtext(cr, 'TOWARD LAKE HURON  ·  EAST', W - 170, 250, 2)
    cr.set_source_rgba(*INK3, a); cr.set_line_width(2); cr.move_to(CX, Y0 - 20); cr.line_to(CX, Y1 + 20); cr.stroke()
    font(cr, MONO, 16, 'bold'); cr.set_source_rgba(*INK2, a); text(cr, 'SURFACE', 170, Y0 + 6, 2); text(cr, 'BOTTOM', 170, Y1 + 6, 2)
    n = len(prof)
    for j, v in enumerate(prof):
        y = Y0 + (Y1 - Y0) * j / (n - 1)
        arrow(cr, CX, CX + v * SC * a, y, 12, WARM if v > 0 else COLD, a)
    day = 1 + k / 24
    font(cr, DISP, 54, 'bold'); cr.set_source_rgba(*INK, a); text(cr, 'Day %d' % int(day), 170, 130)
    font(cr, MONO, 16); cr.set_source_rgba(*INK2, a); text(cr, 'OF THE MODEL RUN  ·  ONE FRAME PER HOUR', 172, 164, 2)
    # scale: 0.2 m/s
    sx = W - 170 - 0.2 * SC; cr.set_source_rgba(*INK2, a); cr.set_line_width(3); cr.move_to(sx, 140); cr.line_to(W - 170, 140); cr.stroke()
    font(cr, MONO, 15, 'bold'); rtext(cr, '0.2 M/S (ABOUT HALF A MILE AN HOUR)', W - 170, 172, 1.5)
    tag(cr, 'MODEL', "NOAA GLERL'S MODELLED CURRENTS IN THE STRAITS, SURFACE TO BOTTOM  ·  REDRAWN BY GREAT LAKES FILES", ease(seg(t, 0.3, 0.9)))
    brand(cr)


SHOTS = {'spine': spine, 'card': card, 'big': big, 'photo': photo, 'map': map_, 'model': model}


def render_spec(desc):
    kind, kv = spec(desc)
    fn = SHOTS[kind]
    return lambda cr, t, d: fn(cr, t, d, kv)


def _build():
    p = os.path.join(V16, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V16, 'shots-untimed.json')
    if not os.path.exists(p): return
    for s in json.load(open(p)):
        if s.get('kind') == 'G': G[s['gid']] = render_spec(s['desc'])


_build()
