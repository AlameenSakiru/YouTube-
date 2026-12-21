"""Video 16 graphics: "the instrument log", moving-water look (the owner's choice, 21 Dec 2026).

Why Water Near the Mackinac Bridge Can Flow Both Ways at Once. Dark, clean and data-first: the water moves.
  flow      NOAA GLERL's modelled SURFACE currents in the Straits, hour by hour, as moving trails over the real outline
            (arrows read from GLERL's own animation; amber = heading east toward Lake Huron, teal = heading west)
  layers    a side view along the Straits with moving trails at every depth (GLERL's modelled surface-to-bottom
            currents, or a direction-only pattern for the measured averages)
  spine     the same side view as a still diagram with arrows (modes)
  photo / map / chart   real pictures in natural colour (NASA, National Archives, Library of Congress, USGS)
  card      the instrument card that opens each chapter;  big / quote / items / fieldnote   numbers and records
  diagrams  section, narrowwide, tower, film, sextant, ledger, dots, units, storm, seesaw, speed, balance, twoest,
            questions, profiler, doppler, dualrec, tempprof, modelcmp, season, wave, slosh, helmholtz, nested, wall,
            radar, triplet, river, tilt, profile
  overlays  subscribe=1 (the ask), qr=corner, big=..., note=...
Every frame carries a source tag: PHOTO, RECORD, DOCUMENT, DATA, MODEL or DIAGRAM. Living people are never named.
Spec: "background; key=value; ...".
"""
import os, json, math
import numpy as np
import cairo
import cv2
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V16 = os.path.join(ROOT, 'video-16')
PICS = os.path.join(ROOT, 'research', 'video-16-mackinac', 'pictures')
W, H, FPS = 1920, 1080, 30
G = {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


BG = hexc('#08131B'); BG2 = hexc('#0D1E2A'); GRID = hexc('#11222E'); WATER = hexc('#0E2A3B'); LAND = hexc('#141C22')
COAST = hexc('#8CA3AE'); INK = hexc('#E9EFF2'); INK2 = hexc('#9FB3BD'); INK3 = hexc('#5E7380')
WARM = hexc('#F2A33A'); COLD = hexc('#2EB6C8'); RED = hexc('#E5604A'); ICE = hexc('#DCE8EC')
SANS, DISP, MONO = 'Inter', 'Inter Display', 'JetBrains Mono'
NOAA76 = 'NOAA, 1976 PAPER ON THE 1973 MEASUREMENTS'
NOAA17 = 'NOAA, 2017 STUDY (2014 MEASUREMENTS AND MODEL)'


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


def fl(kv, k, d):
    return float(kv.get(k, d))


# ---------------------------------------------------------------- text
def font(cr, fam, size, bold=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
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


def col(c, a=1.0):
    return (c[0], c[1], c[2], a)


# ---------------------------------------------------------------- grounds, tags
def ground(cr, grid=True):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *BG2); g.add_color_stop_rgb(1, *BG)
    cr.set_source(g); cr.paint()
    if grid:
        cr.set_source_rgba(*GRID, 0.9); cr.set_line_width(1)
        for x in range(0, W + 1, 96): cr.move_to(x + 0.5, 0); cr.line_to(x + 0.5, H)
        for y in range(0, H + 1, 96): cr.move_to(0, y + 0.5); cr.line_to(W, y + 0.5)
        cr.stroke()


def tag(cr, kind, line, a=1.0, plate=False):
    if a <= 0: return
    x, y = 56, H - 74
    font(cr, MONO, 15, True); kw = tw(cr, kind, 1.5)
    font(cr, SANS, 15); lw = tw(cr, line, 0.6) if line else 0
    if plate:
        cr.set_source_rgba(*BG, 0.72 * a); rrect(cr, x - 12, y - 23, kw + lw + 58, 36, 18); cr.fill()
    cr.set_source_rgba(*INK, a); font(cr, MONO, 15, True); text(cr, kind, x + 4, y, 1.5)
    cr.set_source_rgba(*INK2, a); font(cr, SANS, 15); text(cr, line, x + kw + 24, y, 0.6)


def head(cr, s, a, y=128, x=120):
    if not s: return
    font(cr, MONO, 19, True); cr.set_source_rgba(*INK2, a); text(cr, s, x, y, 3)


def title(cr, s, a, y=200, x=116, size=60):
    if not s: return
    font(cr, DISP, size, True); cr.set_source_rgba(*INK, a); text(cr, s, x, y)


def surf_from_rgb(a):
    a = np.ascontiguousarray(a)
    bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)])
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, a.shape[1], a.shape[0], a.shape[1] * 4)


# ---------------------------------------------------------------- arrows
def arrow(cr, x0, x1, y, thick, c, a=1.0, hd=None):
    if a <= 0 or abs(x1 - x0) < 2: return
    d = 1 if x1 > x0 else -1
    hd = hd or thick * 2.0; hl = min(abs(x1 - x0) * 0.6, thick * 1.7)
    cr.set_source_rgba(*c, a)
    cr.move_to(x0, y - thick / 2); cr.line_to(x1 - d * hl, y - thick / 2); cr.line_to(x1 - d * hl, y - hd / 2)
    cr.line_to(x1, y); cr.line_to(x1 - d * hl, y + hd / 2); cr.line_to(x1 - d * hl, y + thick / 2); cr.line_to(x0, y + thick / 2)
    cr.close_path(); cr.fill()


def varrow(cr, x, y0, y1, thick, c, a=1.0):
    cr.save(); cr.translate(x, y0); cr.rotate(math.pi / 2 if y1 > y0 else -math.pi / 2)
    arrow(cr, 0, abs(y1 - y0), 0, thick, c, a); cr.restore()


# ---------------------------------------------------------------- pictures
_IMG = {}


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
    cr.set_source_surface(surf_from_rgb(np.asarray(crop)), 0, 0); cr.paint()
    return (cx - cw / 2, cy - ch / 2, s)


def shade(cr, k=0.5, top=False):
    g = cairo.LinearGradient(0, H - 300, 0, H); g.add_color_stop_rgba(0, *BG, 0); g.add_color_stop_rgba(1, *BG, k)
    cr.set_source(g); cr.rectangle(0, H - 300, W, 300); cr.fill()
    if top:
        g = cairo.LinearGradient(0, 0, 0, 360); g.add_color_stop_rgba(0, *BG, k + 0.15); g.add_color_stop_rgba(1, *BG, 0)
        cr.set_source(g); cr.rectangle(0, 0, W, 360); cr.fill()


def dim(cr, k):
    if k > 0: cr.set_source_rgba(*BG, k); cr.paint()


