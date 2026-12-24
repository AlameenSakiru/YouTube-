"""The Great Lakes Shipwreck Atlas: wall map.

    python3 build_map.py OUT.pdf  WIDTH_IN HEIGHT_IN      (vector, for print)
    python3 build_map.py OUT.png  WIDTH_IN HEIGHT_IN [PX_WIDTH]   (preview)

Reads wrecks.csv beside this file. Shorelines: GSHHG (basemap-data). Drawn with cairo.
"""
import csv, math, os, sys
import numpy as np
import cairo

HERE = os.path.dirname(os.path.abspath(__file__))
D = '/usr/local/lib/python3.13/site-packages/mpl_toolkits/basemap_data'
SERIF, SANS = 'Caladea', 'Inter'

# colours (a paper chart)
PAPER = (0.957, 0.933, 0.878); LAND = (0.925, 0.893, 0.820); INK = (0.13, 0.17, 0.22)
WATER = (0.80, 0.875, 0.885); DEEP = (0.60, 0.745, 0.775); COAST = (0.20, 0.36, 0.42)
BORDER = (0.60, 0.55, 0.47); MUTED = (0.42, 0.42, 0.40)
C_SEE = (0.05, 0.50, 0.47)      # can be seen without diving
C_DIVE = (0.10, 0.25, 0.45)     # divers only
C_NONE = (0.45, 0.45, 0.47)     # not accessible
C_LOST = (0.72, 0.22, 0.16)     # never found
GOLD = (0.80, 0.58, 0.12)

# Where to draw wrecks that have no published position. Rounded, from the place description in
# wrecks.csv. These are for placing a ring on the map only: they are NOT positions.
AREA = {
    'GL01': (47.0, -85.1), 'GL02': (47.0, -87.4), 'GL06': (48.0, -87.5), 'GL12': (47.4, -85.9),
    'GL14': (44.2, -82.6), 'GL15': (45.5, -83.45), 'GL24': (45.6, -81.4), 'GL25': (45.5, -85.9),
    'GL27': (42.2, -87.7), 'GL28': (45.3, -86.8), 'GL36': (42.3, -80.95), 'GL37': (41.6, -82.1),
    'GL38': (41.7, -81.5), 'GL43': (41.5, -82.9), 'GL44': (43.3, -79.3), 'GL45': (43.5, -78.3),
    'GL46': (43.3, -77.1),
}
# Wrecks told in a Great Lakes Files video
VIDEOS = {'GL01', 'GL02', 'GL13', 'GL15', 'GL25'}      # wrecks with a film of their own: gold ring (keep in step with VIDEO_LINKS in build_guide.py)

CITIES = [('Duluth', 46.79, -92.10, 'l'), ('Thunder Bay', 48.38, -89.25, 'l'), ('Marquette', 46.54, -87.40, 'b'),
          ('Sault Ste. Marie', 46.50, -84.35, 'b'), ('Alpena', 45.06, -83.43, 'l'),
          ('Tobermory', 45.25, -81.66, 'r'), ('Green Bay', 44.51, -88.01, 'l'), ('Milwaukee', 43.04, -87.91, 'l'),
          ('Chicago', 41.88, -87.63, 'l'), ('Detroit', 42.33, -83.05, 'l'), ('Toledo', 41.65, -83.54, 'b'),
          ('Cleveland', 41.50, -81.69, 'b'), ('Erie', 42.13, -80.09, 'b'), ('Buffalo', 42.89, -78.88, 'r'),
          ('Toronto', 43.65, -79.38, 't'), ('Rochester', 43.16, -77.61, 'b'), ('Oswego', 43.46, -76.51, 'b'),
          ('Kingston', 44.23, -76.48, 't'), ('Munising', 46.41, -86.65, 'b'), ('Whitefish Point', 46.77, -84.96, 'b')]
LAKE_LABELS = [('LAKE SUPERIOR', 48.12, -86.75, 0.82, 3), ('LAKE MICHIGAN', 43.35, -86.78, 0.74, -84),
               ('LAKE HURON', 44.55, -82.45, 0.85, -58), ('GEORGIAN BAY', 45.35, -80.75, 0.40, -42),
               ('LAKE ERIE', 42.18, -81.25, 0.72, -22), ('LAKE ONTARIO', 43.68, -77.85, 0.66, -8)]
