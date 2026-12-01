"""Every graphic in video 7 (the Cedarville), keyed by its G number in video-07/edit-plan.json.
Selected by render.py when GFX_SET=video7.

Built from the case-file blocks of videos 3 to 6 with its own look: fog greys and grey-green water, fog-lamp amber
for the Cedarville and her side of the case, red for the Norwegian ship and for what went wrong, green for what the
record shows. Maps of the Straits use the full-resolution coastline. The collision point and the beach she ran for
are approximate and say so; the wreck is at the preserve's published position. The court and Coast Guard findings
are quoted only where the words were found quoted in the sources (scripts/07-cedarville.md); everything else is
paraphrased. The bottom of the frame stays clear for the captions.
"""
import math, os, json, re
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance
from style import *
import maps
from maps import View, LAKES, ISLANDS, basemap, _poly, _load, GREAT_LAKES
import video3 as v3

G = {}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
V7 = os.path.join(ROOT, 'video-07')

OR = (1.0, 0.63, 0.22)          # fog-lamp amber: the Cedarville
CY = (0.74, 0.86, 0.88)         # fog grey-teal: labels, water
WH = (0.95, 0.94, 0.91)
GR = (0.72, 0.77, 0.79)
RD = (1.0, 0.36, 0.30)          # the Norwegian ship, what went wrong
GN = (0.50, 0.88, 0.64)         # what the record shows
NV = (0.03, 0.05, 0.07)
LIME = (0.80, 0.79, 0.74)       # limestone

_swap = {v3.OR: OR, v3.CY: CY}
v3.OR, v3.CY, v3.WH, v3.GR = OR, CY, WH, GR
for _f in list(vars(v3).values()):
    if callable(_f) and getattr(_f, '__module__', '') == 'video3' and getattr(_f, '__defaults__', None):
        _f.__defaults__ = tuple(_swap.get(x, x) if isinstance(x, tuple) else x for x in _f.__defaults__)
v3.hud.__defaults__ = ('FILE 07 · CEDARVILLE', None, 1.0)
HEAD, MONO, BODY = v3.HEAD, v3.MONO, v3.BODY


# ---------------------------------------------------------------- the picture behind each graphic
def _prev_images():
    p = os.path.join(V7, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V7, 'shots-untimed.json')
    try:
        plan = json.load(open(p))
    except Exception:
        return {}
    out, prev = {}, ('video-07', 1)
    for s in plan:
        if s['kind'] == 'G': out[s['gid']] = prev
        elif re.match(r'V\d$', s['kind']): prev = ('video-%02d' % int(s['kind'][1]), s['img'])
        elif s.get('img'): prev = ('video-07', s['img'])
    return out


BACK = _prev_images()
BACK.update({'G69': ('video-07', 57)})
try:
    _TT = json.load(open(os.path.join(V7, 'gfx-times.json')))      # when key words land inside a graphic (from the voice)
except Exception:
    _TT = {}


def TT(gid, i, default):
    v = _TT.get(gid)
    return max(0.15, v[i]) if v and i < len(v) and v[i] > 0 else default


_SURF = {}


def _src(folder, n):
    return os.path.join(ROOT, folder, 'images', '%03d.jpg' % n)


def _bg(folder, n, blur, dark):
    d = os.path.join(V7, 'build', 'bg'); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'v7-%s-%03d-%d-%d.png' % (folder[-2:], n, blur, int(dark * 100)))
    if not os.path.exists(out):
        src = os.path.join(ROOT, folder)
        cf = os.path.join(src, 'images', 'crops.json')
        crops = json.load(open(cf)) if os.path.exists(cf) else {}
        im = Image.open(_src(folder, n)).convert('RGB')
        if '%03d' % n in crops: im = im.crop(tuple(crops['%03d' % n]))
        w, h = im.size
        if w / h > 16 / 9: nw = int(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else: nh = int(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        im = im.resize((2112, 1188), Image.LANCZOS)
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
        im = ImageEnhance.Brightness(im).enhance(dark)
        a = np.asarray(im, np.float32) * np.array([0.97, 1.0, 1.02])
        tmp = out + '.%d.tmp.png' % os.getpid()
        Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(tmp)
        os.replace(tmp, out)
    return out


def backdrop(cr, gid, t, d, blur=14, dark=0.56, n=None):
    folder, img = ('video-07', n) if n else BACK.get(gid, ('video-07', 1))
    if not os.path.exists(_src(folder, img)):         # pictures not made yet: a plain fog-grey ground
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.12, 0.15, 0.17); g.add_color_stop_rgb(1, 0.03, 0.05, 0.06)
        cr.set_source(g); cr.paint()
    else:
        key = (folder, img, blur, dark)
        if key not in _SURF: _SURF[key] = cairo.ImageSurface.create_from_png(_bg(folder, img, blur, dark))
        s = _SURF[key]
        z = 1.0 + 0.05 * (t / max(d, 0.1))
        cr.save(); cr.translate(W / 2, H / 2); cr.scale(z * W / 2112, z * H / 1188)
        cr.translate(-2112 / 2, -1188 / 2); cr.set_source_surface(s, 0, 0); cr.paint(); cr.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 100, W / 2, H / 2, W * 0.7)
    g.add_color_stop_rgba(0, 0.02, 0.03, 0.04, 0.34); g.add_color_stop_rgba(0.6, 0.02, 0.03, 0.04, 0.22)
    g.add_color_stop_rgba(1, 0.02, 0.03, 0.04, 0.58)
    cr.set_source(g); cr.paint()


v3.backdrop = backdrop
from video3 import (hud, head, mono, body, bar, box, stamp, count, sonar, cursor, bell, thumb, sub_button,
                    comment_box, card_quote, card_lines)


def reg(gid):
    def deco(fn):
        G[gid] = fn; return fn
    return deco


def tag(cr, s, x, y, col, a, size=22, align='left'):
    if a <= 0: return
    font(cr, MONO, size, bold=True); w = text_width(cr, s, 2)
    if align == 'right': x -= w
    elif align == 'center': x -= w / 2
    box(cr, x - 12, y - size - 6, w + 24, size + 20, 6, fill=(0.02, 0.04, 0.05), fa=0.85 * a)
    text(cr, s, x, y, col, a, tracking=2)


def tick(cr, x, y, s, col, a, ok=True):
    """A drawn tick or cross (the fonts have no reliable glyphs for them)."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgba(*col, a); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if ok: cr.move_to(-22, 2); cr.line_to(-6, 18); cr.line_to(24, -20)
    else: cr.move_to(-18, -18); cr.line_to(18, 18); cr.move_to(18, -18); cr.line_to(-18, 18)
    cr.stroke(); cr.restore()


def fog(cr, a=0.5, y0=0, y1=H, seed=7):
    """Soft drifting fog bands over a graphic."""
    rng = np.random.default_rng(seed)
    for k in range(7):
        y = y0 + (y1 - y0) * rng.random(); r = 260 + 300 * rng.random(); x = W * rng.random()
        g = cairo.RadialGradient(x, y, 10, x, y, r)
        g.add_color_stop_rgba(0, 0.82, 0.86, 0.87, 0.16 * a); g.add_color_stop_rgba(1, 0.82, 0.86, 0.87, 0)
        cr.set_source(g); cr.paint()


# ---------------------------------------------------------------- the Straits, full resolution
def _near(a, la0=45.55, la1=46.05, lo0=-85.2, lo1=-84.25):
    return ((a[:, 1] > la0) & (a[:, 1] < la1) & (a[:, 0] > lo0) & (a[:, 0] < lo1)).any()


_FULL = _load('gshhs', 'f')
S_LAKES = [a for lvl, a in _FULL if lvl == 2 and len(a) > 40 and _near(a)]
S_ISL = [a for lvl, a in _FULL if lvl == 3 and _near(a)]
del _FULL

PT = {
    'bridge_s': (45.788, -84.7275), 'bridge_n': (45.8535, -84.7255), 'tower_s': (45.8106, -84.7273),
    'collision': (45.8130, -84.7070),          # approximate: "1 mile east of the Mackinac Bridge"
    'wreck': (45.7873, -84.6708),              # Straits of Mackinac Shipwreck Preserve (bow buoy)
    'beach': (45.7575, -84.6636),              # approximate: a beach 4.3 miles from the collision, 2 miles past the wreck
    'mackinaw': (45.7775, -84.7275), 'stignace': (45.866, -84.727),
    'rogers': (45.4214, -83.8183), 'gary': (41.5934, -87.3464),
}
STRAITS = View(45.797, -84.69, 6200)       # the bridge, the water east of it and the south shore
WIDE_S = View(45.80, -84.72, 3600)
MICH = View(44.4, -85.6, 150)              # Michigan's two peninsulas
ROUTE = View(43.6, -85.6, 118)             # Rogers City to Gary


def grid_s(cr, v, a=0.14):
    cr.set_line_width(1); cr.set_source_rgba(*CY, a)
    for lat in np.arange(45.60, 46.05, 0.02 if v.scale > 5000 else 0.05):
        _, y = v.xy(lat, -84.7); cr.move_to(0, y); cr.line_to(W, y); cr.stroke()
    for lon in np.arange(-85.2, -84.2, 0.04 if v.scale > 5000 else 0.1):
        x, _ = v.xy(45.8, lon); cr.move_to(x, 0); cr.line_to(x, H); cr.stroke()


def straits(cr, v, t, label='FILE 07 · STRAITS OF MACKINAC', names=True):
    cr.set_source_rgb(*LAND); cr.paint()
    for a in S_LAKES:
        _poly(cr, v.pts(a)); cr.set_source_rgb(*WATER); cr.fill()
    for a in S_ISL:
        _poly(cr, v.pts(a)); cr.set_source_rgb(*LAND); cr.fill()
    cr.set_line_width(1.8); cr.set_source_rgba(*COAST, 0.8)
    for a in S_LAKES + S_ISL:
        _poly(cr, v.pts(a)); cr.stroke()
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0.02, 0.03, 0.55)
    cr.set_source(g); cr.paint()
    grid_s(cr, v)
    if names:
        font(cr, MONO, 22)
        for s, (la, lo) in (('ST. IGNACE', (45.872, -84.745)), ('MACKINAW CITY', (45.768, -84.745)),
                            ('MACKINAC ISLAND', (45.885, -84.625)), ('LAKE MICHIGAN', (45.815, -84.86)),
                            ('LAKE HURON', (45.835, -84.55)), ('BOIS BLANC ISLAND', (45.775, -84.50))):
            x, y = v.xy(la, lo)
            if 80 < x < W - 80 and 80 < y < H - 200:
                text(cr, s, x, y, WH if 'LAKE' not in s else CY, 0.7, 'center', tracking=4)
    hud(cr, t, label, None)


def bridge(cr, v, t, start=0.0, label=True, a=1.0):
    k = ramp(t, start, 0.6) * a
    if k <= 0: return
    x0, y0 = v.xy(*PT['bridge_s']); x1, y1 = v.xy(*PT['bridge_n'])
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(0, 0, 0, 0.5 * k); cr.set_line_width(11); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
    cr.set_source_rgba(*WH, k); cr.set_line_width(6); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
    for f in (0.34, 0.50):
        circle(cr, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, 9, CY, k)
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    if label:
        font(cr, MONO, 22, bold=True)
        text(cr, 'MACKINAC BRIDGE', x1 - 20, y1 + 50, WH, 0.9 * k, 'right', tracking=3)


def pin(cr, v, key, t, start, lab, col=OR, dx=24, dy=-14, align='left', ring=True, sub=None, size=34):
    a = ramp(t, start, 0.4)
    if a <= 0: return
    x, y = v.xy(*PT[key]) if isinstance(key, str) else v.xy(*key)
    if ring: sonar(cr, x, y, t - start, col, a=a, rmax=90)
    else: circle(cr, x, y, 9, col, a); circle(cr, x, y, 17, col, 0.45 * a, fill=False, width=2)
    font(cr, HEAD, size)
    xx = x + dx if align == 'left' else x - dx
    text(cr, lab, xx, y + dy, col, a, align)
    if sub: tag(cr, sub, xx + (2 if align == 'left' else -2), y + dy + 42, WH, a, 20, align)


def dash_path(cr, pts, t, start, dur, col, width=5, a=1.0, head_=True, dashes=(18, 12)):
    k = ease_in_out(ramp(t, start, dur))
    if k <= 0: return
    L = [0.0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    goal = L[-1] * k
    cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_dash(list(dashes)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(*pts[0]); end = pts[0]; ang = 0
    for i in range(1, len(pts)):
        if L[i] <= goal:
            cr.line_to(*pts[i]); end = pts[i]
            ang = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        else:
            f = (goal - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            end = (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f)
            ang = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
            cr.line_to(*end); break
    cr.stroke(); cr.set_dash([])
    if head_:
        cr.save(); cr.translate(*end); cr.rotate(ang)
        cr.move_to(4, 0); cr.line_to(-18, -11); cr.line_to(-18, 11); cr.close_path()
        cr.set_source_rgba(*col, a); cr.fill(); cr.restore()


def ship_icon(cr, x, y, ang, L, col, a=1.0, label=None, lab_dy=-34):
    """A ship seen from above, bow pointing along ang (radians)."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    w = L * 0.16
    cr.move_to(L / 2, 0); cr.curve_to(L / 2 - L * 0.12, -w, L / 2 - L * 0.2, -w, L / 2 - L * 0.3, -w)
    cr.line_to(-L / 2, -w); cr.line_to(-L / 2, w); cr.line_to(L / 2 - L * 0.3, w)
    cr.curve_to(L / 2 - L * 0.2, w, L / 2 - L * 0.12, w, L / 2, 0); cr.close_path()
    cr.set_source_rgba(0.03, 0.05, 0.06, 0.85 * a); cr.fill_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(3); cr.stroke()
    cr.restore()
    if label:
        tag(cr, label, x, y + lab_dy, col, a, 22, 'center')