PHOTOS = {
    'iss2018': ('iss055e018833.jpg', None, 'PHOTO', 'THE MACKINAC BRIDGE AND DRIFTING ICE FROM THE SPACE STATION, 10 APRIL 2018  ·  NASA'),
    'iss2005': ('iss010e20813.jpg', (0.0, 0.0, 1.0, 0.965), 'PHOTO', 'THE ICEBOUND STRAITS AND ICEBREAKER LANES, 22 MARCH 2005  ·  NASA (SPACE STATION CREW)'),
    'uscg1944': ('nara-26-g-47-35-uscg-1944.jpg', (0.155, 0.14, 0.85, 0.82), 'RECORD', 'TWO COAST GUARD CUTTERS AND THE FERRY SAINTE MARIE IN ICE, 12 MAY 1944  ·  U.S. COAST GUARD, NATIONAL ARCHIVES'),
    'ferry1900': ('loc-det-4a04931-car-ferry-sainte-marie-c1900.jpg', (0.03, 0.03, 0.97, 0.90), 'PHOTO', 'THE CAR FERRY SAINTE MARIE IN THE STRAITS, ABOUT 1900  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
    'wawatam1912': ('loc-pcrd-1d02608-chief-wawatam-1912.jpg', (0.02, 0.03, 0.98, 0.97), 'PHOTO', 'LOADING A TRAIN ON THE RAIL FERRY CHIEF WAWATAM, MACKINAW CITY, 1912 (POSTCARD)  ·  LIBRARY OF CONGRESS'),
    'chart1867': ('nara-rg77-1867-chart-north-end-lake-michigan.jpg', (0.02, 0.02, 0.98, 0.98), 'RECORD', 'NORTH END OF LAKE MICHIGAN AND THE STRAITS OF MACKINAC, 1867 CHART  ·  U.S. ARMY CORPS OF ENGINEERS, NATIONAL ARCHIVES'),
    'landsat': ('usgs-landsat-michigan-straits.jpg', None, 'PHOTO', 'LANDSAT 8 STATE MOSAIC (2013 TO 2019), CROPPED  ·  USGS EROS'),
    'haerwide': ('loc-haer-mi-329-1-bridge-2000.jpg', (0.045, 0.09, 0.935, 0.945), 'PHOTO', 'THE MACKINAC BRIDGE, OCTOBER 2000 (LONG LENS)  ·  HISTORIC AMERICAN ENGINEERING RECORD  ·  LIBRARY OF CONGRESS'),
    'haer': ('loc-haer-mi-329-2-bridge-looking-south-2000.jpg', (0.045, 0.085, 0.935, 0.94), 'PHOTO', 'THE MACKINAC BRIDGE LOOKING SOUTH FROM THE NORTH SHORE, OCTOBER 2000  ·  HISTORIC AMERICAN ENGINEERING RECORD  ·  LIBRARY OF CONGRESS'),
    'niagara1973': ('nara-412-DA-7069-american-falls-from-the-air-1973.jpg', (0.02, 0.025, 0.98, 0.975), 'PHOTO', 'THE NIAGARA RIVER AT THE AMERICAN FALLS, FROM THE AIR, MAY 1973  ·  EPA DOCUMERICA  ·  NATIONAL ARCHIVES (412-DA-7069)'),
}
PLACES = {'Lake Michigan': (760, 840, 'water'), 'Lake Huron': (2150, 700, 'water'), 'St. Ignace': (1560, 520, 'town'),
          'Mackinaw City': (1572, 625, 'town'), 'Upper Peninsula': (1000, 260, 'land'), 'Lower Peninsula': (1760, 930, 'land'),
          'western end': (1460, 590, 'area'), 'the narrows': (1566, 572, 'area')}


def photo(cr, t, d, kv):
    f, crop, kind, line = PHOTOS[kv['file']]
    im = load(os.path.join(PICS, f), crop)
    z0, z1 = [float(v) for v in kv.get('z', '1.0>1.06').split('>')]
    ox, oy, s = kenburns(cr, im, t, d, z0, z1, fl(kv, 'fx', 0.5), fl(kv, 'fy', 0.5))
    if kv['file'] == 'landsat':
        labels = kv.get('labels', '')
        for i, name in enumerate([n for n in labels.split('|') if n]):
            px, py, k = PLACES[name]; x = (px - ox) * s; y = (py - oy) * s
            a = ease(seg(t, 0.5 + i * 0.3, 1.0 + i * 0.3))
            if k == 'water':
                font(cr, DISP, 46, True); cr.set_source_rgba(1, 1, 1, 0.92 * a); ctext(cr, name, x, y, 1)
            elif k == 'land':
                font(cr, MONO, 20, True); cr.set_source_rgba(1, 1, 1, 0.75 * a); ctext(cr, name.upper(), x, y, 4)
            elif k == 'area':
                cr.set_source_rgba(*WARM, a); cr.set_line_width(4); cr.arc(x, y, 46, 0, 2 * math.pi); cr.stroke()
                font(cr, SANS, 26, True); w = tw(cr, name.upper(), 2)
                cr.set_source_rgba(*BG, 0.7 * a); rrect(cr, x - w / 2 - 12, y - 102, w + 24, 40, 8); cr.fill()
                cr.set_source_rgba(*WARM, a); ctext(cr, name.upper(), x, y - 73, 2)
            else:
                cr.set_source_rgba(1, 1, 1, a); cr.arc(x, y, 7, 0, 2 * math.pi); cr.fill()
                font(cr, SANS, 27, True); w = tw(cr, name)
                lx = x + 18 if name != 'St. Ignace' else x - 18 - w
                ly = y + 9 if name != 'Mackinaw City' else y + 36
                cr.set_source_rgba(*BG, 0.55 * a); rrect(cr, lx - 10, ly - 29, w + 20, 40, 8); cr.fill()
                cr.set_source_rgba(1, 1, 1, a); text(cr, name, lx, ly)
        if kv.get('ew') == '1':
            a = ease(seg(t, 1.0, 1.6))
            arrow(cr, W / 2 - 160, W / 2 - 520, H / 2 + 260, 18, COLD, a); arrow(cr, W / 2 + 160, W / 2 + 520, H / 2 + 260, 18, WARM, a)
            font(cr, MONO, 20, True); cr.set_source_rgba(*INK, a); ctext(cr, 'WEST', W / 2 - 340, H / 2 + 228, 4); ctext(cr, 'EAST', W / 2 + 340, H / 2 + 228, 4)
    shade(cr, 0.55, top=bool(kv.get('big') or kv.get('quote')))
    over(cr, t, d, kv)
    tag(cr, kv.get('kind', kind), kv.get('line', line), ease(seg(t, 0.3, 0.9)), plate=True)


# ---------------------------------------------------------------- shared overlays
def over(cr, t, d, kv):
    a = ease(seg(t, fl(kv, 'at', 0.5), fl(kv, 'at', 0.5) + 0.6))
    if kv.get('big'):
        font(cr, DISP, int(kv.get('bs', 92)), True); cr.set_source_rgba(*INK, a)
        lines = kv['big'].split('|'); y0 = H / 2 - (len(lines) - 1) * 52 + 20
        for i, ln in enumerate(lines): ctext(cr, ln, W / 2, y0 + i * 104)
        if kv.get('sub'):
            font(cr, MONO, 22, True); cr.set_source_rgba(*INK2, a); ctext(cr, kv['sub'], W / 2, y0 + (len(lines) - 1) * 104 + 70, 3)
    if kv.get('quote'):
        font(cr, DISP, int(kv.get('qs', 50))); ql = wrap(cr, '\u201c' + kv['quote'] + '\u201d', 1300)
        y0 = H - 250 - (len(ql) - 1) * 64
        g = cairo.LinearGradient(0, y0 - 160, 0, H); g.add_color_stop_rgba(0, *BG, 0); g.add_color_stop_rgba(0.35, *BG, 0.78 * a); g.add_color_stop_rgba(1, *BG, 0.9 * a)
        cr.set_source(g); cr.rectangle(0, y0 - 160, W, H - y0 + 160); cr.fill()
        for i, ln in enumerate(ql):
            cr.set_source_rgba(*INK, a); text(cr, ln, 120, y0 + i * 64)
        if kv.get('qsrc'):
            font(cr, MONO, 17, True); cr.set_source_rgba(*WARM, a); text(cr, kv['qsrc'], 122, y0 + len(ql) * 64 - 10, 2)
    if kv.get('note'):
        font(cr, MONO, 20, True); w = tw(cr, kv['note'], 2)
        cr.set_source_rgba(*BG, 0.75 * a); rrect(cr, 104, 104, w + 36, 48, 8); cr.fill()
        cr.set_source_rgba(*WARM, a); text(cr, kv['note'], 122, 136, 2)
    if kv.get('subscribe'):
        b = ease(seg(t, 0.8, 1.4))
        font(cr, SANS, 30, True); s = 'SUBSCRIBE'; w = tw(cr, s, 3)
        x = W / 2 - (w + 110) / 2; y = H - 330
        cr.set_source_rgba(*BG, 0.85 * b); rrect(cr, x, y, w + 110, 80, 12); cr.fill()
        cr.set_source_rgba(*INK, b); cr.set_line_width(3); cr.rectangle(x + 28, y + 24, 32, 32); cr.stroke()
        if t > 1.6:
            p = ease(seg(t, 1.6, 2.1)); cr.set_source_rgba(*WARM, b); cr.set_line_width(5)
            cr.move_to(x + 31, y + 42); cr.line_to(x + 31 + 10 * min(1, p * 2), y + 42 + 10 * min(1, p * 2))
            if p > 0.5: cr.line_to(x + 41 + 22 * (p - 0.5) * 2, y + 52 - 30 * (p - 0.5) * 2)
            cr.stroke()
        cr.set_source_rgba(*INK, b); text(cr, s, x + 80, y + 51, 3)
        if kv.get('askline'):
            font(cr, MONO, 19, True); cr.set_source_rgba(*INK2, b); ctext(cr, kv['askline'], W / 2, y - 26, 3)
    if kv.get('qr') == 'corner':
        qr_corner(cr, t, d)


# ---------------------------------------------------------------- NOAA GLERL surface currents: moving trails
_FIELDS = None; _LAND = None
SX0, SX1, SY0, SY1 = 14, 886, 55, 608
_FSTATE = {}


def _fields():
    global _FIELDS, _LAND
    if _FIELDS is None:
        cache = os.path.join(V16, 'build', 'flowfields.npy')
        _LAND = cv2.imread(os.path.join(PICS, 'glerl-surface-land.png'), 0) > 0
        if os.path.exists(cache):
            _FIELDS = np.load(cache)
        else:
            d = json.load(open(os.path.join(PICS, 'glerl-surface-vectors.json')))['frames']
            gx, gy = np.meshgrid(np.arange(SX0, SX1, 4.0), np.arange(SY0, SY1, 4.0))
            gp = np.stack([gx.ravel(), gy.ravel()], 1); lg = _LAND[gy.astype(int), gx.astype(int)]
            out = np.zeros((len(d),) + gx.shape + (2,), np.float32)
            for k, vs in enumerate(d):
                v = np.array(vs, float); c = v[:, :2] + v[:, 2:] * 0.5; uv = v[:, 2:]
                d2 = ((gp[:, None, :] - c[None, :, :]) ** 2).sum(-1)
                idx = np.argpartition(d2, 6, axis=1)[:, :6]; dist = np.sqrt(np.take_along_axis(d2, idx, 1))
                w = 1 / (dist + 3) ** 2; f = (uv[idx] * w[..., None]).sum(1) / w.sum(1)[:, None]
                f = f.reshape(gx.shape + (2,)); f[lg] = 0; out[k] = f
            os.makedirs(os.path.dirname(cache), exist_ok=True); np.save(cache, out); _FIELDS = out
    return _FIELDS, _LAND


VIEWS = {'full': (SX0, SX1, SY0, SY1), 'narrows': (250, 700, 260, 545), 'west': (14, 560, 100, 600), 'east': (380, 886, 55, 520)}
_BASE = {}


def _flow_base(view):
    if view in _BASE: return _BASE[view]
    _, land = _fields(); x0, x1, y0, y1 = VIEWS[view]
    lm = cv2.resize(land[y0:y1, x0:x1].astype(np.uint8) * 255, (W, H), interpolation=cv2.INTER_LINEAR)
    lf = (lm / 255.0)[..., None].astype(np.float32)
    water = np.array(WATER, np.float32)[::-1]; landc = np.array(LAND, np.float32)[::-1]   # BGR
    edge = cv2.GaussianBlur(cv2.Canny(lm, 50, 150).astype(np.float32) / 255, (0, 0), 1.6)[..., None]
    base = water * (1 - lf) + landc * lf + edge * np.array(COAST, np.float32)[::-1] * 0.55
    _BASE[view] = (base, lf); return _BASE[view]


def _flow_step(st, f, view, sp):
    x0, x1, y0, y1 = VIEWS[view]
    px, py = st['px'], st['py']
    i = np.clip(((py - SY0) / 4).astype(int), 0, f.shape[0] - 1); j = np.clip(((px - SX0) / 4).astype(int), 0, f.shape[1] - 1)
    u, v = f[i, j, 0], f[i, j, 1]
    nx, ny = px + u * sp, py + v * sp
    sx = W / (x1 - x0); sy = H / (y1 - y0)
    acc = st['acc']; acc *= 0.84
    X0 = ((px - x0) * sx).astype(np.int32); Y0 = ((py - y0) * sy).astype(np.int32)
    X1 = ((nx - x0) * sx).astype(np.int32); Y1 = ((ny - y0) * sy).astype(np.int32)
    spd = np.hypot(u, v); lum = np.clip(spd / 22, 0.22, 1.0)
    east = np.clip(0.5 + u / (spd + 1e-6) * 0.5, 0, 1)
    amber = np.array(WARM, np.float32)[::-1]; teal = np.array(COLD, np.float32)[::-1]
    cs = (amber[None] * east[:, None] + teal[None] * (1 - east[:, None])) * lum[:, None]
    for k in range(len(px)):
        cv2.line(acc, (int(X0[k]), int(Y0[k])), (int(X1[k]), int(Y1[k])), cs[k].tolist(), 1 if view == 'full' else 2, cv2.LINE_AA)
    st['px'], st['py'] = nx, ny; st['age'] += 1
    _, land = _fields()
    ix = np.clip(nx.astype(int), 0, land.shape[1] - 1); iy = np.clip(ny.astype(int), 0, land.shape[0] - 1)
    bad = land[iy, ix] | (nx < x0) | (nx >= x1) | (ny < y0) | (ny >= y1) | (st['age'] > 45)
    nb = int(bad.sum())
    if nb:
        w = st['water']; p = w[st['rng'].integers(0, len(w), nb)]
        st['px'][bad] = p[:, 1] + x0 + st['rng'].random(nb); st['py'][bad] = p[:, 0] + y0 + st['rng'].random(nb); st['age'][bad] = 0


def _flow_frame(key, t, d, kv):
    F, land = _fields()
    view = kv.get('view', 'full'); x0, x1, y0, y1 = VIEWS[view]
    k0, k1 = [float(v) for v in kv.get('k', '140>236').split('>')]
    freeze = fl(kv, 'freeze', 1e9)
    st = _FSTATE.get(key)
    if st is None or t < st['t'] - 1e-6 or t > st['t'] + 2.5 / FPS:
        rng = np.random.default_rng(7)
        wpts = np.argwhere(~land[y0:y1, x0:x1])
        n = 2200 if view == 'full' else 1500
        p = wpts[rng.integers(0, len(wpts), n)]
        st = {'px': p[:, 1] + x0 + rng.random(n), 'py': p[:, 0] + y0 + rng.random(n), 'age': rng.integers(0, 45, n).astype(float),
              'acc': np.zeros((H, W, 3), np.float32), 'rng': rng, 'water': wpts, 't': -1 / FPS}
        _FSTATE[key] = st
        # warm up so the trails are already flowing on the first frame
        kk = k0
        f = F[int(kk)]
        for _ in range(24): _flow_step(st, f, view, 0.10 * (x1 - x0) / (SX1 - SX0) if False else 0.10)
    sp = 0.10
    while st['t'] + 1e-6 < t:
        st['t'] += 1 / FPS
        tt = min(st['t'], freeze)
        k = k0 + (k1 - k0) * min(1, tt / max(d, 0.1)); i0 = int(min(k, len(F) - 1)); fr = k - i0; i1 = min(i0 + 1, len(F) - 1)
        f = (1 - fr) * F[i0] + fr * F[i1]
        _flow_step(st, f if st['t'] < freeze else f * 0.0, view, sp)
    st['k'] = k0 + (k1 - k0) * min(1, min(t, freeze) / max(d, 0.1))
    base, lf = _flow_base(view)
    img = np.clip(base + st['acc'] * (1 - lf), 0, 1)
    return (img[:, :, ::-1] * 255).astype(np.uint8), st


def flow(cr, t, d, kv):
    rgb, st = _flow_frame(kv.get('_key', 'flow'), t, d, kv)
    cr.set_source_surface(surf_from_rgb(rgb), 0, 0); cr.paint()
    a = ease(seg(t, 0.2, 0.8)); view = kv.get('view', 'full')
    if view == 'full' and kv.get('labels', '1') == '1':
        font(cr, DISP, 40, True); cr.set_source_rgba(*INK, 0.85 * a)
        text(cr, 'Lake Michigan', 100, 420); rtext(cr, 'Lake Huron', W - 120, 300)
        font(cr, MONO, 16, True); cr.set_source_rgba(*INK2, 0.8 * a); text(cr, 'WEST', 102, 380, 4); rtext(cr, 'EAST', W - 122, 260, 4)
    if kv.get('day', '1') == '1':
        font(cr, DISP, 50, True); cr.set_source_rgba(*INK, a); text(cr, 'Day %d' % int(1 + st['k'] / 24), 100, 130)
        font(cr, MONO, 15, True); cr.set_source_rgba(*INK2, a); text(cr, 'OF A NOAA MODEL RUN  ·  SURFACE CURRENTS, HOUR BY HOUR', 102, 162, 2)
    if kv.get('meter', '1') == '1':
        F, _ = _fields(); f = F[int(min(st['k'], len(F) - 1))]
        nb = f[int((360 - SY0) / 4):int((480 - SY0) / 4), int((370 - SX0) / 4):int((520 - SX0) / 4), 0]
        mu = float(nb[nb != 0].mean()) if (nb != 0).any() else 0.0
        x, y = W - 470, 72
        cr.set_source_rgba(*BG, 0.78 * a); rrect(cr, x, y, 380, 96, 12); cr.fill()
        font(cr, MONO, 15, True); cr.set_source_rgba(*INK2, a); text(cr, 'AT THE NARROWS', x + 24, y + 34, 2.5)
        font(cr, DISP, 34, True)
        if abs(mu) < 1.5:
            cr.set_source_rgba(*INK, a); text(cr, 'Turning', x + 24, y + 76)
        elif mu > 0:
            cr.set_source_rgba(*WARM, a); text(cr, 'Flowing east', x + 24, y + 76); arrow(cr, x + 290, x + 350, y + 64, 10, WARM, a)
        else:
            cr.set_source_rgba(*COLD, a); text(cr, 'Flowing west', x + 24, y + 76); arrow(cr, x + 350, x + 290, y + 64, 10, COLD, a)
    shade(cr, 0.45)
    over(cr, t, d, kv)
    tag(cr, 'MODEL', kv.get('line', "NOAA GLERL'S MODELLED SURFACE CURRENTS IN THE STRAITS  ·  REDRAWN AS MOVING TRAILS  ·  NOT A MEASUREMENT"), ease(seg(t, 0.3, 0.9)), plate=True)


# ---------------------------------------------------------------- the side view: moving layers
_PROF = None
_LSTATE = {}
LX0, LX1, LYS = 120, W - 120, 330


def _prof():
    global _PROF
    if _PROF is None: _PROF = np.array(json.load(open(os.path.join(PICS, 'glerl-model-profile.json')))['data'], np.float32)
    return _PROF


def bed_y(x):
    u = (x - LX0) / (LX1 - LX0)
    return 770 + (960 - 770) * (abs(u - 0.5) * 2) ** 2.4


def _profile_at(kv, t, d):
    mode = kv.get('mode', 'model'); n = 20
    if mode == 'model':
        P = _prof(); k0, k1 = [float(v) for v in kv.get('k', '16>40').split('>')]
        k = k0 + (k1 - k0) * min(1, t / max(d, 0.1)); i0 = int(k); fr = k - i0; i1 = min(i0 + 1, len(P) - 1)
        return (1 - fr) * P[i0] + fr * P[i1], k
    z = np.linspace(0, 1, n)
    if mode == 'avg':                 # direction only: warm layer east, deep layer west
        return np.where(z < 0.42, 0.28 * (1 - z / 0.42) + 0.06, -0.06 - 0.18 * np.clip((z - 0.42) / 0.3, 0, 1) * (1 - np.clip((z - 0.85) / 0.15, 0, 1))), None
    if mode == 'fall':                # direction only: westward throughout (2014 western station after turnover)
        return -0.16 * (1 - 0.4 * z), None
    if mode == 'east':
        return 0.2 * (1 - 0.4 * z) + 0 * z, None
    if mode in ('mixed', 'ice'):      # schematic: the whole column swings together
        s = math.sin(2 * math.pi * t / max(fl(kv, 'period', 8.0), 0.1))
        return 0.22 * s * (1 - 0.35 * z), None
    if mode == 'wind_w':               # westerly wind: warm layer east, return west (schematic)
        return np.where(z < 0.42, 0.26, -0.15), None
    if mode == 'wind_e':               # easterly wind: the layered pattern reversed (schematic)
        return np.where(z < 0.42, -0.24, 0.12), None
    return np.zeros(n), None


def layers(cr, t, d, kv):
    key = kv.get('_key', 'layers')
    ground(cr, grid=False)
    a = ease(seg(t, 0.15, 0.7)); mode = kv.get('mode', 'model')
    strat = kv.get('strat', '1' if mode in ('model', 'avg', 'wind_w', 'wind_e') else '0') == '1'
    TL = 545
    # water and layers
    cr.save()
    cr.move_to(LX0, LYS); cr.line_to(LX1, LYS)
    for x in np.linspace(LX1, LX0, 80): cr.line_to(x, bed_y(x))
    cr.close_path(); cr.clip()
    if strat:
        g = cairo.LinearGradient(0, LYS, 0, 960)
        g.add_color_stop_rgba(0, *WARM, 0.20); g.add_color_stop_rgba((TL - LYS) / (960 - LYS) - 0.02, *WARM, 0.12)
        g.add_color_stop_rgba((TL - LYS) / (960 - LYS) + 0.02, *COLD, 0.12); g.add_color_stop_rgba(1, *COLD, 0.20)
    else:
        g = cairo.LinearGradient(0, LYS, 0, 960); g.add_color_stop_rgba(0, *COLD, 0.14); g.add_color_stop_rgba(1, *COLD, 0.18)
    cr.set_source(g); cr.paint()
    cr.restore()
    # particles
    prof, k = _profile_at(kv, t, d)
    st = _LSTATE.get(key)
    if st is None or t < st['t'] - 1e-6 or t > st['t'] + 2.5 / FPS:
        rng = np.random.default_rng(3); n = 1400
        xs = rng.uniform(LX0, LX1, n); ys = rng.uniform(LYS + 6, 955, n)
        st = {'x': xs, 'y': ys, 'rng': rng, 't': -1 / FPS, 'acc': np.zeros((H, W, 3), np.float32),
              'age': rng.integers(0, 50, n).astype(float), 'life': rng.integers(30, 70, n).astype(float)}
        _LSTATE[key] = st
    while st['t'] + 1e-6 < t:
        st['t'] += 1 / FPS
        pr, _ = _profile_at(kv, st['t'], d)
        z = np.clip((st['y'] - LYS) / (bed_y(st['x']) - LYS + 1e-6), 0, 0.999)
        zi = z * (len(pr) - 1); i0 = zi.astype(int); fr = zi - i0; i1 = np.minimum(i0 + 1, len(pr) - 1)
        u = (1 - fr) * pr[i0] + fr * pr[i1]
        nx = st['x'] + u * 9.0
        acc = st['acc']; acc *= 0.86
        spd = np.abs(u); lum = np.clip(spd / 0.25, 0.25, 1.0)
        for j in range(len(nx)):
            c = WARM if u[j] > 0 else COLD
            cv2.line(acc, (int(st['x'][j]), int(st['y'][j])), (int(nx[j]), int(st['y'][j])),
                     (c[2] * lum[j], c[1] * lum[j], c[0] * lum[j]), 2, cv2.LINE_AA)
        st['x'] = nx
        st['age'] += 1
        out = (nx < LX0) | (nx > LX1) | (st['y'] > np.array([bed_y(x) for x in np.clip(nx, LX0, LX1)]) - 4) | (st['age'] > st['life'])
        no = int(out.sum())
        if no:
            xs = st['rng'].uniform(LX0 + 4, LX1 - 4, no)
            ys = np.array([st['rng'].uniform(LYS + 6, bed_y(x) - 8) for x in xs])
            st['x'][out] = xs; st['y'][out] = ys; st['age'][out] = 0
    # composite the trails inside the water
    rgb = np.clip(st['acc'][:, :, ::-1], 0, 1)
    s = surf_from_rgb((rgb * 255).astype(np.uint8))
    cr.save()
    cr.move_to(LX0, LYS); cr.line_to(LX1, LYS)
    for x in np.linspace(LX1, LX0, 80): cr.line_to(x, bed_y(x))
    cr.close_path(); cr.clip()
    cr.set_operator(cairo.OPERATOR_ADD); cr.set_source_surface(s, 0, 0); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
    cr.restore()
    # bed, surface, thermocline, ice
    cr.move_to(LX0, H)
    for x in np.linspace(LX0, LX1, 80): cr.line_to(x, bed_y(x))
    cr.line_to(LX1, H); cr.close_path(); cr.set_source_rgb(*LAND); cr.fill()
    for x in np.linspace(LX0, LX1, 80): cr.line_to(x, bed_y(x))
    cr.set_source_rgba(*COAST, 0.6); cr.set_line_width(2.5); cr.stroke()
    cr.set_source_rgba(*INK, 0.9); cr.set_line_width(3); cr.move_to(LX0 - 40, LYS); cr.line_to(LX1 + 40, LYS); cr.stroke()
    if strat:
        cr.set_source_rgba(*INK2, 0.5); cr.set_line_width(2); cr.set_dash([10, 8]); cr.move_to(LX0, TL); cr.line_to(LX1, TL); cr.stroke(); cr.set_dash([])
        font(cr, MONO, 16, True); cr.set_source_rgba(*WARM, 0.9 * a); text(cr, 'WARMER UPPER LAYER', LX0 + 60, LYS + 40, 2)
        cr.set_source_rgba(*COLD, 0.9 * a); text(cr, 'COLDER DEEP LAYER', LX0 + 60, TL + 44, 2)
        font(cr, MONO, 14); cr.set_source_rgba(*INK2, 0.8 * a); rtext(cr, 'THERMOCLINE', LX1 - 60, TL - 12, 2)
    if mode == 'ice' or kv.get('ice') == '1':
        cr.set_source_rgba(*ICE, 0.9); cr.rectangle(LX0 - 40, LYS - 26, LX1 - LX0 + 80, 26); cr.fill()
        font(cr, MONO, 16, True); cr.set_source_rgba(*BG, 1); ctext(cr, 'ICE', W / 2, LYS - 7, 6)
        if kv.get('qmark') == '1':
            font(cr, DISP, 170, True); cr.set_source_rgba(*INK, 0.85 * ease(seg(t, 1.0, 1.8))); ctext(cr, '?', W / 2, 720)
    if kv.get('wind'):
        b = ease(seg(t, 0.6, 1.2)); wd = 1 if kv['wind'] == 'w' else -1
        for i in range(3):
            xs = W / 2 - 260 * wd + i * 0; yy = 200 + i * 34
            arrow(cr, W / 2 - 300 * wd, W / 2 + 300 * wd, 190 + i * 40, 6, INK2, b * 0.8)
        font(cr, MONO, 17, True); cr.set_source_rgba(*INK2, b); ctext(cr, 'WIND FROM THE WEST' if wd > 0 else 'WIND FROM THE EAST', W / 2, 160, 3)
    font(cr, MONO, 17, True); cr.set_source_rgba(*INK2, a)
    text(cr, 'WEST', LX0, 230 if not kv.get('wind') else 110, 3); rtext(cr, 'EAST', LX1, 230 if not kv.get('wind') else 110, 3)
    font(cr, DISP, 38, True); cr.set_source_rgba(*INK, a)
    text(cr, 'Lake Michigan', LX0, 276 if not kv.get('wind') else 156); rtext(cr, 'Lake Huron', LX1, 276 if not kv.get('wind') else 156)
    font(cr, MONO, 15, True); cr.set_source_rgba(*INK2, 0.8 * a); ctext(cr, 'THE STRAITS', W / 2, 800, 4)
    if kv.get('head'): head(cr, kv['head'], a, 96, 120)
    if mode == 'model' and kv.get('day', '1') == '1':
        font(cr, MONO, 16, True); cr.set_source_rgba(*INK2, a); rtext(cr, 'MODEL RUN, DAY %d' % int(1 + k / 24), LX1, 96, 2)
    over(cr, t, d, kv)
    if mode == 'model':
        tag(cr, 'MODEL', kv.get('line', "NOAA GLERL'S MODELLED CURRENTS, SURFACE TO BOTTOM  ·  REDRAWN AS MOVING TRAILS  ·  NOT TO SCALE"), ease(seg(t, 0.3, 0.9)))
    else:
        tag(cr, 'DIAGRAM', kv.get('line', 'DIRECTION ONLY  ·  NOT TO SCALE'), ease(seg(t, 0.3, 0.9)))


# ---------------------------------------------------------------- the still side view with arrows
def spine(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.7)); mode = kv.get('mode', 'summer')
    strat = mode in ('summer', 'stack', 'return', 'wind_w', 'wind_e', 'avg1973', 'time', 'tilt')
    TL = 545
    cr.save(); cr.move_to(LX0, LYS); cr.line_to(LX1, LYS)
    for x in np.linspace(LX1, LX0, 80): cr.line_to(x, bed_y(x))
    cr.close_path(); cr.clip()
    if strat:
        tilt = 0
        if mode == 'tilt': tilt = 60 * ease(seg(t, 1.0, 2.5))
        cr.set_source_rgba(*WARM, 0.18); cr.paint()
        cr.move_to(LX0, TL - tilt); cr.line_to(LX1, TL + tilt); cr.line_to(LX1, 980); cr.line_to(LX0, 980); cr.close_path()
        cr.set_source_rgb(*BG); cr.fill_preserve(); cr.set_source_rgba(*COLD, 0.18); cr.fill()
        cr.set_source_rgba(*INK2, 0.55); cr.set_line_width(2); cr.set_dash([10, 8]); cr.move_to(LX0, TL - tilt); cr.line_to(LX1, TL + tilt); cr.stroke(); cr.set_dash([])
    else:
        cr.set_source_rgba(*COLD, 0.16); cr.paint()
    cr.restore()
    cr.move_to(LX0, H)
    for x in np.linspace(LX0, LX1, 80): cr.line_to(x, bed_y(x))
    cr.line_to(LX1, H); cr.close_path(); cr.set_source_rgb(*LAND); cr.fill()
    for x in np.linspace(LX0, LX1, 80): cr.line_to(x, bed_y(x))
    cr.set_source_rgba(*COAST, 0.6); cr.set_line_width(2.5); cr.stroke()
    cr.set_source_rgba(*INK, 0.9); cr.set_line_width(3); cr.move_to(LX0 - 40, LYS); cr.line_to(LX1 + 40, LYS); cr.stroke()
    if mode == 'river':
        b = ease(seg(t, 0.6, 1.4)); cr.set_source_rgba(*WARM, b); cr.set_line_width(5); cr.set_dash([14, 10])
        cr.move_to(W / 2 - 420, 800); cr.curve_to(W / 2 - 150, 760, W / 2 + 150, 760, W / 2 + 420, 800); cr.stroke(); cr.set_dash([])
        font(cr, MONO, 18, True); cr.set_source_rgba(*WARM, b); ctext(cr, 'THE OLD RIVER CHANNEL  ·  THE DEEPEST PART OF THE STRAITS', W / 2, 870, 2)
    font(cr, MONO, 17, True); cr.set_source_rgba(*INK2, a); text(cr, 'WEST', LX0, 230, 3); rtext(cr, 'EAST', LX1, 230, 3)
    font(cr, DISP, 38, True); cr.set_source_rgba(*INK, a); text(cr, 'Lake Michigan', LX0, 276); rtext(cr, 'Lake Huron', LX1, 276)
    if strat:
        font(cr, MONO, 16, True); cr.set_source_rgba(*WARM, 0.9 * a); text(cr, kv.get('top', 'WARMER UPPER LAYER'), LX0 + 60, LYS + 40, 2)
        cr.set_source_rgba(*COLD, 0.9 * a); text(cr, kv.get('bot', 'COLDER DEEP LAYER'), LX0 + 60, TL + 44, 2)
    cx = W / 2; up = ease(seg(t, fl(kv, 't1', 0.6), fl(kv, 't1', 0.6) + 0.8)); dn = ease(seg(t, fl(kv, 't2', 1.4), fl(kv, 't2', 1.4) + 0.8))
    yt, yb = 440, 650
    if mode in ('summer', 'avg1973'):
        arrow(cr, cx - 320, cx - 320 + 640 * up, yt, 36, WARM, up); arrow(cr, cx + 320, cx + 320 - 640 * dn, yb, 36, COLD, dn)
    elif mode == 'return':
        arrow(cr, cx - 320, cx + 320, yt, 36, WARM, a); arrow(cr, cx + 320, cx + 320 - 640 * dn, yb, 36, COLD, dn)
        font(cr, MONO, 17, True); cr.set_source_rgba(*COLD, dn); ctext(cr, 'A RETURN FLOW BELOW THE SURFACE', cx, yb + 70, 2)
    elif mode == 'fall':
        arrow(cr, cx + 320, cx + 320 - 640 * up, 470, 36, COLD, up); arrow(cr, cx + 320, cx + 320 - 640 * dn, 650, 36, COLD, dn)
    elif mode == 'net':
        arrow(cr, cx - 320, cx - 320 + 640 * up, 560, 44, INK, up)
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, up); ctext(cr, kv.get('netlab', 'ON BALANCE: TOWARD LAKE HURON'), cx, 640, 3)
    elif mode == 'time':     # two arrows at different moments: one now, one later
        k = (t % 4.0) / 4.0
        if k < 0.5: arrow(cr, cx - 320, cx + 320, 560, 40, WARM, a); lab = 'ONE MOMENT'
        else: arrow(cr, cx + 320, cx - 320, 560, 40, COLD, a); lab = 'A FEW HOURS LATER'
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, a); ctext(cr, lab, cx, 660, 3)
    elif mode == 'wind_w':
        arrow(cr, cx - 320, cx - 320 + 640 * up, yt, 36, WARM, up); arrow(cr, cx + 320, cx + 320 - 640 * dn, yb, 36, COLD, dn)
    elif mode == 'wind_e':
        arrow(cr, cx + 320, cx + 320 - 640 * up, yt, 36, COLD, up); arrow(cr, cx - 320, cx - 320 + 640 * dn, yb, 36, WARM, dn)
    if mode in ('wind_w', 'wind_e', 'tilt'):
        b = ease(seg(t, 0.2, 0.8)); wd = -1 if mode == 'wind_e' else 1
        for i in range(3): arrow(cr, cx - 280 * wd, cx + 280 * wd, 150 + i * 30, 5, INK2, b * 0.8)
        font(cr, MONO, 16, True); cr.set_source_rgba(*INK2, b); ctext(cr, 'WIND FROM THE WEST' if wd > 0 else 'WIND FROM THE EAST', cx, 124, 3)
    if kv.get('head'): head(cr, kv['head'], a, 96)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', kv.get('line', 'DIRECTION ONLY  ·  NOT TO SCALE'), ease(seg(t, 0.3, 0.9)))


