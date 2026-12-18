"""Video 14 graphics: "the identification" (the ship with no name), deep lake-teal look with a mussel-amber accent.

Every shot in video-14/shot-plan.txt is a spec "type; key=value; ..." drawn here (see the header of the shot plan).
Look: dark lake-teal ground (not video 13's graphite), pale teal-grey lines, one amber accent for mussels and for the
answer. Inter for words, JetBrains Mono for numbers, Charter italic for quotations. Every frame carries a source tag
top left: ARCHIVE, DOCUMENT, DATA, DIAGRAM, RECORD or ILLUSTRATION. Wreck positions are approximate areas only, and
the Lake Huron wreck's site is shown only as "not made public".
"""
import os, sys, math, json, subprocess
import numpy as np
import cairo
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V14 = os.path.join(ROOT, 'video-14')
W, H = 1920, 1080
G = {}


def hexc(h, a=None):
    h = h.lstrip('#'); c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else c + (a,)


BG = hexc('#0B1416'); WATER = hexc('#071012'); LAND = hexc('#162125'); COAST = hexc('#7F999B')
BORDER = hexc('#2C3B3E'); INK = hexc('#E6ECEA'); INK2 = hexc('#93A6A6'); AMB = hexc('#E6AE45'); DIM = hexc('#22302F')
SANS, MONO, SERIF = 'Inter', 'JetBrains Mono', 'Bitstream Charter'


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
def font(cr, fam, size, bold=False, italic=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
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


def tag(cr, kind, line, alpha=1.0, x=56, y=52):
    """The source tag: a light pill with the kind, then the source line."""
    if alpha <= 0: return
    font(cr, SANS, 15, True); kw = tw(cr, kind, 2.2)
    font(cr, SANS, 15); lw = tw(cr, line, 1.5) if line else -16
    cr.set_source_rgba(*BG, 0.78 * alpha); rrect(cr, x - 8, y - 8, kw + lw + 60, 44, 8); cr.fill()
    cr.set_source_rgba(*INK, alpha); rrect(cr, x, y, kw + 24, 28, 5); cr.fill()
    font(cr, SANS, 15, True); cr.set_source_rgba(*BG, alpha); text(cr, kind, x + 12, y + 19.5, 2.2)
    if line:
        font(cr, SANS, 15); cr.set_source_rgba(*INK2, alpha); text(cr, line, x + kw + 40, y + 19.5, 1.5)


def ground(cr):
    cr.set_source_rgb(*BG); cr.paint()


def gridlines(cr, a=0.05, step=48):
    cr.set_line_width(1)
    for gx in range(0, W, step):
        cr.move_to(gx + 0.5, 0); cr.line_to(gx + 0.5, H)
    for gy in range(0, H, step):
        cr.move_to(0, gy + 0.5); cr.line_to(W, gy + 0.5)
    cr.set_source_rgba(*INK2, a); cr.stroke()


def fadeio(cr, t, d, a=0.35):
    k = min(1, seg(t, 0, a)) * min(1, seg(d - t, 0, a))
    if k < 1:
        cr.set_source_rgba(*BG, 1 - k); cr.paint()


def note(cr, s, a, y=None):
    """A dark label bottom left."""
    font(cr, SANS, 20, True); w = tw(cr, s, 2); y = y or H - 150
    cr.set_source_rgba(*BG, 0.86 * a); rrect(cr, 56, y, w + 36, 50, 6); cr.fill()
    cr.set_source_rgba(*INK, a); text(cr, s, 74, y + 33, 2)


# ---------------------------------------------------------------- images
_IMG = {}


def surf_from_pil(im):
    im = im.convert('RGB'); a = np.asarray(im)
    bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)])
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)


def pil(path):
    if path not in _IMG:
        Image.MAX_IMAGE_PIXELS = None
        _IMG[path] = Image.open(path).convert('RGB')
    return _IMG[path]


def kenburns(cr, im, t, d, z0, z1, fx, fy, box=(0, 0, W, H), dim=0.0):
    bx, by, bw, bh = box
    f = ease(t / d) * 0.6 + (t / d) * 0.4 if d > 0 else 0
    z = z0 + (z1 - z0) * f
    iw, ih = im.size
    s = max(bw / iw, bh / ih) * z
    cw, ch = bw / s, bh / s
    cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    crop = im.transform((int(bw), int(bh)), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC, fillcolor=(11, 20, 22))
    cr.save(); cr.rectangle(bx, by, bw, bh); cr.clip()
    cr.set_source_surface(surf_from_pil(crop), bx, by); cr.paint()
    if dim: cr.set_source_rgba(*BG, dim); cr.paint()
    cr.restore()


def vignette(cr, k=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, k)
    cr.set_source(g); cr.paint()
    g = cairo.LinearGradient(0, 0, 0, 170); g.add_color_stop_rgba(0, *BG, 0.6); g.add_color_stop_rgba(1, *BG, 0)
    cr.set_source(g); cr.rectangle(0, 0, W, 170); cr.fill()


def pending(cr, label):
    ground(cr); gridlines(cr, 0.04)
    font(cr, MONO, 34); cr.set_source_rgba(*INK2, 0.8); ctext(cr, label, W / 2, H / 2)


_CLIP = {}


def clip_frames(n):
    if n not in _CLIP:
        p = os.path.join(V14, 'images', 'clip-%d.mp4' % n)
        if not os.path.exists(p):
            _CLIP[n] = None
        else:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d' % (W, H, W, H),
                                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, stdin=subprocess.DEVNULL).stdout
            _CLIP[n] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return _CLIP[n]