def miles_tag(cr, p0, p1, s, a, col=WH, off=(0, -30)):
    if a <= 0: return
    cr.set_source_rgba(*col, 0.8 * a); cr.set_line_width(2); cr.set_dash([6, 6])
    cr.move_to(*p0); cr.line_to(*p1); cr.stroke(); cr.set_dash([])
    for p in (p0, p1): circle(cr, p[0], p[1], 5, col, a)
    tag(cr, s, (p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], col, a, 24, 'center')


# ---------------------------------------------------------------- the Cedarville in side view
def laker_side(cr, x0, x1, deck, keel, a=1.0, color=(0.30, 0.32, 0.34), hatches=18, cargo=0.0, flood=None, hole=None,
               numbers=False):
    """The Cedarville side on, bow on the right: grey hull, forward cabins and pilothouse, unloading boom along the
    deck, aft deckhouse and funnel. cargo: limestone fill of the holds (0-1). flood: (first hatch, last hatch, level 0-1)
    water in the holds. hole: (hatch a, hatch b) where the hull was holed."""
    L = x1 - x0; hd = keel - deck
    hx0, hx1 = x0 + L * 0.17, x1 - L * 0.14
    step = (hx1 - hx0) / hatches

    def hx(k):                      # left edge of hatch k, counted from the bow (1 = nearest the bow)
        return hx1 - k * step

    # hull
    cr.move_to(x0 + 22, deck); cr.line_to(x1 - 30, deck - 5); cr.line_to(x1 + 8, deck - 14); cr.line_to(x1 - 24, keel)
    cr.line_to(x0 + 30, keel); cr.curve_to(x0 + 6, keel - 6, x0, deck + 22, x0 + 22, deck); cr.close_path()
    cr.set_source_rgba(*color, a); cr.fill_preserve()
    cr.set_source_rgba(*CY, 0.5 * a); cr.set_line_width(2); cr.stroke()
    if cargo > 0 or flood:
        cr.save()
        cr.rectangle(hx1 - hatches * step, deck + 8, hatches * step, hd - 16); cr.clip()
        if cargo > 0:
            top = keel - 8 - (hd - 20) * cargo
            cr.set_source_rgba(*LIME, 0.95 * a); cr.rectangle(hx1 - hatches * step, top, hatches * step, keel - top); cr.fill()
            rng = np.random.default_rng(3)
            for _ in range(160):
                px = hx1 - hatches * step + hatches * step * rng.random(); py = top + (keel - top) * rng.random()
                circle(cr, px, py, 2 + 3 * rng.random(), (0.62, 0.61, 0.57), 0.8 * a)
        if flood:
            f0, f1, lev = flood
            if lev > 0:
                xa, xb = hx(f1), hx(f0 - 1)
                top = keel - 8 - (hd - 16) * lev
                cr.set_source_rgba(0.20, 0.55, 0.70, 0.85 * a); cr.rectangle(xa, top, xb - xa, keel - top); cr.fill()
        cr.restore()
        cr.set_source_rgba(*CY, 0.35 * a); cr.set_line_width(1.5)
        for k in range(1, hatches):
            x = hx(k); cr.move_to(x, deck + 8); cr.line_to(x, keel - 8); cr.stroke()
    # boot top
    cr.set_source_rgba(0.36, 0.14, 0.12, a); cr.rectangle(x0 + 20, keel - hd * 0.16, L - 50, hd * 0.12); cr.fill()
    # forward cabins and pilothouse
    cr.set_source_rgba(0.93, 0.92, 0.88, a)
    cr.rectangle(x1 - L * 0.095, deck - hd * 0.55, L * 0.07, hd * 0.55); cr.fill()
    cr.rectangle(x1 - L * 0.085, deck - hd * 0.95, L * 0.05, hd * 0.42); cr.fill()
    cr.set_source_rgba(0.25, 0.32, 0.36, a)
    for k in range(4): cr.rectangle(x1 - L * 0.082 + k * L * 0.012, deck - hd * 0.88, L * 0.008, hd * 0.16); cr.fill()
    # aft deckhouse and funnel
    cr.set_source_rgba(0.93, 0.92, 0.88, a); cr.rectangle(x0 + L * 0.03, deck - hd * 0.62, L * 0.12, hd * 0.62); cr.fill()
    cr.set_source_rgba(0.12, 0.12, 0.13, a); cr.rectangle(x0 + L * 0.07, deck - hd * 1.45, L * 0.032, hd * 0.85); cr.fill()
    cr.set_source_rgba(0.58, 0.20, 0.16, a); cr.rectangle(x0 + L * 0.07, deck - hd * 1.20, L * 0.032, hd * 0.14); cr.fill()
    # hatch covers and the unloading boom lying along the deck
    cr.set_source_rgba(0.52, 0.54, 0.55, a)
    for k in range(1, hatches + 1): cr.rectangle(hx(k) + step * 0.15, deck - 5, step * 0.7, 5); cr.fill()
    cr.set_source_rgba(0.70, 0.70, 0.66, a); cr.set_line_width(7)
    cr.move_to(x0 + L * 0.16, deck - hd * 0.30); cr.line_to(x0 + L * 0.60, deck - hd * 0.18); cr.stroke()
    cr.set_line_width(3); cr.move_to(x0 + L * 0.16, deck - hd * 0.30); cr.line_to(x0 + L * 0.155, deck - hd * 1.0); cr.stroke()
    if numbers:
        font(cr, MONO, 18, bold=True)
        for k in range(1, hatches + 1):
            text(cr, str(k), hx(k) + step / 2, deck - 16, WH if k not in (7, 8) else OR, 0.75 * a, 'center')
    if hole:
        ha, hb = hole
        xa, xb = hx(hb) + step * 0.6, hx(ha) + step * 0.4
        y = deck + hd * 0.55
        cr.move_to(xa, y - 20)
        for k in range(9):
            f = k / 8; cr.line_to(xa + (xb - xa) * f, y + (-26 if k % 2 else 30) * (0.6 + 0.4 * math.sin(k * 1.7)))
        cr.close_path(); cr.set_source_rgba(0.01, 0.01, 0.01, a); cr.fill_preserve()
        cr.set_source_rgba(*RD, a); cr.set_line_width(3); cr.stroke()
    return hx


# ---------------------------------------------------------------- card layouts
def big_number(cr, gid, t, d, num, label, sub=None, kicker=None, color=OR, suffix='', prefix=''):
    backdrop(cr, gid, t, d); hud(cr, t)
    if kicker: mono(cr, kicker, W / 2, 330, 32, CY, align='center', t=t, start=0.0, bold=True)
    v = count(t, 0.05, min(1.0, d * 0.4), num)
    font(cr, HEAD, 280); text(cr, prefix + '{:,}'.format(v) + suffix, W / 2, 590, color, ramp(t, 0, 0.25), 'center', tracking=-3)
    mono(cr, label, W / 2, 685, 40, WH, align='center', t=t, start=0.35, bold=True, cps=60)
    if sub: body(cr, sub, W / 2, 752, 34, GR, align='center', t=t, start=0.7)


def title_card(cr, gid, t, d, kicker, title, line=None, size=150, dark=0.42, color=WH, y=560, line_col=OR):
    backdrop(cr, gid, t, d, dark=dark); hud(cr, t)
    mono(cr, kicker, W / 2, y - 160, 32, CY, align='center', t=t, start=0.0, bold=True, cps=60)
    head(cr, title, W / 2, y, size, color, align='center', t=t, start=0.1)
    bar(cr, W / 2 - 260, y + 45, 520, t, 0.35, color=OR)
    if line: mono(cr, line, W / 2, y + 120, 32, line_col, align='center', t=t, start=0.5, bold=True, cps=60)