# ---------------------------------------------------------------- instrument card
def card(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.15, 0.75)); b = ease(seg(t, 0.45, 1.05))
    font(cr, MONO, 21, True); cr.set_source_rgba(*COLD, a); text(cr, kv.get('part', ''), 170, 300, 4)
    font(cr, DISP, 210, True); cr.set_source_rgba(*INK, a); text(cr, kv.get('year', ''), 158, 500)
    cr.set_source_rgba(*WARM, b); cr.rectangle(170, 548, 150 * b, 8); cr.fill()
    font(cr, DISP, 78, True); cr.set_source_rgba(*INK, b); text(cr, kv.get('title', ''), 168, 664)
    font(cr, MONO, 22); cr.set_source_rgba(*INK2, b); text(cr, kv.get('instr', ''), 172, 722, 2.5)
    arrow(cr, W - 460, W - 200, 300, 22, WARM, a); arrow(cr, W - 200, W - 460, 356, 22, COLD, a)
    font(cr, MONO, 15, True); cr.set_source_rgba(*INK3, a); rtext(cr, 'THE INSTRUMENT LOG', W - 200, 420, 3)
    over(cr, t, d, kv)
    if kv.get('src'): tag(cr, kv.get('kind', 'DOCUMENT'), kv['src'], ease(seg(t, 0.4, 1.0)))