def flow_shot(cr, t, d, kv):
    fr = clip_frames(int(kv['clip'])) if kv.get('clip') else None
    if fr is not None:
        k = min(len(fr) - 1, int((t / max(d, 0.01)) * (len(fr) - 1)))
        cr.set_source_surface(surf_from_pil(Image.fromarray(fr[k])), 0, 0); cr.paint(); vignette(cr, 0.45)
    else:
        n = int(kv.get('n') or kv.get('still')); p = os.path.join(V14, 'images', '%03d.jpg' % n)
        if not os.path.exists(p):
            pending(cr, 'FLOW IMAGE %03d  ·  PENDING' % n); return
        z0, z1 = (float(x) for x in kv.get('z', '1.0>1.08').split('>'))
        kenburns(cr, pil(p), t, d, z0, z1, float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)))
        cr.set_source_rgba(*hexc('#0f2a2e'), 0.18); cr.set_operator(cairo.OPERATOR_SOFT_LIGHT); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
        vignette(cr, 0.5)
    if kv.get('note'): note(cr, kv['note'], ease(seg(t, 0.8, 1.4)))
    tag(cr, 'ILLUSTRATION', kv.get('line', 'NOT A PHOTOGRAPH  ·  MADE WITH AI (GOOGLE FLOW)'), ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- NOAA figures (small, so shown framed)
NOAA = {
    # name: (file, crop box in source px or None, tag kind, tag line, caption)
    'nameboard2011': ('fig30_31.jpg', (252, 0, 500, 157), 'ARCHIVE', 'NOAA THUNDER BAY NATIONAL MARINE SANCTUARY, 2011  ·  PUBLIC DOMAIN',
                      'THE KYLE SPANGLER\'S CARVED NAMEBOARD, 2011'),
    'anchor2008': ('fig37_38.jpg', (252, 0, 500, 163), 'ARCHIVE', 'NOAA THUNDER BAY NATIONAL MARINE SANCTUARY, 2008  ·  PUBLIC DOMAIN',
                   'THE KYLE SPANGLER\'S ANCHOR, 2008'),
    'spread': ('fig36.jpg', None, 'DATA', 'NOAA GREAT LAKES ENVIRONMENTAL RESEARCH LABORATORY  ·  IN NOAA\'S 2013 CONDITION REPORT',
               'LAKE MICHIGAN: ZEBRA MUSSELS (LEFT) AND QUAGGAS (RIGHT), 1994 TO 2010'),
    'spangler': ('fig43.jpg', None, 'DIAGRAM', 'NOAA THUNDER BAY NATIONAL MARINE SANCTUARY  ·  PUBLIC DOMAIN',
                 'THE KYLE SPANGLER, 185 FEET DOWN: A NOAA DRAWING'),
}


def noaa_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.03)
    f, box, k, line, cap = NOAA[kv['file']]
    im = pil(os.path.join(V14, 'footage', 'noaa', f))
    if box: im = im.crop(box)
    if kv['file'] == 'spread': im = im.convert('RGB')
    maxw, maxh = (1600, 620) if kv['file'] == 'spread' else (1180, float(kv.get('maxh', 760)))
    s = min(maxw / im.width, maxh / im.height); z = 1.0 + 0.04 * seg(t, 0, d)
    w_, h_ = im.width * s * z, im.height * s * z
    x0, y0 = (W - w_) / 2, (H - h_) / 2 - 30 + float(kv.get('dy', 0))   # dy: room for a chapter title above
    big = im.resize((int(w_), int(h_)), Image.LANCZOS)
    a = ease(seg(t, 0.2, 0.9))
    cr.set_source_rgba(0, 0, 0, 0.5 * a); rrect(cr, x0 - 14, y0 - 14, w_ + 28, h_ + 28, 10); cr.fill()
    cr.save(); cr.rectangle(x0, y0, w_, h_); cr.clip(); cr.set_source_surface(surf_from_pil(big), x0, y0); cr.paint_with_alpha(a); cr.restore()
    cr.set_source_rgba(*INK2, 0.6 * a); cr.set_line_width(1.5); cr.rectangle(x0, y0, w_, h_); cr.stroke()
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK, ease(seg(t, 0.6, 1.2))); ctext(cr, kv.get('caption', cap), W / 2, y0 + h_ + 70, 2)
    if kv.get('sub'):
        font(cr, SANS, 17, True); cr.set_source_rgba(*INK2, ease(seg(t, 1.0, 1.6))); ctext(cr, kv['sub'], W / 2, y0 + h_ + 108, 1.6)
    tag(cr, k, line, ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- projection and base map
R_E = 6371.0
_l1, _l2, _l0, _o0 = map(math.radians, (33, 45, 40, -84))
_n = math.log(math.cos(_l1) / math.cos(_l2)) / math.log(math.tan(math.pi / 4 + _l2 / 2) / math.tan(math.pi / 4 + _l1 / 2))
_F = math.cos(_l1) * math.tan(math.pi / 4 + _l1 / 2) ** _n / _n
_rho0 = R_E * _F / math.tan(math.pi / 4 + _l0 / 2) ** _n


def proj(lon, lat):
    lon = np.radians(np.asarray(lon, float)); lat = np.radians(np.asarray(lat, float))
    rho = R_E * _F / np.tan(np.pi / 4 + lat / 2) ** _n; th = _n * (lon - _o0)
    return rho * np.sin(th), _rho0 - rho * np.cos(th)


class View:
    def __init__(self, lon, lat, s, box=(0, 0, W, H)):
        self.cx, self.cy = proj(lon, lat); self.s = s; self.box = box

    def px(self, x, y):
        bx, by, bw, bh = self.box
        return bx + bw / 2 + (x - self.cx) * self.s, by + bh / 2 - (y - self.cy) * self.s

    def ll(self, lon, lat):
        return self.px(*proj(lon, lat))


def lerp_view(v0, v1, f):
    v = View.__new__(View)
    v.cx = v0.cx + (v1.cx - v0.cx) * f; v.cy = v0.cy + (v1.cy - v0.cy) * f
    v.s = math.exp(math.log(v0.s) + (math.log(v1.s) - math.log(v0.s)) * f); v.box = v0.box
    return v


VIEWS = {
    'lakes': View(-83.6, 44.9, 1.0), 'huron': View(-82.3, 44.6, 2.3), 'bruce': View(-81.55, 44.95, 5.2),
    'michigan': View(-87.0, 44.0, 1.9), 'greenbay': View(-87.55, 45.0, 7.0), 'algoma': View(-87.2, 44.5, 4.5),
    'thunder': View(-83.3, 45.05, 6.0), 'superior': View(-87.6, 47.4, 1.9), 'ontario': View(-78.0, 43.6, 2.6),
    'stclair': View(-81.4, 42.5, 2.7), 'voyage': View(-81.6, 43.5, 2.0),
}

BD = '/usr/local/lib/python3.13/site-packages/mpl_toolkits/basemap_data'


def _load(kind, res='i', box=(-118, -60, 28, 60)):
    meta = [l.split() for l in open(f'{BD}/{kind}meta_{res}.dat')]
    raw = open(f'{BD}/{kind}_{res}.dat', 'rb').read(); out = []
    for m in meta:
        off, cnt = int(m[5]), int(m[6])
        a = np.frombuffer(raw[off:off + cnt], dtype='<f4').reshape(-1, 2).astype(float)
        if len(a) and a[:, 0].max() > box[0] and a[:, 0].min() < box[1] and a[:, 1].max() > box[2] and a[:, 1].min() < box[3]:
            out.append((int(m[0]), np.column_stack(proj(a[:, 0], a[:, 1]))))
    return out


_BASE = {}


def base():
    if not _BASE:
        sh = _load('gshhs')
        _BASE['land'] = [a for lv, a in sh if lv == 1]
        _BASE['lake'] = [a for lv, a in sh if lv == 2 and len(a) > 40]
        _BASE['isle'] = [a for lv, a in sh if lv == 3]
        _BASE['states'] = [a for _, a in _load('states')]
        _BASE['countries'] = [a for _, a in _load('countries')]
    return _BASE


def poly(cr, v, a, close=True):
    x, y = v.px(a[:, 0], a[:, 1])
    bx, by, bw, bh = v.box
    if (x.max() < bx - 50 or x.min() > bx + bw + 50 or y.max() < by - 50 or y.min() > by + bh + 50): return
    cr.move_to(x[0], y[0])
    for i in range(1, len(x)):
        cr.line_to(x[i], y[i])
    if close: cr.close_path()


# lake polygons by a point inside each (for tinting)
LAKE_PT = {'SUPERIOR': (-87.5, 47.6), 'MICHIGAN': (-87.0, 43.5), 'HURON': (-82.4, 44.6), 'ERIE': (-81.2, 42.2), 'ONTARIO': (-77.8, 43.6),
           'GEORGIAN': (-80.8, 45.3)}


def _inside(poly_xy, x, y):
    px, py = poly_xy[:, 0], poly_xy[:, 1]
    j = np.roll(np.arange(len(px)), 1)
    c = ((py > y) != (py[j] > y)) & (x < (px[j] - px) * (y - py) / (py[j] - py + 1e-12) + px)
    return c.sum() % 2 == 1


_LAKEPOLY = {}


def lake_poly(name):
    if name not in _LAKEPOLY:
        x, y = proj(*LAKE_PT[name])
        cand = [a for a in base()['lake'] if _inside(a, float(x), float(y))]
        _LAKEPOLY[name] = max(cand, key=len) if cand else None
    return _LAKEPOLY[name]


def basemap(cr, v, coast_a=0.85, tint=None):
    B = base()
    cr.save(); cr.rectangle(*v.box); cr.clip()
    cr.set_source_rgb(*WATER); cr.paint()
    for a in B['land']: poly(cr, v, a)
    cr.set_source_rgb(*LAND); cr.fill()
    for a in B['lake']: poly(cr, v, a)
    cr.set_source_rgb(*WATER); cr.fill()
    if tint:
        # GSHHS joins the lakes into one outline, so tint by region: Lake Superior's box is cut out of the others
        sup = [(-92.6, 46.36), (-84.32, 46.36), (-84.32, 49.3), (-92.6, 49.3)]
        def sup_path():
            pts = [v.ll(lo, la) for lo, la in sup]
            cr.move_to(*pts[0]); [cr.line_to(*q) for q in pts[1:]]; cr.close_path()
        for nm, col, al in tint:
            p = lake_poly(nm)
            if p is None or al <= 0: continue
            cr.save()
            if nm == 'SUPERIOR':
                sup_path(); cr.clip()
            else:
                cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.rectangle(*v.box); sup_path(); cr.clip(); cr.set_fill_rule(cairo.FILL_RULE_WINDING)
            poly(cr, v, p); cr.set_source_rgba(*col, al); cr.fill()
            cr.restore()
    for a in B['isle']: poly(cr, v, a)
    cr.set_source_rgb(*LAND); cr.fill()
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for a in B['states']: poly(cr, v, a, close=False)
    cr.set_source_rgba(*BORDER, 0.9); cr.set_line_width(0.9); cr.set_dash([5, 4]); cr.stroke(); cr.set_dash([])
    for a in B['countries']: poly(cr, v, a, close=False)
    cr.set_source_rgba(*BORDER, 1); cr.set_line_width(1.4); cr.stroke()
    for grp in ('land', 'lake', 'isle'):
        for a in B[grp]: poly(cr, v, a)
    cr.set_source_rgba(*COAST, coast_a); cr.set_line_width(1.25 if v.s < 3 else 1.8); cr.stroke()
    cr.restore()


PLACE = {
    'LAKE SUPERIOR': (-87.6, 47.75), 'LAKE MICHIGAN': (-87.2, 43.2), 'LAKE HURON': (-82.6, 44.35), 'LAKE ERIE': (-81.4, 42.15),
    'LAKE ONTARIO': (-77.9, 43.55), 'LAKE ST. CLAIR': (-82.72, 42.45), 'GEORGIAN BAY': (-80.7, 45.25),
    'BRUCE PENINSULA': (-81.35, 44.95), 'OWEN SOUND': (-80.943, 44.567), 'ASHTABULA': (-80.790, 41.900), 'KINGSTON': (-76.48, 44.23),
    'TOBERMORY': (-81.665, 45.255), 'ALGOMA': (-87.433, 44.607), 'GREEN BAY': (-87.85, 44.85), 'GREEN ISLAND': (-87.497, 45.050),
    'MARQUETTE': (-87.395, 46.543), 'ALPENA': (-83.432, 45.062), 'APOSTLE ISLANDS': (-90.65, 46.95), 'DULUTH': (-92.10, 46.78),
    'DETROIT': (-83.05, 42.33), 'MILWAUKEE': (-87.91, 43.04), 'CHICAGO': (-87.63, 41.88),
    'STRAITS OF MACKINAC': (-84.73, 45.81), 'LAKE CHAMPLAIN': (-73.35, 44.55),
}
LBL = {'STRAITS OF MACKINAC': 'STRAITS OF MACKINAC'}
# approximate areas only (lon, lat, radius in km, label, sub)
AREA = {
    'africa': (-81.75, 44.98, 22, 'THE LAKE HURON WRECK', 'EXACT SITE NOT MADE PUBLIC'),
    'trinidad': (-87.30, 44.62, 12, 'THE TRINIDAD', 'OFF ALGOMA  ·  APPROXIMATE AREA'),
    'newman': (-87.49, 45.05, 6, 'THE G.L. NEWMAN SITE', 'GREEN ISLAND  ·  APPROXIMATE AREA'),
    'spangler': (-83.25, 45.15, 10, 'THE KYLE SPANGLER', 'THUNDER BAY SANCTUARY  ·  APPROXIMATE AREA'),
    'tomboy': (-87.40, 46.62, 10, 'THE TOM BOY', 'NEAR MARQUETTE  ·  APPROXIMATE AREA'),
    'sevona': (-90.75, 47.00, 12, 'THE SEVONA', 'APOSTLE ISLANDS  ·  APPROXIMATE AREA'),
    'hamilton': (-79.30, 43.33, 14, 'THE HAMILTON AND THE SCOURGE', 'LAKE ONTARIO  ·  APPROXIMATE AREA'),
    'fathom': (-81.66, 45.28, 10, 'FATHOM FIVE NATIONAL MARINE PARK', 'LAKE HURON'),
    'stclair': (-82.72, 42.45, 14, '1988: ZEBRA MUSSELS', 'LAKE ST. CLAIR'),
    'erie': (-80.2, 42.45, 40, '1989: QUAGGA MUSSELS', 'THE LAKE ERIE AREA'),
}


def place(cr, v, name, a=1.0, size=17, dx=12, dy=-10, dot=True, col=None):
    x, y = v.ll(*PLACE[name])
    if dot:
        cr.set_source_rgba(*(col or INK), a); cr.arc(x, y, 5, 0, 2 * math.pi); cr.fill()
    font(cr, SANS, size, True); s = LBL.get(name, name)
    cr.set_source_rgba(*BG, 0.65 * a); w = tw(cr, s, 1.6); rrect(cr, x + dx - 6, y + dy - size, w + 12, size + 10, 4); cr.fill()
    cr.set_source_rgba(*(col or INK), a); text(cr, s, x + dx, y + dy, 1.6)


def area(cr, v, key, a, t, label=True, side=1):
    lon, lat, km, lab, sub = AREA[key]
    x, y = v.ll(lon, lat); r = max(16, km * v.s)
    pul = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.6)
    g = cairo.RadialGradient(x, y, 0, x, y, r * 1.5)
    g.add_color_stop_rgba(0, *AMB, 0.28 * a); g.add_color_stop_rgba(1, *AMB, 0)
    cr.set_source(g); cr.arc(x, y, r * 1.5, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*AMB, (0.7 + 0.25 * pul) * a); cr.set_line_width(2.4); cr.set_dash([7, 6]); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke(); cr.set_dash([])
    if label:
        font(cr, SANS, 18, True); lw = tw(cr, lab, 1.8)
        font(cr, SANS, 14); sw = tw(cr, sub, 1.5)
        tx = x + r + 18 if side > 0 else x - r - 18 - max(lw, sw)
        cr.set_source_rgba(*BG, 0.72 * a); rrect(cr, tx - 10, y - 26, max(lw, sw) + 20, 56, 6); cr.fill()
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK, a); text(cr, lab, tx, y - 4, 1.8)
        font(cr, SANS, 14); cr.set_source_rgba(*INK2, a); text(cr, sub, tx, y + 18, 1.5)