def cards(cr, t, items, starts, cols=None, y=430, w=440, h=250, face_down=None, size=None, subs=None):
    n = len(items); gap = 44
    x0 = W / 2 - (n * w + (n - 1) * gap) / 2
    for i, (word, st) in enumerate(zip(items, starts)):
        k = ramp(t, st, 0.35)
        if k <= 0: continue
        col = (cols[i] if cols else CY)
        x = x0 + i * (w + gap); yy = y + 40 * (1 - ease_out(k))
        flip = 1.0 if face_down is None else ramp(t, face_down[i], 0.35)
        sx = abs(math.cos(math.pi * (1 - flip))) if face_down is not None else 1.0
        cr.save(); cr.translate(x + w / 2, yy + h / 2); cr.scale(max(0.02, sx), 1); cr.translate(-(x + w / 2), -(yy + h / 2))
        box(cr, x, yy, w, h, 22, fill=(0.03, 0.05, 0.06), fa=0.9 * k, stroke=col, sa=0.8 * k, lw=3)
        shown = face_down is None or flip > 0.5
        font(cr, MONO, 26, bold=True); text(cr, '%d' % (i + 1), x + 30, yy + 52, col, k)
        if shown:
            lines = word.split('\n')
            sz = size or (50 if max(len(l) for l in lines) < 12 else 40)
            font(cr, HEAD, sz)
            for j, l in enumerate(lines):
                text(cr, l, x + w / 2, yy + h * 0.62 + (j - (len(lines) - 1) / 2) * sz * 1.1, WH, k, 'center')
            if subs and subs[i]:
                font(cr, MONO, 20, bold=True); text(cr, subs[i], x + w / 2, yy + h - 26, col, 0.9 * k, 'center', tracking=2)
        else:
            font(cr, HEAD, 110); text(cr, '?', x + w / 2, yy + h * 0.68, col, 0.8 * k, 'center')
        cr.restore()


def comment_cta(cr, t, d, s='COMMENT  ↓', y=800, start=None):
    k = ramp(t, d * 0.55 if start is None else start, 0.4)
    if k <= 0: return
    p = 1 + 0.05 * math.sin(t * 6)
    cr.save(); cr.translate(W / 2, y); cr.scale(p, p)
    font(cr, BODY, 40, bold=True); w = text_width(cr, s)
    box(cr, -w / 2 - 50, -50, w + 100, 92, 46, fill=(0.86, 0.13, 0.13), fa=k)
    text(cr, s, 0, 14, WH, k, 'center')
    cr.restore()


def sub_anim(cr, gid, t, d, line, kicker=None, y=520):
    backdrop(cr, gid, t, d, dark=0.42); hud(cr, t)
    k = ramp(t, 0, 0.4); click = min(2.0, d * 0.42)
    if kicker: mono(cr, kicker, W / 2, y - 170, 32, OR, align='center', t=t, start=0.1, bold=True, cps=50)
    sub_button(cr, W / 2 - 80, y, t, click, k)
    bell(cr, W / 2 + 260, y, 1.3, k, ring=max(0, t - click - 0.5), filled=t > click + 0.5)
    if t > click + 0.5: sonar(cr, W / 2 + 260, y, t - click - 0.5, OR, r0=0.1, rings=2, a=0.9, rmax=90)
    f_in = ramp(t, 0.3, max(0.4, click - 0.3))
    if t <= click: cx, cy = W / 2 - 60 + 300 * (1 - f_in), y + 10 + 220 * (1 - f_in)
    else: f2 = ramp(t, click + 0.15, 0.3); cx, cy = W / 2 - 60 + 320 * f2, y + 10
    cursor(cr, cx, cy, k, press=max(0.0, 1 - min(abs(t - click), abs(t - click - 0.5)) / 0.15))
    mono(cr, line, W / 2, y + 165, 30, WH, align='center', t=t, start=0.6, bold=True, cps=50)


def like_card(cr, gid, t, d, kicker, line):
    backdrop(cr, gid, t, d, dark=0.40); hud(cr, t)
    k = ramp(t, 0, 0.4); y = 520; c1 = min(1.4, d * 0.35)
    liked = t > c1
    pop = 1 + 0.25 * max(0.0, 1 - abs(t - c1) / 0.25)
    box(cr, W / 2 - 150, y - 90, 300, 180, 90, fill=(0.2, 0.24, 0.26), fa=0.85 * k)
    thumb(cr, W / 2, y + 4, 1.45 * pop, k, liked)
    if liked: sonar(cr, W / 2, y, t - c1, OR, r0=0.1, rings=2, a=0.8, rmax=130)
    f = ramp(t, 0.2, max(0.3, c1 - 0.2))
    cursor(cr, W / 2 - 10 + 280 * (1 - f), y + 20 + 220 * (1 - f), k, press=max(0.0, 1 - abs(t - c1) / 0.15))
    mono(cr, kicker, W / 2, 330, 34, OR, align='center', t=t, start=0.2, bold=True, cps=50)
    mono(cr, line, W / 2, y + 200, 28, WH, align='center', t=t, start=0.8, bold=True, cps=50)


def stat_pair(cr, gid, t, d, a, b, kicker=None, sub=None):
    backdrop(cr, gid, t, d); hud(cr, t)
    if kicker: mono(cr, kicker, W / 2, 300, 30, CY, align='center', t=t, start=0.0, bold=True)
    for i, (num, pre, suf, lab, col) in enumerate((a, b)):
        cx = W / 2 + (-380 if i == 0 else 380); st = 0.1 + i * 0.5
        v = count(t, st, min(1.0, d * 0.35), num)
        font(cr, HEAD, 210); text(cr, pre + '{:,}'.format(v) + suf, cx, 580, col, ramp(t, st, 0.25), 'center', tracking=-3)
        mono(cr, lab, cx, 670, 36, WH, align='center', t=t, start=st + 0.3, bold=True, cps=60)
    cr.set_source_rgba(*CY, 0.35 * ramp(t, 0.3, 0.4)); cr.rectangle(W / 2 - 1, 400, 2, 300); cr.fill()
    if sub: body(cr, sub, W / 2, 780, 34, GR, align='center', t=t, start=1.2)


def evidence(cr, gid, t, d, kicker, lines, source=None, size=64, y0=420, col=OR, step=0.5):
    """A file card: kicker, a few big lines, a source line."""
    backdrop(cr, gid, t, d, dark=0.40); hud(cr, t)
    k = ramp(t, 0, 0.35)
    box(cr, 180, y0 - 150, W - 360, 150 + len(lines) * size * 1.3 + (90 if source else 40), 18, fill=(0.03, 0.05, 0.06), fa=0.78 * k,
        stroke=col, sa=0.5 * k, lw=2)
    mono(cr, kicker, 240, y0 - 70, 30, col, t=t, start=0.05, bold=True, cps=60)
    for i, ln in enumerate(lines):
        st = TT(gid, i, 0.3 + i * step) if isinstance(step, float) else step[i]
        head(cr, ln, 240, y0 + 30 + i * size * 1.3, size, WH, t=t, start=st)
    if source: mono(cr, source, 242, y0 + 30 + (len(lines) - 1) * size * 1.3 + 80, 24, GR, t=t, start=0.6 + len(lines) * 0.4)


def plans(cr, t, d, gid, stage):
    """Two ships head-on in fog, each with its own passing plan (simplified, not to scale).
    stage 1: both plans drawn; 2: plan 1 only; 3: both plans meet, red cross."""
    backdrop(cr, gid, t, d, dark=0.34); hud(cr, t, 'FILE 07 · TWO PLANS · SIMPLIFIED, NOT TO SCALE', None)
    fog(cr, 0.8, 300, 900)
    yC, yT = 520, 560
    xc = 1480 - 60 * ease_out(ramp(t, 0, 1.2)); xt = 440 + 40 * ease_out(ramp(t, 0, 1.2))
    ship_icon(cr, xc, yC, math.pi, 230, OR, ramp(t, 0, 0.4), 'CEDARVILLE', -50)
    ship_icon(cr, xt, yT, 0, 200, RD, ramp(t, 0.2, 0.4), 'TOPDALSFJORD', 70)
    meet = (960, 470)
    p1 = [(xc - 125, yC), (1200, yC - 10), (1060, 490), meet]
    p2 = [(xt + 110, yT), (720, yT - 10), (860, 500), meet]
    s1 = TT(gid, 0, 0.6) if stage != 3 else 0.2
    dash_path(cr, p1, t, s1, 1.2, OR, 5)
    a1 = ramp(t, s1 + 0.6, 0.4)
    tag(cr, 'PLAN 1 · CROSS AHEAD OF HER', 1250, 390, OR, a1, 24, 'center')
    if stage in (1, 3):
        s2 = TT(gid, 1, d * 0.5) if stage == 1 else 0.4
        dash_path(cr, p2, t, s2, 1.2, RD, 5)
        tag(cr, 'PLAN 2 · PASS RIGHT SIDE TO RIGHT SIDE', 700, 740, RD, ramp(t, s2 + 0.6, 0.4), 24, 'center')
    if stage == 3:
        k = ramp(t, TT(gid, 0, 1.6), 0.3)
        if k > 0:
            tick(cr, meet[0], meet[1], 2.0 * (1.4 - 0.4 * k), RD, k, ok=False)
            sonar(cr, meet[0], meet[1], t - TT(gid, 0, 1.6), RD, a=k, rmax=120)
            tag(cr, 'THE SAME WATER', meet[0], meet[1] + 110, WH, k, 26, 'center')


def straits_scene(cr, t, label, v=STRAITS, br=True):
    straits(cr, v, t, label)
    if br: bridge(cr, v, t, 0.0)


# ================================================================ the graphics, in order
@reg('G01')
def g01(cr, t, d):
    title_card(cr, 'G01', t, d, '7 MAY 1965 · MORNING', 'STRAITS OF MACKINAC', 'SAID "MACKINAW"', size=118, dark=0.46)


@reg('G02')
def g02(cr, t, d):
    plans(cr, t, d, 'G02', 1)


@reg('G03')
def g03(cr, t, d):
    plans(cr, t, d, 'G03', 3)


@reg('G04')
def g04(cr, t, d):
    big_number(cr, 'G04', t, d, 10, 'OF 35 MEN DIED', kicker='ABOUT 40 MINUTES LATER', color=RD)


@reg('G05')
def g05(cr, t, d):
    title_card(cr, 'G05', t, d, 'U.S. COAST GUARD · 1965', 'CAPTAIN AT FAULT', 'GUILTY PLEA · LICENSE SUSPENDED 1 YEAR', size=130)


@reg('G06')
def g06(cr, t, d):
    title_card(cr, 'G06', t, d, 'A FEDERAL JUDGE · 1967 · ALSO BLAMED THE OWNER', 'UNITED STATES STEEL', 'HER OWNER', size=120)


@reg('G07')
def g07(cr, t, d):
    backdrop(cr, 'G07', t, d, dark=0.38); hud(cr, t)
    steps = [('1965', 'COAST GUARD', 'BLAMES THE CAPTAIN', OR), ('1967', 'FEDERAL JUDGE', 'ALSO BLAMES THE COMPANY', RD),
             ('1969', 'APPEALS COURT', 'THROWS THAT PART OUT', GN)]
    x0, x1, y = 360, 1560, 520
    k = ease_in_out(ramp(t, 0.1, max(1.0, d * 0.7)))
    cr.set_source_rgba(*CY, 0.6); cr.set_line_width(4); cr.move_to(x0, y); cr.line_to(x0 + (x1 - x0) * k, y); cr.stroke()
    for i, (yr, who, what, col) in enumerate(steps):
        x = x0 + i * (x1 - x0) / 2; st = TT('G07', i, 0.1 + i * d * 0.3)
        a = ramp(t, st, 0.4)
        if a <= 0: continue
        circle(cr, x, y, 16, col, a); circle(cr, x, y, 30, col, 0.4 * a, fill=False, width=3)
        head(cr, yr, x, y - 70, 96, WH, align='center', t=t, start=st)
        mono(cr, who, x, y + 80, 30, col, align='center', t=t, start=st + 0.2, bold=True, cps=60)
        mono(cr, what, x, y + 130, 26, WH, align='center', t=t, start=st + 0.4, bold=True, cps=60)