# ---------------------------------------------------------------- big numbers and bars
def big(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.7))
    head(cr, kv.get('head', ''), a, 220, 170)
    num = kv.get('num', '')
    if kv.get('count'):
        v = float(kv['count']) * ease(seg(t, 0.3, 2.0)); num = '{:,}'.format(int(round(v / float(kv.get('round', 1))) * float(kv.get('round', 1))))
    font(cr, DISP, int(kv.get('ns', 160)), True); cr.set_source_rgba(*INK, a); text(cr, num, 160, 390)
    font(cr, SANS, 30); cr.set_source_rgba(*INK2, a)
    for i, u in enumerate(kv.get('unit', '').split('|')): text(cr, u, 172, 450 + i * 42)
    bars = [b.split(':') for b in kv.get('bars', '').split('|') if b]
    if bars:
        vmax = max(float(v) for _, v, *_ in bars); y0 = 560 if not kv.get('unit2') else 600
        for i, (lab, v, *c) in enumerate(bars):
            t0 = fl(kv, 'bt', 0.8) + i * fl(kv, 'bstep', 0.45); k = ease(seg(t, t0, t0 + 0.8)); y = y0 + i * 112
            w = (W - 520) * float(v) / vmax * k
            cc = WARM if (c and c[0] == 'warm') else (COLD if (c and c[0] == 'cold') else INK3)
            cr.set_source_rgba(*cc, 1); rrect(cr, 170, y, max(w, 6), 56, 6); cr.fill()
            font(cr, SANS, 25, True); cr.set_source_rgba(*INK, ease(seg(t, t0, t0 + 0.4))); text(cr, lab, 170, y - 14)
            font(cr, MONO, 23, True); cr.set_source_rgba(*INK2, k); text(cr, '{:,}'.format(int(float(v))), 170 + max(w, 6) + 18, y + 37)
    if kv.get('mult'):
        b = ease(seg(t, fl(kv, 'mt', 2.2), fl(kv, 'mt', 2.2) + 0.6))
        font(cr, DISP, 120, True); cr.set_source_rgba(*WARM, b); rtext(cr, kv['mult'], W - 170, 390)
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK2, b); rtext(cr, kv.get('multsub', ''), W - 172, 440, 2)
    if kv.get('two'):
        L, R = kv['two'].split('|'); ls, rs = kv.get('twosub', '|').split('|')
        tt = [float(v) for v in kv.get('twot', '0.4|1.4').split('|')]
        for k2, (s, sub, cx) in enumerate(((L, ls, W * 0.3), (R, rs, W * 0.7))):
            b = ease(seg(t, tt[k2], tt[k2] + 0.6))
            font(cr, DISP, 104, True); cr.set_source_rgba(*(INK if k2 == 0 else WARM), b); ctext(cr, s, cx, 560)
            font(cr, MONO, 20, True); cr.set_source_rgba(*INK2, b)
            for j, ln in enumerate(sub.split('/')): ctext(cr, ln.strip(), cx, 630 + j * 34, 2)
    over(cr, t, d, kv)
    tag(cr, kv.get('kind', 'DATA'), kv.get('src', ''), ease(seg(t, 0.3, 0.9)))


# ---------------------------------------------------------------- quotes, lists, notes
def quote(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.2, 0.9))
    font(cr, DISP, int(kv.get('qs', 60))); ql = wrap(cr, '\u201c' + kv['q'] + '\u201d', 1480)
    lh = int(int(kv.get('qs', 60)) * 1.3); y0 = H / 2 - (len(ql) - 1) * lh / 2 + 10
    for i, ln in enumerate(ql):
        cr.set_source_rgba(*INK, ease(seg(t, 0.2 + i * 0.12, 0.8 + i * 0.12))); text(cr, ln, 200, y0 + i * lh)
    cr.set_source_rgba(*WARM, a); cr.rectangle(170, y0 - lh + 18, 6, len(ql) * lh); cr.fill()
    font(cr, MONO, 19, True); cr.set_source_rgba(*WARM, a); text(cr, kv.get('who', ''), 202, y0 + len(ql) * lh + 4, 2.5)
    over(cr, t, d, kv)
    tag(cr, kv.get('kind', 'DOCUMENT'), kv.get('src', ''), ease(seg(t, 0.4, 1.0)))


def items(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6))
    head(cr, kv.get('head', ''), a, 200, 170)
    if kv.get('title'): title(cr, kv['title'], a, 280, 166, 64)
    rows = [r.split(':', 1) for r in kv.get('rows', '').split('|') if r]
    hl = int(kv.get('hl', 0)); y0 = int(kv.get('y0', 400)); step = int(kv.get('step', 120))
    for i, (k, v) in enumerate(rows):
        t0 = fl(kv, 'rt', 0.5) + i * fl(kv, 'rstep', 0.9); b = ease(seg(t, t0, t0 + 0.5))
        on = (hl == 0) or (hl == i + 1) or (kv.get('hlt') and t > fl(kv, 'hlt', 0) + i * fl(kv, 'hstep', 1.6))
        y = y0 + i * step
        font(cr, DISP, 64, True); cr.set_source_rgba(*(WARM if on else INK3), b); text(cr, k, 170, y)
        font(cr, SANS, 34); cr.set_source_rgba(*(INK if on else INK3), b)
        for j, ln in enumerate(wrap(cr, v, 1080)): text(cr, ln, 600, y - 8 + j * 44)
        cr.set_source_rgba(*GRID, b); cr.rectangle(170, y + 42, W - 340, 2); cr.fill()
    over(cr, t, d, kv)
    tag(cr, kv.get('kind', 'DOCUMENT'), kv.get('src', ''), ease(seg(t, 0.3, 0.9)))


def fieldnote(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6))
    x, y, w, h = 300, 170, W - 600, 700
    cr.set_source_rgba(*BG2, 0.95 * a); rrect(cr, x, y, w, h, 14); cr.fill()
    cr.set_source_rgba(*INK3, 0.6 * a); cr.set_line_width(2); rrect(cr, x, y, w, h, 14); cr.stroke()
    font(cr, MONO, 18, True); cr.set_source_rgba(*COLD, a); text(cr, kv.get('head', 'FIELD NOTES'), x + 60, y + 76, 3)
    font(cr, MONO, 15); cr.set_source_rgba(*INK3, a); rtext(cr, kv.get('ref', ''), x + w - 60, y + 76, 2)
    rows = [r for r in kv.get('rows', '').split('|') if r]
    for i, r in enumerate(rows):
        t0 = fl(kv, 'rt', 0.6) + i * fl(kv, 'rstep', 1.4); b = ease(seg(t, t0, t0 + 0.5))
        k, _, v = r.partition(':'); yy = y + 180 + i * 120
        font(cr, MONO, 22, True); cr.set_source_rgba(*INK2, b); text(cr, k.strip(), x + 60, yy, 2)
        font(cr, DISP, 46, True); cr.set_source_rgba(*(RED if v.strip().upper() == 'LOST' else INK), b); text(cr, v.strip(), x + 60, yy + 56)
    over(cr, t, d, kv)
    tag(cr, 'DOCUMENT', kv.get('src', 'FEDERAL WATER POLLUTION CONTROL ADMINISTRATION, LAKE CURRENTS (1967), P. 179  ·  SUMMARY, RETYPED'), ease(seg(t, 0.3, 0.9)))


# ---------------------------------------------------------------- channel cross-section (north to south)
def _ns_channel(cr, a):
    """The channel seen across (Upper Peninsula left, Lower Peninsula right): returns the bed function."""
    X0, X1, YS = 260, W - 260, 330
    def by(x):
        u = (x - X0) / (X1 - X0)
        return YS + 40 + 470 * math.sin(math.pi * min(1, max(0, u))) ** 0.8
    cr.move_to(X0, YS)
    for x in np.linspace(X0, X1, 80): cr.line_to(x, by(x))
    cr.line_to(X1, YS); cr.close_path(); cr.set_source_rgba(*COLD, 0.14 * a); cr.fill()
    cr.move_to(X0 - 100, YS); cr.line_to(X0, YS)
    for x in np.linspace(X0, X1, 80): cr.line_to(x, by(x))
    cr.line_to(X1, YS); cr.line_to(X1 + 100, YS); cr.line_to(X1 + 100, H); cr.line_to(X0 - 100, H); cr.close_path()
    cr.set_source_rgb(*LAND); cr.fill()
    for x in np.linspace(X0, X1, 80): cr.line_to(x, by(x))
    cr.set_source_rgba(*COAST, 0.6 * a); cr.set_line_width(2.5); cr.stroke()
    cr.set_source_rgba(*INK, 0.9 * a); cr.set_line_width(3); cr.move_to(X0 - 100, YS); cr.line_to(X1 + 100, YS); cr.stroke()
    font(cr, MONO, 17, True); cr.set_source_rgba(*INK2, a); text(cr, 'NORTH  ·  UPPER PENINSULA', X0 - 100, YS - 30, 2); rtext(cr, 'LOWER PENINSULA  ·  SOUTH', X1 + 100, YS - 30, 2)
    return X0, X1, YS, by


def section(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6)); mode = kv.get('mode', 'moorings')
    X0, X1, YS, by = _ns_channel(cr, a)
    if kv.get('head'): head(cr, kv['head'], a, 120, 120)
    if mode == 'moorings':      # the 1973 line of four moorings
        xs = [X0 + (X1 - X0) * f for f in (0.18, 0.40, 0.62, 0.84)]
        for i, x in enumerate(xs):
            b = ease(seg(t, 0.6 + i * 0.5, 1.1 + i * 0.5)); yb = by(x)
            cr.set_source_rgba(*INK, b); cr.set_line_width(3); cr.move_to(x, YS); cr.line_to(x, yb); cr.stroke()
            for j in range(3):
                yy = YS + 40 + (yb - YS - 60) * j / 2
                cr.set_source_rgba(*WARM, b); cr.rectangle(x - 9, yy - 9, 18, 18); cr.fill()
            font(cr, MONO, 16, True); cr.set_source_rgba(*INK2, b); ctext(cr, 'MOORING %d' % (i + 1), x, YS - 56, 2)
        b = ease(seg(t, 2.8, 3.4))
        cr.set_source_rgba(*INK2, b); cr.set_line_width(2); cr.move_to(X0, H - 150); cr.line_to(X1, H - 150); cr.stroke()
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); ctext(cr, 'ABOUT 6.25 KM ACROSS', (X0 + X1) / 2, H - 162, 2)
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); ctext(cr, 'ABOUT 70 M DEEP AT THE DEEPEST', (X0 + X1) / 2, H - 112, 2)
        tag(cr, 'DIAGRAM', kv.get('line', 'AFTER THE 1976 NOAA PAPER, FIG. 2  ·  REDRAWN, NOT TO SCALE'), ease(seg(t, 0.3, 0.9)))
    elif mode == 'three':       # 1963: one station, three depths
        x = (X0 + X1) / 2; yb = by(x)
        cr.set_source_rgba(*INK, a); cr.set_line_width(3); cr.move_to(x, YS); cr.line_to(x, yb); cr.stroke()
        for j in range(3):
            b = ease(seg(t, 0.6 + j * 0.5, 1.1 + j * 0.5)); yy = YS + 70 + (yb - YS - 120) * j / 2
            cr.set_source_rgba(*WARM, b); cr.rectangle(x - 11, yy - 11, 22, 22); cr.fill()
            font(cr, MONO, 18, True); cr.set_source_rgba(*INK, b); text(cr, ['UPPER', 'MIDDLE', 'LOWER'][j] + ' METER', x + 30, yy + 7, 2)
        tag(cr, 'DIAGRAM', 'AFTER THE 1967 FEDERAL SURVEY  ·  ONE STATION, THREE DEPTHS  ·  NOT TO SCALE', ease(seg(t, 0.3, 0.9)))
    elif mode == 'areas':       # each reading stands for a panel of the channel
        x = (X0 + X1) / 2; yb = by(x); panels = [(YS, YS + (yb - YS) / 3), (YS + (yb - YS) / 3, YS + 2 * (yb - YS) / 3), (YS + 2 * (yb - YS) / 3, yb)]
        for j, (ya, yz) in enumerate(panels):
            b = ease(seg(t, 0.6 + j * 0.6, 1.2 + j * 0.6))
            cr.save(); cr.move_to(X0, YS)
            for xx in np.linspace(X0, X1, 80): cr.line_to(xx, by(xx))
            cr.line_to(X1, YS); cr.close_path(); cr.clip()
            cr.set_source_rgba(*(WARM if j % 2 == 0 else COLD), 0.22 * b); cr.rectangle(X0, ya, X1 - X0, yz - ya); cr.fill(); cr.restore()
            cr.set_source_rgba(*INK, b); cr.rectangle(x - 10, (ya + yz) / 2 - 10, 20, 20); cr.fill()
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, ease(seg(t, 2.4, 3.0))); ctext(cr, 'EACH READING HAS TO STAND FOR A WHOLE SLICE OF THE CHANNEL', W / 2, H - 150, 2)
        tag(cr, 'DIAGRAM', 'HOW A FLOW IS ESTIMATED FROM A FEW METERS  ·  NOT TO SCALE', ease(seg(t, 0.3, 0.9)))
    elif mode == 'whole':       # speed x area across the opening
        for i in range(9):
            x = X0 + (X1 - X0) * (i + 0.5) / 9; yb = by(x)
            for j in range(4):
                yy = YS + 40 + (yb - YS - 60) * j / 3
                if yy > yb - 20: continue
                b = ease(seg(t, 0.4 + (i + j) * 0.08, 0.8 + (i + j) * 0.08))
                arrow(cr, x - 30, x + 30, yy, 6, WARM, b)
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, ease(seg(t, 1.8, 2.4))); ctext(cr, 'SPEED AT EVERY POINT  \u00d7  THE AREA IT COVERS  =  THE FLOW', W / 2, H - 150, 2)
        tag(cr, 'DIAGRAM', 'HOW A FLOW IS ESTIMATED  ·  NOT TO SCALE', ease(seg(t, 0.3, 0.9)))
    elif mode == 'dots':        # many readings build the picture
        rng = np.random.default_rng(5); n = 90; pts = []
        for i in range(n):
            x = X0 + 40 + (X1 - X0 - 80) * rng.random(); yb = by(x); y = YS + 20 + (yb - YS - 40) * rng.random()
            pts.append((x, y))
        k = int(n * ease(seg(t, 0.4, d - 1.0)))
        for i, (x, y) in enumerate(pts[:k]):
            top = (y - YS) < 190
            arrow(cr, x - 24 if top else x + 24, x + 24 if top else x - 24, y, 5, WARM if top else COLD, 0.9)
        tag(cr, 'DIAGRAM', 'EACH ARROW: ONE SPEED AND ONE DIRECTION, AT ONE DEPTH, AT ONE MOMENT  ·  ILLUSTRATIVE', ease(seg(t, 0.3, 0.9)))
    elif mode == 'station':     # the 2014 station: two profilers and a sensor chain
        x = X0 + (X1 - X0) * 0.45; yb = by(x)
        b = ease(seg(t, 0.4, 1.0))
        cr.set_source_rgba(*INK, b); rrect(cr, x - 40, yb - 40, 80, 40, 6); cr.fill()
        for j, (y0, y1, c) in enumerate(((YS + 20, YS + 200, WARM), (YS + 200, yb - 40, COLD))):
            bb = ease(seg(t, 0.8 + j * 0.8, 1.4 + j * 0.8))
            cr.set_source_rgba(*c, 0.18 * bb); cr.move_to(x - 12, yb - 40); cr.line_to(x - 140, y0); cr.line_to(x + 140, y0); cr.line_to(x + 12, yb - 40); cr.close_path(); cr.fill()
            font(cr, MONO, 17, True); cr.set_source_rgba(*c, bb); rtext(cr, ['PROFILER 1  ·  UPPER WATER', 'PROFILER 2  ·  LOWER WATER'][j], x - 160, (y0 + y1) / 2 + (-40 if j == 0 else 40), 2)
        if kv.get('chain') == '1':
            cx = x + 420; cb = ease(seg(t, 2.4, 3.0))
            cr.set_source_rgba(*INK2, cb); cr.set_line_width(2); cr.move_to(cx, YS); cr.line_to(cx, by(cx)); cr.stroke()
            for j in range(21):
                yy = YS + 10 + (310 - 10) * j / 20
                cr.set_source_rgba(*(WARM if yy < YS + 180 else COLD), cb); cr.arc(cx, yy, 5, 0, 2 * math.pi); cr.fill()
            font(cr, MONO, 17, True); cr.set_source_rgba(*INK, cb); text(cr, '21 TEMPERATURE SENSORS', cx + 24, YS + 90, 2); text(cr, 'TOP 40 METERS', cx + 24, YS + 120, 2)
        tag(cr, 'DIAGRAM', 'THE 2014 STATION, AFTER THE 2017 NOAA STUDY  ·  POSITIONS APPROXIMATE, NOT TO SCALE', ease(seg(t, 0.3, 0.9)))
    over(cr, t, d, kv)