def arrow(cr, x0, y0, x1, y1, w=3, head=18, col=INK, a=1.0):
    cr.set_source_rgba(*col, a); cr.set_line_width(w); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    cr.move_to(x1, y1); cr.line_to(x1 - head * math.cos(ang - 0.42), y1 - head * math.sin(ang - 0.42))
    cr.line_to(x1 - head * math.cos(ang + 0.42), y1 - head * math.sin(ang + 0.42)); cr.close_path(); cr.fill()


def path(cr, v, pts, f, col=INK, w=3.5, dash=None, a=1.0):
    xy = [v.ll(*p) for p in pts]
    L = [0]
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]): L.append(L[-1] + math.hypot(x1 - x0, y1 - y0))
    tot = L[-1] * f
    cr.set_source_rgba(*col, a); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if dash: cr.set_dash(dash)
    cr.move_to(*xy[0]); end = xy[0]
    for i in range(1, len(xy)):
        if L[i] <= tot: cr.line_to(*xy[i]); end = xy[i]
        else:
            g = (tot - L[i - 1]) / max(L[i] - L[i - 1], 1e-6); end = (xy[i - 1][0] + (xy[i][0] - xy[i - 1][0]) * g, xy[i - 1][1] + (xy[i][1] - xy[i - 1][1]) * g)
            cr.line_to(*end); break
    cr.stroke(); cr.set_dash([])
    return end