REGIONS = [('ONTARIO', 49.0, -85.6), ('MINNESOTA', 47.6, -92.6), ('WISCONSIN', 46.05, -90.7), ('MICHIGAN', 43.6, -84.7),
           ('MICHIGAN', 46.22, -85.75), ('OHIO', 41.0, -82.6), ('NEW YORK', 42.75, -77.2),
           ('ONTARIO', 44.2, -79.9), ('INDIANA', 41.25, -86.3)]


def load(kind, res='h'):
    meta = [l.split() for l in open(f'{D}/{kind}meta_{res}.dat')]
    raw = open(f'{D}/{kind}_{res}.dat', 'rb').read(); out = []
    for m in meta:
        off, cnt = int(m[5]), int(m[6])
        a = np.frombuffer(raw[off:off + cnt], dtype='<f4').reshape(-1, 2).astype(float)
        if len(a) and a[:, 0].max() > -96 and a[:, 0].min() < -72 and a[:, 1].max() > 39 and a[:, 1].min() < 51:
            out.append((int(m[0]), float(m[1]) if len(m) > 1 else 0.0, a))
    return out


def category(r):
    if r['status'].startswith('not found'): return 'lost'
    ways = [w.split('(')[0].split('[')[0].strip().lower() for w in r['how_to_see'].split(';')]
    if 'no wreck visible' in r['how_to_see']: return 'none'
    if any(w.startswith(k) for w in ways for k in ('shore', 'kayak', 'snorkel', 'glass-bottom')): return 'see'
    if any('dive' in w for w in ways): return 'dive'
    return 'none'


CAT = {'see': C_SEE, 'dive': C_DIVE, 'none': C_NONE, 'lost': C_LOST}