def narrowwide(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6))
    for k, (x, w, sp, lab) in enumerate(((260, 360, 3.0, 'NARROW AND FAST'), (1000, 680, 1.6, 'WIDE AND SLOW'))):
        b = ease(seg(t, 0.4 + k * 0.6, 1.0 + k * 0.6)); y = 360; h = 420 * (360 / w) if k == 0 else 420 * 360 / 680
        h = 300 if k == 0 else 160
        cr.set_source_rgba(*COLD, 0.2 * b); cr.rectangle(x, y, w, h); cr.fill()
        cr.set_source_rgba(*COAST, 0.7 * b); cr.set_line_width(2); cr.rectangle(x, y, w, h); cr.stroke()
        off = (t * 140 * sp) % 120
        for r in range(4):
            for c in range(int(w / 120) + 2):
                xx = x + c * 120 + off - 120
                if x < xx < x + w - 40: arrow(cr, xx, xx + 40 * sp / 1.6, y + (r + 0.5) * h / 4, 5, WARM, b)
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); text(cr, lab, x, y - 30, 2)
    font(cr, DISP, 52, True); cr.set_source_rgba(*INK, ease(seg(t, 2.0, 2.6))); ctext(cr, 'The same amount of water', W / 2, 800)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'ILLUSTRATIVE  ·  NOT TO SCALE', ease(seg(t, 0.3, 0.9)))


def tower(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6))
    YS = 420; cr.set_source_rgba(*COLD, 0.14); cr.rectangle(0, YS, W, H - YS); cr.fill()
    cr.set_source_rgba(*INK, 0.9); cr.set_line_width(3); cr.move_to(0, YS); cr.line_to(W, YS); cr.stroke()
    cr.set_source_rgb(*LAND); cr.rectangle(0, 940, W, 140); cr.fill(); cr.move_to(1420, YS); cr.line_to(1560, 300); cr.line_to(W, 300); cr.line_to(W, 940); cr.line_to(1420, 940); cr.close_path(); cr.fill()
    b = ease(seg(t, 0.4, 1.0)); x = 620
    cr.set_source_rgba(*INK, b); cr.set_line_width(5); cr.move_to(x - 40, 940); cr.line_to(x, 340); cr.line_to(x + 40, 940); cr.stroke()
    for yy in range(400, 940, 90): cr.move_to(x - 40 * (940 - yy) / 600, yy); cr.line_to(x + 40 * (940 - yy) / 600, yy)
    cr.stroke()
    for j, yy in enumerate((520, 700, 860)):
        cr.set_source_rgba(*WARM, b); cr.rectangle(x - 14, yy - 14, 28, 28); cr.fill()
    c = ease(seg(t, 1.2, 2.2))
    cr.set_source_rgba(*COLD, c); cr.set_line_width(4); cr.set_dash([14, 8]); cr.move_to(x, 930); cr.curve_to(900, 930, 1300, 935, 1480 * c + x * (1 - c), 940 - 640 * 0 if c < 1 else 940); cr.stroke(); cr.set_dash([])
    font(cr, MONO, 18, True); cr.set_source_rgba(*COLD, c); ctext(cr, 'UNDERWATER CABLE', 1050, 900, 2)
    e = ease(seg(t, 2.0, 2.6)); px, py = 1640, 180
    cr.set_source_rgba(*INK, e); rrect(cr, px - 120, py - 60, 240, 150, 8); cr.stroke()
    cr.set_source_rgba(*WARM, e); cr.set_line_width(3); cr.move_to(px - 100, py + 30)
    for i in range(40): cr.line_to(px - 100 + i * 5, py + 30 - 30 * math.sin(i * 0.4 + t * 3) * min(1, (t - 2.0)))
    cr.stroke()
    font(cr, MONO, 17, True); cr.set_source_rgba(*INK, e); ctext(cr, 'CHART RECORDER ON SHORE', px, py - 80, 2)
    font(cr, MONO, 18, True); cr.set_source_rgba(*INK, b); text(cr, 'A TOWER BUILT FOR THE STUDY', x + 70, 380, 2); text(cr, 'CURRENT METERS', x + 70, 700, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'AFTER THE 1976 NOAA PAPER  ·  ILLUSTRATIVE, NOT TO SCALE', ease(seg(t, 0.3, 0.9)))


def film(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); off = -(t * 180) % 300
    y = 330; cr.set_source_rgba(*INK3, 0.9 * a); cr.rectangle(0, y, W, 380); cr.fill()
    for i in range(-1, 9):
        x = i * 300 + off
        cr.set_source_rgba(*BG, a); rrect(cr, x + 30, y + 60, 240, 260, 8); cr.fill()
        for k in range(6):
            cr.set_source_rgba(*BG, a); rrect(cr, x + 20 + k * 46, y + 14, 26, 30, 4); cr.fill(); rrect(cr, x + 20 + k * 46, y + 336, 26, 30, 4); cr.fill()
        cx, cy = x + 150, y + 190
        cr.set_source_rgba(*INK2, a); cr.set_line_width(3); cr.arc(cx, cy, 80, 0, 2 * math.pi); cr.stroke()
        ang = (i * 1.7) % (2 * math.pi)
        cr.set_source_rgba(*WARM, a); cr.set_line_width(5); cr.move_to(cx, cy); cr.line_to(cx + 70 * math.cos(ang), cy + 70 * math.sin(ang)); cr.stroke()
    font(cr, MONO, 20, True); cr.set_source_rgba(*INK, a); ctext(cr, 'METERS THAT RECORDED THEIR READINGS ON 16 MM FILM', W / 2, 800, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'AFTER THE 1976 NOAA PAPER  ·  ILLUSTRATIVE (THE FRAMES ARE NOT REAL READINGS)', ease(seg(t, 0.3, 0.9)))


def sextant(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6))
    cr.set_source_rgba(*COLD, 0.12); cr.rectangle(0, 0, W, H); cr.fill()
    cr.set_source_rgb(*LAND); cr.move_to(0, 0); cr.line_to(W, 0); cr.line_to(W, 150); cr.curve_to(1300, 220, 600, 120, 0, 200); cr.close_path(); cr.fill()
    cr.move_to(0, H); cr.line_to(W, H); cr.line_to(W, 930); cr.curve_to(1300, 880, 700, 960, 0, 900); cr.close_path(); cr.fill()
    m1, m2 = (520, 190), (1450, 900)
    for m in (m1, m2):
        cr.set_source_rgba(*INK, a); cr.move_to(m[0], m[1] - 30); cr.line_to(m[0] - 18, m[1]); cr.line_to(m[0] + 18, m[1]); cr.close_path(); cr.fill()
    fx = 600 + 520 * ease(seg(t, 0.3, d)); fy = 520 + 40 * math.sin(t * 0.8)
    trail = [(600 + 520 * ease(seg(tt, 0.3, d)), 520 + 40 * math.sin(tt * 0.8)) for tt in np.linspace(0, t, 40)]
    cr.set_source_rgba(*WARM, 0.6); cr.set_line_width(3); cr.set_dash([8, 8]); cr.move_to(*trail[0])
    for p in trail[1:]: cr.line_to(*p)
    cr.stroke(); cr.set_dash([])
    cr.set_source_rgba(*WARM, a); cr.arc(fx, fy, 12, 0, 2 * math.pi); cr.fill()
    font(cr, MONO, 17, True); cr.set_source_rgba(*WARM, a); text(cr, 'DRIFTING FLOAT', fx + 22, fy - 18, 2)
    bx, by_ = fx - 160, fy + 120
    cr.set_source_rgba(*INK, a); cr.move_to(bx - 40, by_); cr.line_to(bx + 40, by_); cr.line_to(bx + 28, by_ + 20); cr.line_to(bx - 28, by_ + 20); cr.close_path(); cr.fill()
    b = ease(seg(t, 1.2, 1.8))
    cr.set_source_rgba(*INK2, b); cr.set_line_width(2); cr.set_dash([6, 6]); cr.move_to(bx, by_); cr.line_to(*m1); cr.move_to(bx, by_); cr.line_to(*m2); cr.stroke(); cr.set_dash([])
    font(cr, MONO, 17, True); cr.set_source_rgba(*INK, b); text(cr, 'SMALL BOAT  ·  SEXTANT: THE ANGLE BETWEEN TWO SHORE MARKS', bx - 40, by_ + 60, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'AFTER THE 1976 NOAA PAPER  ·  ILLUSTRATIVE, NOT TO SCALE', ease(seg(t, 0.3, 0.9)))


def ledger(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6))
    cols = ['DATE', 'TIME', 'DEPTH', 'SPEED', 'DIRECTION']; xs = [220, 520, 760, 1000, 1260]
    font(cr, MONO, 19, True); cr.set_source_rgba(*COLD, a)
    for c, x in zip(cols, xs): text(cr, c, x, 260, 2)
    cr.set_source_rgba(*INK3, a); cr.rectangle(200, 285, W - 400, 2); cr.fill()
    rng = np.random.default_rng(11); n = int(12 * ease(seg(t, 0.4, d - 0.6)))
    font(cr, MONO, 26)
    for i in range(n):
        y = 340 + i * 46
        row = ['%02d SEP' % (10 + i // 4), '%02d:%02d' % (6 + i, (i * 17) % 60), ['5 M', '20 M', '35 M', '55 M'][i % 4], '%d CM/S' % rng.integers(5, 60), ['E', 'ENE', 'W', 'WSW'][rng.integers(0, 4)]]
        cr.set_source_rgba(*INK, 0.9)
        for v, x in zip(row, xs): text(cr, v, x, y)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'ILLUSTRATIVE TABLE  ·  NOT THE REAL 1973 READINGS', ease(seg(t, 0.3, 0.9)))


def units(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); stage = kv.get('stage', 'all')
    head(cr, kv.get('head', 'ONE WAY TO PICTURE IT  ·  1973, THE LAYERED WEEKS'), a, 180, 170)
    UW = 300
    def block(x, y, c, b, lab=''):
        cr.set_source_rgba(*c, b); rrect(cr, x, y, UW - 20, 110, 10); cr.fill()
    if stage in ('one', 'all', 'net'):
        pass
    t1, t2, t3 = fl(kv, 't1', 0.5), fl(kv, 't2', 3.0), fl(kv, 't3', 6.0)
    for i in range(3):
        b = ease(seg(t, t1 + i * 0.4, t1 + i * 0.4 + 0.5))
        gone = stage == 'net' and i < 2 and t > t3
        g = ease(seg(t, t3, t3 + 0.8)) if (stage == 'net' and i < 2) else 0
        block(300 + i * UW, 330, WARM, b * (1 - g))
    arrow(cr, 300 + 3 * UW, 300 + 3 * UW + 160, 385, 18, WARM, ease(seg(t, t1 + 1.2, t1 + 1.8)))
    font(cr, MONO, 20, True); cr.set_source_rgba(*WARM, ease(seg(t, t1 + 1.2, t1 + 1.8))); text(cr, 'TOP LAYER: ABOUT 3 UNITS EAST', 300, 300, 2)
    for i in range(2):
        b = ease(seg(t, t2 + i * 0.4, t2 + i * 0.4 + 0.5)); g = ease(seg(t, t3, t3 + 0.8)) if stage == 'net' else 0
        block(300 + i * UW, 560, COLD, b * (1 - g))
    arrow(cr, 280, 120, 615, 18, COLD, ease(seg(t, t2 + 0.8, t2 + 1.4)) * (1 - (ease(seg(t, t3, t3 + 0.8)) if stage == 'net' else 0)))
    font(cr, MONO, 20, True); cr.set_source_rgba(*COLD, ease(seg(t, t2 + 0.8, t2 + 1.4))); text(cr, 'DEEP LAYER: ABOUT 2 UNITS BACK WEST', 300, 530, 2)
    if stage == 'net':
        b = ease(seg(t, t3 + 0.8, t3 + 1.4))
        font(cr, DISP, 64, True); cr.set_source_rgba(*INK, b); text(cr, '3 \u2212 2 = 1 unit east', 300, 830)
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK2, b); text(cr, 'THE NET FLOW: THE NUMBER THAT GOES INTO THE WATER BUDGET', 304, 880, 2)
    over(cr, t, d, kv)
    tag(cr, 'DATA', NOAA76 + ', PP. 232 AND 236  ·  ROUNDED', ease(seg(t, 0.3, 0.9)))