# the Africa's last voyage, October 1895 (approximate: Ashtabula, up the rivers, north along the Lake Huron shore)
VOYAGE = [(-80.79, 41.90), (-81.6, 41.95), (-82.6, 41.88), (-83.10, 42.05), (-83.05, 42.33), (-82.72, 42.45), (-82.47, 42.62),
          (-82.42, 42.98), (-82.20, 43.40), (-81.95, 43.95), (-81.85, 44.40), (-81.78, 44.85)]
ONWARD = [(-81.78, 44.85), (-81.85, 45.25), (-81.55, 45.32), (-81.15, 45.10), (-80.95, 44.75), (-80.943, 44.567)]
TINT_ALL = [('MICHIGAN', AMB, 0.24), ('ERIE', AMB, 0.24), ('ONTARIO', AMB, 0.24)]   # Michigan's outline includes Huron (Superior cut out)


def view_of(vs, f):
    a, b = vs.split('>')
    return lerp_view(VIEWS[a], VIEWS[b], ease(f))


def map_shot(cr, t, d, kv):
    ground(cr)
    vs = kv.get('view', 'lakes'); f = seg(t, 0, d)
    v = view_of(vs, f) if '>' in vs else VIEWS[vs]
    a = ease(seg(t, 0.4, 1.2))
    tint = None
    if kv.get('lower'):
        b = ease(seg(t, 0.6, 1.6)); tint = [(n, c, al * b) for n, c, al in TINT_ALL]
        if kv.get('superior'): tint.append(('SUPERIOR', INK2, 0.07 * ease(seg(t, 1.6, 2.4))))
    basemap(cr, v, tint=tint)
    for nm in (kv.get('marks') or '').split(','):
        nm = nm.strip()
        if nm in PLACE:
            off = {'OWEN SOUND': (12, 26), 'TOBERMORY': (12, -12), 'GREEN ISLAND': (12, 28), 'ASHTABULA': (12, 28), 'KINGSTON': (12, 26)}.get(nm, (12, -10))
            place(cr, v, nm, a, 19 if v.s > 3 else 17, dx=off[0], dy=off[1])
    for nm in (kv.get('names') or '').split(','):
        nm = nm.strip()
        if nm in PLACE: place(cr, v, nm, a * 0.85, 16, dot=False, dx=-60, dy=0, col=INK2)
    for k, key in enumerate((kv.get('area') or '').split(',')):
        key = key.strip()
        if key in AREA: area(cr, v, key, ease(seg(t, 0.6 + 0.5 * k, 1.4 + 0.5 * k)), t, side=-1 if key in ('africa', 'hamilton') else 1)
    if kv.get('route') == 'voyage':
        end = path(cr, v, VOYAGE, ease(seg(t, 0.4, d * 0.75)), INK, 4)
        place(cr, v, 'ASHTABULA', a); place(cr, v, 'OWEN SOUND', a)
        b = ease(seg(t, d * 0.75, d * 0.95))
        if b > 0:
            path(cr, v, ONWARD, 1.0, INK2, 2.5, dash=[6, 8], a=0.7 * b)
            note(cr, 'OCTOBER 1895  ·  BOUND FOR OWEN SOUND, SHE NEVER ARRIVED', b)
    if kv.get('note') and kv.get('route') != 'voyage': note(cr, kv['note'], a)
    if kv.get('lower'):
        b = ease(seg(t, 1.2, 2.0))
        lab = kv.get('legend', 'AMBER: LAKES WHERE QUAGGA MUSSELS ARE NOW THE MAIN MUSSEL')
        note(cr, lab, b)
    tag(cr, 'DATA', kv.get('src', 'COASTLINE: GSHHS  ·  DRAWN BY GREAT LAKES FILES  ·  WRECK SITES SHOWN AS APPROXIMATE AREAS'), ease(seg(t, 0.3, 0.9)))
    if kv.get('qr') == 'corner': qr_corner(cr, t)
    fadeio(cr, t, d)


# ---------------------------------------------------------------- cards and quotations
def card_text(cr, kv, t, top=None):
    a = ease(seg(t, 0.2, 0.9))
    big, sub, src = kv.get('big'), kv.get('sub'), kv.get('src')
    y = top or (H / 2 - 40 if sub else H / 2 + 20)
    if big:
        size = 92 if len(big) < 16 else 64 if len(big) < 32 else 48
        font(cr, SANS, size, True); lines = wrap(cr, big, W - 360, 2)
        y -= (len(lines) - 1) * size * 0.6
        for ln in lines:
            cr.set_source_rgba(*(AMB if kv.get('amber') else INK), a); ctext(cr, ln, W / 2, y, 2); y += size * 1.18
    if sub:
        b = ease(seg(t, 0.6, 1.3)); font(cr, SANS, 26, True); y += 20
        for ln in wrap(cr, sub, W - 400, 1.8):
            cr.set_source_rgba(*INK2, b); ctext(cr, ln, W / 2, y, 1.8); y += 40
    if src:
        c = ease(seg(t, 0.9, 1.6)); font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, 0.85 * c)
        for k, ln in enumerate(wrap(cr, src, W - 300, 1.6)): ctext(cr, ln, W / 2, H - 110 + k * 26, 1.6)
        cr.set_source_rgba(*AMB, c); cr.rectangle(W / 2 - 32, H - 150, 64, 3); cr.fill()


_LUM = {}


def bg_layer(cr, t, d, spec_, dim=0.66):
    kind, _, name = spec_.partition(':')
    if kind == 'flow':
        path_ = os.path.join(V14, 'images', '%03d.jpg' % int(name)); lab = ('ILLUSTRATION', 'BACKGROUND: MADE WITH AI')
    else:
        path_ = os.path.join(V14, 'footage', 'photos', name + '.jpg'); lab = ('ARCHIVE', 'BACKGROUND: REAL PHOTO')
    if not os.path.exists(path_):
        ground(cr); gridlines(cr, 0.035); return None
    im = pil(path_)
    lum = _LUM.setdefault(path_, float(np.asarray(im.convert('L').resize((64, 36))).mean()))
    if lum > 95: dim = min(0.86, dim + 0.10)
    kenburns(cr, im, t, d, 1.02, 1.08, 0.5, 0.5)
    cr.set_source_rgba(*BG, dim); cr.paint()
    vignette(cr, 0.6)
    return lab