@reg('G08')
def g08(cr, t, d):
    backdrop(cr, 'G08', t, d, dark=0.38); hud(cr, t)
    mono(cr, 'CASE FILE 07 · WHO WAS TO BLAME?', W / 2, 330, 32, OR, align='center', t=t, start=0.0, bold=True)
    flips = [TT('G08', i, 0.6 + i * d * 0.22) for i in range(3)]
    cards(cr, t, ['THE\nCAPTAIN', 'THE\nCOMPANY', 'THE FOG\n& THE OTHER SHIP'], [0.1, 0.2, 0.3], cols=[OR, RD, CY], y=420, w=500, h=280,
          face_down=flips, size=50)


@reg('G09')
def g09(cr, t, d):
    sub_anim(cr, 'G09', t, d, 'THE SUREST WAY TO SEE THE NEXT ONE', kicker='MORE STORIES FROM THE STRAITS?')


@reg('G10')
def g10(cr, t, d):
    backdrop(cr, 'G10', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'SPELLED', W / 2, 330, 32, CY, align='center', t=t, start=0.0, bold=True)
    head(cr, 'MACKINAC', W / 2, 480, 150, WH, align='center', t=t, start=0.1)
    k = ramp(t, TT('G10', 0, 0.9), 0.4)
    if k > 0:
        arrow(cr, [(W / 2, 520), (W / 2, 520 + 90 * ease_out(k))], OR, k, 6, 22, 1.0)
    mono(cr, 'SAID', W / 2, 660, 32, CY, align='center', t=t, start=TT('G10', 0, 0.9), bold=True)
    head(cr, 'MACKINAW', W / 2, 790, 130, OR, align='center', t=t, start=TT('G10', 0, 0.9) + 0.15)


def michigan(cr, v, t, label):
    basemap(cr, v, labels=False)
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0.01, 0.02, 0.5)
    cr.set_source(g); cr.paint()
    hud(cr, t, label, None)


@reg('G11')
def g11(cr, t, d):
    v = MICH
    michigan(cr, v, t, 'FILE 07 · MICHIGAN')
    for s, ll, col, st in (('LAKE MICHIGAN', (43.8, -87.1), CY, 0.2), ('LAKE HURON', (44.9, -82.6), CY, TT('G11', 0, 0.8)),
                           ('UPPER PENINSULA', (46.35, -86.8), WH, 0.4), ('LOWER PENINSULA', (43.6, -84.8), WH, 0.5)):
        a = ramp(t, st, 0.4); x, y = v.xy(*ll)
        font(cr, MONO, 26, bold=True); text(cr, s, x, y, col, 0.85 * a, 'center', tracking=4)
    st = TT('G11', 1, d * 0.45)
    x, y = v.xy(45.82, -84.73)
    a = ramp(t, st, 0.4)
    if a > 0:
        sonar(cr, x, y, t - st, OR, a=a, rmax=110)
        tag(cr, 'THE STRAITS OF MACKINAC', x + 40, y - 60, OR, a, 26)


@reg('G12')
def g12(cr, t, d):
    backdrop(cr, 'G12', t, d, dark=0.34); hud(cr, t, 'FILE 07 · HOW SPRING FOG FORMS · SIMPLIFIED', None)
    ywater = 680
    g = cairo.LinearGradient(0, ywater, 0, H)
    g.add_color_stop_rgba(0, 0.18, 0.42, 0.56, 0.9); g.add_color_stop_rgba(1, 0.05, 0.14, 0.20, 0.9)
    cr.set_source(g); cr.rectangle(0, ywater, W, H - ywater); cr.fill()
    mono(cr, 'ICE-COLD LAKE WATER', W / 2, ywater + 80, 30, CY, align='center', t=t, start=0.2, bold=True)
    k = ramp(t, 0.3, 0.6)
    for i in range(4):
        y = 330 + i * 42; off = (t * 160 + i * 140) % 400
        a = k * 0.9
        arrow(cr, [(120 + off, y), (420 + off, y)], OR, a, 6, 20, 1.0)
        arrow(cr, [(900 + off, y + 10), (1200 + off, y + 10)], OR, a * 0.7, 6, 20, 1.0)
    mono(cr, 'WARM, DAMP SPRING AIR', 260, 290, 30, OR, t=t, start=0.3, bold=True)
    f = ramp(t, TT('G12', 0, d * 0.45), max(0.8, d * 0.4))
    if f > 0:
        top = ywater - 260 * ease_out(f)
        gg = cairo.LinearGradient(0, top, 0, ywater)
        gg.add_color_stop_rgba(0, 0.86, 0.89, 0.90, 0); gg.add_color_stop_rgba(0.55, 0.86, 0.89, 0.90, 0.45 * f)
        gg.add_color_stop_rgba(1, 0.86, 0.89, 0.90, 0.75 * f)
        cr.set_source(gg); cr.rectangle(0, top, W, ywater - top); cr.fill()
        tag(cr, 'THE AIR COOLS OVER THE WATER → FOG', W / 2, ywater - 170, WH, f, 30, 'center')


@reg('G13')
def g13(cr, t, d):
    v = View(45.62, -84.30, 330)
    michigan(cr, v, t, 'FILE 07 · ROGERS CITY')
    pin(cr, v, (45.82, -84.73), t, 0.2, 'THE STRAITS', CY, dx=-24, align='right', ring=False)
    pin(cr, v, 'rogers', t, 0.5, 'ROGERS CITY', OR)
    k = ramp(t, 1.0, 0.6)
    if k > 0:
        miles_tag(cr, v.xy(45.82, -84.73), v.xy(*PT['rogers']), 'ABOUT 50 MILES', k, WH, off=(60, -10))
    a = ramp(t, TT('G13', 0, d * 0.55), 0.4)
    tag(cr, 'LIMESTONE QUARRY · HOME OF THE FLEET', v.xy(*PT['rogers'])[0] + 24, v.xy(*PT['rogers'])[1] + 70, WH, a, 22)


@reg('G14')
def g14(cr, t, d):
    backdrop(cr, 'G14', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'THE CEDARVILLE\'S FLEET MATE', W / 2, 260, 30, CY, align='center', t=t, start=0.0, bold=True)
    head(cr, 'CARL D. BRADLEY', W / 2, 390, 110, WH, align='center', t=t, start=0.1)
    mono(cr, '18 NOVEMBER 1958 · LAKE MICHIGAN', W / 2, 460, 30, OR, align='center', t=t, start=0.3, bold=True)
    for i, (num, lab, col) in enumerate(((33, 'OF 35 MEN DIED', RD), (23, 'FROM ROGERS CITY', OR))):
        cx = W / 2 + (-380 if i == 0 else 380); st = TT('G14', i, 0.6 + i * 0.9)
        v = count(t, st, 0.8, num)
        font(cr, HEAD, 190); text(cr, str(v), cx, 690, col, ramp(t, st, 0.25), 'center', tracking=-3)
        mono(cr, lab, cx, 770, 32, WH, align='center', t=t, start=st + 0.3, bold=True, cps=60)


@reg('G15')
def g15(cr, t, d):
    v = ROUTE
    michigan(cr, v, t, 'FILE 07 · HER LAST TRIP, 7 MAY 1965')
    route = [(45.4214, -83.8183), (45.62, -84.10), (45.80, -84.55), (45.815, -84.73), (45.80, -85.00), (45.55, -85.60),
             (44.80, -86.55), (43.60, -87.05), (42.40, -87.25), (41.75, -87.30), (41.62, -87.34)]
    pts = [v.xy(*p) for p in route]
    pin(cr, v, 'rogers', t, 0.1, 'ROGERS CITY', OR, ring=False, size=30)
    dash_path(cr, pts, t, 0.4, max(1.5, d * 0.6), OR, 5)
    pin(cr, v, (45.82, -84.73), t, 0.8, 'THE STRAITS', CY, dx=-24, align='right', ring=False, size=28)
    pin(cr, v, 'gary', t, TT('G15', 0, d * 0.55), 'GARY, INDIANA', WH, ring=False, size=30, dx=-24, align='right', sub='THE STEEL MILLS')


@reg('G16')
def g16(cr, t, d):
    backdrop(cr, 'G16', t, d, dark=0.34); hud(cr, t, 'FILE 07 · CEDARVILLE · ILLUSTRATION', None)
    head(cr, 'CEDARVILLE', W / 2, 250, 96, WH, align='center', t=t, start=0.0)
    mono(cr, 'SELF-UNLOADING FREIGHTER · BUILT 1927 · 588 FT', W / 2, 310, 28, CY, align='center', t=t, start=0.2, bold=True, cps=60)
    k = ramp(t, 0.3, 0.6)
    cr.save(); cr.translate(-1600 * (1 - ease_out(k)), 0)
    laker_side(cr, 260, 1660, 500, 640, cargo=0.78 * ease_out(ramp(t, 0.8, 1.2)))
    cr.restore()
    a = ramp(t, TT('G16', 0, 1.4), 0.4)
    if a > 0:
        font(cr, HEAD, 70); text(cr, '14,411 TONS', W / 2, 760, LIME, a, 'center')
        mono(cr, 'OF LIMESTONE IN HER HOLDS', W / 2, 815, 28, WH, align='center', t=t, start=TT('G16', 0, 1.4) + 0.2, bold=True)


@reg('G17')
def g17(cr, t, d):
    backdrop(cr, 'G17', t, d, dark=0.30); hud(cr, t, 'FILE 07 · HOW FAR THEY COULD SEE · TO SCALE, FROM ABOVE', None)
    px = 0.75                     # pixels per foot
    cx, cy = W / 2 - 120, 520
    bowx = cx + 588 * px / 2
    ship_icon(cr, cx, cy, 0, 588 * px, OR, ramp(t, 0.1, 0.4))
    tag(cr, 'CEDARVILLE · 588 FT', cx, cy + 90, OR, ramp(t, 0.2, 0.4), 24, 'center')
    for i, (r, lab) in enumerate(((300, '300 FT'), (600, '600 FT'))):
        st = TT('G17', 0, 0.8) + i * 0.6; a = ramp(t, st, 0.5)
        if a <= 0: continue
        cr.set_source_rgba(*WH, 0.8 * a); cr.set_line_width(3); cr.set_dash([10, 8])
        cr.new_sub_path(); cr.arc(bowx - 30, cy, r * px * ease_out(a), 0, 2 * math.pi); cr.stroke(); cr.set_dash([])
        tag(cr, lab, bowx - 30 + r * px * 0.72, cy - r * px * 0.72, WH, a, 22, 'center')
    a = ramp(t, TT('G17', 0, 0.8) + 0.2, 0.8)
    if a > 0:
        cr.save(); cr.rectangle(0, 0, W, H); cr.new_sub_path()
        cr.arc(bowx - 30, cy, 450 * px, 0, 2 * math.pi); cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        cr.set_source_rgba(0.80, 0.84, 0.85, 0.62 * a); cr.fill(); cr.restore()
    mono(cr, 'VISIBILITY: A FEW HUNDRED FEET', 240, 860, 30, WH, t=t, start=TT('G17', 0, 0.8) + 0.8, bold=True)