# ---------------------------------------------------------------- Great Lakes map, storm, seesaw
_GL = None


def _gl():
    global _GL
    if _GL is None:
        m = cv2.imread(os.path.join(PICS, 'glerl-great-lakes-mask.png'), 0)
        m = m[150:1150, 0:1600]
        _GL = m
    return _GL


def glmap(cr, t, d, kv, a):
    m = _gl(); s = min((W - 200) / m.shape[1], (H - 200) / m.shape[0]); ox = (W - m.shape[1] * s) / 2; oy = (H - m.shape[0] * s) / 2 + 20
    r = cv2.resize(m, (int(m.shape[1] * s), int(m.shape[0] * s)), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
    img = np.zeros((H, W, 3), np.float32); img[:] = np.array(BG, np.float32)
    lf = np.zeros((H, W), np.float32); lf[int(oy):int(oy) + r.shape[0], int(ox):int(ox) + r.shape[1]] = r
    edge = cv2.GaussianBlur(cv2.Canny((lf * 255).astype(np.uint8), 50, 150).astype(np.float32) / 255, (0, 0), 1.4)
    img = img * (1 - lf[..., None]) + np.array(WATER, np.float32) * lf[..., None] * 1.6 + edge[..., None] * np.array(COAST, np.float32) * 0.7
    cr.set_source_surface(surf_from_rgb((np.clip(img, 0, 1) * 255).astype(np.uint8)), 0, 0); cr.paint()
    return lambda x, y: (ox + x * s, oy + (y - 150) * s)


def storm(cr, t, d, kv):
    a = ease(seg(t, 0.1, 0.6)); P = glmap(cr, t, d, kv, a); mode = kv.get('mode', 'low')
    font(cr, DISP, 34, True); cr.set_source_rgba(*INK, 0.8 * a)
    for name, (x, y) in (('Superior', (380, 360)), ('Michigan', (470, 860)), ('Huron', (930, 720))):
        X, Y = P(x, y); ctext(cr, name, X, Y)
    if mode == 'low':
        k = ease(seg(t, 0.4, d)); X, Y = P(160 + 520 * k, 330 - 40 * k)
        for r in range(5):
            cr.set_source_rgba(*RED, 0.5 * a * (1 - r / 5)); cr.set_line_width(3); cr.arc(X, Y, 50 + r * 45, 0, 2 * math.pi); cr.stroke()
        font(cr, DISP, 90, True); cr.set_source_rgba(*RED, a); ctext(cr, 'L', X, Y + 32)
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK, a); text(cr, 'AN INTENSE LOW-PRESSURE SYSTEM, 1 NOVEMBER 1973', 120, 130, 2)
        tag(cr, 'DIAGRAM', 'AFTER THE 1976 NOAA PAPER, P. 235  ·  TRACK SCHEMATIC  ·  LAKE OUTLINES: NOAA GLERL', ease(seg(t, 0.3, 0.9)))
    elif mode == 'tilt':
        b = ease(seg(t, 0.6, 1.4))
        for name, (x, y), up in (('MICHIGAN', (470, 760), 1), ('HURON', (930, 640), -1)):
            X, Y = P(x, y); varrow(cr, X + 120, Y, Y - 70 * up * b, 10, WARM if up > 0 else COLD, b)
        font(cr, DISP, 64, True); cr.set_source_rgba(*INK, b); text(cr, 'About 10 cm out of level', 120, 150)
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK2, b); text(cr, 'ABOUT 4 INCHES  ·  THE TEAM\u2019S CALCULATION', 124, 196, 2)
        tag(cr, 'DIAGRAM', 'AFTER THE 1976 NOAA PAPER, P. 235  ·  HEIGHTS EXAGGERATED  ·  LAKE OUTLINES: NOAA GLERL', ease(seg(t, 0.3, 0.9)))
    elif mode == 'channel':
        X, Y = P(760, 585); b = ease(seg(t, 0.6, 1.2))
        cr.set_source_rgba(*WARM, b); cr.set_line_width(4); cr.arc(X, Y, 40 + 8 * math.sin(t * 3), 0, 2 * math.pi); cr.stroke()
        font(cr, MONO, 18, True); cr.set_source_rgba(*WARM, b); text(cr, 'THE ONLY WAY THROUGH: THE STRAITS', X + 60, Y - 40, 2)
        tag(cr, 'DIAGRAM', 'LAKE OUTLINES: NOAA GLERL  ·  SIMPLIFIED', ease(seg(t, 0.3, 0.9)))
    over(cr, t, d, kv)


def seesaw(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6))
    per = fl(kv, 'period', 4.0); s = math.sin(2 * math.pi * t / per) * ease(seg(t, 0.6, 1.4))
    X0, X1, Y = 160, W - 160, 560
    cr.set_source_rgba(*COLD, 0.16); cr.move_to(X0, Y - 40 * s * 3)
    cr.line_to(X1, Y + 40 * s * 3); cr.line_to(X1, 860); cr.line_to(X0, 860); cr.close_path(); cr.fill()
    cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.move_to(X0, Y - 120 * s); cr.line_to(X1, Y + 120 * s); cr.stroke()
    cr.set_source_rgb(*LAND); cr.rectangle(0, 860, W, 220); cr.fill()
    cx = W / 2
    cr.set_source_rgba(*WARM, a); cr.move_to(cx, Y); cr.line_to(cx - 30, Y + 50); cr.line_to(cx + 30, Y + 50); cr.close_path(); cr.fill()
    font(cr, MONO, 18, True); cr.set_source_rgba(*WARM, a); ctext(cr, 'MACKINAW CITY GAUGE: BARELY MOVES', cx, Y + 100, 2)
    font(cr, DISP, 38, True); cr.set_source_rgba(*INK, a); text(cr, 'Lake Michigan', X0, 300); rtext(cr, 'Lake Huron', X1, 300)
    font(cr, MONO, 16, True); cr.set_source_rgba(*INK2, a); text(cr, 'LEVEL RISES AND FALLS', X0, 340, 2); rtext(cr, 'LEVEL RISES AND FALLS', X1, 340, 2)
    u = math.cos(2 * math.pi * t / per)
    arrow(cr, cx - 160 * u, cx + 160 * u, Y + 200, 22, WARM if u > 0 else COLD, a * min(1, abs(u) * 2))
    font(cr, MONO, 16, True); cr.set_source_rgba(*INK2, a); ctext(cr, 'THE CURRENT THROUGH THE NARROWS', cx, Y + 260, 2)
    if kv.get('labels') == '1':
        b = ease(seg(t, 1.0, 1.6)); font(cr, DISP, 46, True); cr.set_source_rgba(*INK, b)
        ctext(cr, 'The ends go up and down. The pivot stays still.', W / 2, 190)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'AFTER THE 1976 NOAA PAPER, P. 235  ·  SCHEMATIC, HEIGHTS EXAGGERATED', ease(seg(t, 0.3, 0.9)))


def speed(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); head(cr, '1 NOVEMBER 1973  ·  SPEED OF THE CURRENT IN THE NARROWS', a, 200, 170)
    for i, (lab, v, c) in enumerate((('AVERAGED ACROSS THE WHOLE CHANNEL', 69, INK3), ('THE FASTEST READINGS', 110, WARM))):
        b = ease(seg(t, 0.6 + i * 1.2, 1.4 + i * 1.2)); y = 380 + i * 200
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); text(cr, lab, 170, y - 20, 2)
        w = (W - 600) * v / 110 * b; cr.set_source_rgba(*c, 1); rrect(cr, 170, y, max(w, 6), 70, 8); cr.fill()
        font(cr, DISP, 50, True); cr.set_source_rgba(*INK, b); text(cr, 'about %d cm/s' % (70 if v == 69 else 110), 190 + max(w, 6), y + 52)
    b = ease(seg(t, 3.2, 3.8)); font(cr, DISP, 72, True); cr.set_source_rgba(*WARM, b); text(cr, '\u2248 2.5 miles an hour', 170, 880)
    over(cr, t, d, kv)
    tag(cr, 'DATA', NOAA76 + ', P. 235  ·  MILES AN HOUR: OUR CONVERSION', ease(seg(t, 0.3, 0.9)))


def balance(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); head(cr, 'METHOD 1  ·  A WATER BALANCE', a, 180, 170)
    bx, by, bw, bh = 760, 400, 400, 320
    cr.set_source_rgba(*COLD, 0.2 * a); rrect(cr, bx, by, bw, bh, 14); cr.fill(); cr.set_source_rgba(*COAST, a); cr.set_line_width(2); rrect(cr, bx, by, bw, bh, 14); cr.stroke()
    lv = by + bh * (0.45 - 0.08 * math.sin(t * 1.2)); cr.set_source_rgba(*COLD, 0.45 * a); cr.rectangle(bx + 2, lv, bw - 4, by + bh - lv - 2); cr.fill()
    for i, (lab, x0, x1, y, c) in enumerate((('WATER COMING IN', 300, 740, 480, WARM), ('WATER GOING OUT', 1180, 1620, 640, COLD))):
        b = ease(seg(t, 0.6 + i * 0.8, 1.2 + i * 0.8)); arrow(cr, x0, x1, y, 22, c, b)
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); ctext(cr, lab, (x0 + x1) / 2, y - 40, 2)
    b = ease(seg(t, 2.2, 2.8)); font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); ctext(cr, 'HOW MUCH STAYS IN STORAGE', bx + bw / 2, by + bh + 60, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'HOW A WATER BALANCE WORKS  ·  SIMPLIFIED', ease(seg(t, 0.3, 0.9)))


def questions(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); head(cr, kv.get('head', 'WHY THE TWO METHODS DIFFERED: THE QUESTIONS THEY CONSIDERED'), a, 220, 170)
    qs = [q for q in kv.get('qs', '').split('|') if q]
    for i, q in enumerate(qs):
        b = ease(seg(t, fl(kv, 'qt', 0.6) + i * fl(kv, 'qstep', 3.0), fl(kv, 'qt', 0.6) + i * fl(kv, 'qstep', 3.0) + 0.6))
        y = 400 + i * 200
        font(cr, DISP, 90, True); cr.set_source_rgba(*WARM, b); text(cr, '?', 170, y + 20)
        font(cr, DISP, 48, True); cr.set_source_rgba(*INK, b)
        for j, ln in enumerate(wrap(cr, q, 1350)): text(cr, ln, 270, y + j * 60)
    if kv.get('open') == '1':
        b = ease(seg(t, fl(kv, 'ot', 6.0), fl(kv, 'ot', 6.0) + 0.6)); font(cr, MONO, 24, True); cr.set_source_rgba(*COLD, b); text(cr, 'THE REPORT LEFT IT OPEN', 270, 900, 3)
    over(cr, t, d, kv)
    tag(cr, 'DOCUMENT', kv.get('src', 'NOAA GLERL, FY 1993 REPORT, P. 7  ·  PARAPHRASED'), ease(seg(t, 0.3, 0.9)))


def doppler(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6))
    cr.set_source_rgba(*COLD, 0.12); cr.rectangle(0, 0, W, 900); cr.fill(); cr.set_source_rgb(*LAND); cr.rectangle(0, 900, W, 180); cr.fill()
    x, y = W / 2, 880
    cr.set_source_rgba(*INK, a); rrect(cr, x - 60, y - 40, 120, 40, 6); cr.fill()
    for k in range(6):
        r = ((t * 220) + k * 140) % 840
        cr.set_source_rgba(*WARM, 0.5 * (1 - r / 840) * a); cr.set_line_width(3); cr.arc(x, y - 40, r, math.pi * 1.15, math.pi * 1.85); cr.stroke()
    rng = np.random.default_rng(2)
    for i in range(70):
        px = (rng.uniform(0, W) + t * 90) % W; py = rng.uniform(150, 820)
        cr.set_source_rgba(*INK2, 0.8 * a); cr.arc(px, py, 4, 0, 2 * math.pi); cr.fill()
    if kv.get('mode') == 'shift':
        b = ease(seg(t, 0.8, 1.4)); yy = 300
        cr.set_source_rgba(*INK, b); cr.set_line_width(3); cr.move_to(200, yy)
        for i in range(400): cr.line_to(200 + i, yy + 30 * math.sin(i / 400 * 2 * math.pi * 8))
        cr.stroke(); cr.set_source_rgba(*WARM, b); cr.move_to(1300, yy)
        for i in range(400): cr.line_to(1300 + i, yy + 30 * math.sin(i / 400 * 2 * math.pi * 11))
        cr.stroke()
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK, b); ctext(cr, 'SOUND SENT OUT', 400, yy - 60, 2); cr.set_source_rgba(*WARM, b); ctext(cr, 'ECHO: PITCH SHIFTED', 1500, yy - 60, 2)
    font(cr, MONO, 19, True); cr.set_source_rgba(*INK, a); ctext(cr, 'AN ACOUSTIC CURRENT PROFILER: PULSES OF SOUND, ECHOES FROM TINY PARTICLES', W / 2, 120, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'HOW A PROFILER WORKS (NOAA OCEAN SERVICE; USGS)  ·  ILLUSTRATIVE', ease(seg(t, 0.3, 0.9)))