def bg_tag(cr, lab, t):
    if not lab: return
    a = ease(seg(t, 0.3, 0.9)) * 0.9
    font(cr, SANS, 13, True); kw = tw(cr, lab[0], 2.0)
    font(cr, SANS, 13); lw = tw(cr, lab[1], 1.4)
    x = W - 56 - (kw + lw + 44); y = 52
    cr.set_source_rgba(*BG, 0.7 * a); rrect(cr, x - 8, y - 6, kw + lw + 56, 38, 7); cr.fill()
    cr.set_source_rgba(*INK2, a); rrect(cr, x, y, kw + 20, 26, 5); cr.fill()
    font(cr, SANS, 13, True); cr.set_source_rgba(*BG, a); text(cr, lab[0], x + 10, y + 18, 2.0)
    font(cr, SANS, 13); cr.set_source_rgba(*INK2, a); text(cr, lab[1], x + kw + 32, y + 18, 1.4)


ROWS_REAL = [('ARCHIVE', 'Real photographs, most of them from NOAA, with the source on screen.'),
             ('DOCUMENT', 'Real reports: NOAA, the Wisconsin Historical Society, Parks Canada.'),
             ('DATA', 'Real figures and maps, redrawn by us. Nothing in them is invented.'),
             ('ILLUSTRATION', 'Scenes no camera recorded, made with AI, and labelled every time.')]


def card_shot(cr, t, d, kv):
    lab = None
    if kv.get('bg'): lab = bg_layer(cr, t, d, kv['bg'], dim=0.78 if kv.get('rows') else 0.66)
    else: ground(cr); gridlines(cr, 0.035)
    a = ease(seg(t, 0.2, 0.9))
    if kv.get('tags'):
        dy = float(kv.get('dy', 0))   # room for a chapter title above
        font(cr, SANS, 40, True); cr.set_source_rgba(*INK, a); text(cr, "WHAT'S REAL IN THIS FILM", 160, 300 + dy, 4)
        cr.set_source_rgba(*AMB, a); cr.rectangle(160, 330 + dy, 64, 4); cr.fill()
        for i, (k, s) in enumerate(ROWS_REAL):
            b = ease(seg(t, 0.6 + i * 0.7, 1.2 + i * 0.7)); y = 430 + dy + i * 110; dx = (1 - b) * 24
            font(cr, SANS, 18, True); kw = tw(cr, k, 2.6)
            cr.set_source_rgba(*INK, b); rrect(cr, 160 + dx, y - 26, kw + 30, 40, 6); cr.fill()
            cr.set_source_rgba(*BG, b); text(cr, k, 175 + dx, y + 1, 2.6)
            font(cr, SANS, 26); cr.set_source_rgba(*INK, b); text(cr, s, 460 + dx, y + 4)
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, ease(seg(t, 3.4, 4.0)))
        text(cr, 'THE REAL FOOTAGE OF THE LAKE HURON WRECK BELONGS TO INSPIRED PLANET PRODUCTIONS ("ALL TOO CLEAR")', 160, 900 + dy, 1.6)
        if kv.get('qr') == 'corner': qr_corner(cr, t)
        fadeio(cr, t, d); return
    if kv.get('rows'):
        rows = kv['rows'].split('|')
        if kv.get('big'):
            font(cr, SANS, 44, True); cr.set_source_rgba(*INK, a); ctext(cr, kv['big'], W / 2, 290, 3)
        y0 = 450 if kv.get('big') else H / 2 - (len(rows) - 1) * 70
        for k, r in enumerate(rows):
            b = ease(seg(t, 0.5 + k * 0.7, 1.1 + k * 0.7)); y = y0 + k * 130
            hot = r.startswith('*'); r = r.lstrip('*')
            font(cr, MONO, 46 if len(r) < 34 else 36); cr.set_source_rgba(*(AMB if hot else INK), b); ctext(cr, r.replace('>', '  →  '), W / 2, y)
        if kv.get('src'):
            c = ease(seg(t, 0.9, 1.6)); font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, 0.85 * c); ctext(cr, kv['src'], W / 2, H - 110, 1.6)
        tag(cr, kv.get('kind', 'RECORD'), kv.get('src', ''), ease(seg(t, 0.3, 0.9)))
        bg_tag(cr, lab, t); fadeio(cr, t, d); return
    if kv.get('subscribe') or kv.get('like'):
        lab_ = 'SUBSCRIBE' if kv.get('subscribe') else 'LIKE'
        font(cr, SANS, 30, True); cr.set_source_rgba(*INK, a); ctext(cr, kv.get('big', 'TOLD FROM THE REAL RECORDS'), W / 2, H / 2 - 20, 3)
        font(cr, SANS, 22, True); w = tw(cr, lab_, 3)
        cr.set_source_rgba(*AMB, a); rrect(cr, W / 2 - w / 2 - 30, H / 2 + 30, w + 60, 56, 28); cr.fill()
        cr.set_source_rgba(*BG, a); ctext(cr, lab_, W / 2, H / 2 + 67, 3)
        bg_tag(cr, lab, t); fadeio(cr, t, d); return
    card_text(cr, kv, t)
    if kv.get('src'): tag(cr, kv.get('kind', 'RECORD'), kv.get('tagline', kv['src']), ease(seg(t, 0.3, 0.9)))
    bg_tag(cr, lab, t)
    fadeio(cr, t, d)


def quote_shot(cr, t, d, kv):
    lab = bg_layer(cr, t, d, kv['bg'], dim=0.74) if kv.get('bg') else None
    if not lab: ground(cr); gridlines(cr, 0.03)
    a = ease(seg(t, 0.2, 1.0))
    q = kv['text']; size = 64 if len(q) < 40 else 50 if len(q) < 110 else 42 if len(q) < 200 else 36
    font(cr, SERIF, size, italic=True)
    lines = wrap(cr, '“' + q + '”', W - 420)
    y = H / 2 - (len(lines) - 1) * size * 0.62 - 20
    for k, ln in enumerate(lines):
        b = a * ease(seg(t, 0.2 + k * 0.25, 0.9 + k * 0.25))
        cr.set_source_rgba(*INK, b); ctext(cr, ln, W / 2, y); y += size * 1.3
    font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, a * ease(seg(t, 0.9, 1.6)))
    for ln in wrap(cr, kv.get('who', ''), W - 400, 1.6):
        ctext(cr, ln, W / 2, y + 40, 1.6); y += 30
    cr.set_source_rgba(*AMB, a); cr.rectangle(W / 2 - 32, y + 70, 64, 3); cr.fill()
    tag(cr, kv.get('kind', 'RECORD'), kv.get('src', 'QUOTED WORD FOR WORD'), ease(seg(t, 0.3, 0.9)))
    bg_tag(cr, lab, t)
    fadeio(cr, t, d)


# ---------------------------------------------------------------- the investigation's own graphics
NAMES = [('ECLIPSE', 'LAST SEEN 1883'), ('AFRICA', 'LOST 1895'), ('SATURN', 'LOST 1901')]