@reg('G18')
def g18(cr, t, d):
    backdrop(cr, 'G18', t, d); hud(cr, t)
    mono(cr, 'THE RULES FOR SHIPS IN FOG · 1965', 220, 370, 28, CY, t=t, start=0.0, bold=True)
    items = ['GO AT A MODERATE SPEED: SLOW ENOUGH TO STOP', 'SOUND YOUR FOG SIGNAL', 'UNSURE WHAT ANOTHER SHIP IS DOING? SLOW DOWN']
    for i, it in enumerate(items):
        st = TT('G18', i, 0.4 + i * d * 0.25)
        k = ramp(t, st, 0.4)
        if k <= 0: continue
        y = 470 + i * 110
        font(cr, HEAD, 40); text(cr, '%d' % (i + 1), 222, y, OR, k)
        head(cr, it, 280, y, 50, WH, a=k)


@reg('G19')
def g19(cr, t, d):
    backdrop(cr, 'G19', t, d, dark=0.34); hud(cr, t, 'FILE 07 · ENGINE ORDER · ILLUSTRATION', None)
    cx, cy, r = W / 2, 690, 300
    a = ramp(t, 0, 0.4)
    circle(cr, cx, cy, r + 30, (0.55, 0.45, 0.25), 0.9 * a); circle(cr, cx, cy, r + 10, (0.06, 0.07, 0.07), a)
    marks = ['STOP', 'SLOW', 'HALF', 'FULL']
    for i, m in enumerate(marks):
        ang = math.pi + math.pi * (0.12 + i * 0.25)
        font(cr, MONO, 30, bold=True)
        text(cr, m, cx + (r - 70) * math.cos(ang), cy + (r - 70) * math.sin(ang) + 10, OR if m == 'FULL' else WH, a, 'center', tracking=2)
        cr.set_source_rgba(*GR, 0.6 * a); cr.set_line_width(3)
        cr.move_to(cx + (r - 10) * math.cos(ang), cy + (r - 10) * math.sin(ang)); cr.line_to(cx + r * math.cos(ang), cy + r * math.sin(ang)); cr.stroke()
    val = 0.12 + 0.75 * ease_out(ramp(t, 0.4, 0.9))
    ang = math.pi + math.pi * val
    cr.set_source_rgba(*OR, a); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(cx, cy); cr.line_to(cx + (r - 120) * math.cos(ang), cy + (r - 120) * math.sin(ang)); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    circle(cr, cx, cy, 22, OR, a)
    mono(cr, 'IN FOG, THE CEDARVILLE KEPT GOING AT FULL SPEED', W / 2, 300, 30, WH, align='center', t=t, start=0.6, bold=True, cps=60)


@reg('G20')
def g20(cr, t, d):
    backdrop(cr, 'G20', t, d, dark=0.36); hud(cr, t)
    head(cr, 'WHY FULL SPEED?', W / 2, 520, 140, WH, align='center', t=t, start=0.0)
    stamp(cr, 'HOLD THAT THOUGHT', W / 2, 700, t, 0.6, 56, OR)


@reg('G21')
def g21(cr, t, d):
    evidence(cr, 'G21', t, d, '1967 · A FEDERAL JUDGE FOUND', ['FULL SPEED IN FOG', 'WAS COMPANY PRACTICE'],
             'Federal court, Northern District of Ohio · more in a few minutes', size=80, y0=460, col=RD)


@reg('G22')
def g22(cr, t, d):
    backdrop(cr, 'G22', t, d, dark=0.26); hud(cr, t, 'FILE 07 · RADAR · ILLUSTRATION', None)
    cx, cy, r = W / 2, 560, 300
    a = ramp(t, 0, 0.4)
    circle(cr, cx, cy, r + 14, (0.10, 0.12, 0.12), a); circle(cr, cx, cy, r, (0.01, 0.06, 0.03), a)
    cr.set_source_rgba(0.3, 0.9, 0.5, 0.25 * a); cr.set_line_width(1.5)
    for rr in (100, 200, 300): cr.arc(cx, cy, rr, 0, 2 * math.pi); cr.stroke()
    ang = t * 2.2
    for k in range(30):
        aa = ang - k * 0.03
        cr.set_source_rgba(0.3, 0.95, 0.5, 0.35 * (1 - k / 30) * a); cr.set_line_width(3)
        cr.move_to(cx, cy); cr.line_to(cx + r * math.cos(aa), cy + r * math.sin(aa)); cr.stroke()
    circle(cr, cx, cy, 8, (0.3, 0.95, 0.5), a)
    blips = [(cx - 40, cy - 180), (cx + 150, cy - 90)]
    for i, (bx, by) in enumerate(blips):
        circle(cr, bx, by, 11, (0.6, 1.0, 0.7), a)
        st = TT('G22', 0, d * 0.35) + 0.3 * i; k = ramp(t, st, 0.5)
        if k <= 0: continue
        for dx in (-60, 0, 60):
            arrow(cr, [(bx, by - 18), (bx + dx * k, by - 18 - 70 * k)], WH, 0.7 * k, 3, 12, 1.0)
        font(cr, HEAD, 50); text(cr, '?', bx + 70, by - 70, OR, k)
    mono(cr, 'RADAR SHOWED WHERE A SHIP WAS · NOT WHICH WAY SHE WOULD TURN', W / 2, 920 - 60, 26, WH, align='center',
         t=t, start=TT('G22', 0, d * 0.35) + 0.6, bold=True, cps=70)


@reg('G23')
def g23(cr, t, d):
    backdrop(cr, 'G23', t, d, dark=0.32); hud(cr, t, 'FILE 07 · AGREEING HOW TO PASS · SIMPLIFIED', None)
    y = 520
    xa = 1500 - 260 * ease_in_out(ramp(t, 0.2, max(1.0, d * 0.7))); xb = 420 + 260 * ease_in_out(ramp(t, 0.2, max(1.0, d * 0.7)))
    ship_icon(cr, xa, y - 40, math.pi, 200, OR, ramp(t, 0, 0.4))
    ship_icon(cr, xb, y + 40, 0, 200, WH, ramp(t, 0, 0.4))
    a = ramp(t, TT('G23', 0, 0.6), 0.4)
    if a > 0:
        tag(cr, 'RADIO', W / 2 - 180, 330, CY, a, 28, 'center')
        tag(cr, 'WHISTLE SIGNALS', W / 2 + 160, 330, CY, a, 28, 'center')
        for k in range(3):
            rr = 30 + ((t * 80 + k * 30) % 90)
            cr.set_source_rgba(*CY, a * (1 - rr / 120)); cr.set_line_width(3)
            cr.arc(W / 2, 400, rr, math.pi * 1.15, math.pi * 1.85); cr.stroke()
    b = ramp(t, TT('G23', 1, d * 0.6), 0.4)
    tag(cr, 'AGREED: WHICH SIDE EACH SHIP PASSES ON', W / 2, 700, WH, b, 28, 'center')


@reg('G24')
def g24(cr, t, d):
    v = STRAITS
    straits_scene(cr, t, 'FILE 07 · 7 MAY 1965 · POSITIONS APPROXIMATE')
    fog(cr, 0.7)
    kC = ease_in_out(ramp(t, 0.2, max(2.0, d)))
    c0, c1 = v.xy(45.828, -84.57), v.xy(45.818, -84.66)
    ship_icon(cr, c0[0] + (c1[0] - c0[0]) * kC, c0[1] + (c1[1] - c0[1]) * kC, math.atan2(c1[1] - c0[1], c1[0] - c0[0]), 70, OR,
              ramp(t, 0.1, 0.4), 'CEDARVILLE · HEADING WEST', -40)
    st = TT('G24', 0, 0.8)
    kW = ease_in_out(ramp(t, st, max(2.0, d)))
    w0, w1 = v.xy(45.832, -84.80), v.xy(45.828, -84.73)
    ship_icon(cr, w0[0] + (w1[0] - w0[0]) * kW, w0[1] + (w1[1] - w0[1]) * kW, 0, 60, WH, ramp(t, st, 0.4), 'WEISSENBURG', -40)
    st2 = TT('G24', 1, d * 0.5)
    a = ramp(t, st2, 0.4)
    if a > 0:
        x0, y0 = v.xy(45.820, -84.745); x1, y1 = v.xy(45.817, -84.695)
        x = x0 + (x1 - x0) * ease_in_out(ramp(t, st2, max(2.0, d))); y = y0 + (y1 - y0) * ease_in_out(ramp(t, st2, max(2.0, d)))
        ship_icon(cr, x, y, 0, 60, RD, a)
        sonar(cr, x, y, t - st2, RD, a=a, rmax=70)
        tag(cr, 'ANOTHER SHIP JUST AHEAD', x, y + 70, RD, a, 22, 'center')


@reg('G25')
def g25(cr, t, d):
    plans(cr, t, d, 'G25', 2)


@reg('G26')
def g26(cr, t, d):
    plans(cr, t, d, 'G26', 3)


@reg('G27')
def g27(cr, t, d):
    backdrop(cr, 'G27', t, d, dark=0.34); hud(cr, t)
    mono(cr, 'JUST BEFORE THE COLLISION', W / 2, 300, 30, CY, align='center', t=t, start=0.0, bold=True)
    for i, (name, speed, col, val) in enumerate((('TOPDALSFJORD', 'DEAD SLOW', RD, 0.15), ('CEDARVILLE', 'FULL SPEED', OR, 0.92))):
        cx = W / 2 + (-420 if i == 0 else 420); st = 0.2 + i * 0.6
        a = ramp(t, st, 0.4)
        if a <= 0: continue
        head(cr, name, cx, 420, 64, WH, align='center', t=t, start=st)
        x0 = cx - 260; y = 520
        box(cr, x0, y, 520, 46, 23, fill=(0.06, 0.08, 0.09), fa=0.9 * a, stroke=col, sa=0.6 * a)
        k = ease_out(ramp(t, st + 0.3, 1.0)) * val
        box(cr, x0 + 4, y + 4, max(40, 512 * k), 38, 19, fill=col, fa=0.9 * a)
        font(cr, HEAD, 70); text(cr, speed, cx, 680, col, a, 'center')
    mono(cr, 'FEDERAL COURT RECORD, 1967', W / 2, 790, 24, GR, align='center', t=t, start=1.4)