class Sheet:
    """A page in design units. rect = where the map goes; bounds = (lat0, lat1, lon0, lon1) that must fit inside it."""
    def __init__(self, cr, W, H, rect, bounds):
        self.cr, self.W, self.H = cr, float(W), float(H)
        self.rx, self.ry, self.rw, self.rh = rect
        la0, la1, lo0, lo1 = bounds
        self.lat0, self.lon0 = (la0 + la1) / 2, (lo0 + lo1) / 2
        self.k = math.cos(math.radians(self.lat0))
        self.s = min(self.rw / ((lo1 - lo0) * self.k), self.rh / (la1 - la0))      # units per degree of latitude
        self.cx, self.cy = self.rx + self.rw / 2, self.ry + self.rh / 2
        self.mh = self.ry + self.rh

    def xy(self, lat, lon):
        return self.cx + (lon - self.lon0) * self.k * self.s, self.cy - (lat - self.lat0) * self.s

    def pts(self, a):
        return np.column_stack([self.cx + (a[:, 0] - self.lon0) * self.k * self.s, self.cy - (a[:, 1] - self.lat0) * self.s])

    def font(self, face, size, bold=False, italic=False):
        self.cr.select_font_face(face, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                                 cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
        self.cr.set_font_size(size)

    def width(self, s, tracking=0):
        return self.cr.text_extents(s).x_advance + tracking * max(0, len(s) - 1)

    def text(self, s, x, y, col=INK, a=1.0, align='left', tracking=0, angle=0):
        cr = self.cr; w = self.width(s, tracking)
        cr.save(); cr.translate(x, y); cr.rotate(math.radians(angle))
        ox = {'left': 0, 'center': -w / 2, 'right': -w}[align]
        cr.set_source_rgba(*col, a)
        if tracking == 0:
            cr.move_to(ox, 0); cr.show_text(s)
        else:
            for ch in s:
                cr.move_to(ox, 0); cr.show_text(ch); ox += cr.text_extents(ch).x_advance + tracking
        cr.new_path(); cr.restore()

    def path(self, p, close=True):
        cr = self.cr; cr.move_to(*p[0])
        for q in p[1:]: cr.line_to(*q)
        if close: cr.close_path()


def marker(S, x, y, r, cat, kind, num, star=False):
    cr = S.cr; col = CAT[cat]; cr.new_path()
    if star:
        cr.arc(x, y, r + 5.5, 0, 2 * math.pi); cr.set_source_rgb(*GOLD); cr.set_line_width(3.2); cr.stroke()
    cr.new_path(); cr.arc(x, y, r, 0, 2 * math.pi)
    if kind == 'exact':
        cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgb(*PAPER); cr.set_line_width(1.6); cr.stroke(); tc = PAPER
    else:
        cr.set_source_rgb(*PAPER); cr.fill_preserve(); cr.set_source_rgb(*col); cr.set_line_width(2.6)
        if kind == 'lost': cr.set_dash([5, 4])
        cr.stroke(); cr.set_dash([]); tc = col
    S.font(SANS, r * 1.08, bold=True)
    S.text(str(num), x, y + r * 0.39, tc, 1, 'center')


TITLE = 'The Great Lakes Shipwreck Atlas'
_CACHE = {}
UNLABELED = []      # names that found no room on the last map drawn (checked by check_maps.py)


def data():
    if not _CACHE:
        shores = load('gshhs')
        _CACHE['lakes'] = [a for lvl, ar, a in shores if lvl == 2 and (np.ptp(a[:, 0]) * np.ptp(a[:, 1])) > 0.05]
        _CACHE['isl'] = [a for lvl, ar, a in shores if lvl == 3]
        _CACHE['states'] = [a for _, _, a in load('states')]; _CACHE['countries'] = [a for _, _, a in load('countries')]
    return _CACHE


def surface(out, Wi, Hi, W, px=None):
    """A PDF page of Wi x Hi inches, or a PNG preview px wide, with W design units across."""
    if out.endswith('.pdf'):
        U = Wi * 72 / W; surf = out if isinstance(out, cairo.Surface) else cairo.PDFSurface(out, Wi * 72, Hi * 72)
        surf.set_metadata(cairo.PDFMetadata.TITLE, TITLE); surf.set_metadata(cairo.PDFMetadata.AUTHOR, 'Great Lakes Files')
    else:
        px = px or 3600; U = px / W; surf = cairo.ImageSurface(cairo.FORMAT_RGB24, px, int(round(px * Hi / Wi)))
    cr = cairo.Context(surf); cr.scale(U, U)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    return surf, cr


def visible(S, polys, thin=1):
    """Only the shapes that touch the sheet's window, optionally keeping every thin-th point (for small maps)."""
    dx = S.rw / 2 / (S.k * S.s); dy = S.rh / 2 / S.s
    lo0, lo1, la0, la1 = S.lon0 - dx, S.lon0 + dx, S.lat0 - dy, S.lat0 + dy; out = []
    for a in polys:
        if a[:, 0].max() < lo0 or a[:, 0].min() > lo1 or a[:, 1].max() < la0 or a[:, 1].min() > la1: continue
        if thin > 1 and len(a) > 40:
            if np.ptp(a[:, 0]) * S.k * S.s < 3 and np.ptp(a[:, 1]) * S.s < 3: continue       # too small to see
            a = np.vstack([a[::thin], a[-1:]])
        out.append(a)
    return out


def base(S, z=1.0, regions=True, lake_labels=LAKE_LABELS, cities=CITIES, city_size=17, lake_size=62, region_size=22, thin=1):
    """Land, lakes with shore bands, borders and names, clipped to the sheet's map rectangle. z scales line widths."""
    cr = S.cr; d = data(); lakes, isl = visible(S, d['lakes'], thin), visible(S, d['isl'], thin)
    cr.save(); cr.rectangle(S.rx, S.ry, S.rw, S.rh); cr.clip()
    cr.set_source_rgb(*LAND); cr.paint()
    cr.set_line_width(1.3 * z); cr.set_source_rgba(*BORDER, 0.55)
    for a in visible(S, d['states'], thin):
        S.path(S.pts(a), False); cr.stroke()
    cr.set_dash([14 * z, 9 * z]); cr.set_line_width(2.2 * z); cr.set_source_rgba(*BORDER, 0.95)
    for a in visible(S, d['countries'], thin):
        S.path(S.pts(a), False); cr.stroke()
    cr.set_dash([])
    for a in lakes: S.path(S.pts(a))
    for a in isl: S.path(S.pts(a))
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    cr.set_source_rgb(*DEEP); cr.fill_preserve(); cr.save(); cr.clip()
    f0 = S.s / 278.0
    for w, f in ((150, 0.30), (104, 0.52), (64, 0.74), (30, 1.0)):     # paler toward the shore
        col = [DEEP[i] + (WATER[i] - DEEP[i]) * f for i in range(3)]
        for a in lakes + isl: S.path(S.pts(a))
        cr.set_source_rgb(*col); cr.set_line_width(w * f0); cr.stroke()
    cr.restore()
    for a in lakes + isl:
        S.path(S.pts(a)); cr.set_source_rgba(*COAST, 0.95); cr.set_line_width(1.5 * z); cr.stroke()
    if regions:
        S.font(SERIF, region_size)
        for n, la, lo in REGIONS:
            x, y = S.xy(la, lo); S.text(n, x, y, BORDER, 0.9, 'center', tracking=region_size * 0.4)
    for n, la, lo, k, ang in lake_labels:
        S.font(SERIF, lake_size * k, italic=True); x, y = S.xy(la, lo)
        S.text(n, x, y, COAST, 0.50, 'center', tracking=lake_size * 0.26 * k, angle=ang)
    S.font(SANS, city_size)
    for n, la, lo, side in cities_inside(S, cities, city_size):
        x, y = S.xy(la, lo); cr.new_path(); cr.arc(x, y, city_size * 0.21, 0, 2 * math.pi); cr.set_source_rgba(*INK, 0.75); cr.fill()
        dx, dy, al = city_off(side, city_size)
        S.text(n, x + dx, y + dy, INK, 0.72, al)
    cr.restore()


def city_off(side, size):
    q = size / 17.0
    return {'l': (-9 * q, 6 * q, 'right'), 'r': (9 * q, 6 * q, 'left'), 'b': (0, 24 * q, 'center'), 't': (0, -11 * q, 'center')}[side]


def cities_inside(S, cities, size):
    S.font(SANS, size); out = []
    for c in cities:
        x, y = S.xy(c[1], c[2]); w = S.width(c[0]); dx, dy, al = city_off(c[3], size)
        x0 = x + dx - {'left': 0, 'center': w / 2, 'right': w}[al]
        if x0 > S.rx + 6 and x0 + w < S.rx + S.rw - 6 and S.ry + size * 1.3 < y + dy < S.ry + S.rh - 6: out.append(c)
    return out


def city_boxes(S, cities=CITIES, size=17):
    out = []; S.font(SANS, size)
    for n, la, lo, side in cities_inside(S, cities, size):
        x, y = S.xy(la, lo); w = S.width(n); dx, dy, al = city_off(side, size)
        x0 = x + dx - {'left': 0, 'center': w / 2, 'right': w}[al]; out.append((x0 - 2, y + dy - size * 0.95, x0 + w + 2, y + dy + size * 0.25))
    return out


def wreck_items(S, rows, first=1):
    items = []
    for i, r in enumerate(rows):
        if r['lat'] and r['lon']: la, lo, kind = float(r['lat']), float(r['lon']), 'exact'
        else:
            la, lo = AREA[r['id']]; kind = 'lost' if r['status'].startswith('not found') else 'area'
        x, y = S.xy(la, lo); items.append(dict(r=r, n=int(r['id'][2:]), x=x, y=y, kind=kind, cat=category(r)))
    return items


def place(S, items, boxes, R=17.0, name_size=16.5, sub_size=13.5, nfixed=3):
    """Put a numbered badge and a name beside every wreck, moving badges off crowded spots on a leader line."""
    cr = S.cr; q = R / 17.0
    x0, y0, x1, y1 = S.rx, S.ry, S.rx + S.rw, S.ry + S.rh
    pts = [(it['x'], it['y']) for it in items]
    order = sorted(items, key=lambda it: -sum(1 for p in pts if math.hypot(p[0] - it['x'], p[1] - it['y']) < 150 * q))
    placed = []
    for it in order:
        cands = [(0, 0)] + [(d * math.cos(a), d * math.sin(a)) for d in (2.7 * R, 3.8 * R, 5.2 * R, 7 * R, 9 * R)
                            for a in [math.radians(t) for t in (-30, 30, 150, 210, -90, 90, 0, 180, -60, 60, 120, 240)]]
        # first look for a spot that hides no city name; only if there is none, allow one that does
        for dx, dy, strict in [c + (True,) for c in cands] + [c + (False,) for c in cands]:
            bx, by = it['x'] + dx, it['y'] + dy; b = (bx - R - 3, by - R - 3, bx + R + 3, by + R + 3)
            if strict and hit((bx - R, by - R, bx + R, by + R), boxes[nfixed:]): continue
            if hit(b, boxes[:nfixed]) or by > y1 - R - 6 or by < y0 + R + 6 or bx < x0 + R + 6 or bx > x1 - R - 6: continue
            if any(math.hypot(bx - p['bx'], by - p['by']) < 2 * R + 5 * q for p in placed): continue
            if (dx or dy) and any(math.hypot(bx - p[0], by - p[1]) < R + 7 * q for p in pts): continue
            if not (dx or dy) and any(p is not it and math.hypot(bx - p['x'], by - p['y']) < R + 7 * q for p in items): continue
            it['bx'], it['by'] = bx, by; placed.append(it); break
        else:
            it['bx'], it['by'] = it['x'], it['y']; placed.append(it); print('   could not place', it['n'], it['r']['name'])
    boxes = list(boxes)
    for it in items:
        it['rr'] = R + (8 * q if it['r']['id'] in VIDEOS else 0); rr = it['rr'] + 2 * q       # a gold ring needs more room
        boxes.append((it['bx'] - rr, it['by'] - rr, it['bx'] + rr, it['by'] + rr))
    for it in items:
        if (it['bx'], it['by']) != (it['x'], it['y']):
            cr.new_path(); cr.move_to(it['x'], it['y']); cr.line_to(it['bx'], it['by']); cr.set_source_rgba(*INK, 0.75); cr.set_line_width(1.5 * q); cr.stroke()
            cr.new_path(); cr.arc(it['x'], it['y'], 4.2 * q, 0, 2 * math.pi); cr.set_source_rgb(*CAT[it['cat']]); cr.fill_preserve()
            cr.set_source_rgb(*PAPER); cr.set_line_width(1.0 * q); cr.stroke()
    for it in (sorted(items, key=lambda it: it['n']) if name_size else []):
        name = it['r']['name']; S.font(SANS, name_size, bold=True); w = S.width(name)
        S.font(SANS, sub_size); sub = year(it['r']); w2 = S.width(sub)
        bx, by = it['bx'], it['by']; lh = name_size
        cands = []
        for f in (1.0, 1.6, 2.4, 3.4):            # farther out only when nothing nearer fits
            g = (it['rr'] + 6 * q) * f
            cands += [(bx + g, by - 2 * q, 'left', f), (bx - g, by - 2 * q, 'right', f), (bx, by - g - lh * 1.2, 'center', f), (bx, by + g + lh, 'center', f),
                      (bx + g * 0.8, by - g * 0.9, 'left', f), (bx + g * 0.8, by + g * 0.9 + lh * 0.7, 'left', f),
                      (bx - g * 0.8, by - g * 0.9, 'right', f), (bx - g * 0.8, by + g * 0.9 + lh * 0.7, 'right', f)]
        for (tx, ty, al, f) in cands:
            ww = max(w, w2); xl = tx - {'left': 0, 'center': ww / 2, 'right': ww}[al]
            b = (xl - 3 * q, ty - lh, xl + ww + 3 * q, ty + lh * 1.2)
            if hit(b, boxes) or b[0] < x0 + 4 or b[2] > x1 - 4 or b[3] > y1 - 3 or b[1] < y0 + 3: continue
            if any(b[0] < p[0] < b[2] and b[1] < p[1] < b[3] for p in pts): continue
            boxes.append(b)
            if f > 1:                               # a label moved away from its badge gets a thin line back to it
                ax = min(max(bx, b[0] + 2 * q), b[2] - 2 * q); ay = min(max(by, b[1] + 2 * q), b[3] - 2 * q)
                d = math.hypot(ax - bx, ay - by) or 1; sx, sy = bx + (ax - bx) / d * (R + 1.5 * q), by + (ay - by) / d * (R + 1.5 * q)
                cr.new_path(); cr.move_to(sx, sy); cr.line_to(ax, ay); cr.set_source_rgba(*INK, 0.6); cr.set_line_width(1.2 * q); cr.stroke()
            S.font(SANS, name_size, bold=True); halo(S, name, tx, ty, INK, al, 5.5 * q)
            S.font(SANS, sub_size); halo(S, sub, tx, ty + lh * 0.97, MUTED, al, 5.5 * q); break
        else:
            UNLABELED.append(name)
    for it in items:
        marker(S, it['bx'], it['by'], R, it['cat'], it['kind'], it['n'], it['r']['id'] in VIDEOS)


def build(out, Wi, Hi, px=None):
    rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8')))
    W = 3600.0; H = W * Hi / Wi; foot = 62.0
    surf, cr = surface(out, Wi, Hi, W, px)
    S = Sheet(cr, W, H, (0, 0, W, H - foot), (40.95, 49.35, -93.1, -75.5)); S.foot = foot; S.Wi = Wi
    base(S)
    return S, surf, rows


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def panel(S, x, y, w, h):
    cr = S.cr
    rrect(cr, x, y, w, h, 10); cr.set_source_rgba(*PAPER, 0.97); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(2.4); cr.stroke()
    rrect(cr, x + 9, y + 9, w - 18, h - 18, 5); cr.set_source_rgba(*INK, 0.55); cr.set_line_width(0.9); cr.stroke()


def halo(S, s, x, y, col, align='left', lw=5.5):
    cr = S.cr; w = S.width(s); ox = {'left': 0, 'center': -w / 2, 'right': -w}[align]
    cr.new_path(); cr.move_to(x + ox, y); cr.text_path(s); cr.set_source_rgba(*PAPER, 0.92); cr.set_line_width(lw); cr.stroke_preserve()
    cr.set_source_rgb(*col); cr.fill()


def year(r): return r['date_lost'][:4] if r['date_lost'][:4].isdigit() else ''


def short(r):
    if r['status'].startswith('not found'): return 'never found'
    d = r['depth_ft'].strip()
    return (d.replace('-', '–') + ' ft') if d else ''


def hit(b, boxes):
    return any(b[0] < o[2] and b[2] > o[0] and b[1] < o[3] and b[3] > o[1] for o in boxes)


def overlay(S, rows, title=True):
    cr = S.cr; W, mh = S.W, S.mh; R = 17.0
    # ---- panels (fixed obstacles)
    ix, iw = 46, 900; ih = 1188; iy = mh - ih - 40
    tw, th = 1040, 372; tx, ty = W - tw - 46, 46
    lw, lh = 860, 286; lx, ly = W - lw - 46, mh - lh - 40
    boxes = [(ix, iy, ix + iw, iy + ih), (tx, ty, tx + tw, ty + th), (lx, ly, lx + lw, ly + lh)]
    boxes += city_boxes(S)
    items = wreck_items(S, rows)
    place(S, items, boxes, R)

    # ---- title
    panel(S, tx, ty, tw, th); cx = tx + tw / 2
    S.font(SERIF, 30); S.text('THE GREAT LAKES', cx, ty + 82, INK, 0.9, 'center', tracking=15)
    S.font(SERIF, 104, bold=True); S.text('Shipwreck Atlas', cx, ty + 186, INK, 1, 'center')
    cr.set_source_rgba(*INK, 0.6); cr.set_line_width(1.2); cr.move_to(cx - 310, ty + 222); cr.line_to(cx + 310, ty + 222); cr.stroke()
    S.font(SERIF, 27, italic=True); S.text('Fifty wrecks of the five lakes: where they lie,', cx, ty + 268, INK, 0.9, 'center')
    S.text('how deep, and how you can see them', cx, ty + 302, INK, 0.9, 'center')
    S.font(SANS, 15); S.text('GREAT LAKES FILES  ·  2026 EDITION', cx, ty + 342, MUTED, 1, 'center', tracking=3.5)

    # ---- index
    panel(S, ix, iy, iw, ih)
    S.font(SERIF, 40, bold=True); S.text('The Fifty Wrecks', ix + 40, iy + 70, INK)
    S.font(SANS, 14.5); S.text('Year lost  ·  depth of water (where published)', ix + 40, iy + 98, MUTED)
    lakes = [('LAKE SUPERIOR', 'Superior'), ('LAKE HURON', 'Huron'), ('LAKE MICHIGAN', 'Michigan'), ('LAKE ERIE', 'Erie'), ('LAKE ONTARIO', 'Ontario')]
    colx = [ix + 40, ix + 40 + (iw - 60) / 2]; yy = [iy + 148, iy + 148]; rowh = 33.5
    for li, (title_, key) in enumerate(lakes):
        c = 0 if li < 2 else 1; x = colx[c]
        S.font(SERIF, 19, bold=True); S.text(title_, x, yy[c], COAST, 1, tracking=4.5)
        cr.set_source_rgba(*COAST, 0.6); cr.set_line_width(1); cr.move_to(x, yy[c] + 9); cr.line_to(x + (iw - 60) / 2 - 34, yy[c] + 9); cr.stroke()
        yy[c] += rowh + 3
        for it in items:
            if not it['r']['lake'].startswith(key): continue
            marker(S, x + 13, yy[c] - 6, 12.5, it['cat'], it['kind'], it['n'], it['r']['id'] in VIDEOS and False)
            S.font(SANS, 17, bold=True); nm = it['r']['name']; S.text(nm, x + 34, yy[c], INK)
            nw = S.width(nm); S.font(SANS, 14)
            S.text('  ·  '.join(t for t in (year(it['r']), short(it['r'])) if t), x + 34 + nw + 10, yy[c], MUTED)
            yy[c] += rowh
        yy[c] += 20

    # ---- legend
    panel(S, lx, ly, lw, lh); x, y = lx + 36, ly + 52
    S.font(SERIF, 24, bold=True); S.text('How to read the map', x, y, INK); y += 40
    leg = [('see', 'exact', 'Can be seen without diving (shore, kayak, snorkel or tour boat)'),
           ('dive', 'exact', 'For divers only'),
           ('none', 'area', 'Ring: general area only (no public position, a grave, or withheld)'),
           ('lost', 'lost', 'Never found: the ring marks roughly where she was last seen')]
    for cat, kind, t in leg:
        marker(S, x + 13, y - 6, 12.5, cat, kind, ''); S.font(SANS, 15.5); S.text(t, x + 36, y, INK, 0.92); y += 31
    cr.new_path(); cr.arc(x + 13, y - 6, 15, 0, 2 * math.pi); cr.set_source_rgb(*GOLD); cr.set_line_width(3); cr.stroke()
    S.font(SANS, 15.5); S.text('Gold ring: the story is told in a Great Lakes Files video', x + 36, y, INK, 0.92); y += 34
    S.font(SANS, 13); S.text('The color of a dot or ring shows how the wreck can be seen.', x, y - 4, MUTED)
    mi = 100 / 69.0 * S.s; bx0 = lx + lw - 74 - mi; by0 = ly + 54
    cr.set_source_rgb(*INK); cr.set_line_width(2)
    cr.move_to(bx0, by0); cr.line_to(bx0 + mi, by0); cr.stroke()
    for f in (0, 0.5, 1): cr.move_to(bx0 + mi * f, by0 - 6); cr.line_to(bx0 + mi * f, by0 + 6); cr.stroke()
    S.font(SANS, 13); S.text('0', bx0, by0 - 12, INK, 0.9, 'center'); S.text('50', bx0 + mi / 2, by0 - 12, INK, 0.9, 'center'); S.text('100 miles', bx0 + mi, by0 - 12, INK, 0.9, 'center')

    # ---- footer
    cr.rectangle(0, mh, W, S.foot); cr.set_source_rgb(*PAPER); cr.fill()
    cr.move_to(0, mh); cr.line_to(W, mh); cr.set_source_rgb(*INK); cr.set_line_width(2.4); cr.stroke()
    S.font(SANS, 14.5)
    S.text('Not for navigation or dive planning. Positions are those published by NOAA, the National Park Service, state and provincial preserves, research groups '
           'or Wikipedia; rings are general areas only. Wrecks are protected by law: look, do not take. Check local rules before visiting.', 46, mh + 27, INK, 0.85)
    S.text('Every wreck has its own page, with sources, in the Atlas guidebook.  Shorelines: GSHHG.  © 2026 Great Lakes Files', 46, mh + 49, MUTED, 1)
    # no outer frame: the poster has no bleed, and a frame at the edge would be trimmed unevenly




if __name__ == '__main__':
    out, Wi, Hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    S, surf, rows = build(out, Wi, Hi, int(sys.argv[4]) if len(sys.argv) > 4 else None)
    overlay(S, rows)
    if out.endswith('.png'): surf.write_to_png(out)
    surf.finish()