def list_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.035)
    mode = kv.get('mode', 'list')
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, ease(seg(t, 0.2, 0.8)))
    text(cr, 'SHIPS LOST OFF THAT COAST THAT COULD FIT', 360, 300, 2.6)
    for k, (nm, sub) in enumerate(NAMES):
        b = ease(seg(t, 0.5 + k * 0.6, 1.1 + k * 0.6)); y = 430 + k * 150
        win = mode == 'reveal' and nm == 'AFRICA'
        fade = 0.28 if (mode == 'reveal' and not win and t > 1.6) else 1.0
        font(cr, MONO, 30); cr.set_source_rgba(*INK2, b * fade); text(cr, '%d' % (k + 1), 360, y)
        font(cr, SANS, 64, True); cr.set_source_rgba(*(AMB if win and t > 1.6 else INK), b * fade); text(cr, nm, 430, y, 4)
        font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, b * fade); text(cr, sub, 900, y - 6, 2.2)
        if mode == 'clues' and k == 1:
            pass
    if mode == 'list':
        c = ease(seg(t, 2.6, 3.2)); font(cr, SANS, 24, True); cr.set_source_rgba(*AMB, c)
        text(cr, 'THE NAME THAT WOULD SETTLE IT: UNDER THE MUSSELS', 360, 900, 2.2)
    if mode == 'clues':
        for k, s in enumerate(('CLUE 1: COAL IN THE SILT', 'CLUE 2: A LENGTH OF PERHAPS 45 METRES')):
            c = ease(seg(t, 0.8 + k * 1.0, 1.4 + k * 1.0)); font(cr, SANS, 26, True); cr.set_source_rgba(*AMB, c)
            text(cr, s, 1240, 470 + k * 90, 2.2)
    tag(cr, 'RECORD', 'CANADIAN GEOGRAPHIC, 6 OCTOBER 2023', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def _ship_bar(cr, x, y, L, a, col=INK, h=46, label=None):
    """A simple side profile of a wooden steamer, L pixels long."""
    cr.set_source_rgba(*col, a)
    cr.move_to(x, y); cr.line_to(x + L, y); cr.line_to(x + L - h * 0.5, y + h); cr.line_to(x + h * 0.4, y + h); cr.close_path(); cr.fill()
    cr.rectangle(x + L * 0.70, y - h * 0.7, L * 0.16, h * 0.7); cr.fill()
    cr.rectangle(x + L * 0.79, y - h * 1.6, h * 0.22, h * 0.9); cr.fill()
    if label:
        font(cr, MONO, 34); cr.set_source_rgba(*col, a); ctext(cr, label, x + L / 2, y + h + 64)


def length_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.035)
    mode = kv.get('mode', 'measure'); a = ease(seg(t, 0.2, 0.9))
    px_m = 28.0; x0 = (W - 45 * px_m) / 2
    if mode == 'measure':
        _ship_bar(cr, x0, 470, 45 * px_m, a, INK2)
        b = ease(seg(t, 0.8, 2.0)); cr.set_source_rgba(*AMB, b); cr.set_line_width(3)
        cr.move_to(x0, 620); cr.line_to(x0 + 45 * px_m * b, 620); cr.stroke()
        for xx in (x0, x0 + 45 * px_m * b): cr.move_to(xx, 600); cr.line_to(xx, 640); cr.stroke()
        font(cr, MONO, 52); cr.set_source_rgba(*AMB, ease(seg(t, 1.8, 2.4))); ctext(cr, 'PERHAPS 45 METRES', W / 2, 720)
        font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, ease(seg(t, 2.2, 2.8))); ctext(cr, 'ABOUT 150 FEET, MEASURED THROUGH THE MUSSELS', W / 2, 770, 2)
        tag(cr, 'DIAGRAM', 'CANADIAN GEOGRAPHIC, 2023  ·  NOT TO EXACT SCALE', ease(seg(t, 0.3, 0.9)))
    elif mode == 'puzzle':
        font(cr, SANS, 20, True); cr.set_source_rgba(*INK2, a); text(cr, 'MEASURED THROUGH THE CRUST', x0, 330, 2.2)
        _ship_bar(cr, x0, 380, 45 * px_m, a, INK2); font(cr, MONO, 34); cr.set_source_rgba(*INK2, a); text(cr, '~45 M', x0 + 45 * px_m + 30, 420)
        b = ease(seg(t, 1.0, 1.7))
        font(cr, SANS, 20, True); cr.set_source_rgba(*INK, b); text(cr, 'ONE SHIP ON THE LIST, AS BUILT', x0, 600, 2.2)
        _ship_bar(cr, x0, 650, 41 * px_m, b, INK); font(cr, MONO, 34); cr.set_source_rgba(*INK, b); text(cr, '41 M', x0 + 45 * px_m + 30, 690)
        c = ease(seg(t, 2.0, 2.7)); xg = x0 + 41 * px_m
        cr.set_source_rgba(*AMB, c); cr.set_line_width(3); cr.set_dash([8, 8]); cr.rectangle(xg + 6, 650, 4 * px_m - 12, 46); cr.stroke(); cr.set_dash([])
        font(cr, SANS, 96, True); cr.set_source_rgba(*AMB, c); ctext(cr, '?', xg + 2 * px_m, 860)
        tag(cr, 'DIAGRAM', 'CANADIAN GEOGRAPHIC, 2023  ·  NOT TO EXACT SCALE', ease(seg(t, 0.3, 0.9)))
    else:
        font(cr, SANS, 20, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE AFRICA, 1873: A PASSENGER STEAMER', x0, 360, 2.2)
        _ship_bar(cr, x0, 410, 41 * px_m, a, INK); font(cr, MONO, 34); cr.set_source_rgba(*INK, a); text(cr, '41 M', x0 + 41 * px_m + 30, 450)
        b = ease(seg(t, 1.0, 1.8))
        font(cr, SANS, 20, True); cr.set_source_rgba(*INK2, b); text(cr, 'AFTER THE 1886 FIRE: REBUILT AS A BARGE', x0, 620, 2.2)
        _ship_bar(cr, x0, 670, 41 * px_m, b, INK)
        cr.set_source_rgba(*AMB, b); cr.rectangle(x0 + 41 * px_m - 6, 670, 4 * px_m + 6, 46); cr.fill()
        font(cr, MONO, 34); cr.set_source_rgba(*AMB, b); text(cr, '+4 M', x0 + 45 * px_m + 30, 710)
        c = ease(seg(t, 2.2, 3.0)); font(cr, MONO, 64); cr.set_source_rgba(*AMB, c); ctext(cr, '41 + 4 = 45 METRES', W / 2, 880)
        tag(cr, 'DIAGRAM', 'CANADIAN GEOGRAPHIC, FROM 1880s AND 1890s RECORDS  ·  NOT TO EXACT SCALE', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def switch_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.035)
    a = ease(seg(t, 0.2, 0.9))
    font(cr, SANS, 30, True); cr.set_source_rgba(*INK, a); ctext(cr, 'MUSSELS IN LAKE MICHIGAN', W / 2, 250, 3)
    bars = [('2000', 98, 'ZEBRA MUSSELS: MORE THAN 98%', INK), ('2005', 97.7, 'QUAGGA MUSSELS: 97.7%', AMB)]
    for k, (yr, pct, lab, col) in enumerate(bars):
        b = ease(seg(t, 0.6 + k * 1.4, 1.6 + k * 1.4)); y = 420 + k * 230; L = 1200
        font(cr, MONO, 44); cr.set_source_rgba(*INK2, b); text(cr, yr, 200, y + 44)
        cr.set_source_rgba(*DIM, b); cr.rectangle(400, y, L, 64); cr.fill()
        cr.set_source_rgba(*col, b); cr.rectangle(400, y, L * pct / 100 * b, 64); cr.fill()
        font(cr, SANS, 24, True); cr.set_source_rgba(*col, b); text(cr, lab, 400, y + 112, 2)
    tag(cr, 'DATA', 'ASSOCIATED PRESS, 2023, CITING UC RIVERSIDE\'S CENTER FOR INVASIVE SPECIES RESEARCH', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def clarity_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.035)
    a = ease(seg(t, 0.2, 0.9))
    top, px_ft = 260, 10.0
    cr.set_source_rgba(*INK2, 0.5 * a); cr.set_line_width(2); cr.move_to(300, top); cr.line_to(W - 300, top); cr.stroke()
    font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE SURFACE', 300, top - 20, 2)
    for ft in range(0, 71, 10):
        y = top + ft * px_ft; font(cr, MONO, 20); cr.set_source_rgba(*INK2, 0.7 * a); text(cr, '%d FT' % ft, 200, y + 7)
        cr.set_source_rgba(*INK2, 0.12 * a); cr.move_to(300, y); cr.line_to(W - 300, y); cr.stroke()
    cols = [('LATE 1980s', 20, 'ABOUT 20 FEET', INK, 0.6), ('BY 2010', 60, 'ABOUT THREE TIMES AS FAR', AMB, 2.2)]
    for k, (lab, ft, sub, col, st) in enumerate(cols):
        b = ease(seg(t, st, st + 1.2)); x = 640 + k * 520
        g = cairo.LinearGradient(0, top, 0, top + ft * px_ft * b)
        g.add_color_stop_rgba(0, *col, 0.55 * b); g.add_color_stop_rgba(1, *col, 0.08 * b)
        cr.set_source(g); cr.rectangle(x, top, 260, ft * px_ft * b); cr.fill()
        font(cr, SANS, 24, True); cr.set_source_rgba(*col, b); ctext(cr, lab, x + 130, top + ft * px_ft * b + 46, 2)
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, b); ctext(cr, sub, x + 130, top + ft * px_ft * b + 78, 1.6)
    tag(cr, 'DATA', 'LAKE MICHIGAN, AVERAGE DEPTH YOU CAN SEE  ·  PBS NEWSHOUR 2018; NOAA SCIENTIST, 2011  ·  ROUNDED', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def calcium_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.035)
    a = ease(seg(t, 0.2, 0.9)); x0, x1, y = 260, W - 260, 560
    s = (x1 - x0) / 40.0
    font(cr, SANS, 30, True); cr.set_source_rgba(*INK, a); ctext(cr, 'CALCIUM IN THE WATER  ·  MILLIGRAMS PER LITRE', W / 2, 300, 2.4)
    cr.set_source_rgba(*DIM, a); rrect(cr, x0, y - 22, x1 - x0, 44, 22); cr.fill()
    for v_ in range(0, 41, 10):
        font(cr, MONO, 22); cr.set_source_rgba(*INK2, a); ctext(cr, str(v_), x0 + v_ * s, y + 70)
    b = ease(seg(t, 0.8, 1.6))
    cr.set_source_rgba(*INK2, 0.35 * b); cr.rectangle(x0 + 20 * s, y - 22, 2 * s, 44); cr.fill()
    font(cr, SANS, 20, True); cr.set_source_rgba(*INK, b); ctext(cr, 'MUSSELS STRUGGLE BELOW ABOUT 20', x0 + 21 * s, y - 50, 1.8)
    c = ease(seg(t, 2.0, 2.8)); xs = x0 + 12 * s
    cr.set_source_rgba(*AMB, c); cr.arc(xs, y, 20, 0, 2 * math.pi); cr.fill()
    font(cr, SANS, 26, True); cr.set_source_rgba(*AMB, c); ctext(cr, 'LAKE SUPERIOR: ABOUT 12', xs, y + 140, 2)
    font(cr, SANS, 17, True); cr.set_source_rgba(*INK2, c); ctext(cr, 'AVERAGE, AS REPORTED BY BRIDGE MICHIGAN', xs, y + 176, 1.6)
    tag(cr, 'DATA', 'BRIDGE MICHIGAN, 2025; USGS STUDY, 2021 (ABOUT 22)  ·  ONLY SUPERIOR\'S FIGURE IS SHOWN', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- the Atlas QR code and the end card
_QR = {}


def qr_matrix():
    import segno
    if 'm' not in _QR:
        q = segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m')
        _QR['m'] = [[bool(c) for c in row] for row in q.matrix]
    return _QR['m']


def draw_qr(cr, x0, y0, size, a):
    m = qr_matrix(); quiet = 4; cell = size / (len(m) + 2 * quiet)
    cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill()
    cr.set_source_rgba(0, 0, 0, a)
    for r, row in enumerate(m):
        for c, on in enumerate(row):
            if on: cr.rectangle(x0 + (c + quiet) * cell, y0 + (r + quiet) * cell, cell + 0.4, cell + 0.4)
    cr.fill()


QR_CORNER = (1.0, 12.0)


def qr_corner(cr, t):
    a = ease(seg(t, QR_CORNER[0], QR_CORNER[0] + 0.6)) * (1 - ease(seg(t, QR_CORNER[1] - 0.6, QR_CORNER[1])))
    if a <= 0: return
    size = 340; x0 = W - 60 - size; y0 = 44
    draw_qr(cr, x0, y0, size, a)
    xr = x0 - 32

    def rtext(s_, y, ls):
        text(cr, s_, xr - tw(cr, s_, ls), y, ls)
    font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, a); rtext('THE SHIPWRECK ATLAS', y0 + 120, 2.2)
    font(cr, SANS, 36, True); cr.set_source_rgba(*INK, a); rtext('50 WRECKS', y0 + 170, 3)
    cr.set_source_rgba(*AMB, a); cr.rectangle(xr - 64, y0 + 194, 64, 4); cr.fill()
    font(cr, SANS, 14, True); cr.set_source_rgba(*INK2, a)
    rtext('SCAN THE CODE,', y0 + 236, 1.8); rtext('OR SEE THE DESCRIPTION', y0 + 260, 1.8)