@reg('G28')
def g28(cr, t, d):
    backdrop(cr, 'G28', t, d, dark=0.34); hud(cr, t)
    cx, cy, r = 640, 540, 210
    a = ramp(t, 0, 0.3)
    circle(cr, cx, cy, r, (0.05, 0.07, 0.08), 0.9 * a); circle(cr, cx, cy, r, WH, 0.8 * a, fill=False, width=5)
    for k in range(12):
        ang = k * math.pi / 6
        cr.set_source_rgba(*WH, 0.8 * a); cr.set_line_width(5 if k % 3 == 0 else 2)
        cr.move_to(cx + (r - 30) * math.sin(ang), cy - (r - 30) * math.cos(ang)); cr.line_to(cx + (r - 10) * math.sin(ang), cy - (r - 10) * math.cos(ang)); cr.stroke()
    m = 45 * ease_out(ramp(t, 0, 0.8)); hh = 9 + m / 60
    for ang, ln, wd in ((hh / 12 * 2 * math.pi, r * 0.5, 10), (m / 60 * 2 * math.pi, r * 0.78, 6)):
        cr.set_source_rgba(*OR, a); cr.set_line_width(wd); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        cr.move_to(cx, cy); cr.line_to(cx + ln * math.sin(ang), cy - ln * math.cos(ang)); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    head(cr, 'ABOUT 9:45 A.M.', 940, 540, 110, WH, t=t, start=0.2)
    mono(cr, 'FRIDAY 7 MAY 1965', 944, 610, 32, OR, t=t, start=0.5, bold=True)


@reg('G29')
def g29(cr, t, d):
    backdrop(cr, 'G29', t, d, dark=0.30); hud(cr, t, 'FILE 07 · WHERE SHE WAS HIT · ILLUSTRATION', None)
    mono(cr, 'CEDARVILLE · PORT (LEFT) SIDE · BOW ON THE RIGHT', W / 2, 280, 28, CY, align='center', t=t, start=0.0, bold=True)
    deck, keel = 470, 620
    wl = deck + 90
    a = ramp(t, 0.1, 0.4)
    k = ramp(t, TT('G29', 0, 1.0), 0.3)
    hx = laker_side(cr, 220, 1700, deck, keel, a=a, numbers=True, hole=(7, 8) if k > 0.5 else None)
    cr.set_source_rgba(0.18, 0.45, 0.58, 0.45 * a); cr.rectangle(0, wl, W, H - wl); cr.fill()
    cr.set_source_rgba(*CY, 0.8 * a); cr.set_line_width(2); cr.move_to(0, wl); cr.line_to(W, wl); cr.stroke()
    tag(cr, 'WATERLINE', 1740, wl - 14, CY, a, 20)
    if k > 0:
        x = (hx(8) + hx(6)) / 2
        sonar(cr, x, deck + 100, t - TT('G29', 0, 1.0), RD, a=k, rmax=110)
        tag(cr, 'BETWEEN HATCHES 7 AND 8 · BELOW THE WATERLINE', x, 780, RD, k, 26, 'center')


@reg('G30')
def g30(cr, t, d):
    backdrop(cr, 'G30', t, d, dark=0.30); hud(cr, t, 'FILE 07 · THE HOLD FLOODS · ILLUSTRATION', None)
    lev = 0.75 * ease_in_out(ramp(t, 0.3, max(1.5, d * 0.9)))
    laker_side(cr, 220, 1700, 450, 620, cargo=0.55, flood=(5, 9, lev), hole=(7, 8))
    mono(cr, 'THE LAKE POURS INTO HER CARGO HOLD', W / 2, 760, 32, WH, align='center', t=t, start=0.4, bold=True)


@reg('G31')
def g31(cr, t, d):
    backdrop(cr, 'G31', t, d, dark=0.34); hud(cr, t)
    mono(cr, 'YOUR SHIP IS FLOODING · YOUR CALL', W / 2, 320, 32, OR, align='center', t=t, start=0.0, bold=True)
    cards(cr, t, ['WAIT\nFOR HELP', 'RUN FOR\nTHE BEACH'], [0.3, TT('G31', 0, d * 0.5)], cols=[WH, OR], y=420, w=560, h=290, size=64)


@reg('G32')
def g32(cr, t, d):
    v = STRAITS
    straits_scene(cr, t, 'FILE 07 · AFTER THE COLLISION · POSITIONS APPROXIMATE')
    pin(cr, v, 'collision', t, 0.1, 'CEDARVILLE', OR, sub='FLOODING')
    x, y = v.xy(45.831, -84.686)
    ship_icon(cr, x, y, math.pi * 0.85, 60, WH, ramp(t, 0.4, 0.4), 'WEISSENBURG · STANDING BY', -40)
    a = ramp(t, TT('G32', 0, d * 0.4), 0.4)
    if a > 0:
        p0 = v.xy(*PT['collision']); p1 = v.xy(*PT['beach'])
        tag(cr, 'THE SOUTH SHORE · A FEW MILES', p1[0], p1[1] + 40, GN, a, 24, 'center')
        circle(cr, p1[0], p1[1], 12, GN, a)


@reg('G33')
def g33(cr, t, d):
    backdrop(cr, 'G33', t, d, dark=0.36); hud(cr, t)
    head(cr, 'WAIT, OR RUN?', W / 2, 500, 150, WH, align='center', t=t, start=0.0)
    comment_box(cr, W / 2 - 520, 580, 1040, 'Run for the beach. No, wait for the German ship.', t, 0.5, cps=24)
    comment_cta(cr, t, d, 'YOUR CALL IN THE COMMENTS  ↓', y=820, start=0.8)


@reg('G34')
def g34(cr, t, d):
    backdrop(cr, 'G34', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'THE WEISSENBURG\'S CAPTAIN', W / 2, 330, 30, CY, align='center', t=t, start=0.0, bold=True)
    head(cr, 'HELP OFFERED', W / 2, 500, 120, WH, align='center', t=t, start=0.1)
    stamp(cr, 'TURNED DOWN', W / 2, 690, t, TT('G34', 0, d * 0.5), 80, RD)


@reg('G35')
def g35(cr, t, d):
    v = STRAITS
    straits_scene(cr, t, 'FILE 07 · THE RUN FOR THE BEACH · APPROXIMATE')
    pin(cr, v, 'collision', t, 0.1, 'COLLISION', RD, ring=False, sub='ABOUT 1 MILE EAST OF THE BRIDGE')
    st = TT('G35', 0, 0.6)
    p0 = v.xy(*PT['collision']); pw = v.xy(*PT['wreck']); pb = v.xy(*PT['beach'])
    dash_path(cr, [p0, pw, pb], t, st, max(1.2, d * 0.5), GN, 5)
    a = ramp(t, st + 0.8, 0.4)
    if a > 0:
        circle(cr, pb[0], pb[1], 14, GN, a)
        tag(cr, 'A BEACH · ABOUT 4 MILES', pb[0] + 20, pb[1] + 50, GN, a, 24)


def _bottom(x):
    return 560 + 60 * math.sin(x / 300)


@reg('G36')
def g36(cr, t, d):
    backdrop(cr, 'G36', t, d, dark=0.30); hud(cr, t, 'FILE 07 · WHY RUN FOR A BEACH · SIMPLIFIED', None)
    ys = 420
    cr.set_source_rgba(0.18, 0.45, 0.58, 0.5); cr.rectangle(0, ys, W, 300); cr.fill()
    cr.set_source_rgba(*CY, 0.8); cr.set_line_width(2); cr.move_to(0, ys); cr.line_to(W, ys); cr.stroke()
    cr.set_source_rgba(0.42, 0.36, 0.26, 1); cr.move_to(0, 560); cr.line_to(W, 540); cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
    sink = 40 * ease_out(ramp(t, 0.3, 1.0))
    float_up = 60 * ease_in_out(ramp(t, TT('G36', 0, d * 0.6), 1.2))
    cr.save(); cr.translate(0, sink - float_up)
    laker_side(cr, 460, 1460, 380, 520)
    cr.restore()
    mono(cr, 'SHALLOW WATER: SHE RESTS ON THE BOTTOM', W / 2, 130, 30, GN, align='center', t=t, start=0.3, bold=True)
    a = ramp(t, TT('G36', 0, d * 0.6), 0.4)
    tag(cr, 'PATCH HER · FLOAT HER OFF · CREW SAFE ON BOARD', W / 2, 800, WH, a, 26, 'center')


@reg('G37')
def g37(cr, t, d):
    backdrop(cr, 'G37', t, d, dark=0.30); hud(cr, t, 'FILE 07 · WHY RUN FOR A BEACH · SIMPLIFIED', None)
    ys = 300
    g = cairo.LinearGradient(0, ys, 0, H); g.add_color_stop_rgba(0, 0.18, 0.45, 0.58, 0.55); g.add_color_stop_rgba(1, 0.01, 0.04, 0.06, 0.95)
    cr.set_source(g); cr.rectangle(0, ys, W, H - ys); cr.fill()
    cr.set_source_rgba(*CY, 0.8); cr.set_line_width(2); cr.move_to(0, ys); cr.line_to(W, ys); cr.stroke()
    k = ramp(t, 0.2, max(1.2, d * 0.8)) ** 2
    cr.save(); cr.translate(0, 620 * k)
    laker_side(cr, 560, 1360, 250, 340, a=1 - 0.6 * k)
    cr.restore()
    mono(cr, 'DEEP WATER: SHE\'S GONE', W / 2, 220, 34, RD, align='center', t=t, start=0.2, bold=True)


@reg('G38')
def g38(cr, t, d):
    backdrop(cr, 'G38', t, d, dark=0.30); hud(cr, t, 'FILE 07 · DOWN BY THE BOW · ILLUSTRATION', None)
    wl = 560
    k = ease_in_out(ramp(t, 0.2, max(1.5, d * 0.9)))
    cr.save(); cr.translate(W / 2, 520); cr.rotate(0.10 * k); cr.translate(-W / 2, -520 + 40 * k)
    laker_side(cr, 280, 1640, 440, 600, cargo=0.5, flood=(1, 12, 0.3 + 0.55 * k))
    cr.restore()
    cr.set_source_rgba(0.18, 0.45, 0.58, 0.5); cr.rectangle(0, wl, W, H - wl); cr.fill()
    cr.set_source_rgba(*CY, 0.8); cr.set_line_width(2); cr.move_to(0, wl); cr.line_to(W, wl); cr.stroke()
    mono(cr, 'THE WATER INSIDE HER DRAGS HER BOW DOWN', W / 2, 180, 30, WH, align='center', t=t, start=0.3, bold=True)


@reg('G39')
def g39(cr, t, d):
    v = STRAITS
    straits_scene(cr, t, 'FILE 07 · THE RUN FOR THE BEACH · APPROXIMATE')
    p0 = v.xy(*PT['collision']); pw = v.xy(*PT['wreck']); pb = v.xy(*PT['beach'])
    cr.set_source_rgba(*GN, 0.35); cr.set_line_width(4); cr.set_dash([10, 10]); cr.move_to(*pw); cr.line_to(*pb); cr.stroke(); cr.set_dash([])
    circle(cr, pb[0], pb[1], 12, GN, 0.6)
    dash_path(cr, [p0, pw], t, 0.1, max(1.0, d * 0.35), OR, 6, head_=False, dashes=(1, 0))
    a = ramp(t, 0.2 + max(1.0, d * 0.35), 0.3)
    if a > 0:
        tick(cr, pw[0], pw[1], 1.8, RD, a, ok=False)
        tag(cr, 'SHE SANK HERE · JUST OVER 2 MILES', pw[0] + 30, pw[1] - 40, RD, a, 24)
        tag(cr, '2 MILES SHORT OF THE BEACH', (pw[0] + pb[0]) / 2 + 30, (pw[1] + pb[1]) / 2 + 30, GN, a, 22)
    b = ramp(t, TT('G39', 0, d * 0.6), 0.4)
    if b > 0:
        font(cr, HEAD, 80); text(cr, 'ABOUT 10:25 A.M.', 140, 330, WH, b)