def season(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); mode = kv.get('mode', 'layers')
    months = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
    X0, X1, Y = 170, W - 170, 620; mw = (X1 - X0) / 12
    for i, m in enumerate(months):
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK2, a); ctext(cr, m, X0 + (i + 0.5) * mw, Y + 60, 2)
    cr.set_source_rgba(*INK3, a); cr.rectangle(X0, Y, X1 - X0, 3); cr.fill()
    if mode == 'layers':
        b = ease(seg(t, 0.6, 1.6)); xa = X0 + 5.5 * mw; xb = X0 + (5.5 + 3.8 * b) * mw
        cr.set_source_rgba(*WARM, 0.35); rrect(cr, xa, Y - 160, xb - xa, 70, 10); cr.fill(); cr.set_source_rgba(*COLD, 0.35); rrect(cr, xa, Y - 90, xb - xa, 70, 10); cr.fill()
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); text(cr, 'LAYERED SEASON: FROM AROUND JUNE TO THE FALL MIXING', xa, Y - 190, 2)
        font(cr, MONO, 17, True); cr.set_source_rgba(*INK2, b); text(cr, '1973: MID-JUNE TO MID-SEPTEMBER', xa, Y + 120, 2)
        tag(cr, 'DATA', NOAA76 + ', P. 232; ' + NOAA17 + ', P. 2', ease(seg(t, 0.3, 0.9)))
    elif mode == 'swing':
        for i in range(12):
            v = 0.45 + 0.55 * (1 if i in (9, 10) else (0.6 if i in (8, 11) else 0.35))
            b = ease(seg(t, 0.3 + i * 0.12, 0.8 + i * 0.12)); h = 300 * v * b
            cr.set_source_rgba(*(WARM if i in (9, 10) else INK3), 1); rrect(cr, X0 + i * mw + 14, Y - h, mw - 28, h, 6); cr.fill()
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, a); text(cr, 'THE BACK-AND-FORTH SWING RUNS ALL YEAR  ·  STRONGEST IN OCTOBER AND NOVEMBER', X0, 220, 2)
        tag(cr, 'DIAGRAM', NOAA17 + ', P. 5  ·  BAR HEIGHTS SCHEMATIC', ease(seg(t, 0.3, 0.9)))
    elif mode == 'deploy':
        b = ease(seg(t, 0.6, 2.4)); xa = X0 + 5.33 * mw; xb = xa + (11.7 * mw) * b
        cr.set_source_rgba(*COLD, 0.6); rrect(cr, xa, Y - 80, min(xb, X1) - xa, 50, 8); cr.fill()
        if xb > X1: cr.set_source_rgba(*COLD, 0.6); rrect(cr, X0, Y - 80, xb - X1, 50, 8); cr.fill()
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, a); text(cr, 'IN THE WATER: 11 JUNE 2014 TO 21 MAY 2015, RIGHT THROUGH THE WINTER', X0, 260, 2)
        tag(cr, 'DATA', NOAA17 + ', PP. 4 TO 5', ease(seg(t, 0.3, 0.9)))
    elif mode == '1973':
        b = ease(seg(t, 0.6, 2.4)); xa = X0 + 7.27 * mw; xb = xa + (3.45 * mw) * b
        cr.set_source_rgba(*WARM, 0.7); rrect(cr, xa, Y - 80, xb - xa, 50, 8); cr.fill()
        font(cr, DISP, 64, True); cr.set_source_rgba(*INK, a); text(cr, '9 August to 15 November 1973', X0, 330)
        font(cr, MONO, 22, True); cr.set_source_rgba(*WARM, ease(seg(t, 1.8, 2.4))); text(cr, 'NEARLY 100 DAYS', X0 + 4, 390, 3)
        tag(cr, 'DATA', NOAA76 + ', P. 230', ease(seg(t, 0.3, 0.9)))
    over(cr, t, d, kv)


def wave(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); X0, X1, Y = 170, W - 170, 560
    cr.set_source_rgba(*INK3, a); cr.rectangle(X0, Y, X1 - X0, 2); cr.fill()
    font(cr, MONO, 17, True); cr.set_source_rgba(*WARM, a); text(cr, 'TOWARD HURON', X0, Y - 200, 2); cr.set_source_rgba(*COLD, a); text(cr, 'TOWARD MICHIGAN', X0, Y + 220, 2)
    k = ease(seg(t, 0.4, d * 0.7)); n = int(600 * k)
    for i in range(n):
        x = X0 + (X1 - X0) * i / 600; v = math.sin(2 * math.pi * i / 600 * 2)
        cr.set_source_rgba(*(WARM if v > 0 else COLD), 1); cr.rectangle(x, Y - 160 * v if v > 0 else Y, 2.6, abs(160 * v)); cr.fill()
    if kv.get('mode') in ('reversal', 'cycle'):
        b = ease(seg(t, d * 0.5, d * 0.5 + 0.6))
        for xr in (X0 + (X1 - X0) * 0.25, X0 + (X1 - X0) * 0.5, X0 + (X1 - X0) * 0.75):
            cr.set_source_rgba(*INK, b); cr.arc(xr, Y, 10, 0, 2 * math.pi); cr.fill()
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK, b); ctext(cr, 'A CHANGE OF DIRECTION', X0 + (X1 - X0) * 0.25, Y + 60, 2)
        if kv.get('mode') == 'cycle':
            c = ease(seg(t, d * 0.6, d * 0.6 + 0.6)); cr.set_source_rgba(*WARM, c); cr.set_line_width(3)
            cr.move_to(X0, Y - 250); cr.line_to(X0 + (X1 - X0) * 0.5, Y - 250); cr.stroke()
            font(cr, DISP, 44, True); cr.set_source_rgba(*INK, c); ctext(cr, 'One full cycle: about 3 days, two turns', X0 + (X1 - X0) * 0.25, Y - 280)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'SCHEMATIC  ·  NOT A RECORD', ease(seg(t, 0.3, 0.9)))


def slosh(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6)); mode = kv.get('mode', 'bathtub')
    if mode == 'bathtub':
        X0, X1, Y = 200, W - 200, 520; s = math.sin(2 * math.pi * t / 2.0)
        cr.set_source_rgba(*COLD, 0.3); cr.move_to(X0, Y - 90 * s); cr.line_to(X1, Y + 90 * s); cr.line_to(X1, 820); cr.line_to(X0, 820); cr.close_path(); cr.fill()
        cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.move_to(X0, 300); cr.line_to(X0, 820); cr.line_to(X1, 820); cr.line_to(X1, 300); cr.stroke()
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, a); ctext(cr, '1976: A SEICHE OF THE TWO-LAKE SYSTEM: THE WHOLE THING SLOSHING', W / 2, 220, 2)
        tag(cr, 'DIAGRAM', NOAA76 + ', P. 236  ·  SCHEMATIC', ease(seg(t, 0.3, 0.9)))
    else:  # helmholtz: two basins and a neck
        per = 5.0; s = math.sin(2 * math.pi * t / per) * ease(seg(t, 0.5, 1.5))
        for side, x0 in ((-1, 160), (1, W / 2 + 160)):
            lv = 520 - 90 * s * side
            cr.set_source_rgba(*COLD, 0.3); cr.rectangle(x0, lv, W / 2 - 320, 840 - lv); cr.fill()
            cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.move_to(x0, 300); cr.line_to(x0, 840); cr.line_to(x0 + W / 2 - 320, 840); cr.line_to(x0 + W / 2 - 320, 760); cr.stroke()
        cr.set_source_rgba(*COLD, 0.3); cr.rectangle(W / 2 - 160, 760, 320, 80); cr.fill()
        cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.move_to(W / 2 - 160, 760); cr.line_to(W / 2 + 160, 760); cr.stroke()
        u = math.cos(2 * math.pi * t / per)
        arrow(cr, W / 2 - 110 * u, W / 2 + 110 * u, 800, 16, WARM if u > 0 else COLD, a * min(1, abs(u) * 2))
        font(cr, DISP, 38, True); cr.set_source_rgba(*INK, a); ctext(cr, 'Lake Michigan', 160 + (W / 2 - 320) / 2, 260); ctext(cr, 'Lake Huron', W / 2 + 160 + (W / 2 - 320) / 2, 260)
        font(cr, MONO, 18, True); cr.set_source_rgba(*WARM, a); ctext(cr, 'THE NARROW OPENING', W / 2, 900, 2)
        tag(cr, 'DIAGRAM', 'A HELMHOLTZ OSCILLATION, AFTER THE 2013 NOAA PAPER  ·  SCHEMATIC, NOT TO SCALE', ease(seg(t, 0.3, 0.9)))
    over(cr, t, d, kv)


def nested(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); cx, cy = W / 2, H / 2 + 20
    for i, (r, lab, c) in enumerate(((420, 'A LAYERED SUMMER', COLD), (270, 'A GIANT SLOSH', WARM), (110, 'A TINY TIDE', INK))):
        b = ease(seg(t, 0.4 + i * 1.2, 1.0 + i * 1.2))
        cr.set_source_rgba(*c, 0.10 * b); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(*c, b); cr.set_line_width(3); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.stroke()
        font(cr, MONO, 20, True); cr.set_source_rgba(*c, b); ctext(cr, lab, cx, cy - r + 44, 3)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'ALL IN THE SAME PASSAGE  ·  SCHEMATIC', ease(seg(t, 0.3, 0.9)))


def wall(cr, t, d, kv):
    a = ease(seg(t, 0.1, 0.6)); P = glmap(cr, t, d, kv, a); mode = kv.get('mode', 'wall')
    X, Y = P(760, 585)
    if mode == 'wall':
        b = ease(seg(t, 0.6, 1.2)); cr.set_source_rgba(*RED, b); cr.set_line_width(10); cr.move_to(X, Y - 60); cr.line_to(X, Y + 60); cr.stroke()
        font(cr, MONO, 20, True); cr.set_source_rgba(*RED, b); text(cr, 'THE OLD FORECAST MODELS: A WALL AT THE STRAITS', X + 40, Y - 70, 2)
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK, b); text(cr, 'NO WATER COULD PASS BETWEEN THE LAKES', X + 40, Y - 36, 2)
        tag(cr, 'DIAGRAM', 'AFTER THE 2013 NOAA PAPER, P. 4  ·  LAKE OUTLINES: NOAA GLERL  ·  SIMPLIFIED', ease(seg(t, 0.3, 0.9)))
    else:
        b = ease(seg(t, 0.6, 1.2)); u = math.sin(t * 1.4)
        arrow(cr, X - 70 * u, X + 70 * u, Y, 12, WARM if u > 0 else COLD, b)
        font(cr, MONO, 20, True); cr.set_source_rgba(*WARM, b); text(cr, "TODAY'S FORECAST SYSTEM: THE TWO LAKES AS ONE", X + 40, Y - 70, 2)
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK, b); text(cr, 'HOURLY  ·  CURRENTS AT DIFFERENT DEPTHS  ·  ABOUT 100 M NEAR SHORE', X + 40, Y - 36, 2)
        tag(cr, 'DIAGRAM', 'AFTER NOAA NOS TECHNICAL MEMORANDUM CS 42 (2020)  ·  LAKE OUTLINES: NOAA GLERL', ease(seg(t, 0.3, 0.9)))
    over(cr, t, d, kv)


def radar(cr, t, d, kv):
    rgb, st = _flow_frame(kv.get('_key', 'radar'), t, d, dict(kv, view='narrows', k=kv.get('k', '60>72')))
    cr.set_source_surface(surf_from_rgb(rgb), 0, 0); cr.paint(); dim(cr, 0.35)
    a = ease(seg(t, 0.2, 0.8))
    for (x, y, a0, a1) in ((620, 230, 0.15 * math.pi, 0.75 * math.pi), (700, 930, -0.75 * math.pi, -0.15 * math.pi)):
        cr.set_source_rgba(*INK, a); cr.arc(x, y, 14, 0, 2 * math.pi); cr.fill()
        for r in range(1, 6):
            rr = (r * 120 + t * 80) % 600
            cr.set_source_rgba(*WARM, 0.5 * a * (1 - rr / 600)); cr.set_line_width(3); cr.arc(x, y, rr, a0, a1); cr.stroke()
    font(cr, MONO, 19, True); cr.set_source_rgba(*INK, a); text(cr, 'TWO SHORE RADARS, ONE EACH SIDE, JUST WEST OF THE BRIDGE: THEY MAP THE SURFACE ONLY', 100, 120, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'AS DESCRIBED BY MICHIGAN TECH  ·  POSITIONS SCHEMATIC  ·  BACKGROUND: NOAA GLERL MODEL', ease(seg(t, 0.3, 0.9)), plate=True)


def triplet(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); head(cr, 'WHICH WAY DOES THE WATER GO?', a, 220, 170)
    rows = (('Over the long run', 'toward Lake Huron', WARM, 1), ('Over a day or two', 'it can turn back', COLD, -1), ('In summer', 'it depends on the depth', INK, 0))
    for i, (k, v, c, dr) in enumerate(rows):
        b = ease(seg(t, fl(kv, 'rt', 0.4) + i * fl(kv, 'rstep', 2.6), fl(kv, 'rt', 0.4) + i * fl(kv, 'rstep', 2.6) + 0.6)); y = 400 + i * 180
        font(cr, DISP, 60, True); cr.set_source_rgba(*INK, b); text(cr, k, 170, y)
        font(cr, DISP, 60); cr.set_source_rgba(*c, b); text(cr, v, 900, y)
        if dr: arrow(cr, 1690 - 110 * dr, 1690 + 110 * dr, y - 20, 16, c, b)
        else:
            arrow(cr, 1580, 1800, y - 40, 12, WARM, b); arrow(cr, 1800, 1580, y, 12, COLD, b)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'SUMMARY OF THE FILM  ·  DIRECTION ONLY', ease(seg(t, 0.3, 0.9)))


def river(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6)); stage = kv.get('stage', 'river')
    def ly(x): return 560 + 300 * math.exp(-((x - W / 2) / 260) ** 2) + 30 * math.sin(x / 180)
    cr.move_to(0, H); cr.line_to(0, ly(0))
    for x in np.linspace(0, W, 120): cr.line_to(x, ly(x))
    cr.line_to(W, H); cr.close_path(); cr.set_source_rgb(0.17, 0.22, 0.26); cr.fill()
    for x in np.linspace(0, W, 120): cr.line_to(x, ly(x))
    cr.set_source_rgba(*COAST, 0.8); cr.set_line_width(3); cr.stroke()
    rise = ease(seg(t, fl(kv, 'rt', 1.0), fl(kv, 'rt', 1.0) + 3.5)) if stage == 'drown' else 0
    if stage in ('river', 'drown'):
        cr.set_source_rgba(*COLD, 0.85); cr.move_to(W / 2 - 150, 838)
        cr.curve_to(W / 2 - 70, 870, W / 2 + 70, 870, W / 2 + 150, 838); cr.close_path(); cr.fill()
        font(cr, MONO, 18, True); cr.set_source_rgba(*COLD, a); ctext(cr, 'THE RIVER', W / 2, 920, 4)
    if rise > 0:
        lv = 840 - 520 * rise; cr.set_source_rgba(*COLD, 0.25); cr.rectangle(0, lv, W, H - lv); cr.fill()
        cr.set_source_rgba(*INK, 0.8); cr.set_line_width(3); cr.move_to(0, lv); cr.line_to(W, lv); cr.stroke()
    font(cr, MONO, 20, True); cr.set_source_rgba(*INK, a)
    if stage == 'river': ctext(cr, 'AFTER THE ICE SHEETS: A RIVER MORE THAN 100 KM LONG JOINED THE TWO BASINS', W / 2, 180, 2)
    else: ctext(cr, 'THE WATER ROSE ON THE HURON SIDE AND DROWNED IT  ·  ABOUT 8,000 YEARS AGO', W / 2, 180, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'AFTER THE 2013 AND 2017 NOAA PAPERS  ·  SCHEMATIC, NOT TO SCALE', ease(seg(t, 0.3, 0.9)))


