"""Every graphic in video 8 (the salt sea under Lake Erie), keyed by its G number in video-08/edit-plan.json.
Selected by render.py when GFX_SET=video8.

Built on the case-file blocks of videos 3 to 7, with its own look: a journey down through the rock. The core is
the DESCENT, a cross-section from the lake surface to the salt with a depth counter and a time counter side by side.
Colours: salt white and warm salt-lamp amber for the salt and the mines, cold blue for water (the danger in this
story), red for collapse and damage, green for what the record shows. The cross-sections are simplified and not to
scale, and say so. Maps of eastern Lake Erie use the full-resolution coastline. The salt's extent and the Michigan
Basin are approximate and say so. Quotes are only the words found quoted in the sources (scripts/08-salt-sea.md).
The bottom of the frame stays clear for the captions.
"""
import math, os, json, re
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance
from style import *
import maps
from maps import View, LAKES, ISLANDS, basemap, _poly, _load
import video3 as v3

G = {}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
V8 = os.path.join(ROOT, 'video-08')

OR = (1.0, 0.72, 0.38)          # salt-lamp amber: the salt, the mines
CY = (0.78, 0.88, 0.90)         # pale salt-teal: labels
WH = (0.96, 0.95, 0.92)
GR = (0.72, 0.75, 0.76)
RD = (1.0, 0.38, 0.30)          # collapse, damage
GN = (0.52, 0.88, 0.64)         # what the record shows
BL = (0.38, 0.72, 1.0)          # water: the danger in this story
SALT = (0.90, 0.86, 0.80)

_swap = {v3.OR: OR, v3.CY: CY}
v3.OR, v3.CY, v3.WH, v3.GR = OR, CY, WH, GR
for _f in list(vars(v3).values()):
    if callable(_f) and getattr(_f, '__module__', '') == 'video3' and getattr(_f, '__defaults__', None):
        _f.__defaults__ = tuple(_swap.get(x, x) if isinstance(x, tuple) else x for x in _f.__defaults__)
v3.hud.__defaults__ = ('FILE 08 · UNDER LAKE ERIE', '41°30′N  81°43′W', 1.0)
HEAD, MONO, BODY = v3.HEAD, v3.MONO, v3.BODY


# ---------------------------------------------------------------- the picture behind each graphic
def _prev_images():
    p = os.path.join(V8, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V8, 'shots-untimed.json')
    try:
        plan = json.load(open(p))
    except Exception:
        return {}
    out, prev = {}, ('video-08', 1)
    for s in plan:
        if s['kind'] == 'G': out[s['gid']] = prev
        elif re.match(r'V\d$', s['kind']): prev = ('video-%02d' % int(s['kind'][1]), s['img'])
        elif s.get('img'): prev = ('video-08', s['img'])
    return out


BACK = _prev_images()
try:
    _TT = json.load(open(os.path.join(V8, 'gfx-times.json')))      # when key words land inside a graphic (from the voice)
except Exception:
    _TT = {}


def TT(gid, i, default):
    v = _TT.get(gid)
    return max(0.15, v[i]) if v and i < len(v) and v[i] is not None and v[i] > 0 else default


_SURF = {}


def _src(folder, n):
    return os.path.join(ROOT, folder, 'images', '%03d.jpg' % n)


def _bg(folder, n, blur, dark):
    d = os.path.join(V8, 'build', 'bg'); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'v8-%s-%03d-%d-%d.png' % (folder[-2:], n, blur, int(dark * 100)))
    if not os.path.exists(out):
        cf = os.path.join(ROOT, folder, 'images', 'crops.json')
        crops = json.load(open(cf)) if os.path.exists(cf) else {}
        im = Image.open(_src(folder, n)).convert('RGB')
        if '%03d' % n in crops: im = im.crop(tuple(crops['%03d' % n]))
        w, h = im.size
        if w / h > 16 / 9: nw = int(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
        else: nh = int(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
        im = im.resize((2112, 1188), Image.LANCZOS)
        if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
        im = ImageEnhance.Brightness(im).enhance(dark)
        tmp = out + '.%d.tmp.png' % os.getpid()
        im.save(tmp); os.replace(tmp, out)
    return out


def backdrop(cr, gid, t, d, blur=14, dark=0.56, n=None):
    folder, img = ('video-08', n) if n else BACK.get(gid, ('video-08', 1))
    if not os.path.exists(_src(folder, img)):
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.13, 0.13, 0.13); g.add_color_stop_rgb(1, 0.04, 0.04, 0.05)
        cr.set_source(g); cr.paint()
    else:
        key = (folder, img, blur, dark)
        if key not in _SURF: _SURF[key] = cairo.ImageSurface.create_from_png(_bg(folder, img, blur, dark))
        s = _SURF[key]
        z = 1.0 + 0.05 * (t / max(d, 0.1))
        cr.save(); cr.translate(W / 2, H / 2); cr.scale(z * W / 2112, z * H / 1188)
        cr.translate(-2112 / 2, -1188 / 2); cr.set_source_surface(s, 0, 0); cr.paint(); cr.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 100, W / 2, H / 2, W * 0.7)
    g.add_color_stop_rgba(0, 0.03, 0.03, 0.03, 0.34); g.add_color_stop_rgba(0.6, 0.03, 0.03, 0.03, 0.22)
    g.add_color_stop_rgba(1, 0.03, 0.03, 0.03, 0.58)
    cr.set_source(g); cr.paint()


v3.backdrop = backdrop
from video3 import (head, mono, body, bar, box, stamp, count, sonar, cursor, bell, thumb, sub_button, comment_box,
                    card_quote)
_hud3 = v3.hud


def hud(cr, t, label='FILE 08 · UNDER LAKE ERIE', coords=None, a=1.0):
    """The case-file frame without coordinates: the channel name sits in the top-right corner."""
    _hud3(cr, t, label, None, a)


v3.hud = hud


def reg(gid):
    def deco(fn):
        G[gid] = fn; return fn
    return deco


def tag(cr, s, x, y, col, a, size=22, align='left'):
    if a <= 0: return
    font(cr, MONO, size, bold=True); w = text_width(cr, s, 2)
    if align == 'right': x -= w
    elif align == 'center': x -= w / 2
    box(cr, x - 12, y - size - 6, w + 24, size + 20, 6, fill=(0.03, 0.03, 0.04), fa=0.85 * a)
    text(cr, s, x, y, col, a, tracking=2)


def tick(cr, x, y, s, col, a, ok=True):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgba(*col, a); cr.set_line_width(9); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if ok: cr.move_to(-22, 2); cr.line_to(-6, 18); cr.line_to(24, -20)
    else: cr.move_to(-18, -18); cr.line_to(18, 18); cr.move_to(18, -18); cr.line_to(-18, 18)
    cr.stroke(); cr.restore()


def qmark(cr, x, y, size, col, a):
    if a <= 0: return
    font(cr, HEAD, size); text(cr, '?', x, y + size * 0.36, col, a, 'center')


def arrow_line(cr, p0, p1, col, a, width=5, head_=18, k=1.0):
    if a <= 0 or k <= 0: return
    x1, y1 = p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k
    ang = math.atan2(y1 - p0[1], x1 - p0[0])
    cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(*p0); cr.line_to(x1 - math.cos(ang) * head_ * 0.6, y1 - math.sin(ang) * head_ * 0.6); cr.stroke()
    cr.save(); cr.translate(x1, y1); cr.rotate(ang)
    cr.move_to(4, 0); cr.line_to(-head_, -head_ * 0.6); cr.line_to(-head_, head_ * 0.6); cr.close_path(); cr.fill(); cr.restore()