@reg('G40')
def g40(cr, t, d):
    stat_pair(cr, 'G40', t, d, (25, '', '', 'MEN SAVED', GN), (10, '', '', 'MEN LOST', RD), kicker='THE CEDARVILLE\'S 35 MEN')


@reg('G41')
def g41(cr, t, d):
    backdrop(cr, 'G41', t, d, dark=0.36); hud(cr, t)
    head(cr, 'ROGERS CITY', W / 2, 330, 110, WH, align='center', t=t, start=0.0)
    for i, (yr, name) in enumerate((('1958', 'CARL D. BRADLEY'), ('1965', 'CEDARVILLE'))):
        st = 0.4 + i * 0.8; y = 500 + i * 140
        head(cr, yr, 600, y, 90, OR, t=t, start=st)
        head(cr, name, 860, y, 76, WH, t=t, start=st + 0.2)
    mono(cr, 'THE SAME SMALL TOWN, TWICE IN LESS THAN 7 YEARS', W / 2, 820, 28, GR, align='center', t=t, start=1.8, bold=True)


@reg('G42')
def g42(cr, t, d):
    backdrop(cr, 'G42', t, d, dark=0.36); hud(cr, t)
    a = ramp(t, 0, 0.5)
    cx, cy = W / 2, 430
    for r, al in ((120, 0.9), (100, 0.5)):
        circle(cr, cx, cy, r, OR, al * a, fill=False, width=6)
    for k in range(16):
        ang = k * math.pi / 8 + t * 0.2
        cr.set_source_rgba(*OR, 0.6 * a); cr.set_line_width(4)
        cr.move_to(cx + 130 * math.cos(ang), cy + 130 * math.sin(ang)); cr.line_to(cx + 160 * math.cos(ang), cy + 160 * math.sin(ang)); cr.stroke()
    cr.move_to(cx, cy - 58)
    for k in range(1, 10):
        rr = 58 if k % 2 == 0 else 24; ang = -math.pi / 2 + k * math.pi / 5
        cr.line_to(cx + rr * math.cos(ang), cy + rr * math.sin(ang))
    cr.close_path(); cr.set_source_rgba(*OR, a); cr.fill()
    head(cr, 'GALLANT SHIP AWARD', W / 2, 680, 100, WH, align='center', t=t, start=0.3)
    mono(cr, 'MV WEISSENBURG · FOR THE RESCUE OF 7 MAY 1965', W / 2, 750, 30, OR, align='center', t=t, start=0.7, bold=True)
    mono(cr, 'UNITED STATES MARITIME ADMINISTRATION', W / 2, 805, 24, GR, align='center', t=t, start=1.0)


@reg('G43')
def g43(cr, t, d):
    card_quote(cr, 'G43', t, d, ['"Her lifeboats in readiness,', 'the WEISSENBURG felt her way', 'through the fog to a position', 'close to the stricken ship"'],
               'GALLANT SHIP CITATION · U.S. MARITIME ADMINISTRATION', size=64)


@reg('G44')
def g44(cr, t, d):
    like_card(cr, 'G44', t, d, 'IS THIS STORY WORTH TELLING?', 'A LIKE HELPS IT REACH MORE PEOPLE')


@reg('G45')
def g45(cr, t, d):
    v = STRAITS
    straits_scene(cr, t, 'FILE 07 · STRAITS OF MACKINAC SHIPWRECK PRESERVE')
    pin(cr, v, 'wreck', t, 0.2, 'CEDARVILLE', OR, sub='THE WRECK TODAY')
    a = ramp(t, 0.5, 0.5)
    if a > 0:
        miles_tag(cr, v.xy(*PT['tower_s']), v.xy(*PT['wreck']), 'ABOUT 3 MILES', a, WH, off=(-40, -20))
    tag(cr, 'PROTECTED · STRAITS OF MACKINAC SHIPWRECK PRESERVE', 160, 150, WH, ramp(t, 0.8, 0.4), 22)


def _wreck_section(cr, cx, cy, L, Hh, roll, a=1.0):
    """The wreck lying on her side: a long hull outline, keel up and to one side (illustration)."""
    cr.save(); cr.translate(cx, cy)
    cr.set_source_rgba(0.34, 0.25, 0.18, a)
    cr.move_to(-L / 2, -Hh / 2); cr.line_to(L / 2 - 40, -Hh / 2); cr.line_to(L / 2, 0); cr.line_to(L / 2 - 40, Hh / 2)
    cr.line_to(-L / 2, Hh / 2); cr.close_path(); cr.fill_preserve()
    cr.set_source_rgba(*CY, 0.5 * a); cr.set_line_width(2); cr.stroke()
    cr.restore()


@reg('G46')
def g46(cr, t, d):
    backdrop(cr, 'G46', t, d, dark=0.28); hud(cr, t, 'FILE 07 · THE WRECK TODAY · NOT TO SCALE', None)
    ys, ppf = 250, 5.0
    g = cairo.LinearGradient(0, ys, 0, ys + 110 * ppf); g.add_color_stop_rgba(0, 0.16, 0.42, 0.50, 0.55); g.add_color_stop_rgba(1, 0.02, 0.08, 0.10, 0.95)
    cr.set_source(g); cr.rectangle(0, ys, W, 110 * ppf); cr.fill()
    cr.set_source_rgba(*CY, 0.9); cr.set_line_width(2); cr.move_to(0, ys); cr.line_to(W, ys); cr.stroke()
    yb = ys + 110 * ppf
    cr.set_source_rgba(0.35, 0.31, 0.24, 1); cr.rectangle(0, yb, W, H - yb); cr.fill()
    a = ramp(t, 0.2, 0.5)
    top = ys + 40 * ppf
    cr.save()
    cr.move_to(360, yb); cr.curve_to(360, top + 60, 380, top, 470, top); cr.line_to(1380, top); cr.curve_to(1480, top, 1540, top + 50, 1560, yb)
    cr.close_path()
    g2 = cairo.LinearGradient(0, top, 0, yb); g2.add_color_stop_rgba(0, 0.42, 0.30, 0.21, a); g2.add_color_stop_rgba(1, 0.22, 0.17, 0.13, a)
    cr.set_source(g2); cr.fill_preserve(); cr.set_source_rgba(*CY, 0.4 * a); cr.set_line_width(2); cr.stroke()
    cr.set_source_rgba(0.12, 0.10, 0.08, 0.6 * a); cr.set_line_width(2)
    for k in range(1, 14):
        x = 420 + k * 80; cr.move_to(x, top + 8); cr.line_to(x, yb - 6); cr.stroke()
    cr.restore()
    tag(cr, 'CEDARVILLE · ON HER SIDE', W / 2, yb - 60, WH, a, 22, 'center')
    font(cr, MONO, 22, bold=True)
    for ft in (0, 40, 110):
        y = ys + ft * ppf
        cr.set_source_rgba(*WH, 0.7); cr.set_line_width(2); cr.move_to(140, y); cr.line_to(180, y); cr.stroke()
        text(cr, '%d FT' % ft, 130, y + 8, WH, 0.8, 'right')
    b = ramp(t, TT('G46', 0, d * 0.35), 0.4)
    tag(cr, 'LAKE BED · ABOUT 110 FT', 1600, yb - 20, WH, ramp(t, 0.4, 0.4), 24, 'center')
    if b > 0:
        cr.set_source_rgba(*OR, b); cr.set_line_width(3); cr.set_dash([8, 6]); cr.move_to(200, top); cr.line_to(960, top); cr.stroke(); cr.set_dash([])
        tag(cr, 'TOP OF HER HULL · ABOUT 40 FT', 960, top - 30, OR, b, 26, 'center')


@reg('G47')
def g47(cr, t, d):
    backdrop(cr, 'G47', t, d, dark=0.28); hud(cr, t, 'FILE 07 · HOW SHE LIES · SEEN FROM BEHIND · SIMPLIFIED', None)
    cx, cy = W / 2, 560
    roll = math.radians(135) * ease_in_out(ramp(t, 0.3, max(1.2, d * 0.6)))
    cr.save(); cr.translate(cx, cy); cr.rotate(roll)
    w2, h2 = 150, 110
    cr.move_to(-w2, -h2); cr.line_to(w2, -h2); cr.line_to(w2, h2 - 40); cr.curve_to(w2, h2, w2 - 40, h2, w2 - 60, h2)
    cr.line_to(-w2 + 60, h2); cr.curve_to(-w2 + 40, h2, -w2, h2, -w2, h2 - 40); cr.close_path()
    cr.set_source_rgba(0.30, 0.32, 0.34, 1); cr.fill_preserve(); cr.set_source_rgba(*CY, 0.6); cr.set_line_width(3); cr.stroke()
    cr.set_source_rgba(*OR, 1); cr.set_line_width(8); cr.move_to(-w2, -h2); cr.line_to(w2, -h2); cr.stroke()
    cr.set_source_rgba(*RD, 1); cr.set_line_width(8); cr.move_to(-w2, -h2 + 10); cr.line_to(-w2, h2 - 40); cr.stroke()
    cr.restore()
    def lab(s, px_, py_, col):
        x = cx + px_ * math.cos(roll) - py_ * math.sin(roll); y = cy + px_ * math.sin(roll) + py_ * math.cos(roll)
        font(cr, MONO, 22, bold=True); text(cr, s, x, y + 8, col, 1, 'center', tracking=3)
    lab('DECK', 0, -h2 - 40, OR); lab('BOTTOM', 0, h2 + 40, WH); lab('LEFT SIDE', -w2 - 90, 0, RD); lab('RIGHT SIDE', w2 + 95, 0, WH)
    cr.set_source_rgba(0.35, 0.31, 0.24, 1); cr.rectangle(0, 760, W, H - 760); cr.fill()
    a = ramp(t, TT('G47', 0, d * 0.6), 0.4)
    tag(cr, 'ON HER RIGHT SIDE · ROLLED ABOUT 135°', W / 2, 300, WH, ramp(t, 0.4, 0.4), 26, 'center')
    tag(cr, 'HER LEFT SIDE FACES UP · THE SIDE THAT WAS HIT', W / 2, 860, RD, a, 24, 'center')