def qr_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.03)
    size = 580; x0, y0 = W - 160 - size, H / 2 - size / 2
    a = ease(seg(t, 0.3, 0.9))
    draw_qr(cr, x0, y0, size, a)
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE GREAT LAKES SHIPWRECK ATLAS', 200, 380, 2.4)
    font(cr, SANS, 76, True); cr.set_source_rgba(*INK, a); text(cr, '50 WRECKS', 200, 480, 4)
    font(cr, SANS, 30, True); cr.set_source_rgba(*INK, a); text(cr, 'A WALL MAP AND GUIDE', 200, 540, 3)
    cr.set_source_rgba(*AMB, a); cr.rectangle(200, 580, 64, 4); cr.fill()
    font(cr, SANS, 20, True); cr.set_source_rgba(*INK2, a * ease(seg(t, 0.8, 1.4)))
    text(cr, 'SCAN THE CODE, OR FIND THE LINK IN THE DESCRIPTION', 200, 640, 1.8)
    fadeio(cr, t, d)


def end_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.03)
    a = ease(seg(t, 0.4, 1.2))
    bw, bh = 760, 428; bx, by = W - 160 - bw, H / 2 - bh / 2 + 20
    cr.set_source_rgba(*INK2, 0.5 * a); cr.set_line_width(2); rrect(cr, bx, by, bw, bh, 8); cr.stroke()
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a); text(cr, 'NOVEMBER 1958', 160, 400, 2.4)
    font(cr, SANS, 54, True); cr.set_source_rgba(*INK, a); text(cr, 'ONE WRECK', 160, 480, 3); text(cr, 'ON THE', 160, 548, 3); text(cr, 'LIST', 160, 616, 3)
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE CARL D. BRADLEY, LAKE MICHIGAN', 160, 680, 1.8)
    cr.set_source_rgba(*AMB, a); cr.rectangle(160, 710, 64, 4); cr.fill()