def dash_path(cr, pts, t, start, dur, col, width=5, a=1.0, head_=True, dashes=(18, 12)):
    k = ease_in_out(ramp(t, start, dur))
    if k <= 0: return
    L = [0.0]
    for p, q in zip(pts, pts[1:]): L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    goal = L[-1] * k
    cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_dash(list(dashes) if dashes else []); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(*pts[0]); end = pts[0]; ang = 0
    for i in range(1, len(pts)):
        ang = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        if L[i] <= goal:
            cr.line_to(*pts[i]); end = pts[i]
        else:
            f = (goal - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            end = (pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f)
            cr.line_to(*end); break
    cr.stroke(); cr.set_dash([])
    if head_:
        cr.save(); cr.translate(*end); cr.rotate(ang)
        cr.move_to(4, 0); cr.line_to(-18, -11); cr.line_to(-18, 11); cr.close_path()
        cr.set_source_rgba(*col, a); cr.fill(); cr.restore()


def crystal(cr, x, y, s, a, col=SALT):
    """A salt crystal: a small cube in three faces."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    top = [(0, -50), (52, -24), (0, 2), (-52, -24)]
    left = [(-52, -24), (0, 2), (0, 60), (-52, 34)]
    right = [(52, -24), (0, 2), (0, 60), (52, 34)]
    for face, sh in ((top, 1.0), (left, 0.72), (right, 0.86)):
        cr.move_to(*face[0])
        for p in face[1:]: cr.line_to(*p)
        cr.close_path(); cr.set_source_rgba(col[0] * sh, col[1] * sh, col[2] * sh, a); cr.fill_preserve()
        cr.set_source_rgba(1, 1, 1, 0.5 * a); cr.set_line_width(2); cr.stroke()
    cr.restore()


def snowflake(cr, x, y, r, a, col=CY):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.set_source_rgba(*col, a); cr.set_line_width(max(3, r / 10)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(6):
        cr.save(); cr.rotate(k * math.pi / 3)
        cr.move_to(0, 0); cr.line_to(0, -r)
        for f in (0.45, 0.72):
            cr.move_to(0, -r * f); cr.line_to(-r * 0.22, -r * (f + 0.2)); cr.move_to(0, -r * f); cr.line_to(r * 0.22, -r * (f + 0.2))
        cr.stroke(); cr.restore()
    cr.restore()


def drop_icon(cr, x, y, s, col, a):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(0, -60); cr.curve_to(20, -28, 42, -4, 42, 20); cr.curve_to(42, 46, 22, 62, 0, 62)
    cr.curve_to(-22, 62, -42, 46, -42, 20); cr.curve_to(-42, -4, -20, -28, 0, -60); cr.close_path()
    cr.set_source_rgba(*col, a); cr.fill(); cr.restore()


def flame_icon(cr, x, y, s, col, a):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(0, -66); cr.curve_to(30, -30, 46, 0, 40, 26); cr.curve_to(34, 52, 16, 62, 0, 62)
    cr.curve_to(-16, 62, -34, 52, -40, 26); cr.curve_to(-44, 6, -30, -10, -20, -20); cr.curve_to(-18, -2, -8, 6, -4, 4)
    cr.curve_to(-10, -24, -6, -46, 0, -66); cr.close_path()
    cr.set_source_rgba(*col, a); cr.fill(); cr.restore()


# ---------------------------------------------------------------- card layouts
def big_number(cr, gid, t, d, num, label, sub=None, kicker=None, color=OR, suffix='', prefix='', size=280):
    backdrop(cr, gid, t, d); hud(cr, t)
    if kicker: mono(cr, kicker, W / 2, 330, 32, CY, align='center', t=t, start=0.0, bold=True)
    v = count(t, 0.05, min(1.0, d * 0.4), num)
    font(cr, HEAD, size); text(cr, prefix + '{:,}'.format(v) + suffix, W / 2, 590, color, ramp(t, 0, 0.25), 'center', tracking=-3)
    mono(cr, label, W / 2, 685, 40, WH, align='center', t=t, start=0.35, bold=True, cps=60)
    if sub: body(cr, sub, W / 2, 752, 34, GR, align='center', t=t, start=0.7)


def title_card(cr, gid, t, d, kicker, title, line=None, size=150, dark=0.42, color=WH, y=560, line_col=OR, line2=None):
    backdrop(cr, gid, t, d, dark=dark); hud(cr, t)
    mono(cr, kicker, W / 2, y - 160, 32, CY, align='center', t=t, start=0.0, bold=True, cps=60)
    head(cr, title, W / 2, y, size, color, align='center', t=t, start=0.1)
    bar(cr, W / 2 - 260, y + 45, 520, t, 0.35, color=OR)
    if line: mono(cr, line, W / 2, y + 120, 32, line_col, align='center', t=t, start=0.5, bold=True, cps=60)
    if line2: mono(cr, line2, W / 2, y + 175, 28, WH, align='center', t=t, start=0.9, bold=True, cps=60)


def evidence(cr, gid, t, d, kicker, lines, source=None, size=64, y0=420, col=OR, step=0.5):
    backdrop(cr, gid, t, d, dark=0.40); hud(cr, t)
    k = ramp(t, 0, 0.35)
    box(cr, 180, y0 - 150, W - 360, 150 + len(lines) * size * 1.3 + (90 if source else 40), 18, fill=(0.03, 0.03, 0.04), fa=0.78 * k,
        stroke=col, sa=0.5 * k, lw=2)
    mono(cr, kicker, 240, y0 - 70, 30, col, t=t, start=0.05, bold=True, cps=60)
    for i, ln in enumerate(lines):
        st = TT(gid, i, 0.3 + i * step)
        head(cr, ln, 240, y0 + 30 + i * size * 1.3, size, WH, t=t, start=st)
    if source: mono(cr, source, 242, y0 + 30 + (len(lines) - 1) * size * 1.3 + 80, 24, GR, t=t, start=0.6 + len(lines) * 0.4)


def location(cr, gid, t, d, kicker, name, rows, col=OR, size=110):
    """A place card: kicker, big name, a column of facts."""
    backdrop(cr, gid, t, d, dark=0.40); hud(cr, t)
    g = cairo.LinearGradient(0, 0, W * 0.75, 0); g.add_color_stop_rgba(0, 0.02, 0.02, 0.03, 0.7); g.add_color_stop_rgba(1, 0.02, 0.02, 0.03, 0)
    cr.set_source(g); cr.paint()
    mono(cr, kicker, 160, 300, 30, col, t=t, start=0.0, bold=True, cps=60)
    head(cr, name, 152, 300 + size * 1.05, size, WH, t=t, start=0.15)
    bar(cr, 160, 300 + size * 1.05 + 40, 420, t, 0.4, color=col)
    for i, r in enumerate(rows):
        st = TT(gid, i, 0.6 + i * 0.45)
        y = 300 + size * 1.05 + 120 + i * 62
        a = ramp(t, st, 0.35)
        if a > 0: circle(cr, 172, y - 11, 6, col, a)
        mono(cr, r, 196, y, 32, WH, t=t, start=st, bold=True, cps=60)


def lower_third(cr, gid, t, d, name, role, place_):
    """A name tag over the picture it follows (top of frame: captions sit at the bottom)."""
    backdrop(cr, gid, t, d, blur=0, dark=0.86)
    k = ramp(t, 0.1, 0.4)
    x, y = 110, 120
    font(cr, HEAD, 64); w = max(text_width(cr, name) + 80, 700)
    box(cr, x, y, w * k, 190, 10, fill=(0.03, 0.03, 0.04), fa=0.86)
    cr.set_source_rgba(*OR, k); cr.rectangle(x, y, 10, 190); cr.fill()
    head(cr, name, x + 40, y + 88, 64, WH, t=t, start=0.25)
    mono(cr, role, x + 42, y + 140, 26, OR, t=t, start=0.5, bold=True, cps=60)
    mono(cr, place_, x + 42, y + 176, 22, CY, t=t, start=0.8, bold=True, cps=60)


def cards(cr, t, items, starts, cols=None, y=430, w=440, h=250, size=None, subs=None, hi=None, hi_at=None):
    n = len(items); gap = 44
    x0 = W / 2 - (n * w + (n - 1) * gap) / 2
    for i, (word, st) in enumerate(zip(items, starts)):
        k = ramp(t, st, 0.35)
        if k <= 0: continue
        col = cols[i] if cols else CY
        x = x0 + i * (w + gap); yy = y + 40 * (1 - ease_out(k))
        lit = hi is not None and hi_at is not None and t > hi_at
        dim = 0.35 if (lit and i != hi) else 1.0
        if lit and i == hi:
            sonar(cr, x + w / 2, yy + h / 2, t - hi_at, GN, r0=w * 0.4, rings=2, a=0.6, rmax=80)
        box(cr, x, yy, w, h, 22, fill=(0.03, 0.03, 0.04), fa=0.9 * k, stroke=GN if (lit and i == hi) else col, sa=0.8 * k * dim, lw=4 if lit and i == hi else 3)
        font(cr, MONO, 26, bold=True); text(cr, 'ABC'[i] if n <= 3 else '%d' % (i + 1), x + 30, yy + 52, col, k * dim)
        lines = word.split('\n')
        sz = size or (50 if max(len(l) for l in lines) < 12 else 40)
        font(cr, HEAD, sz)
        for j, l in enumerate(lines):
            text(cr, l, x + w / 2, yy + h * 0.62 + (j - (len(lines) - 1) / 2) * sz * 1.1, WH, k * dim, 'center')
        if subs and subs[i]:
            font(cr, MONO, 20, bold=True); text(cr, subs[i], x + w / 2, yy + h - 26, col, 0.9 * k * dim, 'center', tracking=2)


def comment_cta(cr, t, d, s='COMMENT  ↓', y=800, start=None):
    k = ramp(t, d * 0.55 if start is None else start, 0.4)
    if k <= 0: return
    p = 1 + 0.05 * math.sin(t * 6)
    cr.save(); cr.translate(W / 2, y); cr.scale(p, p)
    font(cr, BODY, 40, bold=True); w = text_width(cr, s)
    box(cr, -w / 2 - 50, -50, w + 100, 92, 46, fill=(0.86, 0.13, 0.13), fa=k)
    text(cr, s, 0, 14, WH, k, 'center')
    cr.restore()


def checklist(cr, gid, t, d, kicker, items, starts, marks=None, y0=420, size=60, col=BL):
    """Open questions with empty boxes; marks: per item None (open), True (tick) or False (cross)."""
    backdrop(cr, gid, t, d, dark=0.38); hud(cr, t)
    mono(cr, kicker, 300, y0 - 110, 30, col, t=t, start=0.0, bold=True, cps=60)
    for i, (it, st) in enumerate(zip(items, starts)):
        a = ramp(t, st, 0.4)
        if a <= 0: continue
        y = y0 + i * size * 1.55
        box(cr, 300, y - size * 0.75, size * 0.8, size * 0.8, 8, stroke=col, sa=a, lw=4)
        m = marks[i] if marks else None
        if m is None: qmark(cr, 300 + size * 0.4, y - size * 0.35, size * 0.6, col, 0.8 * a)
        else: tick(cr, 300 + size * 0.4, y - size * 0.35, size / 60, GN if m else RD, a, ok=m)
        head(cr, it, 300 + size * 1.25, y, size, WH, a=a)


def bars_h(cr, t, rows, x0, y0, wmax, vmax, start=0.2, step=0.4, h=64, gap=40, fmt='{:,}', unit=''):
    """Horizontal bars: rows of (label, value, colour)."""
    for i, (lab, val, col) in enumerate(rows):
        st = start + i * step; k = ease_out(ramp(t, st, 0.9))
        if k <= 0: continue
        y = y0 + i * (h + gap)
        mono(cr, lab, x0, y - 14, 26, CY, t=t, start=st, bold=True, cps=60)
        box(cr, x0, y, max(2, wmax * val / vmax * k), h, 6, fill=col, fa=0.9)
        font(cr, HEAD, h * 0.8); text(cr, fmt.format(int(round(val * k))) + unit, x0 + wmax * val / vmax * k + 24, y + h * 0.8, WH, ramp(t, st, 0.3))


# ================================================================ THE DESCENT
# A simplified column of the rock under the Cleveland mine. Depths in feet, display units in pixels at zoom 1.
LAYERS = [
    # name, top ft, bottom ft, height units, colour, age label
    ('LAKE ERIE', 0, 56, 240, (0.12, 0.30, 0.36)),
    ('MUD, SAND & CLAY · LEFT BY THE ICE', 56, 130, 170, (0.38, 0.31, 0.22)),
    ('DARK SHALE · DEVONIAN', 130, 700, 380, (0.15, 0.15, 0.17)),
    ('LIMESTONE & DOLOMITE · OLD SEAS', 700, 1800, 560, (0.50, 0.47, 0.41)),
    ('ROCK SALT', 1800, 2150, 400, (0.86, 0.82, 0.75)),
]
SKY_U = 160                                      # sky above the lake
BANDS = [(700, 860, 'aq'), (860, 960, 'seal'), (960, 1180, 'aq'), (1180, 1290, 'seal'), (1290, 1520, 'aq'), (1520, 1800, 'seal')]
AQ, SEAL = (0.27, 0.42, 0.55), (0.34, 0.35, 0.37)
TOTAL_U = SKY_U + sum(l[3] for l in LAYERS)
COL_X0, COL_X1 = 110, 1230                        # the column on screen
AGES = [(0, 0), (56, 15000), (130, 20000), (130.001, 360e6), (700, 380e6), (1800, 418e6), (1800.001, 420e6), (2150, 420e6)]


def u_of(ft):
    """Display units from the top of the sky to a depth."""
    u = SKY_U
    for name, a, b, h, c in LAYERS:
        if ft <= b: return u + h * (ft - a) / (b - a)
        u += h
    return u


def age_of(ft):
    for (f0, y0), (f1, y1) in zip(AGES, AGES[1:]):
        if ft <= f1: return y0 + (y1 - y0) * (ft - f0) / max(1e-9, f1 - f0)
    return AGES[-1][1]


def fmt_age(y):
    if y < 1: return 'TODAY'
    if y < 1e6: return '{:,} YEARS AGO'.format(int(round(y, -2 if y > 2000 else 0)))
    return '{:,} MILLION YEARS AGO'.format(int(round(y / 1e6)))


_COL = None


def _column():
    """The column, drawn once at zoom 1 with its textures: sky, water, mud, shale, bands, salt."""
    global _COL
    if _COL is not None: return _COL
    w, h = COL_X1 - COL_X0, int(TOTAL_U) + 2
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    rng = np.random.default_rng(8)
    g = cairo.LinearGradient(0, 0, 0, SKY_U); g.add_color_stop_rgb(0, 0.10, 0.13, 0.16); g.add_color_stop_rgb(1, 0.30, 0.36, 0.40)
    c.set_source(g); c.rectangle(0, 0, w, SKY_U); c.fill()
    for name, a, b, hh, col in LAYERS:
        y0, y1 = u_of(a), u_of(b)
        if name == 'LAKE ERIE':
            g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgb(0, 0.20, 0.42, 0.48); g.add_color_stop_rgb(1, 0.07, 0.19, 0.24)
            c.set_source(g)
        else:
            c.set_source_rgb(*col)
        c.rectangle(0, y0, w, y1 - y0); c.fill()
        if name.startswith('LIMESTONE'):
            for fa, fb, kind in BANDS:
                ya, yb = u_of(fa), u_of(fb)
                base = AQ if kind == 'aq' else SEAL
                c.set_source_rgb(*base); c.rectangle(0, ya, w, yb - ya); c.fill()
                c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(2); c.move_to(0, ya); c.line_to(w, ya); c.stroke()
        # texture
        n = int((y1 - y0) * w / 900)
        if name == 'LAKE ERIE':
            for _ in range(n // 3):
                x, y = rng.random() * w, y0 + rng.random() * (y1 - y0)
                c.set_source_rgba(1, 1, 1, 0.05); c.rectangle(x, y, 20 + 40 * rng.random(), 2); c.fill()
        else:
            for _ in range(n):
                x, y = rng.random() * w, y0 + rng.random() * (y1 - y0)
                sh = rng.random()
                if name.startswith('DARK SHALE'):
                    c.set_source_rgba(1, 1, 1, 0.05 * sh); c.rectangle(x, y, 30 + 60 * rng.random(), 2); c.fill()
                elif name.startswith('ROCK SALT'):
                    c.set_source_rgba(0.55, 0.45, 0.38, 0.25 * sh); c.rectangle(x, y, 4 + 8 * rng.random(), 4 + 8 * rng.random()); c.fill()
                else:
                    c.set_source_rgba(0, 0, 0, 0.18 * sh); c.arc(x, y, 1.5 + 3 * rng.random(), 0, 2 * math.pi); c.fill()
        c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.move_to(0, y0); c.line_to(w, y0); c.stroke()
    # the lake surface
    c.set_source_rgba(0.75, 0.88, 0.92, 0.8); c.set_line_width(3); c.move_to(0, SKY_U)
    for x in range(0, w + 20, 20): c.line_to(x, SKY_U + 3 * math.sin(x / 37))
    c.stroke()
    s.flush()
    _COL = s
    return s


def descent(cr, gid, t, d, ft=(0, 0), yrs=None, move=(0.2, None), zoom=1.0, focus=None, hi=None, hi_at=0.3, label=None,
            notes=(), probe=True, counters=True, bg=True, seal_glow=None):
    """The descent graphic. ft: depth from -> to; yrs: years from -> to (default: the age of each depth);
    move: (start, duration) of the move; zoom: column scale; focus: the depth kept on screen (default the probe);
    hi: 'aq' or 'seal' or 'salt' to highlight bands; notes: (text, ft, start, colour) labels on the column."""
    if bg:
        cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint()
    ms, md = move[0], (move[1] if move[1] is not None else max(0.6, d * 0.55))
    k = ease_in_out(ramp(t, ms, md))
    cur = ft[0] + (ft[1] - ft[0]) * k
    if yrs is None:
        age = age_of(cur)
    else:
        la, lb = math.log10(1 + yrs[0]), math.log10(1 + yrs[1])
        age = 10 ** (la + (lb - la) * k) - 1
    fu = u_of(cur if focus is None else focus)
    ycen = 560
    col = _column()
    top = ycen - fu * zoom                      # screen y of unit 0
    top = min(top, 150)                          # don't show empty space above the sky
    top = max(top, H - TOTAL_U * zoom - 40) if TOTAL_U * zoom > H else top
    cr.save(); cr.translate(COL_X0, top); cr.scale(1, zoom)
    cr.set_source_surface(col, 0, 0); cr.get_source().set_filter(cairo.FILTER_GOOD); cr.paint(); cr.restore()
    # column frame
    cr.set_source_rgba(*CY, 0.35); cr.set_line_width(2)
    cr.rectangle(COL_X0, max(0, top), COL_X1 - COL_X0, min(H, top + TOTAL_U * zoom) - max(0, top)); cr.stroke()

    def sy(f): return top + u_of(f) * zoom

    # highlights
    if hi in ('aq', 'seal', 'seal_top'):
        a = ramp(t, hi_at, 0.5)
        for fa, fb, kind in BANDS:
            if hi == 'seal_top' and fa != 1520: continue
            if (hi == 'aq' and kind == 'aq') or (hi in ('seal', 'seal_top') and kind == 'seal'):
                ya, yb = sy(fa), sy(fb)
                if hi == 'aq':
                    cr.set_source_rgba(*BL, 0.35 * a); cr.rectangle(COL_X0, ya, COL_X1 - COL_X0, yb - ya); cr.fill()
                    for j in range(5):                                   # water moving sideways in the band
                        x = COL_X0 + ((t * 120 + j * 230) % (COL_X1 - COL_X0))
                        cr.set_source_rgba(*BL, 0.8 * a); cr.set_line_width(3)
                        cr.move_to(x, (ya + yb) / 2); cr.line_to(x + 50, (ya + yb) / 2); cr.stroke()
                else:
                    gl = 0.6 + 0.4 * math.sin(t * 4) if seal_glow else 1.0
                    cr.set_source_rgba(*OR, 0.9 * a * gl); cr.set_line_width(5)
                    cr.rectangle(COL_X0 + 3, ya + 3, COL_X1 - COL_X0 - 6, yb - ya - 6); cr.stroke()
        if hi == 'aq':
            fa, fb, _ = BANDS[-1]
            ya = sy(fa); a2 = ramp(t, hi_at + 0.6, 0.4)
            for j in range(4):                                             # water stopped at the top of the seal
                x = COL_X0 + 140 + j * 240
                arrow_line(cr, (x, ya - 70), (x, ya - 6), BL, a2, 4, 14)
                tick(cr, x, ya + 26, 0.8, RD, a2, ok=False)
    if hi == 'salt':
        a = ramp(t, hi_at, 0.5); ya, yb = sy(1800), sy(2150)
        cr.set_source_rgba(*OR, 0.8 * a); cr.set_line_width(5); cr.rectangle(COL_X0 + 3, ya + 3, COL_X1 - COL_X0 - 6, yb - ya - 6); cr.stroke()

    # layer names along the left of the column
    for name, a_, b_, hh, c_ in LAYERS:
        ya, yb = sy(a_), sy(b_)
        yl = min(max(ya + 46, 150), yb - 20)
        if yb - ya < 60 or yl < 140 or yl > H - 60: continue
        dark = name.startswith('ROCK SALT')
        font(cr, MONO, 22, bold=True)
        text(cr, name, COL_X0 + 24, yl, (0.12, 0.10, 0.08) if dark else WH, 0.85, tracking=3)
    # depth ticks
    font(cr, MONO, 18)
    for f in (0, 56, 500, 1000, 1500, 1800, 2000):
        y = sy(f)
        if 70 < y < H - 30:
            cr.set_source_rgba(*CY, 0.6); cr.set_line_width(2); cr.move_to(COL_X1, y); cr.line_to(COL_X1 + 16, y); cr.stroke()
            text(cr, '{:,} FT'.format(f), COL_X1 + 22, y + 6, CY, 0.7)
    for s_, f_, st, c_ in notes:
        a = ramp(t, st, 0.4)
        if a > 0: tag(cr, s_, COL_X0 + (COL_X1 - COL_X0) / 2, sy(f_) + 8, c_, a, 24, 'center')
    # the probe
    if probe:
        yp = sy(cur)
        cr.set_source_rgba(*OR, 0.85); cr.set_line_width(2); cr.set_dash([10, 8])
        cr.move_to(COL_X0, yp); cr.line_to(COL_X1 + 60, yp); cr.stroke(); cr.set_dash([])
        xp = COL_X0 + (COL_X1 - COL_X0) * 0.72
        sonar(cr, xp, yp, t, OR, r0=8, rings=2, a=0.9, rmax=60)
        circle(cr, xp, yp, 10, OR, 1)
    # counters
    if counters:
        x = 1340
        box(cr, x - 30, 200, 520, 520, 16, fill=(0.02, 0.02, 0.03), fa=0.85, stroke=CY, sa=0.3)
        mono(cr, 'DEPTH BELOW THE LAKE', x, 270, 24, CY, bold=True)
        num = '{:,}'.format(int(round(cur)))
        font(cr, HEAD, 120); wn = text_width(cr, num, -2); text(cr, num, x, 400, WH, 1.0, tracking=-2)
        font(cr, MONO, 40, bold=True); text(cr, 'FT', x + wn + 18, 400, OR, 1)
        cr.set_source_rgba(*CY, 0.25); cr.rectangle(x, 450, 460, 2); cr.fill()
        mono(cr, 'TIME', x, 510, 24, CY, bold=True)
        s = fmt_age(age)
        if s == 'TODAY':
            font(cr, HEAD, 96); text(cr, 'TODAY', x, 630, OR, 1)
        else:
            num, rest = s.split(' ', 1)
            font(cr, HEAD, 96); text(cr, num, x, 630, OR, 1, tracking=-2)
            mono(cr, rest, x + 4, 690, 26, WH, bold=True)
    hud(cr, t, label or 'FILE 08 · THE DESCENT · SIMPLIFIED, NOT TO SCALE', '41°30′N  81°43′W')
    return sy


# ================================================================ side-on sections of the mine
# A fixed side view: shore on the left with the mine shaft, the lake, the rock, the salt with rooms and pillars.
SEC = dict(sky=150, lake_top=200, floor=265, mud=290, shale=420, lime=570, seal=620, salt=645, salt_bot=835,
           room_top=705, room_bot=755, shore_x=300)


def section(cr, t, d, label=None, rooms=(380, 1820), lake=1.0, shaft=True, pillars=True, seal_hi=0.0, lake_a=1.0,
            labels=True, sink=0.0):
    S = SEC
    cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint()
    g = cairo.LinearGradient(0, 0, 0, S['lake_top']); g.add_color_stop_rgb(0, 0.08, 0.10, 0.12); g.add_color_stop_rgb(1, 0.22, 0.27, 0.30)
    cr.set_source(g); cr.rectangle(0, 0, W, S['lake_top']); cr.fill()

    def surf(x):                                   # the ground surface / lake floor dip when sinking
        if sink <= 0: return 0
        c = (rooms[0] + rooms[1]) / 2; wdt = (rooms[1] - rooms[0]) / 2
        return sink * 60 * max(0.0, 1 - ((x - c) / wdt) ** 2)

    # the land on the shore side
    cr.set_source_rgb(0.20, 0.19, 0.16)
    cr.move_to(0, S['lake_top'] - 40); cr.line_to(S['shore_x'] - 40, S['lake_top'] - 40); cr.line_to(S['shore_x'] + 40, S['floor'])
    cr.line_to(0, S['floor']); cr.close_path(); cr.fill()
    # the lake (or, with lake=False, more land)
    if lake: cr.set_source_rgba(0.16, 0.38, 0.46, lake_a)
    else: cr.set_source_rgb(0.20, 0.19, 0.16)
    cr.move_to(S['shore_x'] - 40, S['lake_top']); cr.line_to(W, S['lake_top']); cr.line_to(W, S['floor'] + surf(W))
    for x in range(W, S['shore_x'] - 41, -20): cr.line_to(x, S['floor'] + surf(x))
    cr.close_path(); cr.fill()
    # mud, shale, limestone bands, seal, salt
    layers = [(S['floor'], S['mud'], (0.38, 0.31, 0.22)), (S['mud'], S['shale'], (0.15, 0.15, 0.17)),
              (S['shale'], S['lime'], (0.44, 0.42, 0.37)), (S['lime'], S['seal'], AQ), (S['seal'], S['salt'], SEAL),
              (S['salt'], S['salt_bot'], (0.86, 0.82, 0.75)), (S['salt_bot'], H, (0.22, 0.21, 0.20))]
    for y0, y1, c in layers:
        cr.set_source_rgb(*c)
        cr.move_to(0, y0 + surf(0) * 0.8)
        for x in range(0, W + 20, 20): cr.line_to(x, y0 + surf(x) * (0.8 if y0 < S['salt_bot'] else 0.2))
        cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.fill()
    # shale bedding lines
    cr.set_source_rgba(1, 1, 1, 0.05); cr.set_line_width(2)
    for y in range(S['mud'] + 18, S['shale'], 22):
        cr.move_to(0, y + surf(0) * 0.8)
        for x in range(0, W + 40, 40): cr.line_to(x, y + surf(x) * 0.8)
        cr.stroke()
    if seal_hi > 0:
        cr.set_source_rgba(*OR, seal_hi); cr.set_line_width(5); cr.rectangle(3, S['seal'] + 2, W - 6, S['salt'] - S['seal'] - 4); cr.stroke()
    # rooms and pillars
    if pillars:
        x0, x1 = rooms; n = 9; pw = 60
        step = (x1 - x0) / n
        cr.set_source_rgb(0.05, 0.05, 0.06)
        cr.rectangle(x0, S['room_top'], x1 - x0, S['room_bot'] - S['room_top']); cr.fill()
        cr.set_source_rgb(0.80, 0.76, 0.69)
        for i in range(1, n):
            cr.rectangle(x0 + i * step - pw / 2, S['room_top'], pw, S['room_bot'] - S['room_top']); cr.fill()
    if shaft:
        sx = S['shore_x'] - 150
        cr.set_source_rgb(0.05, 0.05, 0.06); cr.rectangle(sx - 14, S['lake_top'] - 40, 28, S['room_bot'] - S['lake_top'] + 40); cr.fill()
        cr.set_source_rgb(0.05, 0.05, 0.06); cr.rectangle(sx, S['room_top'], rooms[0] - sx, S['room_bot'] - S['room_top']); cr.fill()
        # headframe
        cr.set_source_rgba(*GR, 0.9); cr.set_line_width(4)
        cr.move_to(sx - 30, S['lake_top'] - 40); cr.line_to(sx, S['lake_top'] - 100); cr.line_to(sx + 30, S['lake_top'] - 40); cr.stroke()
        circle(cr, sx, S['lake_top'] - 100, 10, GR, 0.9, fill=False, width=4)
    if labels:
        font(cr, MONO, 20, bold=True)
        for s_, y in ((('LAKE ERIE' if lake else 'LAND'), (S['lake_top'] + S['floor']) / 2 + 8), ('SHALE', (S['mud'] + S['shale']) / 2 + 8),
                      ('LIMESTONE & DOLOMITE', (S['shale'] + S['lime']) / 2 + 8), ('ROCK SALT', S['salt'] + 40)):
            text(cr, s_, W - 70, y, WH if s_ != 'ROCK SALT' else (0.15, 0.12, 0.10), 0.8, 'right', tracking=3)
    hud(cr, t, label or 'FILE 08 · SIMPLIFIED, NOT TO SCALE', None)


def water_flow(cr, pts, t, start, col=BL, a=1.0, width=8):
    """Water moving along a path: a solid line with travelling dashes."""
    k = ramp(t, start, 0.5) * a
    if k <= 0: return
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*col, 0.45 * k); cr.set_line_width(width)
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke()
    cr.set_source_rgba(0.85, 0.95, 1.0, 0.9 * k); cr.set_line_width(width * 0.45); cr.set_dash([14, 22], -t * 60)
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    cr.stroke(); cr.set_dash([])


# ================================================================ maps
def _near(a, la0, la1, lo0, lo1):
    return ((a[:, 1] > la0) & (a[:, 1] < la1) & (a[:, 0] > lo0) & (a[:, 0] < lo1)).any()


_FULL = _load('gshhs', 'f')
E_LAKES = [a for lvl, a in _FULL if lvl == 2 and len(a) > 40 and _near(a, 41.3, 42.2, -82.2, -80.6)]
del _FULL

PT = {
    'cleveland': (41.497, -81.712),      # Whiskey Island mine (Cargill), at the harbour
    'fairport': (41.758, -81.276),       # Fairport Harbor (Morton Salt)
    'painesville': (41.724, -81.246),
    'detroit': (42.287, -83.150),        # Detroit salt mine (approximate)
    'goderich': (43.745, -81.715),       # Goderich mine (Compass Minerals)
    'retsof': (42.835, -77.880),
}
ERIE_E = View(41.68, -81.50, 1500)       # Cleveland to Fairport Harbor
FAIRPORT = View(41.79, -81.27, 9000)     # the shore at Fairport Harbor and the water north of it
LAKES_V = View(43.4, -81.6, 150)         # Detroit, Cleveland, Goderich
GL = View(44.6, -83.0, 92)               # the whole basin


def erie_map(cr, v, t, label):
    cr.set_source_rgb(*LAND); cr.paint()
    for a in E_LAKES:
        _poly(cr, v.pts(a)); cr.set_source_rgb(*WATER); cr.fill_preserve()
        cr.set_source_rgba(*COAST, 0.8); cr.set_line_width(1.8); cr.stroke()
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.5)
    cr.set_source(g); cr.paint()
    hud(cr, t, label, None)


def mpin(cr, v, key, t, start, lab, col=OR, dx=24, dy=-14, align='left', ring=True, sub=None, size=34):
    a = ramp(t, start, 0.4)
    if a <= 0: return
    x, y = v.xy(*PT[key]) if isinstance(key, str) else v.xy(*key)
    if ring: sonar(cr, x, y, t - start, col, a=a, rmax=80)
    circle(cr, x, y, 9, col, a)
    font(cr, HEAD, size)
    xx = x + dx if align == 'left' else x - dx
    text(cr, lab, xx, y + dy, col, a, align)
    if sub: tag(cr, sub, xx + (2 if align == 'left' else -2), y + dy + 42, WH, a, 20, align)


def big_map(cr, v, t, label, hi=None):
    basemap(cr, v, borders=True, labels=True, highlight=hi)
    hud(cr, t, label, None)


SALT_EXTENT = [(45.9, -86.4), (45.9, -84.6), (45.2, -83.2), (44.6, -82.0), (43.9, -81.0), (43.3, -79.4), (43.2, -77.2),
               (42.9, -75.8), (42.2, -75.6), (41.9, -77.6), (41.6, -79.6), (41.1, -80.8), (41.0, -81.8), (41.5, -83.2),
               (41.9, -84.7), (42.3, -86.2), (43.3, -86.6), (44.4, -86.5), (45.2, -86.9)]
BASIN = (43.6, -84.7)


def poly_ll(cr, v, pts):
    p = [v.xy(*q) for q in pts]
    cr.move_to(*p[0])
    for q in p[1:]: cr.line_to(*q)
    cr.close_path()


# ================================================================ the fish
def dunk(cr, x, y, L, a, col=(0.30, 0.31, 0.33), outline=None, dashed=False):
    """A side silhouette of Dunkleosteus, facing right, L pixels long (armoured head, tapering body, tail)."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(L / 1000, L / 1000)
    cr.move_to(1000, 20)
    cr.curve_to(990, -60, 930, -120, 820, -135)          # top of the head shield
    cr.curve_to(700, -150, 560, -140, 470, -110)          # back of the armour
    cr.curve_to(320, -80, 180, -50, 90, -20)              # back to the tail
    cr.line_to(0, -110); cr.line_to(30, 0); cr.line_to(0, 90); cr.line_to(90, 20)   # tail
    cr.curve_to(200, 60, 360, 90, 520, 105)               # belly
    cr.curve_to(700, 120, 860, 110, 930, 80)
    cr.line_to(1000, 20); cr.close_path()
    if outline:
        cr.set_source_rgba(*outline, a); cr.set_line_width(6 * 1000 / L)
        if dashed: cr.set_dash([24 * 1000 / L, 16 * 1000 / L])
        cr.stroke(); cr.set_dash([])
    else:
        cr.set_source_rgba(*col, a); cr.fill()
        cr.set_source_rgba(0.55, 0.56, 0.58, a); cr.set_line_width(5 * 1000 / L)   # the armour edge and the eye
        cr.move_to(700, -146); cr.curve_to(690, -40, 700, 40, 720, 112); cr.stroke()
        cr.arc(880, -50, 20, 0, 2 * math.pi); cr.set_source_rgba(0.85, 0.85, 0.8, a); cr.fill()
        cr.set_source_rgba(0.10, 0.10, 0.11, a); cr.set_line_width(6 * 1000 / L)
        cr.move_to(1000, 20); cr.line_to(850, 30); cr.stroke()                       # the mouth line
    cr.restore()


def car(cr, x, y, L, a, col=GR):
    """A side silhouette of a car, L pixels long, wheels on y."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(L / 1000, L / 1000)
    cr.move_to(0, -60); cr.line_to(20, -150); cr.line_to(240, -170); cr.line_to(360, -300); cr.line_to(700, -300)
    cr.line_to(820, -180); cr.line_to(980, -160); cr.line_to(1000, -60); cr.close_path()
    cr.set_source_rgba(*col, a); cr.fill()
    for wx in (210, 790):
        cr.arc(wx, -40, 80, 0, 2 * math.pi); cr.set_source_rgba(0.08, 0.08, 0.09, a); cr.fill()
    cr.restore()


def measure(cr, x0, x1, y, s, col, a):
    if a <= 0: return
    cr.set_source_rgba(*col, a); cr.set_line_width(3)
    cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke()
    for x in (x0, x1): cr.move_to(x, y - 16); cr.line_to(x, y + 16); cr.stroke()
    tag(cr, s, (x0 + x1) / 2, y - 22, col, a, 26, 'center')


# ================================================================ the graphics, in order
# ---- 1 Two thousand feet
@reg('G01')
def g01(cr, t, d):
    backdrop(cr, 'G01', t, d, dark=0.40); hud(cr, t, 'FILE 08 · FAIRPORT HARBOR, OHIO', '41°45′N  81°16′W')
    head(cr, '22 OCTOBER 2026', W / 2, 470, 140, WH, align='center', t=t, start=0.1)
    bar(cr, W / 2 - 260, 515, 520, t, 0.35, color=BL)
    mono(cr, 'WATER IN THE MINE · MINE SHUT', W / 2, 600, 36, BL, align='center', t=t, start=TT('G01', 0, 1.0), bold=True, cps=60)
    stamp(cr, '77 JOBS LOST', W / 2, 720, t, TT('G01', 1, d * 0.5), size=60, color=RD)


@reg('G02')
def g02(cr, t, d):
    k = ease_in_out(ramp(t, 0.0, 1.0))
    descent(cr, 'G02', t, d, ft=(0, 2000), move=(TT('G02', 0, 0.9), d * 0.75), zoom=0.55, focus=1050,
            notes=(('TODAY', 0, 0.3, OR), ('420 MILLION YEARS AGO', 1950, TT('G02', 0, 1.6), OR)))


# ---- 2 Fifty-six feet
@reg('G03')
def g03(cr, t, d):
    backdrop(cr, 'G03', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'AVERAGE DEPTH OF THE FIVE GREAT LAKES', 260, 300, 30, CY, t=t, start=0.0, bold=True, cps=60)
    rows = [('SUPERIOR', 483, GR), ('ONTARIO', 283, GR), ('MICHIGAN', 279, GR), ('HURON', 195, GR), ('ERIE', 62, BL)]
    x0, y0, wb, gap = 300, 380, 230, 34
    for i, (n, v, c) in enumerate(rows):
        st = 0.2 + i * 0.25; k = ease_out(ramp(t, st, 0.8))
        x = x0 + i * (wb + gap); hmax = 380; hh = hmax * v / 483 * k
        lit = n == 'ERIE'
        box(cr, x, y0, wb, max(2, hh), 6, fill=BL if lit else (0.45, 0.50, 0.53), fa=0.9 * ramp(t, st, 0.2))
        font(cr, HEAD, 44); text(cr, '{} FT'.format(int(v * k)), x + wb / 2, y0 + hh + 54, WH, ramp(t, st, 0.3), 'center')
        mono(cr, n, x + wb / 2, y0 - 20, 26, BL if lit else CY, align='center', t=t, start=st, bold=True, cps=60)
    tag(cr, 'THE SHALLOWEST', x0 + 4 * (wb + gap) + wb / 2, y0 + 62 * 380 / 483 + 130, BL, ramp(t, TT('G03', 0, 1.8), 0.4), 26, 'center')
    mono(cr, 'SOURCE: U.S. EPA GREAT LAKES ATLAS', 260, 860, 22, GR, t=t, start=1.2)


@reg('G04')
def g04(cr, t, d):
    descent(cr, 'G04', t, d, ft=(0, 56), yrs=(0, 0), move=(0.1, 1.6), zoom=1.6, focus=40,
            notes=(('THE LAKE FLOOR', 56, 1.6, OR),))


@reg('G05')
def g05(cr, t, d):
    descent(cr, 'G05', t, d, ft=(56, 70), yrs=(0, 15000), move=(0.1, 1.4), zoom=1.6, focus=60)
    a = ramp(t, TT('G05', 0, 1.2), 0.5)
    snowflake(cr, 1600, 800, 46, a, CY)
    mono(cr, 'REMEMBER THE ICE', 1530, 815, 26, CY, a=a, align='right', bold=True)


# ---- 3 Into the rock
@reg('G06')
def g06(cr, t, d):
    descent(cr, 'G06', t, d, ft=(70, 200), yrs=(15000, 360e6), move=(TT('G06', 0, 0.6), 2.2), zoom=1.1,
            notes=(('BEDROCK', 130, TT('G06', 0, 0.6) + 0.8, OR),))


@reg('G07')
def g07(cr, t, d):
    title_card(cr, 'G07', t, d, 'A PERIOD GEOLOGISTS CALL THE', 'DEVONIAN', '360 TO 400 MILLION YEARS AGO', size=170, dark=0.40,
               line2='WARM SEAWATER ABOVE TODAY\'S CLEVELAND')


# ---- 4 The monster in the rock
@reg('G08')
def g08(cr, t, d):
    location(cr, 'G08', t, d, 'FOUND 1867 · BY AMATEUR FOSSIL HUNTER JAY TERRELL', 'DUNKLEOSTEUS',
             ['LAKE ERIE SHORE · WEST OF CLEVELAND'], col=OR, size=120)


@reg('G09')
def g09(cr, t, d):
    evidence(cr, 'G09', t, d, 'ITS BITE', ['AMONG THE MOST POWERFUL', 'OF ANY FISH, EVER'],
             'Estimated from a computer model of its jaws', size=76, y0=470, col=OR)


@reg('G10')
def g10(cr, t, d):
    backdrop(cr, 'G10', t, d, dark=0.34); hud(cr, t)
    mono(cr, 'THE OLD ESTIMATE', 200, 330, 32, CY, t=t, start=0.0, bold=True)
    L = 1500 * ease_out(ramp(t, 0.1, 1.0))
    dunk(cr, 210, 560, max(10, L), ramp(t, 0.1, 0.3), outline=WH, dashed=True)
    measure(cr, 210, 1710, 790, 'ALMOST 30 FT', OR, ramp(t, 0.9, 0.4))


@reg('G11')
def g11(cr, t, d):
    location(cr, 'G11', t, d, 'A NEW STUDY · 2023', 'CASE WESTERN RESERVE UNIVERSITY',
             ['ABOUT 13 FT LONG', 'BUT MUCH STOCKIER'], col=OR, size=84)


@reg('G12')
def g12(cr, t, d):
    backdrop(cr, 'G12', t, d, dark=0.32); hud(cr, t)
    px = 1500 / 30
    dunk(cr, 210, 450, 30 * px, ramp(t, 0.0, 0.4), outline=GR, dashed=True)
    tag(cr, 'OLD ESTIMATE · ALMOST 30 FT', 210, 300, GR, ramp(t, 0.0, 0.4), 24)
    a = ramp(t, TT('G12', 0, 0.8), 0.4)
    # the new estimate: 13 ft, stockier (drawn taller for its length)
    if a > 0:
        cr.save(); cr.translate(210, 650); cr.scale(1, 1.35); cr.translate(-210, -650)
        dunk(cr, 210, 650, 13 * px, a, col=(0.42, 0.40, 0.36)); cr.restore()
        tag(cr, '2023 STUDY · ABOUT 13 FT', 210 + 13 * px / 2, 560, OR, a, 24, 'center')
    a2 = ramp(t, TT('G12', 1, 1.8), 0.4)
    car(cr, 1100, 770, 14.5 * px, a2)
    tag(cr, 'A CAR', 1100 + 14.5 * px / 2, 590, WH, a2, 24, 'center')
    measure(cr, 210, 210 + 13 * px, 805, '13 FT', OR, a)


@reg('G13')
def g13(cr, t, d):
    descent(cr, 'G13', t, d, ft=(300, 900), move=(0.2, d * 0.8), zoom=0.9,
            notes=(('THE MONSTER\'S ROCK', 420, 0.1, OR), ('ROCK LAID DOWN IN ANCIENT SEAS', 780, 1.6, WH)))


@reg('G14')
def g14(cr, t, d):
    sy = descent(cr, 'G14', t, d, ft=(900, 1450), move=(0.1, 1.6), zoom=0.62, focus=1300, hi='aq', hi_at=TT('G14', 0, 0.8))
    a = ramp(t, TT('G14', 0, 0.8), 0.4); a2 = ramp(t, TT('G14', 1, d * 0.5), 0.4)
    tag(cr, 'HOLDS WATER', COL_X0 + 300, sy(1070) + 8, BL, a, 26, 'center')
    tag(cr, 'ALMOST WATERTIGHT', COL_X0 + 300, sy(1740) + 8, OR, a2, 26, 'center')


@reg('G15')
def g15(cr, t, d):
    sy = descent(cr, 'G15', t, d, ft=(1450, 1600), move=(0.1, 1.0), zoom=0.62, focus=1400, hi='seal_top', hi_at=0.2, seal_glow=True)
    stamp(cr, 'HOLD ON TO THAT', COL_X0 + 560, sy(1660) + 20, t, TT('G15', 0, 0.8), size=60, color=OR, angle=-0.04)


@reg('G16')
def g16(cr, t, d):
    descent(cr, 'G16', t, d, ft=(1600, 1800), move=(0.1, d * 0.7), zoom=0.9, focus=None,
            notes=(('THE ROCK CHANGES', 1800, d * 0.6, OR),))


# ---- 5 The salt
@reg('G17')
def g17(cr, t, d):
    descent(cr, 'G17', t, d, ft=(1800, 1830), yrs=(418e6, 420e6), move=(0.1, 0.8), zoom=0.9, hi='salt', hi_at=0.3,
            notes=(('ROCK SALT · MORE THAN 70 FT THICK HERE', 1900, 0.6, OR),))


@reg('G18')
def g18(cr, t, d):
    cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint()
    hud(cr, t, 'FILE 08 · ABOUT 420 MILLION YEARS AGO · SIMPLIFIED', None)
    cx, cy, R = W / 2, 560, 330
    g = cairo.RadialGradient(cx - 120, cy - 120, 40, cx, cy, R); g.add_color_stop_rgb(0, 0.16, 0.36, 0.46); g.add_color_stop_rgb(1, 0.05, 0.14, 0.20)
    cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source(g); cr.fill()
    rot = 0.25 * ease_out(ramp(t, 0, d))
    # the ancient continent (a simple blob) straddling the equator
    cr.save(); cr.arc(cx, cy, R, 0, 2 * math.pi); cr.clip()
    cr.translate(cx - 40 + 60 * rot, cy + 10)
    cr.move_to(-150, -170); cr.curve_to(-40, -230, 120, -200, 170, -120); cr.curve_to(230, -30, 190, 90, 120, 150)
    cr.curve_to(40, 210, -90, 200, -160, 120); cr.curve_to(-230, 40, -230, -100, -150, -170); cr.close_path()
    cr.set_source_rgb(0.42, 0.38, 0.30); cr.fill()
    cr.restore()
    cr.set_source_rgba(*OR, 0.8); cr.set_line_width(2); cr.set_dash([12, 8])
    cr.move_to(cx - R, cy); cr.line_to(cx + R, cy); cr.stroke(); cr.set_dash([])
    tag(cr, 'EQUATOR', cx + R + 20, cy + 8, OR, ramp(t, 0.2, 0.4), 22)
    a = ramp(t, 0.6, 0.4)
    x, y = cx - 40 + 60 * rot + 10, cy + 40
    sonar(cr, x, y, t, BL, a=a, rmax=50); circle(cr, x, y, 8, BL, a)
    tag(cr, 'TODAY\'S GREAT LAKES · A WARM, SHALLOW SEA', x, y + 80, WH, a, 22, 'center')
    mono(cr, 'NORTH AMERICA', cx - 40 + 60 * rot, cy - 120, 26, WH, a=ramp(t, 0.3, 0.4), align='center', bold=True)


@reg('G19')
def g19(cr, t, d):
    big_map(cr, GL, t, 'FILE 08 · THE MICHIGAN BASIN · APPROXIMATE')
    x, y = GL.xy(*BASIN)
    for i, r in enumerate((300, 220, 140, 70)):
        a = ramp(t, 0.3 + i * 0.25, 0.5)
        cr.save(); cr.translate(x, y); cr.scale(1, 1.15)
        cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*OR, 0.08 * a); cr.fill_preserve(); cr.set_source_rgba(*OR, 0.7 * a); cr.set_line_width(2.5); cr.stroke()
    tag(cr, 'A GREAT SINKING BOWL', x, y - 380, OR, ramp(t, 1.0, 0.4), 26, 'center')
    a = ramp(t, TT('G19', 0, d * 0.55), 0.5)
    rng = np.random.default_rng(3)
    for k in range(34):
        ang = 2 * math.pi * k / 34 + 0.05 * rng.random()
        if 0.15 < (ang % (2 * math.pi)) < 0.55: continue           # a gap: seawater could still trickle in
        px, py = x + 330 * math.cos(ang), y + 330 * 1.15 * math.sin(ang)
        circle(cr, px, py, 9, GN, a)
    if a > 0:
        tag(cr, 'REEFS AROUND THE EDGES', 330, 300, GN, a, 24)
        gx, gy = x + 330 * math.cos(0.35), y + 380 * math.sin(0.35)
        arrow_line(cr, (gx + 160, gy + 60), (gx + 10, gy), BL, a, 5, 18)


def evap(cr, t, d, gid, stage):
    backdrop(cr, gid, t, d, dark=0.30); hud(cr, t, 'FILE 08 · SEAWATER DRYING UP · SIMPLIFIED', None)
    x0, x1, yt, yb = 380, 1540, 330, 800
    cr.set_source_rgba(0.30, 0.27, 0.22, 0.95)                       # the basin walls and floor
    cr.rectangle(x0 - 40, yt, 40, yb - yt + 40); cr.rectangle(x1, yt, 40, yb - yt + 40); cr.rectangle(x0 - 40, yb, x1 - x0 + 80, 40); cr.fill()
    layers = [('GYPSUM', (0.80, 0.78, 0.72), 60), ('ANHYDRITE', (0.62, 0.63, 0.68), 60), ('SALT', (0.96, 0.94, 0.90), 110)]
    starts = [TT(gid, 0, 0.3), TT(gid, 1, 1.2), 99] if stage == 1 else [-9, -9, TT(gid, 0, 0.4)]
    y = yb
    for i, (n, c, hh) in enumerate(layers):
        k = ease_out(ramp(t, starts[i], 0.7))
        if k <= 0: continue
        h_ = hh * k
        cr.set_source_rgb(*c); cr.rectangle(x0, y - h_, x1 - x0, h_); cr.fill()
        font(cr, MONO, 26, bold=True); text(cr, n, (x0 + x1) / 2, y - h_ / 2 + 9, (0.12, 0.10, 0.08), ramp(t, starts[i] + 0.3, 0.4), 'center', tracking=4)
        y -= h_
    lev = 0.1 + 0.55 * ease_in_out(ramp(t, 0, d)) if stage == 1 else 0.65 + 0.33 * ease_in_out(ramp(t, 0, d))
    wy = yt + 30 + (yb - yt - 30) * lev
    if wy < y - 2:
        cr.set_source_rgba(0.20, 0.45, 0.55, 0.8); cr.rectangle(x0, wy, x1 - x0, y - wy); cr.fill()
        tag(cr, 'SEAWATER', x0 + 120, wy - 16, BL, 1, 22, 'center')
    circle(cr, 1680, 220, 50, OR, 0.9)
    for k in range(6):
        ph = ((t * 0.6 + k / 6) % 1)
        xx = x0 + 150 + k * 170; yy = min(wy, y) - 20 - 140 * ph
        cr.set_source_rgba(*WH, 0.4 * (1 - ph)); cr.set_line_width(3)
        cr.move_to(xx, yy); cr.curve_to(xx + 14, yy - 14, xx - 14, yy - 28, xx, yy - 42); cr.stroke()


@reg('G20')
def g20(cr, t, d):
    evap(cr, t, d, 'G20', 1)


@reg('G21')
def g21(cr, t, d):
    evap(cr, t, d, 'G21', 2)


@reg('G22')
def g22(cr, t, d):
    cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint(); hud(cr, t, 'FILE 08 · THE MICHIGAN BASIN, CUT THROUGH · SIMPLIFIED', None)
    k = ease_out(ramp(t, 0.1, 1.2))
    xs = np.linspace(160, 1760, 81)

    def depth(x, amp):
        u = (x - 960) / 800
        return amp * (1 - u * u)

    y0 = 300
    bands = [((0.15, 0.15, 0.17), 60, 70), ((0.50, 0.47, 0.41), 70, 60), ((0.90, 0.86, 0.80), 20, 230 * k), ((0.40, 0.37, 0.33), 70, 40)]
    top = np.full_like(xs, y0, dtype=float)
    for c, base, amp in bands:
        bot = top + base + np.array([depth(x, amp) for x in xs])
        cr.move_to(xs[0], top[0])
        for x, y in zip(xs, top): cr.line_to(x, y)
        for x, y in zip(xs[::-1], bot[::-1]): cr.line_to(x, y)
        cr.close_path(); cr.set_source_rgb(*c); cr.fill()
        if c[0] > 0.85: salt_top, salt_bot = top.copy(), bot.copy()
        top = bot
    a = ramp(t, TT('G22', 0, 1.2), 0.4)
    i = 40
    measure_v = (xs[i], salt_top[i], salt_bot[i])
    if a > 0:
        cr.set_source_rgba(*OR, a); cr.set_line_width(4)
        cr.move_to(measure_v[0], measure_v[1]); cr.line_to(measure_v[0], measure_v[2]); cr.stroke()
        for yy in measure_v[1:]: cr.move_to(measure_v[0] - 20, yy); cr.line_to(measure_v[0] + 20, yy); cr.stroke()
        tag(cr, 'ABOUT 1,600 FT OF ROCK SALT', measure_v[0] + 40, (measure_v[1] + measure_v[2]) / 2, OR, a, 28)
    mono(cr, 'THE EDGE', 170, 270, 24, CY, t=t, start=0.3, bold=True)
    mono(cr, 'THE MIDDLE', 960, 270, 24, CY, t=t, start=0.3, bold=True, align='center')
    mono(cr, 'THE EDGE', 1750, 270, 24, CY, t=t, start=0.3, bold=True, align='right')


@reg('G23')
def g23(cr, t, d):
    big_number(cr, 'G23', t, d, 25000, 'CUBIC KILOMETERS OF ROCK SALT', sub='Under Michigan alone · an estimate', kicker='ABOUT', color=OR, size=240)


@reg('G24')
def g24(cr, t, d):
    big_map(cr, GL, t, 'FILE 08 · THE ANCIENT SALT · APPROXIMATE EXTENT')
    k = ramp(t, 0.3, 1.0)
    poly_ll(cr, GL, SALT_EXTENT); cr.set_source_rgba(*SALT, 0.30 * k); cr.fill_preserve()
    cr.set_source_rgba(*OR, 0.8 * k); cr.set_line_width(3); cr.set_dash([12, 8]); cr.stroke(); cr.set_dash([])
    for i, (s_, ll) in enumerate((('MICHIGAN', (44.0, -84.6)), ('ONTARIO', (43.0, -81.4)), ('OHIO', (41.25, -82.2)), ('NEW YORK', (42.6, -77.0)))):
        x, y = GL.xy(*ll); tag(cr, s_, x, y, WH, ramp(t, TT('G24', i, 1.0 + i * 0.5), 0.4), 24, 'center')
    a = ramp(t, TT('G24', 4, d * 0.75), 0.4)
    if a > 0:
        for a_ in LAKES:
            _poly(cr, GL.pts(a_)); cr.set_source_rgba(*BL, 0.30 * a); cr.fill()
        tag(cr, 'AND UNDER THE LAKES THEMSELVES', W / 2, 830, BL, a, 26, 'center')


@reg('G25')
def g25(cr, t, d):
    backdrop(cr, 'G25', t, d, dark=0.34); hud(cr, t)
    mono(cr, 'SALT MINED UNDER DETROIT', W / 2, 300, 30, CY, align='center', t=t, start=0.0, bold=True)
    crystal(cr, 700, 560, 3.0 * ease_out(ramp(t, 0.1, 0.6)), ramp(t, 0.1, 0.4))
    a = ramp(t, TT('G25', 0, 1.4), 0.5)
    for i, (dx, dy, r) in enumerate(((-30, -20, 14), (40, 30, 10), (-60, 70, 8), (20, -80, 9))):
        circle(cr, 700 + dx, 560 + dy, r * (1 + 0.1 * math.sin(t * 3 + i)), BL, 0.9 * a)
    if a > 0:
        cr.set_source_rgba(*BL, a); cr.set_line_width(2); cr.move_to(730, 540); cr.line_to(980, 470); cr.stroke()
    head(cr, 'DROPS OF', 1000, 460, 80, WH, t=t, start=TT('G25', 0, 1.4))
    head(cr, 'ANCIENT SEAWATER', 1000, 550, 80, BL, t=t, start=TT('G25', 0, 1.4) + 0.2)
    mono(cr, 'TRAPPED AS THE CRYSTALS GREW', 1004, 620, 28, WH, t=t, start=TT('G25', 1, 2.6), bold=True)
    mono(cr, 'ABOUT 420 MILLION YEARS OLD', 1004, 670, 28, OR, t=t, start=TT('G25', 2, 3.6), bold=True)


@reg('G26')
def g26(cr, t, d):
    backdrop(cr, 'G26', t, d, dark=0.36); hud(cr, t)
    k = ramp(t, 0, 0.4)
    box(cr, 360, 230, 1200, 220, 16, fill=(0.02, 0.02, 0.03), fa=0.85 * k, stroke=OR, sa=0.5 * k)
    mono(cr, 'FIRST STOP', 410, 290, 26, OR, t=t, start=0.0, bold=True)
    head(cr, '1,800 FT', 410, 400, 100, WH, t=t, start=0.15)
    head(cr, '420 MILLION YEARS', 900, 400, 70, OR, t=t, start=0.35)
    y = 640; click = TT('G26', 0, min(d * 0.55, d - 2.5))
    a = ramp(t, max(0.6, click - 1.4), 0.4)
    sub_button(cr, W / 2 - 80, y, t, click, a)
    bell(cr, W / 2 + 260, y, 1.3, a, ring=max(0, t - click - 0.5), filled=t > click + 0.5)
    if t > click + 0.5: sonar(cr, W / 2 + 260, y, t - click - 0.5, OR, r0=0.1, rings=2, a=0.9, rmax=90)
    f_in = ramp(t, click - 1.2, 1.0)
    if t <= click: cx, cy = W / 2 - 60 + 300 * (1 - f_in), y + 10 + 220 * (1 - f_in)
    else: f2 = ramp(t, click + 0.15, 0.3); cx, cy = W / 2 - 60 + 320 * f2, y + 10
    cursor(cr, cx, cy, a, press=max(0.0, 1 - min(abs(t - click), abs(t - click - 0.5)) / 0.15))
    mono(cr, 'FOR THE NEXT TRIP UNDER THESE LAKES', W / 2, y + 160, 28, WH, align='center', t=t, start=click - 0.6, bold=True, cps=60)


# ---- 6 A city under the lake
@reg('G27')
def g27(cr, t, d):
    location(cr, 'G27', t, d, 'CLEVELAND, OHIO · UNDER LAKE ERIE', 'WHISKEY ISLAND MINE',
             ['OWNED BY CARGILL', 'OPENED 1962', '1,793 FT DOWN'], col=OR, size=104)


@reg('G28')
def g28(cr, t, d):
    cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint()
    cr.set_source_rgb(0.86, 0.82, 0.75); cr.rectangle(80, 130, W - 160, 790); cr.fill()
    hud(cr, t, 'FILE 08 · ROOM AND PILLAR · SEEN FROM ABOVE · SIMPLIFIED', None)
    k = ease_out(ramp(t, 0.1, d * 0.8))
    cols, rows = 9, 4; pw = 100; room = 80
    x0 = W / 2 - (cols * (pw + room) + room) / 2; y0 = 200
    cr.set_source_rgb(0.08, 0.08, 0.09)
    reveal = x0 + (cols * (pw + room) + room) * k
    cr.save(); cr.rectangle(0, 0, reveal, H); cr.clip()
    cr.rectangle(x0, y0, cols * (pw + room) + room, rows * (pw + room) + room); cr.fill()
    cr.set_source_rgb(0.86, 0.82, 0.75)
    for i in range(cols):
        for j in range(rows):
            cr.rectangle(x0 + room + i * (pw + room), y0 + room + j * (pw + room), pw, pw); cr.fill()
    cr.restore()
    a = ramp(t, TT('G28', 0, 1.2), 0.4)
    tag(cr, 'ROOMS · MINED OUT', x0 + room / 2 + 2 * (pw + room), y0 + 40, OR, a, 22, 'center')
    tag(cr, 'PILLARS · LEFT STANDING', x0 + room + 4 * (pw + room) + pw / 2, y0 + room + 2 * (pw + room) + pw / 2 + 8, WH, a, 22, 'center')


@reg('G29')
def g29(cr, t, d):
    cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint(); hud(cr, t, 'FILE 08 · ONE PILLAR · SIMPLIFIED', None)
    cr.set_source_rgb(0.86, 0.82, 0.75); cr.rectangle(0, 180, W, 260); cr.fill()               # the salt roof
    cr.set_source_rgb(0.86, 0.82, 0.75); cr.rectangle(0, 800, W, 120); cr.fill()               # the floor
    cr.set_source_rgb(0.80, 0.76, 0.69); cr.rectangle(W / 2 - 150, 440, 300, 360); cr.fill()    # the pillar
    cr.set_source_rgb(0.06, 0.06, 0.07); cr.rectangle(0, 440, W / 2 - 150, 360); cr.rectangle(W / 2 + 150, 440, W / 2 - 150, 360); cr.fill()
    mono(cr, 'ROOM · ABOUT 25 FT HIGH', 160, 620, 26, CY, t=t, start=0.3, bold=True)
    for i in range(5):
        a = ramp(t, TT('G29', 0, 0.8) + i * 0.1, 0.4)
        x = W / 2 - 240 + i * 120
        arrow_line(cr, (x, 200), (x, 420), OR, a, 6, 22, k=ease_out(ramp(t, TT('G29', 0, 0.8) + i * 0.1, 0.6)))
    tag(cr, 'THE WEIGHT OF EVERYTHING ABOVE', W / 2, 160, OR, ramp(t, TT('G29', 0, 0.8), 0.4), 26, 'center')
    tag(cr, 'THE PILLAR HOLDS IT UP', W / 2, 640, WH, ramp(t, TT('G29', 1, 2.2), 0.4), 26, 'center')


@reg('G30')
def g30(cr, t, d):
    section(cr, t, d, shaft=True)
    S = SEC; a = ramp(t, TT('G30', 0, 0.8), 0.4)
    x = 1500
    if a > 0:
        cr.set_source_rgba(*OR, a); cr.set_line_width(4)
        cr.move_to(x, S['floor']); cr.line_to(x, S['room_top']); cr.stroke()
        for yy in (S['floor'], S['room_top']): cr.move_to(x - 20, yy); cr.line_to(x + 20, yy); cr.stroke()
        tag(cr, 'MORE THAN A QUARTER MILE OF ROCK', x - 40, (S['floor'] + S['room_top']) / 2, OR, a, 26, 'right')
    tag(cr, 'THE LAKE ON TOP', 1000, S['lake_top'] + 50, WH, ramp(t, TT('G30', 1, 2.4), 0.4), 24, 'center')
    tag(cr, 'THE PILLARS', 900, S['room_top'] - 30, OR, ramp(t, 0.4, 0.4), 24, 'center')


@reg('G31')
def g31(cr, t, d):
    erie_map(cr, ERIE_E, t, 'FILE 08 · EASTERN LAKE ERIE')
    mpin(cr, ERIE_E, 'cleveland', t, 0.1, 'CLEVELAND', OR, dy=40, ring=False)
    x0, y0 = ERIE_E.xy(*PT['cleveland']); x1, y1 = ERIE_E.xy(*PT['fairport'])
    dash_path(cr, [(x0, y0), (x1, y1)], t, 0.4, 1.2, BL, 5)
    mpin(cr, ERIE_E, 'fairport', t, 1.3, 'FAIRPORT HARBOR', BL, dy=40)
    tag(cr, 'ABOUT 30 MILES EAST', (x0 + x1) / 2, (y0 + y1) / 2 - 40, WH, ramp(t, 1.0, 0.4), 24, 'center')


@reg('G32')
def g32(cr, t, d):
    backdrop(cr, 'G32', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'IN HARD WINTERS', W / 2, 320, 32, CY, align='center', t=t, start=0.0, bold=True)
    for i, (big_, lab) in enumerate((('3', 'SHIFTS A DAY'), ('7', 'DAYS A WEEK'))):
        cx = W / 2 + (-360 if i == 0 else 360); st = 0.1 + i * 0.5
        font(cr, HEAD, 280); text(cr, big_, cx, 620, OR, ramp(t, st, 0.3), 'center')
        mono(cr, lab, cx, 700, 38, WH, align='center', t=t, start=st + 0.2, bold=True)


@reg('G33')
def g33(cr, t, d):
    evidence(cr, 'G33', t, d, 'CARGILL · ON ITS CLEVELAND MINE TEAMS · MARCH 2026', ['WORKING OVERTIME', 'SINCE SEPTEMBER'], None, size=96, y0=480)


# ---- 7 Under the other lakes
@reg('G34')
def g34(cr, t, d):
    big_map(cr, LAKES_V, t, 'FILE 08 · SALT MINES UNDER THE LAKES')
    mpin(cr, LAKES_V, 'cleveland', t, 0.0, 'CLEVELAND', OR, ring=False, size=28, dy=40)
    mpin(cr, LAKES_V, 'detroit', t, 0.0, 'DETROIT', OR, ring=False, size=28, align='right', dy=40)
    mpin(cr, LAKES_V, 'goderich', t, 0.3, 'GODERICH, ONTARIO', OR, sub='1,800 FT UNDER LAKE HURON', size=40)


@reg('G35')
def g35(cr, t, d):
    card_quote(cr, 'G35', t, d, ['"the largest underground', 'salt mine in the world"'], 'GODERICH · AS ITS OWNER DESCRIBES IT', size=90)


@reg('G36')
def g36(cr, t, d):
    backdrop(cr, 'G36', t, d, dark=0.34); hud(cr, t)
    xs = (W / 2 - 400, W / 2 + 400); y = 520
    m = [TT('G36', 0, d * 0.35), TT('G36', 1, d * 0.6)]
    for i, (lab, yr) in enumerate((('DRILLING FOR OIL', 'GODERICH · 1866'), ('DRILLING FOR GAS', 'CLEVELAND · 1886'))):
        a = ramp(t, 0.1 + i * 0.3, 0.4); f = ramp(t, m[i], 0.6)
        if i == 0: drop_icon(cr, xs[i], y, 1.6 * (1 - f), (0.15, 0.14, 0.12) if False else (0.55, 0.45, 0.25), a * (1 - f))
        else: flame_icon(cr, xs[i], y, 1.6 * (1 - f), BL, a * (1 - f))
        crystal(cr, xs[i], y, 1.6 * f, a * f)
        mono(cr, lab, xs[i], y + 170, 30, WH, a=a, align='center', bold=True)
        mono(cr, yr, xs[i], y + 220, 26, CY, a=a, align='center', bold=True)
        tag(cr, 'FOUND SALT', xs[i], y - 160, OR, f, 26, 'center')


@reg('G37')
def g37(cr, t, d):
    backdrop(cr, 'G37', t, d, dark=0.34); hud(cr, t)
    cx, cy, R = 640, 540, 230
    k = ease_out(ramp(t, 0.2, 1.4))
    cr.set_line_width(80)
    cr.set_source_rgba(0.3, 0.3, 0.32, 0.9); cr.arc(cx, cy, R, 0, 2 * math.pi); cr.stroke()
    cr.set_source_rgba(*OR, 1); cr.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.8 * k); cr.stroke()
    font(cr, HEAD, 120); text(cr, '{}%'.format(int(80 * k)), cx, cy + 42, WH, ramp(t, 0.2, 0.3), 'center')
    mono(cr, 'OF THE CLEVELAND MINE\'S SALT', 1000, 480, 32, CY, t=t, start=0.4, bold=True)
    head(cr, 'GOES ON ROADS', 1000, 590, 96, WH, t=t, start=0.8)
    head(cr, 'IN WINTER', 1000, 690, 96, OR, t=t, start=1.1)
    mono(cr, 'ABOUT', 1000, 400, 26, GR, t=t, start=0.2, bold=True)


@reg('G38')
def g38(cr, t, d):
    backdrop(cr, 'G38', t, d, dark=0.32); hud(cr, t)
    mono(cr, 'ROAD SALT SPREAD BY OHIO\'S HIGHWAY DEPARTMENT', 240, 330, 30, CY, t=t, start=0.0, bold=True, cps=60)
    bars_h(cr, t, [('A TYPICAL WINTER · ABOUT', 630000, GR)], 240, 470, 1000, 1000000, unit=' TONS', h=90)


@reg('G39')
def g39(cr, t, d):
    backdrop(cr, 'G39', t, d, dark=0.32); hud(cr, t)
    mono(cr, 'ROAD SALT SPREAD BY OHIO\'S HIGHWAY DEPARTMENT', 240, 330, 30, CY, t=t, start=0.0, bold=True, cps=60)
    box(cr, 240, 470, 1000 * 0.63, 90, 6, fill=GR, fa=0.9)
    mono(cr, 'A TYPICAL WINTER · ABOUT', 240, 456, 26, CY, bold=True)
    font(cr, HEAD, 72); text(cr, '630,000 TONS', 240 + 630 + 24, 542, WH, 1)
    bars_h(cr, t, [('THE RECORD WINTER, 2013–14 · ABOUT', 1000000, OR)], 240, 660, 1000, 1000000, start=0.3, unit=' TONS', h=90)


@reg('G40')
def g40(cr, t, d):
    backdrop(cr, 'G40', t, d, dark=0.34); hud(cr, t)
    mono(cr, 'THE BOTTOM OF OUR TRIP', W / 2, 360, 32, BL, align='center', t=t, start=0.0, bold=True)
    head(cr, 'FAIRPORT HARBOR', W / 2, 530, 130, WH, align='center', t=t, start=0.1)
    k = ramp(t, 0.4, 0.4); yy = 640 + 10 * math.sin(t * 5)
    font(cr, HEAD, 90); text(cr, '2,000 FT', W / 2 - 40, yy + 60, BL, k, 'center')
    arrow_line(cr, (W / 2 + 210, yy - 10), (W / 2 + 210, yy + 70), BL, k, 8, 26)


@reg('G41')
def g41(cr, t, d):
    backdrop(cr, 'G41', t, d, dark=0.40); hud(cr, t)
    k = ramp(t, 0, 0.4); y = 520; c1 = min(1.6, d * 0.35)
    liked = t > c1
    pop = 1 + 0.25 * max(0.0, 1 - abs(t - c1) / 0.25)
    box(cr, W / 2 - 150, y - 90, 300, 180, 90, fill=(0.2, 0.2, 0.22), fa=0.85 * k)
    thumb(cr, W / 2, y + 4, 1.45 * pop, k, liked)
    if liked: sonar(cr, W / 2, y, t - c1, OR, r0=0.1, rings=2, a=0.8, rmax=130)
    f = ramp(t, 0.2, max(0.3, c1 - 0.2))
    cursor(cr, W / 2 - 10 + 280 * (1 - f), y + 20 + 220 * (1 - f), k, press=max(0.0, 1 - abs(t - c1) / 0.15))
    mono(cr, 'ENJOYING THE TRIP?', W / 2, 330, 34, OR, align='center', t=t, start=0.2, bold=True, cps=50)
    mono(cr, 'A LIKE HELPS IT REACH MORE PEOPLE AROUND THESE LAKES', W / 2, y + 200, 28, WH, align='center', t=t, start=0.8, bold=True, cps=60)


# ---- 8 Salt's one weakness
@reg('G42')
def g42(cr, t, d):
    sy = descent(cr, 'G42', t, d, ft=(1700, 1700), move=(0, 0.1), zoom=0.62, focus=1450, hi='seal_top', hi_at=0.3, seal_glow=True,
                 label='FILE 08 · REMEMBER THIS LAYER · SIMPLIFIED')
    tag(cr, 'ALMOST WATERTIGHT', COL_X0 + 560, sy(1660) + 8, OR, ramp(t, 0.5, 0.4), 28, 'center')
    tag(cr, 'WHAT KEEPS A SALT MINE ALIVE', COL_X0 + 560, sy(1880) + 8, WH, ramp(t, TT('G42', 0, d * 0.5), 0.4), 26, 'center')


@reg('G43')
def g43(cr, t, d):
    evidence(cr, 'G43', t, d, 'U.S. GEOLOGICAL SURVEY · WATER FLOWING INTO A SALT MINE', ['THE CHANNELS IT FLOWS', 'THROUGH GET WIDER'],
             'As the salt around them dissolves', size=86, y0=480, col=BL)


@reg('G44')
def g44(cr, t, d):
    cr.set_source_rgb(0.86, 0.82, 0.75); cr.paint(); cr.set_source_rgb(0.035, 0.035, 0.04); cr.rectangle(0, 0, W, 120); cr.fill()
    hud(cr, t, 'FILE 08 · WATER IN SALT · SIMPLIFIED', None)
    rng = np.random.default_rng(4)
    for _ in range(500):
        cr.set_source_rgba(0.55, 0.45, 0.38, 0.2 * rng.random()); cr.rectangle(rng.random() * W, rng.random() * H, 8, 8); cr.fill()
    k = ease_in_out(ramp(t, 0.6, d * 0.8))
    xs = np.linspace(-20, W + 20, 60)
    yc = 560 + 60 * np.sin(xs / 260)
    wdt = 6 + 120 * k * (0.6 + 0.4 * np.sin(xs / 140) ** 2)
    cr.move_to(xs[0], yc[0] - wdt[0])
    for x, y, w_ in zip(xs, yc, wdt): cr.line_to(x, y - w_)
    for x, y, w_ in zip(xs[::-1], yc[::-1], wdt[::-1]): cr.line_to(x, y + w_)
    cr.close_path(); cr.set_source_rgba(0.20, 0.45, 0.60, 0.95); cr.fill()
    for j in range(8):
        x = (t * 160 + j * 260) % (W + 200) - 100
        arrow_line(cr, (x, 560 + 60 * math.sin(x / 260)), (x + 70, 560 + 60 * math.sin((x + 70) / 260)), (0.85, 0.95, 1.0), 0.8, 4, 14)
    tag(cr, 'WATER FLOWS IN', 300, 360, BL, ramp(t, 0.2, 0.4), 26)
    tag(cr, 'THE SALT DISSOLVES · THE CHANNEL GETS WIDER', W / 2, 820, (0.15, 0.12, 0.10), 0.0, 26, 'center')
    a = ramp(t, TT('G44', 0, d * 0.6), 0.4)
    tag(cr, 'THE HOLE MAKES ITSELF BIGGER', W / 2, 820, OR, a, 28, 'center')
    tag(cr, 'THE SALT AROUND IT DISSOLVES', W / 2, 300, WH, ramp(t, 1.2, 0.4), 26, 'center')


@reg('G45')
def g45(cr, t, d):
    cr.set_source_rgb(0.86, 0.82, 0.75); cr.paint(); cr.set_source_rgb(0.035, 0.035, 0.04); cr.rectangle(0, 0, W, 120); cr.fill()
    hud(cr, t, 'FILE 08 · SALT CREEPS · SIMPLIFIED, SPEEDED UP', None)
    k = ease_in_out(ramp(t, 0.4, d * 0.85))
    x0, x1, y0, y1 = 460, 1460, 380, 720
    sq = 90 * k
    cr.move_to(x0, y0)
    cr.curve_to((x0 + x1) / 2 - 200, y0 + sq * 1.6, (x0 + x1) / 2 + 200, y0 + sq * 1.6, x1, y0)   # the roof sagging
    cr.curve_to(x1 - sq * 1.2, (y0 + y1) / 2 - 100, x1 - sq * 1.2, (y0 + y1) / 2 + 100, x1, y1)  # right wall bulging
    cr.curve_to((x0 + x1) / 2 + 200, y1 - sq * 0.8, (x0 + x1) / 2 - 200, y1 - sq * 0.8, x0, y1)  # floor heaving
    cr.curve_to(x0 + sq * 1.2, (y0 + y1) / 2 + 100, x0 + sq * 1.2, (y0 + y1) / 2 - 100, x0, y0)
    cr.close_path(); cr.set_source_rgb(0.06, 0.06, 0.07); cr.fill()
    for (p0, p1) in (((W / 2, 250), (W / 2, 360 + sq)), ((300, (y0 + y1) / 2), (440 + sq, (y0 + y1) / 2)),
                     ((1620, (y0 + y1) / 2), (1480 - sq, (y0 + y1) / 2))):
        arrow_line(cr, p0, p1, OR, ramp(t, 0.3, 0.4), 6, 22)
    tag(cr, 'LIKE VERY THICK PUTTY', W / 2, 220, (0.15, 0.12, 0.10), 0.0, 26, 'center')
    tag(cr, 'UNDER ALL THAT WEIGHT, SALT SLOWLY FLOWS', W / 2, 200, OR, ramp(t, 0.2, 0.4), 26, 'center')
    tag(cr, 'A ROOM SLOWLY CLOSING', W / 2, 810, WH, ramp(t, TT('G45', 0, d * 0.5), 0.4), 26, 'center')


@reg('G46')
def g46(cr, t, d):
    section(cr, t, d, shaft=False, rooms=(300, 1620))
    S = SEC
    k = ease_in_out(ramp(t, 0.3, 2.0))
    # the roof sags between two pillars
    xa, xb = 300 + (1320 / 9) * 4, 300 + (1320 / 9) * 5
    cr.move_to(xa, S['room_top']); cr.curve_to(xa + 40, S['room_top'] + 40 * k, xb - 40, S['room_top'] + 40 * k, xb, S['room_top'])
    cr.line_to(xb, S['room_top'] - 1); cr.close_path(); cr.set_source_rgb(0.86, 0.82, 0.75); cr.fill()
    a = ramp(t, TT('G46', 0, 2.2), 0.4)
    cx = (xa + xb) / 2
    if a > 0:
        cr.set_source_rgba(*RD, a); cr.set_line_width(4)
        cr.move_to(cx, S['room_top'] + 30 * k); cr.line_to(cx - 20, S['room_top'] - 40); cr.line_to(cx + 15, S['salt'] + 20)
        cr.line_to(cx - 10, S['seal'] + 10); cr.line_to(cx + 10, S['lime'] - 20); cr.stroke()
        tag(cr, 'CRACKS', cx + 60, S['salt'] + 50, RD, a, 24)
    water_flow(cr, [(cx + 10, S['lime'] - 10), (cx - 10, S['seal'] + 14), (cx + 15, S['salt'] + 24), (cx - 20, S['room_top'] - 40),
                    (cx, S['room_top'] + 50)], t, TT('G46', 1, d * 0.6))
    tag(cr, 'THE ROOF SAGS', cx, S['room_bot'] + 60, OR, ramp(t, 0.6, 0.4), 24, 'center')
    tag(cr, 'WATER GETS IN', cx + 300, S['room_top'] - 30, BL, ramp(t, TT('G46', 1, d * 0.6), 0.4), 24)


def caverns(cr, t, d, n, start=0.3):
    S = SEC
    section(cr, t, d, shaft=False, pillars=False, lake=False, label='FILE 08 · SOLUTION MINING · SIMPLIFIED')
    xs = [W / 2] if n == 1 else [400, 820, 1240, 1600][:n]
    for i, x in enumerate(xs):
        st = start + (i * 0.5 if n > 1 else 0)
        k = ease_out(ramp(t, st, d * 0.6 if n == 1 else 1.0))
        # the well from the surface
        cr.set_source_rgba(*GR, 0.9); cr.set_line_width(6); cr.move_to(x, S['lake_top'] - 60); cr.line_to(x, S['salt'] + 40); cr.stroke()
        cr.rectangle(x - 22, S['lake_top'] - 90, 44, 30); cr.fill()
        # the cavern
        rw, rh = 110 * k, 55 * k
        if rw > 1:
            cr.save(); cr.translate(x, S['salt'] + 90); cr.scale(rw, rh); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
            cr.set_source_rgba(0.25, 0.48, 0.58, 0.95); cr.fill()
    return xs


@reg('G47')
def g47(cr, t, d):
    xs = caverns(cr, t, d, 1)
    S = SEC; x = xs[0]
    water_flow(cr, [(x - 14, S['lake_top'] - 40), (x - 14, S['salt'] + 80)], t, 0.4, BL)
    water_flow(cr, [(x + 14, S['salt'] + 80), (x + 14, S['lake_top'] - 40)], t, TT('G47', 0, d * 0.4), (0.85, 0.85, 0.80))
    tag(cr, 'WATER DOWN', x - 40, S['lake_top'] - 120, BL, ramp(t, 0.4, 0.4), 24, 'right')
    tag(cr, 'SALTY WATER UP', x + 40, S['lake_top'] - 120, SALT, ramp(t, TT('G47', 0, d * 0.4), 0.4), 24)
    tag(cr, 'A CAVERN FULL OF BRINE', x, S['salt_bot'] - 22, OR, ramp(t, TT('G47', 1, d * 0.7), 0.4), 26, 'center')


@reg('G48')
def g48(cr, t, d):
    caverns(cr, t, d, 4, start=0.1)
    tag(cr, 'BRINE CAVERNS · DEEP UNDERGROUND', W / 2, SEC['salt_bot'] - 22, OR, ramp(t, 1.2, 0.4), 26, 'center')
    tag(cr, 'KEEP THESE IN MIND', W / 2, 200, WH, ramp(t, TT('G48', 0, d * 0.6), 0.4), 26, 'center')


@reg('G49')
def g49(cr, t, d):
    title_card(cr, 'G49', t, d, 'IT HAS HAPPENED BEFORE · IN THE SAME ANCIENT SALT', 'STARTED FLOODING', 'THE BIGGEST SALT MINE IN NORTH AMERICA',
               size=130, color=BL, line_col=WH)


def quiz(cr, gid, t, d, comment=False, answer=None, answer_at=None):
    backdrop(cr, gid, t, d, dark=0.34); hud(cr, t)
    mono(cr, 'HOW LONG TO FILL COMPLETELY?', W / 2, 300, 36, BL, align='center', t=t, start=0.0, bold=True)
    starts = [TT(gid, i, 0.4 + i * 0.5) for i in range(3)] if not comment else [-1, -1, -1]
    cards(cr, t, ['A DAY', 'A MONTH', 'ALMOST\nTWO YEARS'], starts, cols=[CY, CY, CY], y=400, w=440, h=250, size=56,
          hi=answer, hi_at=answer_at)
    if comment:
        comment_cta(cr, t, d, 'YOUR GUESS IN THE COMMENTS  ↓', y=780, start=0.2)


@reg('G50')
def g50(cr, t, d):
    quiz(cr, 'G50', t, d)


@reg('G51')
def g51(cr, t, d):
    quiz(cr, 'G51', t, d, comment=True)


# ---- 9 The last time
@reg('G52')
def g52(cr, t, d):
    location(cr, 'G52', t, d, 'WESTERN NEW YORK · 1994', 'RETSOF', ['THE LARGEST SALT MINE IN NORTH AMERICA', 'ABOUT 300 WORKERS · 1,000 FT DOWN'],
             col=OR, size=150)


@reg('G53')
def g53(cr, t, d):
    big_number(cr, 'G53', t, d, 110, 'YEARS · DRY', kicker='THE RETSOF MINE HAD STAYED DRY FOR', color=GN)


@reg('G54')
def g54(cr, t, d):
    backdrop(cr, 'G54', t, d, dark=0.28); hud(cr, t, 'FILE 08 · RETSOF, NEW YORK', '42°50′N  77°53′W')
    x0, x1, yc = 160, 1760, 560
    hit = TT('G54', 0, 1.6)
    box(cr, x0 - 20, 380, x1 - x0 + 40, 360, 12, fill=(0.93, 0.92, 0.88), fa=0.95)
    cr.set_source_rgba(0.6, 0.6, 0.6, 0.5); cr.set_line_width(1)
    for y in range(400, 740, 40): cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke()
    head_x = x0 + (x1 - x0) * min(1.0, t / max(0.1, d * 0.85))
    rng = np.random.default_rng(1)
    noise = rng.normal(0, 1, 800)
    cr.set_source_rgb(0.1, 0.1, 0.12); cr.set_line_width(2.5)
    hx = x0 + (x1 - x0) * min(1.0, hit / max(0.1, d * 0.85))
    for i in range(800):
        x = x0 + (x1 - x0) * i / 799
        if x > head_x: break
        dt = abs(x - hx)
        amp = 6 + (150 * math.exp(-dt / 50) if x >= hx - 4 else 0)
        y = yc + noise[i] * amp * (1 if x < hx else math.exp(-(x - hx) / 260) + 0.05)
        y = min(max(y, 390), 730)
        if i == 0: cr.move_to(x, y)
        else: cr.line_to(x, y)
    cr.stroke()
    a = ramp(t, hit, 0.3)
    stamp(cr, 'MAGNITUDE 3.6', W / 2 + 300, 330, t, hit, size=60, color=RD)
    mono(cr, '12 MARCH 1994 · PART OF THE ROOF COLLAPSES', x0, 330, 28, WH, t=t, start=0.1, bold=True, cps=60)
    mono(cr, 'PICKED UP BY INSTRUMENTS 300 MILES AWAY', x0, 800, 28, CY, t=t, start=TT('G54', 1, hit + 1.6), bold=True, cps=60)


@reg('G55')
def g55(cr, t, d):
    backdrop(cr, 'G55', t, d, dark=0.30); hud(cr, t, 'FILE 08 · RETSOF, NEW YORK', '42°50′N  77°53′W')
    mono(cr, 'WATER POURING IN', W / 2, 320, 32, BL, align='center', t=t, start=0.0, bold=True)
    s2 = TT('G55', 0, d * 0.55)
    v = count(t, 0.05, 1.0, 5500) if t < s2 else 5500 + count(t, s2, 1.2, 14500)
    font(cr, HEAD, 240); text(cr, '{:,}'.format(v), W / 2, 590, BL if t < s2 else RD, ramp(t, 0, 0.25), 'center', tracking=-3)
    mono(cr, 'GALLONS A MINUTE', W / 2, 680, 40, WH, align='center', t=t, start=0.3, bold=True)
    mono(cr, 'AFTER A SECOND COLLAPSE, 3 WEEKS LATER: AS MUCH AS 20,000', W / 2, 760, 28, RD, align='center', t=t, start=s2 + 0.4,
         bold=True, cps=60)


@reg('G56')
def g56(cr, t, d):
    backdrop(cr, 'G56', t, d, dark=0.32); hud(cr, t, 'FILE 08 · RETSOF, NEW YORK', '42°50′N  77°53′W')
    x0, x1, y = 300, 1620, 520
    k = ease_in_out(ramp(t, 0.3, max(1.0, d * 0.6)))
    cr.set_source_rgba(*CY, 0.5); cr.set_line_width(4); cr.move_to(x0, y); cr.line_to(x1, y); cr.stroke()
    cr.set_source_rgba(*BL, 0.9); cr.set_line_width(14); cr.move_to(x0, y); cr.line_to(x0 + (x1 - x0) * k, y); cr.stroke()
    for x, top, sub_, col, st in ((x0, 'MARCH 1994', 'THE FIRST COLLAPSE', RD, 0.0), (x1, 'JANUARY 1996', 'THE WHOLE MINE FULL', BL, TT('G56', 0, d * 0.7))):
        a = ramp(t, st, 0.4)
        circle(cr, x, y, 16, col, a)
        head(cr, top, x, y - 60, 70, WH, align='center', t=t, start=st)
        mono(cr, sub_, x, y + 70, 28, col, align='center', t=t, start=st + 0.2, bold=True)
    mono(cr, 'ALMOST TWO YEARS', W / 2, y + 170, 34, WH, align='center', t=t, start=TT('G56', 0, d * 0.7) + 0.5, bold=True)


@reg('G57')
def g57(cr, t, d):
    backdrop(cr, 'G57', t, d, dark=0.40); hud(cr, t)
    k = ease_out(ramp(t, 0.1, 0.7))
    x0, x1, y = W / 2 - 500 * k, W / 2 + 500 * k, 560
    measure(cr, x0, x1, y, 'ABOUT 200 FT WIDE', OR, ramp(t, 0.1, 0.3))
    mono(cr, 'ONE OF THE SINKHOLES', W / 2, 400, 32, CY, align='center', t=t, start=0.0, bold=True)


def well(cr, t, d, gid, gas=False):
    section(cr, t, d, shaft=False, pillars=False, lake=False, label='FILE 08 · A WATER WELL ABOVE A FLOODED MINE · SIMPLIFIED')
    S = SEC; x = 1000
    cr.set_source_rgb(0.20, 0.19, 0.16); cr.rectangle(0, S['lake_top'] - 40, W, S['floor'] - S['lake_top'] + 40); cr.fill()   # land, not lake
    cr.set_source_rgba(0.05, 0.05, 0.06, 0.9); cr.rectangle(300, S['room_top'] - 20, 1400, 90); cr.fill()
    cr.set_source_rgba(0.75, 0.72, 0.62, 0.9); cr.rectangle(300, S['room_top'] - 20, 1400, 90); cr.fill()          # the mine, full of brine
    tag(cr, 'THE MINE · FULL OF BRINE', 1000, S['room_bot'] + 50, OR, 1, 22, 'center')
    # a house and its well
    cr.set_source_rgba(*GR, 0.95); cr.move_to(x - 70, S['lake_top'] - 40); cr.line_to(x - 60, S['lake_top'] - 90); cr.line_to(x, S['lake_top'] - 125)
    cr.line_to(x + 60, S['lake_top'] - 90); cr.line_to(x + 70, S['lake_top'] - 40); cr.close_path(); cr.fill()
    cr.set_source_rgba(*GR, 0.9); cr.set_line_width(8); cr.move_to(x + 120, S['lake_top'] - 50); cr.line_to(x + 120, S['lime'] - 30); cr.stroke()
    tag(cr, 'A FAMILY WELL', x + 150, S['lake_top'] - 70, WH, ramp(t, 0.1, 0.4), 22)
    st = TT(gid, 0, 0.6)
    if not gas:
        k = ease_out(ramp(t, st, d * 0.6))
        y_top = S['lime'] - 30 - (S['lime'] - S['lake_top']) * 0.85 * k
        cr.set_source_rgba(0.75, 0.70, 0.55, 0.95); cr.set_line_width(8); cr.move_to(x + 120, S['lime'] - 30); cr.line_to(x + 120, y_top); cr.stroke()
        tag(cr, 'THE WATER TURNS SALTY', x + 150, (S['lime'] + S['lake_top']) / 2, SALT, ramp(t, st, 0.4), 24)
    else:
        for j in range(10):
            ph = ((t * 0.7 + j / 10) % 1)
            if t < st: break
            yb = S['lime'] - 30 - (S['lime'] - S['lake_top'] + 20) * ph
            circle(cr, x + 120 + 6 * math.sin(j + t * 4), yb, 7, (0.85, 0.92, 1.0), 0.9 * (1 - ph * 0.5))
        tag(cr, 'NATURAL GAS COMES UP THE WELL', x + 150, (S['lime'] + S['lake_top']) / 2, BL, ramp(t, st, 0.4), 24)


@reg('G58')
def g58(cr, t, d):
    well(cr, t, d, 'G58')


@reg('G59')
def g59(cr, t, d):
    well(cr, t, d, 'G59', gas=True)


@reg('G60')
def g60(cr, t, d):
    big_number(cr, 'G60', t, d, 16, 'BILLION GALLONS OF BRINE', kicker='THE RETSOF MINE TODAY · ABOUT', color=SALT)


# ---- 10 The bottom
@reg('G61')
def g61(cr, t, d):
    sw = TT('G61', 0, d * 0.5)
    if t < sw:
        descent(cr, 'G61', t, d, ft=(1830, 2000), yrs=(420e6, 420e6), move=(0.1, sw * 0.8), zoom=0.9)
    else:
        erie_map(cr, ERIE_E, t, 'FILE 08 · EASTERN LAKE ERIE')
        mpin(cr, ERIE_E, 'cleveland', t, sw, 'CLEVELAND', GR, dy=40, ring=False)
        x0, y0 = ERIE_E.xy(*PT['cleveland']); x1, y1 = ERIE_E.xy(*PT['fairport'])
        dash_path(cr, [(x0, y0), (x1, y1)], t, sw + 0.1, 0.8, BL, 5)
        mpin(cr, ERIE_E, 'fairport', t, sw + 0.6, 'FAIRPORT HARBOR', BL, dy=40, sub='MORTON SALT · 2,000 FT DOWN')
        tag(cr, 'ABOUT 30 MILES EAST', (x0 + x1) / 2, (y0 + y1) / 2 - 40, WH, ramp(t, sw + 0.4, 0.4), 24, 'center')


@reg('G62')
def g62(cr, t, d):
    section(cr, t, d, label='FILE 08 · FAIRPORT HARBOR · SIMPLIFIED, NOT TO SCALE')
    S = SEC
    a = ramp(t, 0.2, 0.4)
    if a > 0:
        cr.set_source_rgba(*BL, a); cr.set_line_width(4); x = 1680
        cr.move_to(x, S['lake_top']); cr.line_to(x, S['room_top']); cr.stroke()
        for yy in (S['lake_top'], S['room_top']): cr.move_to(x - 20, yy); cr.line_to(x + 20, yy); cr.stroke()
        tag(cr, 'ABOUT 2,000 FT', x - 40, (S['lake_top'] + S['room_top']) / 2, BL, a, 28, 'right')
    tag(cr, 'MORTON SALT · MINING SINCE ABOUT 1960', 1000, S['room_bot'] + 45, OR, ramp(t, TT('G62', 0, 1.2), 0.4), 24, 'center')


@reg('G63')
def g63(cr, t, d):
    erie_map(cr, FAIRPORT, t, 'FILE 08 · FAIRPORT HARBOR · TUNNELS APPROXIMATE')
    x0, y0 = FAIRPORT.xy(*PT['fairport'])
    mpin(cr, FAIRPORT, 'fairport', t, 0.0, 'FAIRPORT HARBOR', OR, ring=False, dy=50, size=30)
    k = ease_out(ramp(t, 0.4, d * 0.6))
    miles = 3.0; dlat = miles / 69.0
    for j, ang in enumerate((-0.35, -0.12, 0.10, 0.32)):
        la = PT['fairport'][0] + dlat * math.cos(ang) * k; lo = PT['fairport'][1] + dlat * math.sin(ang) / math.cos(math.radians(41.8)) * k
        x1, y1 = FAIRPORT.xy(la, lo)
        cr.set_source_rgba(*SALT, 0.85); cr.set_line_width(5); cr.set_dash([12, 8]); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke(); cr.set_dash([])
    a = ramp(t, TT('G63', 0, d * 0.5), 0.4)
    x1, y1 = FAIRPORT.xy(PT['fairport'][0] + dlat, PT['fairport'][1])
    tag(cr, 'ROUGHLY 3 MILES OUT UNDER THE LAKE', x1, y1 - 30, WH, a, 26, 'center')


@reg('G64')
def g64(cr, t, d):
    card_quote(cr, 'G64', t, d, ['"a significant', 'inflow of water"'], 'MORTON SALT · 22 OCTOBER 2026', size=110)


@reg('G65')
def g65(cr, t, d):
    big_number(cr, 'G65', t, d, 77, 'WORKERS LAID OFF', kicker='FAIRPORT HARBOR MINE', color=RD,
               sub='Federal mine safety inspectors are investigating')


@reg('G66')
def g66(cr, t, d):
    title_card(cr, 'G66', t, d, 'MORTON SALT · FAIRPORT HARBOR', 'REOPENING:', None, size=130, dark=0.40, y=500)
    stamp(cr, 'NO DATE GIVEN', W / 2, 720, t, TT('G66', 0, 1.0), size=70, color=BL)


@reg('G67')
def g67(cr, t, d):
    section(cr, t, d, label='FILE 08 · WHERE IS THE WATER COMING FROM? · SIMPLIFIED')
    S = SEC
    for i, (x, y) in enumerate(((150, 600), (800, 700), (1400, 620))):
        a = ramp(t, 0.3 + i * 0.3, 0.4)
        qmark(cr, x, y, 130 * (0.9 + 0.08 * math.sin(t * 3 + i)), BL, a)
    tag(cr, 'NOBODY KNOWS YET', W / 2, 200, WH, ramp(t, TT('G67', 0, 1.0), 0.4), 28, 'center')


@reg('G68')
def g68(cr, t, d):
    checklist(cr, 'G68', t, d, 'NOT YET REPORTED', ['HOW FAST IS IT COMING IN?', 'WHERE IN THE MINE?'],
              [TT('G68', 0, 0.4), TT('G68', 1, 1.6)])


@reg('G69')
def g69(cr, t, d):
    checklist(cr, 'G69', t, d, 'NOT YET REPORTED', ['HOW FAST IS IT COMING IN?', 'WHERE IN THE MINE?', 'FRESH OR ALREADY SALTY?'],
              [-1, -1, TT('G69', 0, 0.4)])


@reg('G70')
def g70(cr, t, d):
    location(cr, 'G70', t, d, 'TOLD IDEASTREAM PUBLIC MEDIA', 'A GEOLOGIST', ['CASE WESTERN RESERVE UNIVERSITY', 'SEVERAL POSSIBILITIES'], col=OR, size=130)


def paths(cr, t, d, gid, which):
    section(cr, t, d, label='FILE 08 · POSSIBLE PATHS FOR THE WATER · SIMPLIFIED')
    S = SEC; sx = S['shore_x'] - 150
    hi = {1: 0, 2: 1, 3: 2, 4: 3}[which]
    if which >= 1:
        a = 1.0 if which == 1 else 0.3
        water_flow(cr, [(sx + 30, S['lime'] - 40), (sx + 24, S['seal'] + 10), (sx + 22, S['room_top'] + 10)], t, TT(gid, 0, 0.4), BL, a)
        tag(cr, '1 · AROUND A SHAFT', sx + 60, S['lime'] - 60, BL, ramp(t, TT(gid, 0, 0.4), 0.4) * a, 24)
        st2 = TT(gid, 1, d * 0.55) if which == 1 else -1
        a2 = ramp(t, st2, 0.4) * a
        if a2 > 0:
            tick(cr, sx + 24, S['seal'] + 18, 0.9, RD, a2, ok=False)
            tag(cr, '2 · A SEAL THAT FAILED', sx + 60, S['seal'] + 26, RD, a2, 24)
    if which >= 2:
        a = 1.0 if which == 2 else 0.3
        fx = 1250
        k = ramp(t, TT(gid, 0, 0.3) if which == 2 else -1, 0.8)
        cr.set_source_rgba(*RD, 0.9 * a * k); cr.set_line_width(4); cr.set_dash([16, 10])
        cr.move_to(fx - 140, H); cr.line_to(fx + 60, S['floor']); cr.stroke(); cr.set_dash([])
        water_flow(cr, [(fx - 120, H - 40), (fx - 60, S['salt_bot']), (fx - 20, S['room_bot'] - 10)], t, TT(gid, 0, 0.3) + 0.5 if which == 2 else -1, BL, a)
        tag(cr, '3 · UP A FAULT IN THE ROCK', fx + 60, S['lime'] - 40, BL, ramp(t, TT(gid, 0, 0.3) + 0.5, 0.4) * a if which == 2 else a, 24)
    if which >= 3:
        k = ramp(t, TT(gid, 0, 0.4), 0.6)
        cr.set_source_rgba(0.035, 0.035, 0.04, 0.55 * k); cr.rectangle(0, S['lake_top'], W, S['floor'] - S['lake_top']); cr.fill()
        cr.set_source_rgba(*BL, 0.35 * k); cr.rectangle(0, S['salt_bot'], W, H - S['salt_bot']); cr.fill()
        cr.set_source_rgba(*BL, 0.25 * k); cr.rectangle(0, S['shale'], W, S['lime'] - S['shale']); cr.fill()
        tag(cr, 'MORE LIKELY: DEEP GROUNDWATER (BLUE)', W / 2 + 200, 160, BL, k, 26, 'center')
        tag(cr, 'LESS LIKELY: THE LAKE ITSELF', W / 2 + 200, 110, GR, k, 24, 'center')


@reg('G71')
def g71(cr, t, d):
    paths(cr, t, d, 'G71', 1)


@reg('G72')
def g72(cr, t, d):
    paths(cr, t, d, 'G72', 2)


@reg('G73')
def g73(cr, t, d):
    paths(cr, t, d, 'G73', 3)


@reg('G74')
def g74(cr, t, d):
    section(cr, t, d, label='FILE 08 · WHAT THE LAWSUIT CLAIMS · SIMPLIFIED', rooms=(380, 1300))
    S = SEC
    k = ease_out(ramp(t, 0.3, 1.0))
    for i, x in enumerate((1530, 1760)):
        cr.save(); cr.translate(x, S['salt'] + 90); cr.scale(100 * k + 1, 50 * k + 1); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0.25, 0.48, 0.58, 0.95); cr.fill()
    tag(cr, 'OLD BRINE CAVERNS', 1640, S['salt_bot'] - 22, BL, ramp(t, 0.8, 0.4), 24, 'center')
    a = ramp(t, TT('G74', 0, d * 0.35), 0.5)
    if a > 0:
        cr.set_source_rgba(0.05, 0.05, 0.06, a); cr.rectangle(1300, S['room_top'], 120 * a, S['room_bot'] - S['room_top']); cr.fill()
        arrow_line(cr, (1310, S['room_top'] - 40), (1450, S['room_top'] - 40), OR, a, 5, 18)
        tag(cr, 'DIGGING TOWARD THEM', 1300, S['room_top'] - 80, OR, a, 22)
    stamp(cr, 'CLAIM, NOT PROVEN', W / 2, 220, t, TT('G74', 1, d * 0.6), size=64, color=RD)


@reg('G75')
def g75(cr, t, d):
    title_card(cr, 'G75', t, d, 'THE LAWSUIT', 'CLAIMS,', None, size=150, dark=0.40, y=480)
    head(cr, 'NOT FINDINGS', W / 2, 640, 150, OR, align='center', t=t, start=0.5)
    mono(cr, 'NOTHING HAS BEEN PROVEN', W / 2, 740, 32, WH, align='center', t=t, start=TT('G75', 0, 1.6), bold=True)


# ---- 11 What the water could do
@reg('G76')
def g76(cr, t, d):
    lower_third(cr, 'G76', t, d, 'ALBERT COLMAN', 'GEOLOGIST', 'CASE WESTERN RESERVE UNIVERSITY')


@reg('G77')
def g77(cr, t, d):
    section(cr, t, d, label='FILE 08 · BETWEEN THE LAKE AND THE MINE · SIMPLIFIED')
    S = SEC
    a = ramp(t, 0.3, 0.5)
    cr.set_source_rgba(*OR, 0.9 * a); cr.set_line_width(5); cr.rectangle(3, S['mud'] + 2, W - 6, S['shale'] - S['mud'] - 4); cr.stroke()
    tag(cr, 'LAYERS OF STRONG SHALE', W / 2, (S['mud'] + S['shale']) / 2 + 8, OR, a, 28, 'center')
    tag(cr, 'THE LAKE ITSELF: UNLIKELY TO BE CONTAMINATED', W / 2, 200, GN, ramp(t, TT('G77', 0, d * 0.5), 0.4), 26, 'center')


@reg('G78')
def g78(cr, t, d):
    cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint(); hud(cr, t, 'FILE 08 · A PILLAR IN WATER · SIMPLIFIED', None)
    cr.set_source_rgb(0.86, 0.82, 0.75); cr.rectangle(0, 180, W, 260); cr.fill(); cr.rectangle(0, 800, W, 120); cr.fill()
    k = ease_in_out(ramp(t, 0.3, d * 0.85))
    pw = 300; neck = pw * (1 - 0.45 * k)
    cr.move_to(W / 2 - pw / 2, 440); cr.line_to(W / 2 + pw / 2, 440)
    cr.curve_to(W / 2 + pw / 2, 620, W / 2 + neck / 2, 700, W / 2 + neck / 2, 800)
    cr.line_to(W / 2 - neck / 2, 800); cr.curve_to(W / 2 - neck / 2, 700, W / 2 - pw / 2, 620, W / 2 - pw / 2, 440); cr.close_path()
    cr.set_source_rgb(0.80, 0.76, 0.69); cr.fill()
    cr.set_source_rgba(0.20, 0.45, 0.60, 0.9); cr.rectangle(0, 720, W, 80); cr.fill()
    for j in range(8):
        x = (t * 120 + j * 250) % W
        cr.set_source_rgba(0.85, 0.95, 1.0, 0.8); cr.set_line_width(3); cr.move_to(x, 760); cr.line_to(x + 50, 760); cr.stroke()
    tag(cr, 'WATER DISSOLVES THE PILLAR FROM THE BOTTOM', W / 2, 160, BL, ramp(t, 0.3, 0.4), 26, 'center')


@reg('G79')
def g79(cr, t, d):
    backdrop(cr, 'G79', t, d, dark=0.32); hud(cr, t, 'FILE 08 · SIMPLIFIED', None)
    for i, (lab, shrink, col) in enumerate((('FRESH WATER', 0.75, BL), ('ALREADY SALTY WATER', 0.12, GR))):
        cx = W / 2 + (-420 if i == 0 else 420); y = 560
        box(cr, cx - 220, y - 220, 440, 440, 20, fill=(0.20, 0.42, 0.55) if i == 0 else (0.45, 0.47, 0.45), fa=0.55, stroke=col, sa=0.8, lw=3)
        k = ease_in_out(ramp(t, 0.4, d * 0.7))
        crystal(cr, cx, y + 20, 1.9 * (1 - shrink * k), 1.0)
        mono(cr, lab, cx, y - 260, 30, col, align='center', t=t, start=0.1 + i * 0.3, bold=True)
    tag(cr, 'DISSOLVES FAR MORE SALT', W / 2 - 420, 830, BL, ramp(t, TT('G79', 0, d * 0.55), 0.4), 26, 'center')


@reg('G80')
def g80(cr, t, d):
    k = ease_in_out(ramp(t, 0.5, d * 0.7))
    section(cr, t, d, label='FILE 08 · WHAT HE WARNED COULD HAPPEN · SIMPLIFIED', sink=k, shaft=False, rooms=(500, 1500))
    tag(cr, 'THE RISK: THE GROUND SINKING', W / 2, 200, RD, ramp(t, 0.3, 0.4), 26, 'center')
    tag(cr, 'A WARNING, NOT A PREDICTION', W / 2, SEC['salt_bot'] - 22, WH, ramp(t, TT('G80', 0, d * 0.6), 0.4), 24, 'center')


@reg('G81')
def g81(cr, t, d):
    lower_third(cr, 'G81', t, d, 'XIONG "BILL" YU', 'ENGINEER', 'CASE WESTERN RESERVE UNIVERSITY')


@reg('G82')
def g82(cr, t, d):
    big_map(cr, LAKES_V, t, 'FILE 08 · SALT MINES UNDER THE GREAT LAKES')
    for i, (key, lab, al) in enumerate((('goderich', 'GODERICH · UNDER LAKE HURON', 'left'), ('cleveland', 'CLEVELAND · UNDER LAKE ERIE', 'right'),
                                        ('fairport', 'FAIRPORT HARBOR · UNDER LAKE ERIE', 'left'))):
        mpin(cr, LAKES_V, key, t, 0.2 + i * 0.4, lab, BL if key == 'fairport' else OR, size=26, align=al, dy=40 if key == 'cleveland' else -14)
    tag(cr, 'HE URGED A REVIEW OF THE RISK FOR ALL OF THEM', W / 2, 190, WH, ramp(t, TT('G82', 0, d * 0.5), 0.4), 26, 'center')


@reg('G83')
def g83(cr, t, d):
    evidence(cr, 'G83', t, d, 'OHIO EMERGENCY MANAGEMENT AGENCY · 2019', ['NO KNOWN SINKING OF THE GROUND', 'FROM SALT MINING UNDER LAKE ERIE'],
             None, size=66, y0=480, col=GN)


@reg('G84')
def g84(cr, t, d):
    backdrop(cr, 'G84', t, d, dark=0.38); hud(cr, t)
    head(cr, 'NOT A PREDICTION', W / 2, 520, 150, WH, align='center', t=t, start=0.1)
    bar(cr, W / 2 - 260, 565, 520, t, 0.4, color=GN)
    mono(cr, 'A REASON TO TAKE IT SERIOUSLY', W / 2, 650, 36, GN, align='center', t=t, start=TT('G84', 0, d * 0.5), bold=True)


@reg('G85')
def g85(cr, t, d):
    big_number(cr, 'G85', t, d, 6, 'OHIO COUNTIES', kicker='THE MINE SUPPLIED ROAD SALT TO', color=OR)


@reg('G86')
def g86(cr, t, d):
    backdrop(cr, 'G86', t, d, dark=0.32); hud(cr, t)
    mono(cr, 'PAINESVILLE, OHIO · ROAD SALT THIS WINTER', 260, 330, 30, CY, t=t, start=0.0, bold=True, cps=60)
    x0, y0, w, h = 260, 430, 1400, 130
    box(cr, x0, y0, w, h, 10, stroke=GR, sa=0.8, lw=3)
    mono(cr, 'WHAT IT ORDERED', x0, y0 + h + 50, 26, GR, t=t, start=0.3, bold=True)
    k = ease_out(ramp(t, TT('G86', 0, 0.8), 1.0))
    box(cr, x0 + 6, y0 + 6, max(1, (w - 12) / 3 * k), h - 12, 8, fill=OR, fa=0.95)
    tag(cr, 'ABOUT A THIRD', x0 + w / 6, y0 - 30, OR, ramp(t, TT('G86', 0, 0.8) + 0.6, 0.4), 26, 'center')


@reg('G87')
def g87(cr, t, d):
    backdrop(cr, 'G87', t, d, dark=0.32); hud(cr, t)
    mono(cr, 'ONE OHIO TOWNSHIP\'S ROAD SALT ORDER', 240, 330, 30, CY, t=t, start=0.0, bold=True, cps=60)
    bars_h(cr, t, [('ORDERED', 800, GR), ('CUT TO', 253, RD)], 240, 460, 1100, 800, start=0.3, step=TT('G87', 0, 1.6) - 0.3,
           unit=' TONS', h=100, gap=80)


# ---- 12 Back to the surface
@reg('G88')
def g88(cr, t, d):
    cr.set_source_rgb(0.035, 0.035, 0.04); cr.paint()
    for i, (key, lab, yr, col) in enumerate((('G56', 'RETSOF', '1994', RD), ('G64', 'FAIRPORT HARBOR', '2026', BL))):
        cr.save(); x0 = 0 if i == 0 else W / 2
        cr.rectangle(x0, 0, W / 2, H); cr.clip()
        cr.translate(x0 - W / 4, 0)
        backdrop(cr, key, t, d, blur=6, dark=0.5)
        cr.restore()
        a = ramp(t, 0.1 + i * 0.5, 0.4)
        head(cr, lab, x0 + W / 4, 520, 86, WH, align='center', t=t, start=0.1 + i * 0.5)
        head(cr, yr, x0 + W / 4, 640, 110, col, align='center', t=t, start=0.3 + i * 0.5)
        if i == 1: qmark(cr, x0 + W / 4, 790, 120, BL, ramp(t, TT('G88', 0, 1.6), 0.4))
    cr.set_source_rgba(*CY, 0.8); cr.rectangle(W / 2 - 2, 0, 4, H); cr.fill()
    hud(cr, t, 'FILE 08 · THE NEXT RETSOF?', None)


@reg('G89')
def g89(cr, t, d):
    checklist(cr, 'G89', t, d, 'WHAT WE DON\'T KNOW YET', ['HOW MUCH WATER HAS COME IN?', 'WHERE IS IT FROM?', 'CAN IT BE SEALED?'],
              [TT('G89', i, 0.3 + i * 0.7) for i in range(3)])


@reg('G90')
def g90(cr, t, d):
    evidence(cr, 'G90', t, d, 'IT HAS HAPPENED HERE BEFORE · 2013', ['THE CLEVELAND MINE SHUT', 'OVER A SAGGING ROOF'],
             'Reopening began 10 days later', size=76, y0=470, col=GN)


@reg('G91')
def g91(cr, t, d):
    backdrop(cr, 'G91', t, d, dark=0.38); hud(cr, t)
    mono(cr, 'THIS STORY IS AS OF', W / 2, 380, 32, CY, align='center', t=t, start=0.0, bold=True)
    head(cr, 'EARLY DECEMBER 2026', W / 2, 520, 120, WH, align='center', t=t, start=0.15)
    bar(cr, W / 2 - 260, 565, 520, t, 0.4, color=OR)
    mono(cr, 'ANY NEWS: IN THE PINNED COMMENT', W / 2, 650, 36, OR, align='center', t=t, start=TT('G91', 0, d * 0.5), bold=True)


@reg('G92')
def g92(cr, t, d):
    descent(cr, 'G92', t, d, ft=(2000, 0), move=(0.0, d * 0.9), zoom=0.55, focus=None)


@reg('G93')
def g93(cr, t, d):
    backdrop(cr, 'G93', t, d, dark=0.36); hud(cr, t)
    mono(cr, 'TELL ME IN THE COMMENTS', W / 2, 330, 32, OR, align='center', t=t, start=0.0, bold=True)
    head(cr, 'IS YOUR TOWN', W / 2, 480, 110, WH, align='center', t=t, start=0.1)
    head(cr, 'SHORT OF SALT?', W / 2, 600, 110, OR, align='center', t=t, start=0.3)
    comment_cta(cr, t, d, 'COMMENT  ↓', y=760, start=0.8)


@reg('G94')
def g94(cr, t, d):
    backdrop(cr, 'G94', t, d, blur=4, dark=0.62)
    g = cairo.LinearGradient(0, 0, W * 0.6, 0); g.add_color_stop_rgba(0, 0.02, 0.02, 0.03, 0.85); g.add_color_stop_rgba(1, 0.02, 0.02, 0.03, 0)
    cr.set_source(g); cr.paint()
    hud(cr, t, 'GREAT LAKES FILES', None)
    mono(cr, 'END OF FILE 08', 140, 360, 30, OR, t=t, start=0.2, bold=True)
    head(cr, 'THANKS FOR', 134, 500, 110, WH, t=t, start=0.4)
    head(cr, 'WATCHING', 134, 620, 110, WH, t=t, start=0.6)
    mono(cr, 'UNDER THE MACKINAC BRIDGE  →', 140, 740, 32, CY, t=t, start=1.4, bold=True)
    mono(cr, 'SUBSCRIBE FOR THE NEXT TRIP', 140, 800, 28, WH, t=t, start=2.0, bold=True)