@reg('G48')
def g48(cr, t, d):
    backdrop(cr, 'G48', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'A CORRECTION', 240, 330, 32, OR, t=t, start=0.0, bold=True)
    wrong = TT('G48', 0, d * 0.6)
    a = ramp(t, wrong, 0.4)
    head(cr, 'OUR VIDEO 4: "SHE LIES IN TWO HALVES"', 330, 470, 56, WH, t=t, start=0.3)
    if a > 0: tick(cr, 270, 452, 1.4, RD, a, ok=False)
    k = ramp(t, wrong, 0.5)
    if k > 0:
        cr.set_source_rgba(*RD, 0.8 * k); cr.set_line_width(5); cr.move_to(330, 452); cr.line_to(330 + 1250 * ease_out(k), 452); cr.stroke()
    st = wrong + 0.5
    b = ramp(t, st, 0.4)
    head(cr, 'SHE IS IN ONE PIECE, CRACKED NEAR THE MIDDLE', 330, 600, 56, WH, t=t, start=st)
    if b > 0: tick(cr, 270, 582, 1.4, GN, b, ok=True)
    mono(cr, 'SOURCE: STRAITS OF MACKINAC SHIPWRECK PRESERVE · DIVERS IN OUR COMMENTS', 242, 700, 24, GR, t=t, start=st + 0.5)


@reg('G49')
def g49(cr, t, d):
    title_card(cr, 'G49', t, d, 'TO EVERYONE WHO DIVES HER AND TOLD US', 'THANK YOU, DIVERS', 'SOURCE: STRAITS OF MACKINAC SHIPWRECK PRESERVE', size=130,
               line_col=GR)


SUSPECTS = ['THE\nCAPTAIN', 'THE\nCOMPANY', 'THE FOG\n& THE OTHER SHIP']
SUS_COLS = [OR, RD, CY]


def suspects(cr, gid, t, d, shown, flip_at=None, kicker='THREE SUSPECTS', subs=None, hi=None):
    backdrop(cr, gid, t, d, dark=0.36); hud(cr, t)
    mono(cr, kicker, W / 2, 330, 32, OR, align='center', t=t, start=0.0, bold=True)
    big = 1e6
    fd = [(-1 if i < shown else (flip_at if (i == shown and flip_at is not None) else big)) for i in range(3)]
    cards(cr, t, SUSPECTS, [0.05, 0.1, 0.15], cols=SUS_COLS, y=420, w=500, h=280, face_down=fd, size=50, subs=subs)


@reg('G50')
def g50(cr, t, d):
    suspects(cr, 'G50', t, d, 0, kicker='WHO WAS TO BLAME? · THE EVIDENCE')


@reg('G51')
def g51(cr, t, d):
    suspects(cr, 'G51', t, d, 0, flip_at=0.1, subs=['CAPT. MARTIN JOPPICH', '', ''])


@reg('G52')
def g52(cr, t, d):
    evidence(cr, 'G52', t, d, 'U.S. COAST GUARD · 1965', ['4 COUNTS OF', 'FAULTY SEAMANSHIP'],
             'Including failing to slow down in fog', size=90, y0=460, col=OR)


@reg('G53')
def g53(cr, t, d):
    evidence(cr, 'G53', t, d, 'THE COAST GUARD BOARD ALSO FOUND (AS REPORTED)', ['HE MISJUDGED THE DANGER TO HIS CREW', 'AND THE TIME HE HAD LEFT TO BEACH HER'],
             None, size=58, y0=480, col=OR)


@reg('G54')
def g54(cr, t, d):
    backdrop(cr, 'G54', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'THE CAPTAIN · 1965', W / 2, 330, 30, CY, align='center', t=t, start=0.0, bold=True)
    stamp(cr, 'GUILTY PLEA', W / 2, 500, t, 0.2, 90, OR)
    stamp(cr, 'LICENSE SUSPENDED · 1 YEAR', W / 2, 690, t, TT('G54', 0, d * 0.45), 64, RD, angle=0.04)


@reg('G55')
def g55(cr, t, d):
    suspects(cr, 'G55', t, d, 1, flip_at=0.1, subs=['CAPT. MARTIN JOPPICH', 'UNITED STATES STEEL', ''])


@reg('G56')
def g56(cr, t, d):
    card_quote(cr, 'G56', t, d, ['"common practice ... to order', 'its ships to proceed at full', 'speed ahead in the fog"'],
               'FEDERAL COURT, 1967 · AS QUOTED BY THE APPEALS COURT, 1969', size=72)


@reg('G57')
def g57(cr, t, d):
    card_quote(cr, 'G57', t, d, ['"... and to deviate from', 'recommended courses', 'published by the United', 'States Coast Guard"'],
               'FEDERAL COURT, 1967 · AS QUOTED BY THE APPEALS COURT, 1969', size=66)


@reg('G58')
def g58(cr, t, d):
    evidence(cr, 'G58', t, d, 'THE JUDGE ALSO FOUND', ['"CALLOUS DISREGARD"', 'FOR THE CREW'],
             'Company officials did not step in and stop the run for the beach', size=88, y0=470, col=RD)


@reg('G59')
def g59(cr, t, d):
    title_card(cr, 'G59', t, d, 'FEDERAL COURT · OHIO · 1967', 'PUNITIVE DAMAGES', 'MONEY MEANT AS A PUNISHMENT · AGAINST UNITED STATES STEEL', size=130)


@reg('G60')
def g60(cr, t, d):
    card_quote(cr, 'G60', t, d, ['"a tragic error in judgment"', '"good faith"'],
               'U.S. COURT OF APPEALS, SIXTH CIRCUIT, 1969 · ON THE RUN FOR THE BEACH', size=84)


@reg('G61')
def g61(cr, t, d):
    backdrop(cr, 'G61', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'AFTER THE APPEAL · 1969', 240, 330, 32, CY, t=t, start=0.0, bold=True)
    rows = [('THE PUNISHMENT', 'THROWN OUT', RD, False), ('COMPENSATION FOR THE FAMILIES', 'STOOD', GN, True)]
    for i, (what, res, col, ok) in enumerate(rows):
        st = TT('G61', i, 0.3 + i * d * 0.4); a = ramp(t, st, 0.4)
        y = 480 + i * 170
        head(cr, what, 330, y, 64, WH, t=t, start=st)
        if a > 0: tick(cr, 270, y - 22, 1.4, col, a, ok=ok)
        mono(cr, res, 334, y + 60, 32, col, t=t, start=st + 0.3, bold=True)


@reg('G62')
def g62(cr, t, d):
    backdrop(cr, 'G62', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'AUTHOR', W / 2, 330, 30, CY, align='center', t=t, start=0.0, bold=True)
    head(cr, 'L. STEPHEN COX', W / 2, 470, 120, WH, align='center', t=t, start=0.1)
    mono(cr, 'QUESTIONED MANY OF THE SURVIVORS', W / 2, 590, 32, OR, align='center', t=t, start=0.5, bold=True)
    mono(cr, 'ARGUES THE COMPANY DESERVED MORE OF THE BLAME', W / 2, 650, 32, WH, align='center', t=t, start=1.0, bold=True)


@reg('G63')
def g63(cr, t, d):
    backdrop(cr, 'G63', t, d, dark=0.36); hud(cr, t)
    a = ramp(t, 0, 0.4)
    x, y, w, h = 300, 280, 330, 470
    box(cr, x, y, w, h, 10, fill=(0.10, 0.12, 0.13), fa=0.95 * a, stroke=OR, sa=0.8 * a, lw=3)
    cr.set_source_rgba(*OR, 0.8 * a); cr.rectangle(x + 30, y + 60, w - 60, 6); cr.fill(); cr.rectangle(x + 30, y + h - 80, w - 60, 6); cr.fill()
    head(cr, 'THE CEDARVILLE', 720, 470, 96, WH, t=t, start=0.2)
    head(cr, 'CONSPIRACY', 720, 580, 96, OR, t=t, start=0.4)
    mono(cr, 'L. STEPHEN COX · 2005 · UNIVERSITY OF MICHIGAN PRESS', 724, 660, 26, GR, t=t, start=0.8, bold=True)


@reg('G64')
def g64(cr, t, d):
    suspects(cr, 'G64', t, d, 2, flip_at=0.1, subs=['CAPT. MARTIN JOPPICH', 'UNITED STATES STEEL', 'TOPDALSFJORD'])


@reg('G65')
def g65(cr, t, d):
    backdrop(cr, 'G65', t, d, dark=0.36); hud(cr, t)
    for i, (big_, lab, col) in enumerate((('2', 'CAPTAINS · 2 PLANS', OR), ('NO', 'RADIO CONTACT BETWEEN THEM', RD))):
        cx = W / 2 + (-380 if i == 0 else 380); st = 0.1 + i * 0.6
        font(cr, HEAD, 260); text(cr, big_, cx, 600, col, ramp(t, st, 0.3), 'center')
        mono(cr, lab, cx, 690, 36, WH, align='center', t=t, start=st + 0.2, bold=True)


@reg('G66')
def g66(cr, t, d):
    backdrop(cr, 'G66', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'YOUR VERDICT', W / 2, 300, 34, OR, align='center', t=t, start=0.0, bold=True)
    cards(cr, t, ['THE\nCAPTAIN', 'THE\nCOMPANY', 'THE\nFOG', 'ALL\nTHREE'], [0.1, 0.25, 0.4, 0.55], cols=[OR, RD, CY, WH], y=380, w=360, h=250, size=50)
    comment_cta(cr, t, d, 'YOUR VERDICT IN THE COMMENTS  ↓', y=760, start=TT('G66', 0, d * 0.4))


@reg('G67')
def g67(cr, t, d):
    backdrop(cr, 'G67', t, d, dark=0.34); hud(cr, t, 'GREAT LAKES FILES', None)
    mono(cr, 'IN MEMORY', W / 2, 400, 34, OR, align='center', t=t, start=0.0, bold=True)
    head(cr, 'THE 10 MEN OF THE CEDARVILLE', W / 2, 540, 92, WH, align='center', t=t, start=0.2)
    mono(cr, 'STRAITS OF MACKINAC · 7 MAY 1965', W / 2, 620, 32, CY, align='center', t=t, start=0.6, bold=True)


@reg('G68')
def g68(cr, t, d):
    sub_anim(cr, 'G68', t, d, 'FOR MORE STORIES FROM THESE WATERS', kicker='ONE TAP')


@reg('G69')
def g69(cr, t, d):
    backdrop(cr, 'G69', t, d, blur=4, dark=0.62)
    g = cairo.LinearGradient(0, 0, W * 0.6, 0); g.add_color_stop_rgba(0, 0.01, 0.02, 0.03, 0.85); g.add_color_stop_rgba(1, 0.01, 0.02, 0.03, 0)
    cr.set_source(g); cr.paint()
    hud(cr, t, 'GREAT LAKES FILES', None)
    mono(cr, 'END OF FILE 07', 140, 360, 30, OR, t=t, start=0.2, bold=True)
    head(cr, 'THANKS FOR', 134, 500, 110, WH, t=t, start=0.4)
    head(cr, 'WATCHING', 134, 620, 110, WH, t=t, start=0.6)
    mono(cr, 'UNDER THE MACKINAC BRIDGE  →', 140, 740, 32, CY, t=t, start=1.4, bold=True)
    mono(cr, 'SUBSCRIBE FOR THE NEXT ONE', 140, 800, 28, WH, t=t, start=2.0, bold=True)