# ---------------------------------------------------------------- real NOAA footage (silent) and archive photos
# NOAA ONMS "Earth is Blue" video wk273 (Feb 2020): NOAA staff footage, public domain. Its soundtrack is licensed music
# and is never used. Captions and the logo are burned in, so only clean moments are used, or crops that leave them out:
# FULL excludes the logo (x >= 1093); UR excludes lower-left captions (y >= 447); LM excludes upper-left captions (y < 240).
NV = os.path.join(V14, 'footage', 'noaa-video', 'wk273-tbnms-invasive-mussels.mp4')
FULL, UR, LM = (0, 36, 1080, 606), (560, 36, 720, 404), (380, 246, 700, 394)   # even sizes (yuv420)
NOAAV = {
    'overhang': (41.0, 43.8, FULL), 'beam': (52.6, 54.8, FULL), 'pillar': (62.8, 64.8, FULL), 'diverdark': (104.8, 106.8, FULL),
    'overhangfish': (45.0, 51.0, UR), 'beamlight': (55.2, 59.8, LM), 'pillar2': (65.2, 68.6, LM), 'diver': (97.2, 103.4, UR),
    'diver2': (9.0, 14.4, UR), 'deck': (25.2, 30.8, LM), 'wall': (80.4, 86.4, LM), 'carpet': (87.6, 93.8, UR),
    'divers': (1.6, 7.9, (360, 36, 720, 404)), 'deck2': (25.4, 30.6, (600, 36, 680, 382)),   # clear of NOAA's captions and logo
}
_NVC = {}


def nv_frames(key):
    if key not in _NVC:
        _NVC.clear()
        t0, t1, (x, y, w, h) = NOAAV[key]
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', NV, '-an', '-vf', 'crop=%d:%d:%d:%d' % (w, h, x, y),
                              '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, stdin=subprocess.DEVNULL).stdout
        _NVC[key] = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return _NVC[key]


def footage_shot(cr, t, d, kv):
    fr = nv_frames(kv['file'])
    k = min(len(fr) - 1, int((t / max(d, 0.01)) * (len(fr) - 1)))
    im = Image.fromarray(fr[k])
    z0, z1 = (float(x) for x in kv.get('z', '1.0>1.04').split('>'))
    kenburns(cr, im, t, d, z0, z1, 0.5, 0.5)
    vignette(cr, 0.45)
    if kv.get('note'): note(cr, kv['note'], ease(seg(t, 0.8, 1.4)))
    tag(cr, 'ARCHIVE', kv.get('line', 'REAL FOOTAGE: NOAA, THUNDER BAY NATIONAL MARINE SANCTUARY, LAKE HURON  ·  PUBLIC DOMAIN  ·  NOT THE WRECK IN THIS STORY'),
        ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# Library of Congress photos (no known restrictions; published before 1929). crop: fractions of the scan (borders and
# etched captions removed). line: what the tag says, including what the picture is NOT.
LOC = {
    'ashtabula-harbor-1900': ((0.05, 0.05, 0.95, 0.86), 'ASHTABULA HARBOUR, OHIO, ABOUT 1900  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
    'kingston-1900': ((0.05, 0.12, 0.95, 0.85), 'KINGSTON, ONTARIO, ABOUT 1900  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
    'lumber-barge-1900': ((0.05, 0.10, 0.95, 0.86), 'A LUMBER BARGE IN MICHIGAN, ABOUT 1900 (NOT THE AFRICA)  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
    'marquette-coal-docks-1900': ((0.06, 0.10, 0.94, 0.86), 'THE HARBOUR AT MARQUETTE, MICHIGAN, ABOUT 1900  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
    'marquette-steamer-coal-1905': ((0.06, 0.06, 0.93, 0.90), 'A STEAMER UNLOADING COAL, MARQUETTE, 1905  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
    'escanaba-coal-docks-1898': ((0.05, 0.08, 0.95, 0.88), 'COAL DOCKS, ESCANABA, MICHIGAN, 1898  ·  DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'),
    'chicago-fire-1871-plate2': ((0.07, 0.14, 0.92, 0.94), 'CHICAGO AFTER THE FIRE, OCTOBER 1871  ·  LIBRARY OF CONGRESS'),
    'lighthouse-harbor-point-1900': ((0.04, 0.06, 0.96, 0.86), 'A LAKE MICHIGAN LIGHTHOUSE, ABOUT 1900 (HARBOR POINT, NOT GREEN ISLAND)  ·  LIBRARY OF CONGRESS'),
    'leaving-owen-sound-1906': ((0.10, 0.08, 0.47, 0.78), 'LEAVING OWEN SOUND, 1906  ·  STEREOGRAPH, H. C. WHITE CO.  ·  LIBRARY OF CONGRESS'),
    'lake-huron-freighters-1906': ((0.10, 0.08, 0.47, 0.78), 'CROSSING LAKE HURON, 1906  ·  STEREOGRAPH, H. C. WHITE CO.  ·  LIBRARY OF CONGRESS'),
}


def loc_shot(cr, t, d, kv):
    ground(cr)
    name = kv['file']; (a, b, c, e), line = LOC[name]
    im = pil(os.path.join(V14, 'footage', 'loc', name + '.jpg'))
    key = name + '#crop'
    if key not in _IMG: _IMG[key] = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(e * im.height)))
    z0, z1 = (float(x) for x in kv.get('z', '1.0>1.08').split('>'))
    kenburns(cr, _IMG[key], t, d, z0, z1, float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)))
    vignette(cr, 0.5)
    if kv.get('note'): note(cr, kv['note'], ease(seg(t, 0.8, 1.4)))
    tag(cr, 'ARCHIVE', line, ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)

# ---------------------------------------------------------------- registry
def _register(gid, kind, kv):
    def fn(cr, t, d, kind=kind, kv=kv, gid=gid):
        f = {'flow': flow_shot, 'noaa': noaa_shot, 'map': map_shot, 'card': card_shot, 'quote': quote_shot,
             'list': list_shot, 'length': length_shot, 'switch': switch_shot, 'clarity': clarity_shot,
             'calcium': calcium_shot, 'qr': qr_shot, 'end': end_shot, 'footage': footage_shot, 'loc': loc_shot}.get(kind)
        if f is None: pending(cr, kind.upper())
        else: f(cr, t, d, kv)
    G[gid] = fn


def load_plan():
    p = os.path.join(V14, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V14, 'shots-untimed.json')
    if not os.path.exists(p): return
    for s in json.load(open(p)):
        if s.get('kind') == 'G':
            kind, kv = spec(s['desc'])
            _register(s['gid'], kind, kv)


load_plan()