def tilt(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6)); mode = kv.get('mode', 'wind')
    X0, X1, Y = 160, W - 160, 560
    if mode == 'level': s = 0
    elif mode == 'wind': s = ease(seg(t, 0.8, 2.6))
    else: s = 0.5 * math.sin(2 * math.pi * t / 3.5)
    cr.set_source_rgba(*COLD, 0.2); cr.move_to(X0, Y + 70 * s); cr.line_to(X1, Y - 70 * s); cr.line_to(X1, 880); cr.line_to(X0, 880); cr.close_path(); cr.fill()
    cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.move_to(X0, Y + 70 * s); cr.line_to(X1, Y - 70 * s); cr.stroke()
    cr.set_source_rgb(*LAND); cr.rectangle(0, 880, W, 200); cr.fill()
    if mode == 'wind':
        for i in range(3): arrow(cr, W / 2 - 420, W / 2 + 420, 300 + i * 40, 6, INK2, ease(seg(t, 0.3, 0.9)) * 0.8)
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK2, a); ctext(cr, 'WIND', W / 2, 270, 4)
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK, ease(seg(t, 2.0, 2.6))); rtext(cr, 'WATER PILES UP ON THIS SHORE', X1, Y - 110, 2)
    if kv.get('labels', '0') == '1':
        font(cr, MONO, 18, True); cr.set_source_rgba(*INK, a); ctext(cr, 'THE SAME LEVEL ON AVERAGE, OUT OF BALANCE FOR HOURS OR DAYS', W / 2, 200, 2)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'HOW WIND AND AIR PRESSURE TILT A LAKE (IJC; NOAA OCEAN SERVICE)  ·  HEIGHT EXAGGERATED', ease(seg(t, 0.3, 0.9)))


def tempprof(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); X0, X1, Y0, Y1 = 600, 1400, 220, 920
    cr.set_source_rgba(*INK3, a); cr.set_line_width(2); cr.move_to(X0, Y0); cr.line_to(X0, Y1); cr.line_to(X1, Y1); cr.stroke()
    font(cr, MONO, 17, True); cr.set_source_rgba(*INK2, a); text(cr, 'SURFACE', X0 - 140, Y0 + 8, 2); text(cr, 'DEEPER', X0 - 140, Y1 - 10, 2)
    ctext(cr, 'COLDER  \u2190  TEMPERATURE  \u2192  WARMER', (X0 + X1) / 2, Y1 + 50, 2)
    k = ease(seg(t, 0.4, 2.2)); n = int(200 * k)
    cr.set_source_rgba(*WARM, 1); cr.set_line_width(5)
    for i in range(n):
        z = i / 200; tmp = 0.85 - 0.6 / (1 + math.exp(-(z - 0.38) * 22))
        x = X0 + (X1 - X0) * tmp; y = Y0 + (Y1 - Y0) * z
        if i == 0: cr.move_to(x, y)
        else: cr.line_to(x, y)
    cr.stroke()
    b = ease(seg(t, 2.4, 3.0)); yt = Y0 + (Y1 - Y0) * 0.38
    cr.set_source_rgba(*COLD, b); cr.set_line_width(2); cr.set_dash([10, 8]); cr.move_to(X0, yt); cr.line_to(X1 + 200, yt); cr.stroke(); cr.set_dash([])
    font(cr, MONO, 20, True); cr.set_source_rgba(*COLD, b); text(cr, 'THE THERMOCLINE', X1 + 20, yt - 14, 3)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'A SUMMER TEMPERATURE PROFILE (EPA; NOAA OCEAN SERVICE)  ·  SCHEMATIC', ease(seg(t, 0.3, 0.9)))


def modelcmp(cr, t, d, kv):
    ground(cr, grid=False)
    a = ease(seg(t, 0.1, 0.6))
    P = _prof(); k0, k1 = [float(v) for v in kv.get('k', '16>40').split('>')]
    k = k0 + (k1 - k0) * min(1, t / max(d, 0.1)); prof = P[int(min(k, len(P) - 1))]
    mean = float(np.mean(prof))
    for side, (x0, lab, pr) in enumerate(((140, 'SAME DENSITY EVERYWHERE', np.full_like(prof, mean)), (W / 2 + 60, 'LAYERS ALLOWED', prof))):
        b = ease(seg(t, 0.3 + side * 0.8, 0.9 + side * 0.8)); w = W / 2 - 200; Y0, Y1 = 300, 880
        cr.set_source_rgba(*COLD, 0.12 * b); cr.rectangle(x0, Y0, w, Y1 - Y0); cr.fill()
        font(cr, MONO, 20, True); cr.set_source_rgba(*INK, b); text(cr, lab, x0, Y0 - 30, 2)
        cx = x0 + w / 2; cr.set_source_rgba(*INK3, b); cr.rectangle(cx, Y0, 2, Y1 - Y0); cr.fill()
        for j, v in enumerate(pr):
            y = Y0 + 14 + (Y1 - Y0 - 28) * j / (len(pr) - 1); arrow(cr, cx, cx + v * 700 * b, y, 9, WARM if v > 0 else COLD, b)
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'THE IDEA OF THE 2017 STUDY\u2019S TWO RUNS  ·  ILLUSTRATED WITH GLERL\u2019S MODEL PROFILE (RIGHT) AND ITS DEPTH AVERAGE (LEFT)', ease(seg(t, 0.3, 0.9)))


def profile(cr, t, d, kv):
    ground(cr)
    P = _prof(); a = ease(seg(t, 0.1, 0.7))
    k0, k1 = [float(v) for v in kv.get('k', '100>160').split('>')]
    k = k0 + (k1 - k0) * min(1, t / max(d - 0.3, 0.1)); i0 = int(k); fr = k - i0; i1 = min(i0 + 1, len(P) - 1)
    prof = (1 - fr) * P[i0] + fr * P[i1]
    CX = W / 2 + 60; Y0, Y1 = 300, 880; SC = 1100 / 0.6
    font(cr, MONO, 18, True); cr.set_source_rgba(*INK2, a)
    text(cr, 'WEST  ·  TOWARD LAKE MICHIGAN', 170, 250, 2); rtext(cr, 'TOWARD LAKE HURON  ·  EAST', W - 170, 250, 2)
    cr.set_source_rgba(*INK3, a); cr.rectangle(CX - 1, Y0 - 20, 2, Y1 - Y0 + 40); cr.fill()
    font(cr, MONO, 16, True); cr.set_source_rgba(*INK2, a); text(cr, 'SURFACE', 170, Y0 + 6, 2); text(cr, 'BOTTOM', 170, Y1 + 6, 2)
    for j, v in enumerate(prof):
        y = Y0 + (Y1 - Y0) * j / (len(prof) - 1); arrow(cr, CX, CX + v * SC * a, y, 12, WARM if v > 0 else COLD, a)
    font(cr, DISP, 50, True); cr.set_source_rgba(*INK, a); text(cr, 'Day %d' % int(1 + k / 24), 170, 130)
    font(cr, MONO, 15, True); cr.set_source_rgba(*INK2, a); text(cr, 'OF THE MODEL RUN  ·  ONE FRAME PER HOUR', 172, 162, 2)
    over(cr, t, d, kv)
    tag(cr, 'MODEL', "NOAA GLERL'S MODELLED CURRENTS, SURFACE TO BOTTOM  ·  REDRAWN", ease(seg(t, 0.3, 0.9)))


def dualrec(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); P = _prof()
    for side, (x0, lab) in enumerate(((140, 'WHERE THE WATER WAS WARMER OR COLDER'), (W / 2 + 60, 'WHICH WAY IT WAS MOVING'))):
        b = ease(seg(t, 0.3 + side * 1.0, 0.9 + side * 1.0)); w = W / 2 - 200; Y0, Y1 = 300, 880
        font(cr, MONO, 19, True); cr.set_source_rgba(*INK, b); text(cr, lab, x0, Y0 - 30, 2)
        ncol = 80; kk = int(ncol * ease(seg(t, 0.6 + side, d - 0.5)))
        for c in range(kk):
            for j in range(20):
                y = Y0 + (Y1 - Y0) * j / 20; x = x0 + w * c / ncol
                if side == 0:
                    v = 1 - 1 / (1 + math.exp(-(j / 20 - 0.4 - 0.05 * math.sin(c / 9)) * 18))
                    cc = tuple(WARM[i] * v + COLD[i] * (1 - v) for i in range(3)); al = 0.8
                else:
                    u = float(P[(c * 3) % len(P)][j]); cc = WARM if u > 0 else COLD; al = min(1, abs(u) / 0.25)
                cr.set_source_rgba(*cc, al * b); cr.rectangle(x, y, w / ncol + 1, (Y1 - Y0) / 20 + 1); cr.fill()
    over(cr, t, d, kv)
    tag(cr, 'DIAGRAM', 'TWO KINDS OF RECORD, SIDE BY SIDE  ·  LEFT: SCHEMATIC; RIGHT: NOAA GLERL MODEL, REDRAWN', ease(seg(t, 0.3, 0.9)))


def twoest(cr, t, d, kv):
    ground(cr)
    a = ease(seg(t, 0.1, 0.6)); head(cr, 'ONE PERIOD OF 136 DAYS, JUNE TO OCTOBER  ·  TWO ESTIMATES OF THE NET FLOW', a, 220, 170)
    for i, (lab, v, txt, c) in enumerate((('A WATER BALANCE', 1600, 'about 1,600 m\u00b3/s toward Lake Huron', WARM), ('THE MEASURED CURRENTS', 40, 'close to zero', COLD))):
        t0 = fl(kv, 'b0', 0.6) + i * fl(kv, 'step', 1.6); b = ease(seg(t, t0, t0 + 0.8)); y = 420 + i * 230
        font(cr, MONO, 21, True); cr.set_source_rgba(*INK, b); text(cr, lab, 170, y - 24, 2)
        w = (W - 1280) * v / 1600 * b; cr.set_source_rgba(*c, 1); rrect(cr, 170, y, max(w, 8), 80, 8); cr.fill()
        font(cr, DISP, 50, True); cr.set_source_rgba(*INK, b); text(cr, txt, 200 + max(w, 8), y + 58)
    over(cr, t, d, kv)
    tag(cr, 'DATA', 'NOAA GLERL, FY 1993 REPORT, P. 7', ease(seg(t, 0.3, 0.9)))


# ---------------------------------------------------------------- QR code and end card
def qr_matrix():
    import segno
    q = segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m')
    return [[bool(c) for c in row] for row in q.matrix]


_QR = None


def draw_qr(cr, x0, y0, size, a):
    global _QR
    if _QR is None: _QR = qr_matrix()
    m = _QR; quiet = 4; cell = size / (len(m) + 2 * quiet)
    cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill()
    cr.set_source_rgba(0, 0, 0, a)
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            if v: cr.rectangle(x0 + (j + quiet) * cell, y0 + (i + quiet) * cell, cell + 0.4, cell + 0.4)
    cr.fill()


def qr_corner(cr, t, d):
    a = ease(seg(t, 1.0, 1.6)) * (1 - ease(seg(t, d - 0.6, d)))
    if a <= 0: return
    size = 360; x0 = W - 60 - size; y0 = 44
    cr.set_source_rgba(*BG, 0.82 * a); rrect(cr, x0 - 330, y0, 340, size, 6); cr.fill()
    draw_qr(cr, x0, y0, size, a)
    xr = x0 - 30
    font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, a); rtext(cr, 'THE SHIPWRECK ATLAS', xr, y0 + 110, 2.2)
    font(cr, SANS, 36, True); cr.set_source_rgba(*INK, a); rtext(cr, '50 WRECKS', xr, y0 + 160, 3)
    cr.set_source_rgba(*WARM, a); cr.rectangle(xr - 64, y0 + 184, 64, 4); cr.fill()
    font(cr, SANS, 14, True); cr.set_source_rgba(*INK2, a)
    rtext(cr, 'SCAN THE CODE,', xr, y0 + 226, 1.8); rtext(cr, 'OR SEE THE DESCRIPTION', xr, y0 + 250, 1.8)


def end(cr, t, d, kv):
    im = load(os.path.join(PICS, PHOTOS['iss2018'][0]))
    kenburns(cr, im, t, d, 1.15, 1.22, 0.5, 0.5); dim(cr, 0.7)
    a = ease(seg(t, 0.4, 1.2))
    bw, bh = 760, 428; bx, by = W - 160 - bw, 170
    cr.set_source_rgba(*INK2, 0.7 * a); cr.set_line_width(2); cr.set_dash([12, 9]); rrect(cr, bx, by, bw, bh, 6); cr.stroke(); cr.set_dash([])
    font(cr, MONO, 22, True); cr.set_source_rgba(*WARM, a); text(cr, 'WATCH NEXT', 160, 260, 3)
    font(cr, DISP, 60, True); cr.set_source_rgba(*INK, a); text(cr, 'What lies under', 160, 340); text(cr, 'the Mackinac Bridge', 160, 410)
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE BOTTOM OF THE STRAITS OF MACKINAC', 160, 460, 1.8)
    size = 380; qx, qy = 160, 540
    draw_qr(cr, qx, qy, size, a)
    font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE GREAT LAKES SHIPWRECK ATLAS', qx + size + 40, qy + 110, 2.2)
    font(cr, SANS, 40, True); cr.set_source_rgba(*INK, a); text(cr, '50 WRECKS', qx + size + 40, qy + 165, 3)
    cr.set_source_rgba(*WARM, a); cr.rectangle(qx + size + 40, qy + 190, 64, 4); cr.fill()
    font(cr, SANS, 15, True); cr.set_source_rgba(*INK2, a); text(cr, 'SCAN THE CODE, OR FIND THE LINK IN THE DESCRIPTION', qx + size + 40, qy + 236, 1.8)


SHOTS = {'flow': flow, 'layers': layers, 'spine': spine, 'photo': photo, 'card': card, 'big': big, 'quote': quote, 'items': items,
         'fieldnote': fieldnote, 'section': section, 'narrowwide': narrowwide, 'tower': tower, 'film': film, 'sextant': sextant,
         'ledger': ledger, 'units': units, 'storm': storm, 'seesaw': seesaw, 'speed': speed, 'balance': balance,
         'questions': questions, 'doppler': doppler, 'season': season, 'wave': wave, 'slosh': slosh, 'nested': nested,
         'wall': wall, 'radar': radar, 'triplet': triplet, 'river': river, 'tilt': tilt, 'tempprof': tempprof,
         'modelcmp': modelcmp, 'profile': profile, 'dualrec': dualrec, 'twoest': twoest, 'end': end}


def render_spec(desc, key):
    kind, kv = spec(desc); kv['_key'] = key
    fn = SHOTS[kind]
    return lambda cr, t, d: fn(cr, t, d, kv)


def _build():
    p = os.path.join(V16, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V16, 'shots-untimed.json')
    if not os.path.exists(p): return
    for s in json.load(open(p)):
        if s.get('kind') == 'G': G[s['gid']] = render_spec(s['desc'], s['gid'])


_build()
