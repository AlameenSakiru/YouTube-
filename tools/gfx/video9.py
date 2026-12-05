"""Every graphic in video 9 (the very bottom of Lake Superior), keyed by its G number in video-09/edit-plan.json.
Selected by render.py when GFX_SET=video9.

A new look for the channel (not the case-file template of videos 3 to 8): a DIVE LOG. Serif headlines (Caladea),
mono data (JetBrains Mono), deep-water black, the cold white of a robot's lamps, and one accent: the yellow of the
1985 submarine's frame. A thin depth rail on the right of the frame marks how deep each moment is. Maps use the
same coastline data as before, recoloured. Positions on the lake floor (the deepest area, the trench) are
approximate and say so. Quotes are word for word from the sources in scripts/09-bottom-of-lake-superior.md.
The top-left corner stays clear for the channel name.
"""
import math, os, json, re
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance
from style import W, H, ease_out, ease_in_out, ramp
import maps
from maps import View, LAKES, ISLANDS, STATES, COUNTRIES, UPPER, _poly

G = {}
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
V9 = os.path.join(ROOT, 'video-09')

# ---------------------------------------------------------------- palette and type
INKW = (0.93, 0.96, 0.97)        # lamp white
LED = (0.74, 0.88, 0.94)         # cold lamp light: labels
YEL = (1.00, 0.80, 0.26)         # the submarine's yellow: the accent
PINK = (1.00, 0.60, 0.74)        # hydra
RED = (1.00, 0.42, 0.38)         # not found
DIM = (0.52, 0.60, 0.65)
DEEP = (0.016, 0.045, 0.062)
WATER = (0.07, 0.19, 0.25)
WATER2 = (0.11, 0.27, 0.34)
LANDC = (0.10, 0.12, 0.13)
SERIF, MONO = 'Caladea', 'JetBrains Mono'


def reg(gid):
    """Register a graphic. Short graphics play their animation faster, so every step lands before the cut."""
    def deco(fn):
        def run(cr, t, d, fn=fn):
            k = max(1.0, 3.0 / max(d, 0.5))
            fn(cr, t * k, d * k)
        G[gid] = run; return fn
    return deco


def _font(cr, fam, size, bold=False, italic=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def _w(cr, s, tr=0):
    return cr.text_extents(s).x_advance + tr * max(len(s) - 1, 0)


def _draw(cr, s, x, y, col, a, align, tr=0, shadow=True):
    w = _w(cr, s, tr)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    passes = ([((0, 0, 0), a * 0.55, 2)] if shadow else []) + [(col, a, 0)]
    for c, al, off in passes:
        cr.set_source_rgba(*c, al); xx = x
        if tr == 0:
            cr.move_to(xx + off, y + off); cr.show_text(s)
        else:
            for ch in s:
                cr.move_to(xx + off, y + off); cr.show_text(ch); xx += cr.text_extents(ch).x_advance + tr
    return w


def fade(t, start, dur=0.45):
    return ramp(t, start, dur) if t is not None else 1.0


def head(cr, s, x, y, size, col=INKW, align='left', t=None, start=0.0, italic=False, bold=True, rise=14):
    a = fade(t, start)
    if a <= 0: return 0
    _font(cr, SERIF, size, bold=bold, italic=italic)
    return _draw(cr, s, x, y + (1 - a) * rise, col, a, align)


def mono(cr, s, x, y, size, col=LED, align='left', t=None, start=0.0, bold=True, tr=None):
    a = fade(t, start)
    if a <= 0: return 0
    _font(cr, MONO, size, bold=bold)
    return _draw(cr, s, x, y, col, a, align, tr=size * 0.08 if tr is None else tr)


def wrap(cr, s, fam, size, max_w, bold=True, italic=False):
    _font(cr, fam, size, bold=bold, italic=italic)
    out, cur = [], ''
    for w_ in s.split():
        tr = (cur + ' ' + w_).strip()
        if _w(cr, tr) <= max_w or not cur: cur = tr
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out


def line(cr, x0, y0, x1, y1, col, a=1.0, width=3, dash=None):
    cr.set_source_rgba(*col, a); cr.set_line_width(width)
    cr.set_dash(dash or [])
    cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke(); cr.set_dash([])


def grow(cr, x0, y0, x1, y1, t, start, dur, col, a=1.0, width=3, dash=None):
    k = ramp(t, start, dur)
    if k <= 0: return
    line(cr, x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, col, a, width, dash)


def dot(cr, x, y, r, col, a=1.0, fill=True, width=2):
    cr.new_sub_path(); cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*col, a)
    if fill: cr.fill()
    else: cr.set_line_width(width); cr.stroke()


def ping(cr, x, y, t, col=YEL, r0=9, a=1.0):
    ph = (t % 1.8) / 1.8
    dot(cr, x, y, r0 + 46 * ph, col, a * (1 - ph) * 0.9, fill=False, width=3)
    dot(cr, x, y, r0, col, a)


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


# ---------------------------------------------------------------- the picture behind each graphic
def _prev_images():
    p = os.path.join(V9, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V9, 'shots-untimed.json')
    try:
        plan = json.load(open(p))
    except Exception:
        return {}
    out, prev = {}, ('video-09', 1)
    for s in plan:
        if s['kind'] == 'G': out[s['gid']] = prev
        elif re.match(r'V\d$', s['kind']): prev = ('video-%02d' % int(s['kind'][1]), s['img'])
        elif s.get('img'): prev = ('video-09', s['img'])
    return out


BACK = _prev_images()
try:
    _TT = json.load(open(os.path.join(V9, 'gfx-times.json')))
except Exception:
    _TT = {}


def TT(gid, i, default):
    v = _TT.get(gid)
    return max(0.15, v[i]) if v and i < len(v) and v[i] is not None and v[i] > 0 else default


_SURF = {}


def _src(folder, n):
    return os.path.join(ROOT, folder, 'images', '%03d.jpg' % n)


def _bg(folder, n, blur, dark):
    d = os.path.join(V9, 'build', 'bg'); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'v9-%s-%03d-%d-%d.png' % (folder[-2:], n, blur, int(dark * 100)))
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


def backdrop(cr, gid, t, d, blur=16, dark=0.5, n=None, folder=None):
    folder, img = (folder or 'video-09', n) if n else BACK.get(gid, ('video-09', 1))
    if not os.path.exists(_src(folder, img)):
        cr.set_source_rgb(*DEEP); cr.paint()
    else:
        key = (folder, img, blur, dark)
        if key not in _SURF: _SURF[key] = cairo.ImageSurface.create_from_png(_bg(folder, img, blur, dark))
        z = 1.0 + 0.045 * (t / max(d, 0.1))
        cr.save(); cr.translate(W / 2, H / 2); cr.scale(z * W / 2112, z * H / 1188)
        cr.translate(-1056, -594); cr.set_source_surface(_SURF[key], 0, 0); cr.paint(); cr.restore()
    g = cairo.RadialGradient(W / 2, H * 0.55, 120, W / 2, H * 0.55, W * 0.72)
    g.add_color_stop_rgba(0, DEEP[0], DEEP[1], DEEP[2], 0.30); g.add_color_stop_rgba(1, DEEP[0], DEEP[1], DEEP[2], 0.72)
    cr.set_source(g); cr.paint()


def deep_bg(cr):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.05, 0.12, 0.16); g.add_color_stop_rgb(0.5, 0.025, 0.065, 0.09); g.add_color_stop_rgb(1, 0.01, 0.025, 0.035)
    cr.set_source(g); cr.paint()
    rng = np.random.default_rng(9)                       # drifting particles: the lake's own "snow"
    for x, y, r in zip(rng.uniform(0, W, 160), rng.uniform(0, H, 160), rng.uniform(0.8, 2.4, 160)):
        dot(cr, x, y, r, INKW, 0.10 + r * 0.04)


def scrim(cr, w=1100):
    g = cairo.LinearGradient(0, 0, w, 0)
    g.add_color_stop_rgba(0, DEEP[0], DEEP[1], DEEP[2], 0.88); g.add_color_stop_rgba(1, DEEP[0], DEEP[1], DEEP[2], 0)
    cr.set_source(g); cr.rectangle(0, 0, w, H); cr.fill()


def corners(cr, a=1.0, m=64, L=46):
    """The viewfinder: four thin corner marks (the signature of this video's graphics)."""
    cr.set_source_rgba(*INKW, 0.42 * a); cr.set_line_width(2.5)
    for x, y, dx, dy in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
        cr.move_to(x + dx * L, y); cr.line_to(x, y); cr.line_to(x, y + dy * L); cr.stroke()


def kicker(cr, s, x, y, t=None, start=0.0, align='left', col=YEL, size=28):
    a = fade(t, start)
    if a <= 0: return
    _font(cr, MONO, size, True)
    w = _w(cr, s, size * 0.1)
    xl = x if align == 'left' else x - w / 2 if align == 'center' else x - w
    cr.set_source_rgba(*col, a); cr.rectangle(xl - 30, y - size * 0.62, 12, 12); cr.fill()
    _draw(cr, s, xl, y, col, a, 'left', tr=size * 0.1)


# ---------------------------------------------------------------- building blocks
def card(cr, gid, t, d, kick, lines, sub=None, cols=None, size=120, y0=None, blur=16, dark=0.46, sub_col=LED, step=0.25):
    backdrop(cr, gid, t, d, blur, dark); corners(cr)
    n = len(lines); lh = size * 1.08
    y0 = y0 or (H / 2 - (n - 1) * lh / 2 + size * 0.32)
    kicker(cr, kick, W / 2, y0 - size - 34, t, 0.0, 'center')
    for i, s in enumerate(lines):
        head(cr, s, W / 2, y0 + i * lh, size, (cols[i] if cols else INKW), 'center', t, 0.15 + i * step)
    if sub:
        for k, s in enumerate([sub] if isinstance(sub, str) else sub):
            mono(cr, s, W / 2, y0 + (n - 1) * lh + 92 + k * 52, 32, sub_col, 'center', t, 0.4 + n * step + k * 0.3)


def quote(cr, gid, t, d, q, who, role=None, size=78, max_w=1440):
    backdrop(cr, gid, t, d, 18, 0.40); corners(cr)
    lines = wrap(cr, q, SERIF, size, max_w, bold=False, italic=True)
    lh = size * 1.22; y0 = H / 2 - (len(lines) - 1) * lh / 2 - 30
    _font(cr, SERIF, 200, True)
    a = fade(t, 0.0)
    _draw(cr, '“', W / 2, y0 - size * 0.9, YEL, 0.85 * a, 'center', shadow=False)
    for i, s in enumerate(lines):
        head(cr, s, W / 2, y0 + i * lh, size, INKW, 'center', t, 0.1 + i * 0.18, italic=True, bold=False)
    yy = y0 + (len(lines) - 1) * lh + 110
    grow(cr, W / 2 - 60, yy - 42, W / 2 + 60, yy - 42, t, 0.5, 0.4, YEL, 1, 3)
    mono(cr, who.upper(), W / 2, yy, 32, YEL, 'center', t, 0.6)
    if role: mono(cr, role.upper(), W / 2, yy + 48, 26, LED, 'center', t, 0.8, bold=False)


def name_plate(cr, gid, t, d, name, role, org=None, date=None):
    backdrop(cr, gid, t, d, 6, 0.70); corners(cr)
    g = cairo.LinearGradient(0, 0, 1150, 0)
    g.add_color_stop_rgba(0, DEEP[0], DEEP[1], DEEP[2], 0.86); g.add_color_stop_rgba(1, DEEP[0], DEEP[1], DEEP[2], 0)
    cr.set_source(g); cr.rectangle(0, H - 420, 1150, 300); cr.fill()
    k = ramp(t, 0.1, 0.4)
    cr.set_source_rgba(*YEL, k); cr.rectangle(120, H - 362, 8, 190 * k); cr.fill()
    head(cr, name, 160, H - 282, 92, INKW, 'left', t, 0.15)
    mono(cr, role.upper(), 164, H - 222, 30, YEL, 'left', t, 0.35)
    if org: mono(cr, org.upper(), 164, H - 178, 26, LED, 'left', t, 0.5, bold=False)
    if date: mono(cr, date.upper(), W - 140, H - 178, 26, LED, 'right', t, 0.6, bold=False)


def timeline(cr, gid, t, d, y0, y1, marks, span=None, kick=None, big=None, big_col=YEL, dark=0.42):
    """marks: (year, label, col, start). span: (year_a, year_b, label, start) drawn as a bracket."""
    backdrop(cr, gid, t, d, 16, dark); corners(cr)
    x0, x1 = 200, W - 200
    X = lambda yr: x0 + (yr - y0) / (y1 - y0) * (x1 - x0)
    if kick: kicker(cr, kick, W / 2, 250, t, 0.0, 'center')
    grow(cr, x0, 600, x1, 600, t, 0.05, 0.7, LED, 0.7, 3)
    for yr, lab, col, st in marks:
        a = ramp(t, st, 0.4)
        if a <= 0: continue
        x = X(yr)
        line(cr, x, 580, x, 620, col, a, 4); dot(cr, x, 600, 10, col, a)
        mono(cr, str(yr), x, 676, 40, col, 'center', t, st)
        for k, s in enumerate(lab.split('\n')):
            mono(cr, s, x, 728 + k * 40, 26, LED, 'center', t, st + 0.1, bold=False)
    if span:
        a_, b_, lab, st = span
        k = ramp(t, st, 0.8)
        if k > 0:
            xa, xb = X(a_), X(a_) + (X(b_) - X(a_)) * k
            cr.set_source_rgba(*big_col, 0.95); cr.set_line_width(4)
            cr.move_to(xa, 540); cr.line_to(xa, 515); cr.line_to(xb, 515); cr.line_to(xb, 540); cr.stroke()
            head(cr, lab, (X(a_) + X(b_)) / 2, 470, 96 if big is None else big, big_col, 'center', t, st + 0.4)


def checklist(cr, gid, t, d, items, starts, kick='WHAT THE ROBOT DID NOT FIND'):
    backdrop(cr, gid, t, d, 18, 0.42); corners(cr)
    kicker(cr, kick, 330, 300, t, 0.0)
    for i, (s, st) in enumerate(zip(items, starts)):
        y = 430 + i * 150; a = ramp(t, st, 0.4)
        if a <= 0: continue
        cr.set_source_rgba(*INKW, a * 0.8); cr.set_line_width(3); cr.rectangle(330, y - 62, 76, 76); cr.stroke()
        k = ramp(t, st + 0.35, 0.35)
        if k > 0:
            cr.set_source_rgba(*RED, k); cr.set_line_width(8); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            cr.move_to(346, y - 46); cr.line_to(346 + 44 * k, y - 46 + 44 * k); cr.stroke()
            if k > 0.5:
                kk = (k - 0.5) * 2
                cr.move_to(390, y - 46); cr.line_to(390 - 44 * kk, y - 46 + 44 * kk); cr.stroke()
        head(cr, s, 450, y, 78, INKW, 'left', t, st)
        mono(cr, 'NOT FOUND' if 'CAPSULE' in s else 'NOT SEEN', W - 330, y - 14, 30, RED, 'right', t, st + 0.5)


def depth_rail(cr, t, depth, start=0.0, x=1720, label=None, max_ft=1330):
    """The depth rail: surface at the top, the very bottom at the foot, a marker at `depth` feet."""
    y0, y1 = 160, 920
    Y = lambda ft: y0 + ft / max_ft * (y1 - y0)
    a = ramp(t, start, 0.4)
    line(cr, x, y0, x, y1, LED, 0.55 * a, 2)
    for ft in range(0, max_ft + 1, 200):
        line(cr, x - 12, Y(ft), x, Y(ft), LED, 0.55 * a, 2)
        mono(cr, '%d' % ft, x - 22, Y(ft) + 8, 20, LED, 'right', bold=False) if a > 0.5 else None
    mono(cr, 'FT', x - 22, y0 - 26, 20, LED, 'right', bold=False) if a > 0.5 else None
    k = ramp(t, start + 0.2, 1.4)
    yy = Y(depth * ease_in_out(k))
    cr.set_source_rgba(*YEL, a); cr.move_to(x + 4, yy); cr.line_to(x + 30, yy - 14); cr.line_to(x + 30, yy + 14); cr.close_path(); cr.fill()
    line(cr, x - 40, yy, x + 4, yy, YEL, a, 3)
    if label: mono(cr, label, x + 44, yy + 9, 24, YEL, 'left', t, start + 0.6)


def dive_log(cr, gid, t, d, depth, title, line2=None, entry=None, extra=None, big=None):
    backdrop(cr, gid, t, d, 8, 0.55); corners(cr)
    if depth: depth_rail(cr, t, depth, 0.0, label='%s FT' % format(depth, ','))
    if entry: kicker(cr, entry, 180, 380, t, 0.1)
    k = ramp(t, 0.2, 1.2)
    if big: head(cr, big, 170, 530, 150, INKW, 'left', t, 0.15)
    else: head(cr, '%s ft' % format(int(round(depth * k / 10.0) * 10) if k < 1 else depth, ','), 170, 530, 150, INKW, 'left', t, 0.15)
    head(cr, title, 172, 640, 70, YEL, 'left', t, 0.5)
    if line2: mono(cr, line2, 176, 710, 30, LED, 'left', t, 0.8, bold=False)
    if extra: extra()


def action_card(cr, gid, t, d, word, icon, sub=None):
    backdrop(cr, gid, t, d, 20, 0.36); corners(cr)
    a = ramp(t, 0.1, 0.4)
    bw, bh = 560, 140; x = W / 2 - bw / 2; y = H / 2 - 40
    pop = 1 + 0.08 * math.sin(min(1, max(0, (t - 0.9) / 0.4)) * math.pi)
    cr.save(); cr.translate(W / 2, y + bh / 2); cr.scale(pop, pop); cr.translate(-W / 2, -(y + bh / 2))
    rrect(cr, x, y, bw, bh, 70); cr.set_source_rgba(*YEL, 0.95 * a); cr.fill()
    _font(cr, MONO, 54, True); cr.set_source_rgba(*DEEP, a)
    s = word; tw = _w(cr, s, 5)
    icon(cr, x + 70, y + bh / 2, a)
    xx = x + 140 + (bw - 180 - tw) / 2
    for ch in s:
        cr.move_to(xx, y + bh / 2 + 19); cr.show_text(ch); xx += cr.text_extents(ch).x_advance + 5
    cr.restore()
    if sub: head(cr, sub, W / 2, y - 70, 64, INKW, 'center', t, 0.0, italic=True, bold=False)


def _thumb(cr, x, y, a):
    cr.set_source_rgba(*DEEP, a); cr.set_line_width(7); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(x - 22, y + 24); cr.line_to(x - 22, y - 2); cr.line_to(x - 6, y - 2); cr.line_to(x + 2, y - 26)
    cr.line_to(x + 10, y - 22); cr.line_to(x + 8, y - 4); cr.line_to(x + 24, y - 4); cr.line_to(x + 22, y + 24); cr.close_path(); cr.stroke()


def _bell(cr, x, y, a):
    cr.set_source_rgba(*DEEP, a); cr.set_line_width(7)
    cr.move_to(x - 22, y + 16); cr.curve_to(x - 18, y - 30, x + 18, y - 30, x + 22, y + 16); cr.close_path(); cr.stroke()
    dot(cr, x, y + 24, 6, DEEP, a)


def _bubble(cr, x, y, a):
    cr.set_source_rgba(*DEEP, a); cr.set_line_width(7)
    rrect(cr, x - 26, y - 24, 52, 38, 10); cr.stroke()
    cr.move_to(x - 10, y + 14); cr.line_to(x - 16, y + 28); cr.line_to(x + 2, y + 14); cr.stroke()


# ---------------------------------------------------------------- the lake in profile (simplified, not to scale)
SURF_Y, K_FT = 250, 0.46        # pixels per foot of depth
X_TR0, X_TR1 = 1080, 1420       # the trench


def floor_y(x):
    """A simplified Lake Superior floor along a north-south line: a shelf, an average floor, the trench."""
    base = SURF_Y + 483 * K_FT
    shore = SURF_Y + max(0, (x - 140)) * 1.2 if x < 360 else base
    shore = min(shore, base)
    if X_TR0 < x < X_TR1:
        f = (x - X_TR0) / (X_TR1 - X_TR0)
        return base + (1330 - 483) * K_FT * math.sin(math.pi * f) ** 0.7
    wob = 14 * math.sin(x / 90.0) + 8 * math.sin(x / 37.0)
    if x >= 360: return base + wob
    return shore


def profile(cr, t, d, show_avg=0.0, show_trench=None, show_depth=None, eiffel=None, sea=None, diver=None, label=None):
    deep_bg(cr); corners(cr)
    k_tr = 1.0 if show_trench is None else ramp(t, show_trench, 1.2)
    xs = np.linspace(140, 1780, 400)
    def fy(x):
        yb = SURF_Y + 483 * K_FT + 14 * math.sin(x / 90.0) + 8 * math.sin(x / 37.0) if x >= 360 else floor_y(x)
        y = floor_y(x)
        return yb + (y - yb) * k_tr if X_TR0 < x < X_TR1 else y
    cr.move_to(140, SURF_Y)
    for x in xs: cr.line_to(x, fy(x))
    cr.line_to(1780, SURF_Y); cr.close_path()
    g = cairo.LinearGradient(0, SURF_Y, 0, SURF_Y + 1330 * K_FT)
    g.add_color_stop_rgba(0, 0.13, 0.36, 0.46, 0.85); g.add_color_stop_rgba(1, 0.02, 0.07, 0.10, 0.95)
    cr.set_source(g); cr.fill()
    cr.move_to(140, H)
    for x in xs: cr.line_to(x, fy(x))
    cr.line_to(1780, H); cr.close_path(); cr.set_source_rgb(0.16, 0.15, 0.14); cr.fill()
    cr.set_source_rgba(*INKW, 0.6); cr.set_line_width(2)
    cr.move_to(140, fy(140))
    for x in xs: cr.line_to(x, fy(x))
    cr.stroke()
    line(cr, 140, SURF_Y, 1780, SURF_Y, LED, 0.9, 3)
    mono(cr, 'LAKE SURFACE', 170, SURF_Y - 18, 22, LED, 'left', bold=False)
    mono(cr, 'SIMPLIFIED, NOT TO SCALE ACROSS', 1780, H - 70, 18, DIM, 'right', bold=False)
    if show_avg is not None:
        a = ramp(t, show_avg, 0.5); yy = SURF_Y + 483 * K_FT
        if a > 0:
            line(cr, 420, yy, 1040, yy, YEL, a, 3, [14, 10])
            mono(cr, 'AVERAGE DEPTH  483 FT', 440, yy - 18, 26, YEL, 'left', t, show_avg)
    if show_depth is not None:
        a = ramp(t, show_depth, 0.5); yb = SURF_Y + 1330 * K_FT; xm = (X_TR0 + X_TR1) / 2
        if a > 0:
            grow(cr, xm, SURF_Y, xm, yb, t, show_depth, 1.0, YEL, 1, 3)
            ping(cr, xm, yb, t, YEL, 8, a)
            head(cr, 'about 1,330 ft', xm + 40, yb - 30, 64, YEL, 'left', t, show_depth + 0.6)
    if eiffel is not None:
        a = ramp(t, eiffel, 0.8); xm = (X_TR0 + X_TR1) / 2; yb = SURF_Y + 1330 * K_FT; h = 1083 * K_FT
        if a > 0:
            cr.save(); cr.rectangle(0, yb - h * ease_out(a), W, h * ease_out(a) + 4); cr.clip()
            cr.set_source_rgba(*INKW, 0.85); cr.set_line_width(3)
            for s in (-1, 1):
                cr.move_to(xm + s * 70, yb); cr.curve_to(xm + s * 40, yb - h * 0.3, xm + s * 14, yb - h * 0.62, xm + s * 4, yb - h)
            cr.stroke()
            for f, wd in ((0.18, 52), (0.47, 24), (0.75, 10)):
                line(cr, xm - wd, yb - h * f, xm + wd, yb - h * f, INKW, 0.85, 3)
            cr.restore()
            yt = yb - h
            if a > 0.6:
                cr.set_source_rgba(*YEL, 1); cr.set_line_width(3)
                cr.move_to(xm - 160, SURF_Y); cr.line_to(xm - 180, SURF_Y); cr.line_to(xm - 180, yt); cr.line_to(xm - 160, yt); cr.stroke()
                mono(cr, '~250 FT OF WATER', xm - 200, (SURF_Y + yt) / 2 + 9, 26, YEL, 'right', t, eiffel + 0.6)
                mono(cr, 'EIFFEL TOWER  1,083 FT', xm + 90, yb - h * 0.5, 24, INKW, 'left', t, eiffel + 0.4)
    if sea is not None:
        a = ramp(t, sea, 0.5); ys = SURF_Y + 600 * K_FT; yb = SURF_Y + 1330 * K_FT
        if a > 0:
            line(cr, 140, ys, 1780, ys, PINK, a, 2, [8, 8])
            mono(cr, 'SEA LEVEL (THE LAKE SITS ABOUT 600 FT ABOVE IT)', 170, ys - 14, 22, PINK, 'left', t, sea)
            xm = X_TR0 - 40
            cr.set_source_rgba(*PINK, a); cr.set_line_width(3)
            cr.move_to(xm, ys); cr.line_to(xm - 16, ys); cr.line_to(xm - 16, yb); cr.line_to(xm, yb); cr.stroke()
            head(cr, '733 ft below', xm - 40, (ys + yb) / 2 + 4, 60, PINK, 'right', t, sea + 0.5)
            head(cr, 'sea level', xm - 40, (ys + yb) / 2 + 70, 60, PINK, 'right', t, sea + 0.6)
    if diver is not None:
        a = ramp(t, diver, 0.5); yd = SURF_Y + 300 * K_FT
        if a > 0:
            line(cr, 360, yd, 1780, yd, LED, a, 3, [10, 8])
            mono(cr, 'MOST DIVERS  ~300 FT', 400, yd - 16, 28, LED, 'left', t, diver)
            yb = SURF_Y + 1330 * K_FT; xm = (X_TR0 + X_TR1) / 2
            ping(cr, xm, yb, t, YEL, 8, a)
            mono(cr, 'THE BOTTOM  ~1,330 FT', xm + 30, yb - 20, 28, YEL, 'left', t, diver + 0.5)
    if label: kicker(cr, label, W - 200, 170, t, 0.0, 'right')


# ---------------------------------------------------------------- maps
SUP = View(47.55, -87.9, 300)
SUP_E = View(46.95, -86.8, 880)
MUN = (46.411, -86.648)
SITE = (46.90, -86.60)                # approximate: "about 35 miles" (55 km) off Munising


def lake_map(cr, v, t, dim_others=False, lit=None, label_lake=True, a_lake=1.0):
    cr.set_source_rgb(*LANDC); cr.paint()
    cr.set_line_width(1.1); cr.set_source_rgba(0.24, 0.27, 0.29, 1)
    for a in STATES:
        p = v.pts(a); cr.move_to(*p[0])
        for q in p[1:]: cr.line_to(*q)
        cr.stroke()
    for a in LAKES:
        _poly(cr, v.pts(a)); cr.set_source_rgb(*WATER); cr.fill_preserve()
        cr.set_source_rgba(*LED, 0.55); cr.set_line_width(1.6); cr.stroke()
    for a in ISLANDS:
        _poly(cr, v.pts(a)); cr.set_source_rgb(*LANDC); cr.fill()
    g = cairo.RadialGradient(W / 2, H / 2, 150, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    cr.set_source(g); cr.paint()


def site_area(cr, v, t, start, a_max=1.0, outline=False):
    """The deepest area: an approximate ellipse about 30 km (nearly 20 miles) long."""
    a = ramp(t, start, 0.6) * a_max
    if a <= 0: return
    x, y = v.xy(*SITE)
    km = v.scale / 111.0
    cr.save(); cr.translate(x, y); cr.rotate(-0.5); cr.scale(15 * km, 4.2 * km)
    cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*YEL, 0.22 * a); cr.fill_preserve()
    cr.set_source_rgba(*YEL, 0.95 * a); cr.set_line_width(3); cr.set_dash([10, 7] if outline else []); cr.stroke(); cr.set_dash([])


def town(cr, v, ll, name, t, start, align='left', col=INKW):
    a = ramp(t, start, 0.4)
    if a <= 0: return
    x, y = v.xy(*ll); dot(cr, x, y, 8, col, a)
    mono(cr, name, x + (16 if align == 'left' else -16), y + 9, 26, col, align, t, start)


# ---------------------------------------------------------------- small drawings
def sub_side(cr, x, y, s, a=1.0, foam=0.0):
    """Johnson Sea Link, side view, simplified: a clear sphere in front of a frame of tubes and tanks."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_line_width(3 / s * 1.0)
    cr.set_source_rgba(*YEL, a); cr.set_line_width(4)
    cr.rectangle(-60, -55, 380, 110); cr.stroke()
    for xx in (40, 140, 240): line(cr, xx, -55, xx, 55, YEL, a, 3)
    cr.set_source_rgba(*INKW, 0.9 * a)
    for yy in (-30, 30):
        rrect(cr, -30, yy - 18, 320, 36, 18); cr.set_line_width(3); cr.stroke()
    if foam > 0:
        for xx in range(-50, 300, 70):
            cr.set_source_rgba(0.7, 0.72, 0.72, 0.9 * a * foam); cr.rectangle(xx, -95, 58, 34); cr.fill()
    dot(cr, -110, 0, 82, LED, 0.18 * a); dot(cr, -110, 0, 82, LED, 0.95 * a, fill=False, width=4)
    for xx in (330, 345): line(cr, xx, -70, xx, 70, INKW, 0.6 * a, 3)
    cr.restore()


def person(cr, x, y, h, col=INKW, a=1.0, dashed=True):
    """A standing figure of height h pixels, feet at (x, y)."""
    cr.set_source_rgba(*col, a); cr.set_line_width(3); cr.set_dash([8, 6] if dashed else [])
    r = h * 0.07
    cr.new_sub_path(); cr.arc(x, y - h + r, r, 0, 2 * math.pi); cr.stroke()
    cr.move_to(x, y - h + 2 * r); cr.line_to(x, y - h * 0.45)
    cr.move_to(x, y - h * 0.45); cr.line_to(x - h * 0.12, y); cr.move_to(x, y - h * 0.45); cr.line_to(x + h * 0.12, y)
    cr.move_to(x - h * 0.16, y - h * 0.68); cr.line_to(x + h * 0.16, y - h * 0.68); cr.stroke(); cr.set_dash([])


def fish(cr, x, y, L, fat, col, a=1.0, fill=0.25):
    """A trout outline: L long, fat = body depth as a fraction of L."""
    hh = L * fat / 2
    cr.save(); cr.translate(x, y)
    cr.move_to(-L / 2, 0)
    cr.curve_to(-L / 2 + L * 0.15, -hh * 1.05, L * 0.15, -hh, L * 0.32, -hh * 0.22)
    cr.line_to(L / 2, -hh * 0.75); cr.line_to(L * 0.46, 0); cr.line_to(L / 2, hh * 0.75); cr.line_to(L * 0.32, hh * 0.22)
    cr.curve_to(L * 0.15, hh, -L / 2 + L * 0.15, hh * 1.05, -L / 2, 0); cr.close_path()
    cr.set_source_rgba(*col, a * fill); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(3); cr.stroke()
    dot(cr, -L / 2 + L * 0.09, -hh * 0.18, max(3, L * 0.012), col, a)
    cr.restore()


def gauge(cr, x, y, r, val, vmax, t, start, label, unit):
    a = ramp(t, start, 0.4)
    cr.set_source_rgba(*INKW, 0.85 * a); cr.set_line_width(5)
    cr.new_sub_path(); cr.arc(x, y, r, math.radians(150), math.radians(390)); cr.stroke()
    for i in range(0, vmax + 1, 5):
        ang = math.radians(150 + 240 * i / vmax)
        r0 = r - (26 if i % 10 == 0 else 14)
        line(cr, x + r0 * math.cos(ang), y + r0 * math.sin(ang), x + r * math.cos(ang), y + r * math.sin(ang), INKW, 0.8 * a, 3)
        if i % 10 == 0:
            mono(cr, str(i), x + (r - 60) * math.cos(ang), y + (r - 60) * math.sin(ang) + 9, 24, LED, 'center', bold=False) if a > 0.5 else None
    k = ramp(t, start + 0.3, 1.8)
    v = 1 + (val - 1) * ease_in_out(k)
    ang = math.radians(150 + 240 * v / vmax)
    line(cr, x, y, x + (r - 30) * math.cos(ang), y + (r - 30) * math.sin(ang), YEL, a, 7)
    dot(cr, x, y, 14, YEL, a)
    head(cr, '%d×' % round(v), x, y + r * 0.62, 110, YEL, 'center', t, start + 0.3)
    mono(cr, label, x, y + r * 0.62 + 64, 26, LED, 'center', t, start + 0.5)


# ================================================================ SECTION 1: the glint
@reg('G01')
def g01(cr, t, d):
    lake_map(cr, SUP, t); corners(cr)
    site_area(cr, SUP, t, 0.3)
    x, y = SUP.xy(*SITE); ping(cr, x, y, t, YEL, 9, ramp(t, 0.3, 0.4))
    kicker(cr, 'LAKE SUPERIOR', 200, 220, t, 0.0)
    head(cr, 'The very bottom', x + 70, y - 120, 74, INKW, 'left', t, 0.6)
    mono(cr, 'OF THE GREAT LAKES', x + 74, y - 64, 30, YEL, 'left', t, 0.9)
    mono(cr, 'POSITION APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


@reg('G02')
def g02(cr, t, d):
    timeline(cr, 'G02', t, d, 1980, 2030, [(1985, 'LAST HUMAN\nVISIT', LED, 0.2), (2026, 'THE ROBOT', YEL, 0.6)],
             span=(1985, 2026, '40 years', 1.0), kick='NOBODY HAD SEEN IT FOR')


@reg('G03')
def g03(cr, t, d):
    card(cr, 'G03', t, d, '1969 TO 1972', ['12 people', 'walked on the Moon'], cols=[YEL, INKW], size=118,
         sub='BEFORE ANYONE REACHED THE BOTTOM OF LAKE SUPERIOR')


@reg('G04')
def g04(cr, t, d):
    card(cr, 'G04', t, d, 'A TIME CAPSULE', ['Left in the 1980s'], sub=['NOBODY KNOWS EXACTLY WHERE IT IS', 'ILLUSTRATION'], size=120)


# ================================================================ SECTION 2: closer than the Moon
@reg('G05')
def g05(cr, t, d):
    profile(cr, t, d, show_avg=0.3, show_trench=99, label='LAKE SUPERIOR, SIDE VIEW')


@reg('G06')
def g06(cr, t, d):
    v = View.lerp(SUP, SUP_E, ramp(t, 0.0, 1.6)); lake_map(cr, v, t); corners(cr)
    town(cr, v, MUN, 'MUNISING, MICHIGAN', t, 0.6, 'right')
    xa, ya = v.xy(*MUN); xb, yb = v.xy(*SITE)
    k = ramp(t, 1.2, 1.0)
    if k > 0:
        line(cr, xa, ya, xa + (xb - xa) * k, ya + (yb - ya) * k, YEL, 1, 4, [14, 10])
        mono(cr, 'ABOUT 35 MILES', (xa + xb) / 2 + 26, (ya + yb) / 2, 28, YEL, 'left', t, 1.6)
    site_area(cr, v, t, 2.0)
    if ramp(t, 2.0, 0.3) > 0: ping(cr, xb, yb, t, YEL, 8)
    mono(cr, 'POSITION APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


@reg('G07')
def g07(cr, t, d):
    profile(cr, t, d, show_avg=0.0, show_trench=0.3, label='LAKE SUPERIOR, SIDE VIEW')
    mono(cr, 'A LONG TRENCH', (X_TR0 + X_TR1) / 2, SURF_Y + 1330 * K_FT + 70, 28, YEL, 'center', t, 1.2)


@reg('G08')
def g08(cr, t, d):
    profile(cr, t, d, show_avg=0.0, show_depth=0.2, label='LAKE SUPERIOR, SIDE VIEW')


@reg('G09')
def g09(cr, t, d):
    profile(cr, t, d, show_avg=None, show_depth=None, eiffel=0.2, label='STAND THE EIFFEL TOWER IN THE TRENCH')


@reg('G10')
def g10(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, 'HOW FAR AWAY', 200, 200, t, 0.0)
    grow(cr, 200, 420, 1560, 420, t, 0.2, 1.2, LED, 0.8, 3, [12, 10])
    a = ramp(t, 1.2, 0.5)
    if a > 0:
        dot(cr, 1660, 420, 70, (0.82, 0.83, 0.82), a); dot(cr, 1640, 400, 14, (0.6, 0.6, 0.6), a); dot(cr, 1690, 446, 10, (0.6, 0.6, 0.6), a)
    head(cr, 'The Moon', 200, 380, 70, INKW, 'left', t, 0.4)
    mono(cr, 'ABOUT 240,000 MILES', 200, 476, 32, LED, 'left', t, 0.8)
    grow(cr, 200, 620, 200, 780, t, 1.8, 0.6, YEL, 1, 5)
    head(cr, 'The bottom of Lake Superior', 240, 700, 70, YEL, 'left', t, 2.0)
    mono(cr, 'A QUARTER OF A MILE, STRAIGHT DOWN', 244, 760, 32, YEL, 'left', t, 2.3)


@reg('G11')
def g11(cr, t, d):
    timeline(cr, 'G11', t, d, 1965, 1990, [(1969, 'THE MOON', LED, 0.2), (1985, 'THE BOTTOM OF\nLAKE SUPERIOR', YEL, 0.7)],
             span=(1969, 1985, '16 years later', 1.1), kick='WHICH CAME FIRST')


@reg('G12')
def g12(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, 'AT THE BOTTOM', W / 2, 190, t, 0.0, 'center')
    gauge(cr, W / 2, 560, 300, 40, 50, t, 0.1, 'THE PRESSURE AT THE SURFACE', '')
    mono(cr, '× THE PRESSURE AT THE SURFACE', W / 2, 990, 1, LED, 'center')


@reg('G13')
def g13(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, 'AT THE BOTTOM', W / 2, 190, t, 0.0, 'center')
    x, y0, y1 = 760, 300, 820
    cr.set_source_rgba(*INKW, 0.85); cr.set_line_width(5)
    rrect(cr, x - 34, y0, 68, y1 - y0, 34); cr.stroke(); dot(cr, x, y1 + 30, 62, INKW, 0.85, fill=False, width=5)
    k = ramp(t, 0.3, 1.2)
    fill_top = y1 - (y1 - y0 - 60) * 0.32 * k
    cr.set_source_rgba(*LED, 0.95); cr.rectangle(x - 18, fill_top, 36, y1 - fill_top + 20); cr.fill(); dot(cr, x, y1 + 30, 46, LED, 0.95)
    head(cr, '39°F', 900, 560, 200, LED, 'left', t, 0.6)
    mono(cr, 'SUMMER AND WINTER', 912, 640, 36, INKW, 'left', t, 1.0)
    mono(cr, '(4°C)', 912, 700, 30, DIM, 'left', t, 1.2, bold=False)


@reg('G14')
def g14(cr, t, d):
    backdrop(cr, 'G14', t, d, 18, 0.42); corners(cr)
    head(cr, '"Divers reached the bottom', W / 2, 430, 90, INKW, 'center', t, 0.0, italic=True, bold=False)
    head(cr, 'of Lake Superior"', W / 2, 530, 90, INKW, 'center', t, 0.15, italic=True, bold=False)
    k = ramp(t, 0.9, 0.5)
    if k > 0:
        line(cr, W / 2 - 560, 400, W / 2 - 560 + 1120 * k, 400, RED, 1, 8)
        line(cr, W / 2 - 360, 500, W / 2 - 360 + 720 * k, 500, RED, 1, 8)
    head(cr, 'No diver ever has.', W / 2, 720, 110, YEL, 'center', t, TT('G14', 0, 1.4))


@reg('G15')
def g15(cr, t, d):
    profile(cr, t, d, show_avg=None, diver=0.2, label='HOW DEEP DIVERS GO')


# ================================================================ SECTION 3: 1985
GL_V = View(45.4, -84.3, 85)


@reg('G16')
def g16(cr, t, d):
    lake_map(cr, GL_V, t); scrim(cr, 1000); corners(cr)
    x, y = GL_V.xy(47.6, -87.6)
    a = ramp(t, 0.3, 0.5)
    if a > 0: ping(cr, *GL_V.xy(*SITE), t, YEL, 9, a)
    kicker(cr, 'JULY 1985', 200, 200, t, 0.0)
    head(cr, 'The first undersea', 200, 300, 70, INKW, 'left', t, 0.2)
    head(cr, 'research dives', 200, 380, 70, INKW, 'left', t, 0.35)
    head(cr, 'in the Great Lakes', 200, 460, 70, YEL, 'left', t, 0.5)
    mono(cr, "NOAA'S NATIONAL UNDERSEA RESEARCH PROGRAM", 204, 520, 24, LED, 'left', t, 0.8, bold=False)


@reg('G17')
def g17(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, 'JOHNSON SEA LINK II', 200, 200, t, 0.0)
    a = ramp(t, 0.2, 0.6); sub_side(cr, 800, 560, 1.6, a)
    k = ramp(t, 0.9, 0.7)
    if k > 0:
        xa, xb = 800 - 192 * 1.6, 800 + 350 * 1.6
        line(cr, xa, 780, xa + (xb - xa) * k, 780, YEL, 1, 4)
        line(cr, xa, 760, xa, 800, YEL, 1, 4); line(cr, xb, 760, xb, 800, YEL, k, 4)
    head(cr, '22 feet long', 800 + 79 * 1.6, 860, 72, YEL, 'center', t, 1.3)
    mono(cr, '4 PEOPLE: 2 IN THE SPHERE, 2 BEHIND', 800 + 79 * 1.6, 920, 28, LED, 'center', t, 1.7)
    mono(cr, 'SIMPLIFIED DRAWING', W - 140, H - 100, 20, DIM, 'right', t, 1.0, bold=False)


@reg('G18')
def g18(cr, t, d):
    deep_bg(cr); corners(cr)
    k = ramp(t, 0.0, 1.2); s = 1.6 + 1.6 * ease_in_out(k)
    sub_side(cr, 800 + 900 * ease_in_out(k) * 0.55, 560, s, 1.0)
    cx = 800 + 900 * ease_in_out(k) * 0.55 - 110 * s; r = 82 * s
    if k >= 1:
        grow(cr, cx - r, 560 + r + 40, cx + r, 560 + r + 40, t, 1.2, 0.5, YEL, 1, 4)
    head(cr, 'a clear bubble 5 ft across', cx, 560 + r + 120, 64, YEL, 'center', t, 1.4)
    mono(cr, 'THE PILOT AND ONE PASSENGER SAT INSIDE', cx, 560 + r + 176, 26, LED, 'center', t, 1.8)


@reg('G19')
def g19(cr, t, d):
    card(cr, 'G19', t, d, '1986', ['It found the part', "of Challenger's rocket", 'that had failed'], cols=[INKW, INKW, YEL],
         size=92, sub='ONE OF THE TWO SEA LINK SUBMARINES')


@reg('G20')
def g20(cr, t, d):
    deep_bg(cr); corners(cr)
    for i, (lab, lift, foam, col) in enumerate((('SEA WATER', 0, 0, LED), ('FRESH WATER', 50, 1, YEL))):
        x0 = 170 + i * 820; w = 760; ys = 520
        cr.set_source_rgba(0.12, 0.33, 0.43, 0.5); cr.rectangle(x0, ys, w, 330); cr.fill()
        line(cr, x0, ys, x0 + w, ys, LED, 0.8, 3)
        mono(cr, lab, x0 + w / 2, 300, 34, col, 'center', t, 0.2 + i * 0.6)
        sink = 0 if i == 0 else 70 * ramp(t, 0.9, 0.8) * (1 - ramp(t, 2.0, 0.8))
        sub_side(cr, x0 + w / 2 - 40, ys + 10 + sink, 0.9, ramp(t, 0.2 + i * 0.6, 0.4), foam=ramp(t, 2.0, 0.6) if i else 0)
    mono(cr, 'FRESH WATER HOLDS IT UP LESS: FOAM BLOCKS WERE ADDED', W / 2, 930, 28, INKW, 'center', t, 2.2)


@reg('G21')
def g21(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, 'GROOVES IN THE MUD', 200, 200, t, 0.0)
    y = 620; k = ramp(t, 0.2, 0.8)
    cr.move_to(200, y); cr.line_to(800, y); cr.curve_to(860, y, 880, y + 150 * k, 960, y + 150 * k)
    cr.curve_to(1040, y + 150 * k, 1060, y, 1120, y); cr.line_to(1720, y); cr.line_to(1720, H - 120); cr.line_to(200, H - 120); cr.close_path()
    cr.set_source_rgb(0.24, 0.21, 0.18); cr.fill()
    if k >= 1:
        cr.set_source_rgba(*YEL, 1); cr.set_line_width(3)
        cr.move_to(1180, y); cr.line_to(1200, y); cr.line_to(1200, y + 150); cr.line_to(1180, y + 150); cr.stroke()
        head(cr, 'up to 3 ft deep', 1230, y + 100, 64, YEL, 'left', t, 1.1)
    person(cr, 520, y, 300, INKW, ramp(t, 1.4, 0.5))
    mono(cr, 'A PERSON, 6 FT, FOR SCALE', 520, y - 320, 24, INKW, 'center', t, 1.5, bold=False)
    mono(cr, 'SIMPLIFIED DRAWING', W - 140, H - 70, 20, DIM, 'right', t, 1.0, bold=False)


@reg('G22')
def g22(cr, t, d):
    name_plate(cr, 'G22', t, d, 'Val Klump', 'Lake scientist', 'University of Wisconsin-Milwaukee', '30 July 1985')


@reg('G23')
def g23(cr, t, d):
    lake_map(cr, SUP_E, t); corners(cr); site_area(cr, SUP_E, t, 0.2)
    x, y = SUP_E.xy(*SITE); ping(cr, x, y, t, YEL, 9, ramp(t, 0.2, 0.4))
    town(cr, SUP_E, MUN, 'MUNISING', t, 0.4, 'right')
    head(cr, 'The deepest floor', x + 80, y - 120, 70, INKW, 'left', t, 0.6)
    mono(cr, 'OF THE GREAT LAKES', x + 84, y - 66, 30, YEL, 'left', t, 0.9)
    mono(cr, 'POSITION APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


@reg('G24')
def g24(cr, t, d):
    card(cr, 'G24', t, d, '30 JULY 1985', ['The first person', 'to reach the deepest point', 'of the Great Lakes'],
         cols=[INKW, YEL, INKW], size=92)


@reg('G25')
def g25(cr, t, d):
    timeline(cr, 'G25', t, d, 1965, 1990, [(1969, 'FIRST STEPS\nON THE MOON', LED, 0.1), (1985, 'THE VERY BOTTOM\nOF THE GREAT LAKES', YEL, 0.4)],
             span=(1969, 1985, '16 years', 0.7))


# ================================================================ SECTION 4: the capsule
MI_V = View(44.7, -85.6, 210)


@reg('G26')
def g26(cr, t, d):
    card(cr, 'G26', t, d, 'MICHIGAN', ['150 years a state'], sub='1837 TO 1987', size=124)


@reg('G27')
def g27(cr, t, d):
    lake_map(cr, MI_V, t); corners(cr)
    xa, y = MI_V.xy(45.0, -88.2); xb, _ = MI_V.xy(45.0, -82.4)
    grow(cr, xa, y, xb, y, t, 0.3, 1.4, YEL, 1, 4, [16, 10])
    for k, lo in enumerate(np.linspace(-87.8, -83.2, 7)):
        x, yy = MI_V.xy(45.0, lo)
        if maps.in_lake(45.0, lo): continue
        a = ramp(t, 0.6 + k * 0.15, 0.3)
        if a > 0:
            cr.set_source_rgba(*INKW, a); cr.rectangle(x - 7, yy - 26, 14, 26); cr.fill()
    mono(cr, 'THE 45TH PARALLEL', xb - 20, y + 54, 30, YEL, 'right', t, 1.2)
    mono(cr, 'MARKERS ALONG THE LINE (POSITIONS ILLUSTRATIVE)', W - 140, H - 120, 22, DIM, 'right', t, 1.4, bold=False)


@reg('G28')
def g28(cr, t, d):
    deep_bg(cr); corners(cr)
    cx, cy, r = 760, 560, 330
    dot(cr, cx, cy, r, (0.10, 0.25, 0.32), 1); dot(cr, cx, cy, r, LED, 0.7, fill=False, width=3)
    for lat in (-60, -30, 30, 60):
        yy = cy - r * math.sin(math.radians(lat)); rx = r * math.cos(math.radians(lat))
        cr.save(); cr.translate(cx, yy); cr.scale(rx, rx * 0.16); cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*LED, 0.25); cr.set_line_width(2); cr.stroke()
    def lat_line(lat, col, a, width=4):
        yy = cy - r * math.sin(math.radians(lat)); rx = r * math.cos(math.radians(lat))
        cr.save(); cr.translate(cx, yy); cr.scale(rx, rx * 0.16); cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.stroke()
        return yy, rx
    a1 = ramp(t, 0.2, 0.4); a2 = ramp(t, 0.6, 0.4); a3 = ramp(t, 1.0, 0.4)
    dot(cr, cx, cy - r, 10, INKW, a1)
    mono(cr, 'NORTH POLE', cx + 30, cy - r - 10, 28, INKW, 'left', t, 0.2)
    yy, rx = lat_line(45, YEL, a2, 5)
    mono(cr, '45° NORTH', cx + rx + 30, yy + 10, 30, YEL, 'left', t, 0.6)
    mono(cr, 'HALFWAY', cx + rx + 30, yy + 52, 26, YEL, 'left', t, 0.8, bold=False)
    yy, rx = lat_line(0, INKW, a3, 3)
    mono(cr, 'EQUATOR', cx + rx + 30, yy + 10, 28, INKW, 'left', t, 1.0)


@reg('G29')
def g29(cr, t, d):
    quote(cr, 'G29', t, d, 'We hope we have turned over to you the stewardship of our environmental resources in better condition than we received them.',
          'Governor James Blanchard', 'From the letter in the time capsule', size=66)


@reg('G30')
def g30(cr, t, d):
    timeline(cr, 'G30', t, d, 1980, 2040, [(1987, 'MICHIGAN\nTURNS 150', LED, 0.2), (2037, 'MICHIGAN\nTURNS 200', YEL, 0.6)],
             span=(1987, 2037, 'Bring it back up', 1.0), big=80, kick='THE PLAN')


@reg('G31')
def g31(cr, t, d):
    lake_map(cr, SUP_E, t); corners(cr)
    site_area(cr, SUP_E, t, 0.4, outline=True)
    x, y = SUP_E.xy(*SITE)
    a = ramp(t, 0.1, 0.3) * (1 - ramp(t, 0.9, 0.4))
    if a > 0: ping(cr, x, y, t, YEL, 9, a)
    head(cr, 'Not one spot', x + 80, y - 140, 76, INKW, 'left', t, 0.9)
    mono(cr, 'THE DEEPEST PART IS A WHOLE AREA', x + 84, y - 84, 28, YEL, 'left', t, 1.2)
    mono(cr, 'OUTLINE APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


@reg('G32')
def g32(cr, t, d):
    lake_map(cr, SUP_E, t); corners(cr)
    site_area(cr, SUP_E, t, 0.0, outline=True)
    x, y = SUP_E.xy(*SITE)
    km = SUP_E.scale / 111.0; L = 32.2 * km
    k = ramp(t, 0.4, 0.8)
    xa, ya = x - 230, y + 230
    line(cr, xa, ya, xa + L * k, ya, YEL, 1, 5); line(cr, xa, ya - 14, xa, ya + 14, YEL, 1, 4)
    if k >= 1: line(cr, xa + L, ya - 14, xa + L, ya + 14, YEL, 1, 4)
    mono(cr, '20 MILES', xa + L / 2, ya + 50, 30, YEL, 'center', t, 1.0)
    head(cr, 'Nearly 20 miles long', x + 80, y - 140, 76, INKW, 'left', t, 0.6)
    mono(cr, 'AND NO EXACT POSITION FOR THE CAPSULE', x + 84, y - 84, 28, YEL, 'left', t, 1.3)
    mono(cr, 'OUTLINE APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


@reg('G33')
def g33(cr, t, d):
    action_card(cr, 'G33', t, d, 'SUBSCRIBE', _bell, sub='More true stories from the bottom of these lakes')


@reg('G34')
def g34(cr, t, d):
    card(cr, 'G34', t, d, 'BUT FIRST', ['Why is this lake', 'so deep?'], cols=[INKW, YEL], size=130)


# ================================================================ SECTION 5: a crack in the continent
RIFT_V = View(43.6, -90.2, 64)
RIFT = [[(39.0, -97.3), (40.6, -96.2), (42.1, -94.9), (43.6, -93.5), (45.1, -92.8), (46.6, -92.0), (47.2, -90.4),
         (47.5, -88.6), (47.2, -87.2), (46.6, -86.0), (45.4, -85.3), (44.0, -84.8), (42.6, -84.4), (41.4, -84.2)]]


def rift_line(cr, v, t, start, dur=1.6, col=(1.0, 0.45, 0.25), width=16, a=1.0):
    pts = [v.xy(*p) for p in RIFT[0]]
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    L = sum(seg) * ramp(t, start, dur)
    if L <= 0: return
    cr.set_source_rgba(*col, 0.85 * a); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(*pts[0]); acc = 0
    for i, s in enumerate(seg):
        if acc + s >= L:
            f = (L - acc) / s; cr.line_to(pts[i][0] + f * (pts[i + 1][0] - pts[i][0]), pts[i][1] + f * (pts[i + 1][1] - pts[i][1])); break
        cr.line_to(*pts[i + 1]); acc += s
    cr.stroke()


@reg('G35')
def g35(cr, t, d):
    lake_map(cr, RIFT_V, t); corners(cr)
    rift_line(cr, RIFT_V, t, 0.2)
    kicker(cr, '1.1 BILLION YEARS AGO', 200, 200, t, 0.0)
    head(cr, 'A crack 1,200 miles long', 200, 300, 70, INKW, 'left', t, 0.4)
    mono(cr, 'THE MIDCONTINENT RIFT · ROUTE APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


@reg('G36')
def g36(cr, t, d):
    v = View.lerp(RIFT_V, SUP, ramp(t, 0.0, 1.8)); lake_map(cr, v, t); corners(cr)
    rift_line(cr, v, t, -10, 0.1, a=0.75)
    head(cr, 'The lake sits on the scar', 200, 220, 70, INKW, 'left', t, 1.4)
    mono(cr, 'ROUTE APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


TRENCHES = [((47.25, -86.75), 0.35, 34), ((47.0, -86.2), 0.3, 40), ((47.55, -86.35), 0.25, 28), ((46.95, -86.6), -0.5, 26),
            ((47.35, -85.85), 0.2, 30)]


@reg('G37')
def g37(cr, t, d):
    lake_map(cr, SUP, t); corners(cr)
    km = SUP.scale / 111.0
    for i, ((la, lo), rot, L) in enumerate(TRENCHES):
        a = ramp(t, 0.3 + i * 0.2, 0.5)
        if a <= 0: continue
        x, y = SUP.xy(la, lo)
        cr.save(); cr.translate(x, y); cr.rotate(rot - 1.3); cr.scale(L * km / 2, 3.2 * km); cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(*YEL, 0.2 * a); cr.fill_preserve(); cr.set_source_rgba(*YEL, 0.9 * a); cr.set_line_width(2.5); cr.stroke()
    kicker(cr, 'THE EASTERN LAKE FLOOR', 200, 220, t, 0.0)
    head(cr, 'Deep trenches', 200, 310, 70, INKW, 'left', t, 0.5)
    mono(cr, 'MAY HAVE BEEN CUT BY MELTWATER UNDER THE ICE', 204, 368, 26, YEL, 'left', t, 1.0)
    mono(cr, 'SIMPLIFIED, POSITIONS APPROXIMATE', W - 140, H - 120, 22, DIM, 'right', t, 1.0, bold=False)


@reg('G38')
def g38(cr, t, d):
    profile(cr, t, d, show_avg=None, sea=0.2, label='LAKE SUPERIOR, SIDE VIEW')


_AM = None


def _americas():
    global _AM
    if _AM is None:
        D = maps.D
        meta = [l.split() for l in open(f'{D}/gshhsmeta_c.dat')]
        raw = open(f'{D}/gshhs_c.dat', 'rb').read(); out = []
        for m in meta:
            if int(m[0]) != 1: continue
            off, cnt = int(m[5]), int(m[6])
            a = np.frombuffer(raw[off:off + cnt], dtype='<f4').reshape(-1, 2).astype(float)
            if len(a) > 30 and -170 < a[:, 0].mean() < -30 and a[:, 1].max() > -60:
                if (a[:, 0].min() > -170 and a[:, 0].max() < -25): out.append(a)
        _AM = out
    return _AM


@reg('G39')
def g39(cr, t, d):
    deep_bg(cr); corners(cr)
    v = View(12, -78, 7.2)
    k = ramp(t, 0.4, 1.4)
    for a in _americas():
        p = v.pts(a); _poly(cr, p)
        cr.set_source_rgba(0.18, 0.18, 0.17, 1); cr.fill_preserve()
        cr.set_source_rgba(0.20 + 0.0 * k, 0.55, 0.70, 0.75 * k); cr.fill_preserve()
        cr.set_source_rgba(*LED, 0.6); cr.set_line_width(1.5); cr.stroke()
    head(cr, 'All of North', 1150, 430, 66, INKW, 'left', t, 0.6)
    head(cr, 'and South America', 1150, 510, 66, INKW, 'left', t, 0.75)
    head(cr, 'under 1 foot of water', 1150, 600, 66, YEL, 'left', t, 0.9)
    mono(cr, "THAT'S HOW MUCH LAKE SUPERIOR HOLDS", 1154, 660, 24, LED, 'left', t, 1.3, bold=False)


@reg('G40')
def g40(cr, t, d):
    card(cr, 'G40', t, d, 'BELOW ABOUT 660 FT', ['39°F all year'], cols=[LED], size=140)


@reg('G41')
def g41(cr, t, d):
    deep_bg(cr); corners(cr)
    a = ramp(t, 0.1, 0.5); x, y, s = 640, 560, 210
    cr.move_to(x, y - s * 1.3); cr.curve_to(x + s * 0.9, y - s * 0.2, x + s * 0.9, y + s * 0.8, x, y + s * 0.8)
    cr.curve_to(x - s * 0.9, y + s * 0.8, x - s * 0.9, y - s * 0.2, x, y - s * 1.3); cr.close_path()
    cr.set_source_rgba(0.25, 0.60, 0.75, 0.35 * a); cr.fill_preserve(); cr.set_source_rgba(*LED, a); cr.set_line_width(5); cr.stroke()
    head(cr, '191 years', 960, 560, 150, YEL, 'left', t, 0.5)
    mono(cr, 'HOW LONG A DROP OF WATER STAYS, ON AVERAGE', 968, 630, 26, LED, 'left', t, 0.9)


# ================================================================ SECTION 6: what lives in the dark
@reg('G42')
def g42(cr, t, d):
    name_plate(cr, 'G42', t, d, 'Mysis', 'Less than an inch long', 'A leftover from the ice age')


@reg('G43')
def g43(cr, t, d):
    deep_bg(cr); corners(cr)
    x = 960; y0, y1 = 250, 900
    line(cr, 300, y0, 1620, y0, LED, 0.9, 3)
    mono(cr, 'SURFACE', 320, y0 - 16, 22, LED, 'left', bold=False)
    cr.set_source_rgb(0.18, 0.16, 0.14); cr.rectangle(300, y1, 1320, 60); cr.fill()
    mono(cr, 'THE BOTTOM', 320, y1 + 40, 22, LED, 'left', bold=False)
    a1 = ramp(t, 0.3, 0.4); a2 = ramp(t, 1.3, 0.4)
    from_y = y1 - 40 + (y0 + 60 - (y1 - 40)) * ease_in_out(ramp(t, 0.4, 1.0))
    cr.set_source_rgba(*INKW, a1); cr.set_line_width(4)
    if a1 > 0:
        line(cr, 820, y1 - 40, 820, from_y, YEL, a1, 5); dot(cr, 820, from_y, 12, YEL, a1)
        head(cr, 'Night: up to feed', 780, (y0 + y1) / 2 - 30, 60, YEL, 'right', t, 0.5)
    if a2 > 0:
        back_y = y0 + 60 + ((y1 - 40) - (y0 + 60)) * ease_in_out(ramp(t, 1.4, 1.0))
        line(cr, 1100, y0 + 60, 1100, back_y, LED, a2, 5); dot(cr, 1100, back_y, 12, LED, a2)
        head(cr, 'Day: back to the dark', 1140, (y0 + y1) / 2 + 80, 60, LED, 'left', t, 1.5)


@reg('G44')
def g44(cr, t, d):
    name_plate(cr, 'G44', t, d, 'Deepwater sculpin', 'No longer than your hand', 'Lives its whole life on the bottom')


@reg('G45')
def g45(cr, t, d):
    lake_map(cr, GL_V, t); corners(cr)
    fade_k = ramp(t, 1.0, 1.0)
    _scrim_after = True
    x0, y0 = GL_V.xy(49.5, -93.0); x1, y1 = GL_V.xy(46.25, -84.4)
    xm0, ym0 = GL_V.xy(46.25, -88.5); xm1, ym1 = GL_V.xy(41.4, -84.75)
    xh0, yh0 = GL_V.xy(46.4, -84.75); xh1, yh1 = GL_V.xy(43.0, -79.6)
    regions = [('SUPERIOR', (x0, y0, x1 - x0, y1 - y0), 1.0), ('MICHIGAN', (xm0, ym0, xm1 - xm0, ym1 - ym0), 1 - fade_k),
               ('HURON', (xh0, yh0, xh1 - xh0, yh1 - yh0), 1 - fade_k)]
    for name, (rx, ry, rw, rh), a in regions:
        if a <= 0.01: continue
        cr.save(); cr.rectangle(rx, ry, rw, rh); cr.clip()
        _poly(cr, GL_V.pts(UPPER)); cr.set_source_rgba(*YEL, 0.55 * a); cr.fill(); cr.restore()
    ont = max((l for l in LAKES if -80 < l[:, 0].mean() < -76 and 43.1 < l[:, 1].mean() < 44.2), key=len, default=None)
    if ont is not None:                                                    # Lake Ontario
        _poly(cr, GL_V.pts(ont)); cr.set_source_rgba(*YEL, 0.55 * (1 - fade_k)); cr.fill()
    scrim(cr, 900)
    kicker(cr, 'THE KIYI', 200, 200, t, 0.0)
    head(cr, 'Once in four lakes', 200, 290, 64, INKW, 'left', t, 0.2)
    head(cr, 'Now only Lake Superior', 200, 370, 64, YEL, 'left', t, 1.6)
    mono(cr, 'AS FAR AS IS KNOWN', 204, 424, 24, LED, 'left', t, 1.9, bold=False)


@reg('G46')
def g46(cr, t, d):
    card(cr, 'G46', t, d, 'THE KIYI', ['Never seen alive', 'in its own home'], cols=[INKW, YEL], size=120,
         sub='THE PICTURE BEFORE THIS ONE IS AN ILLUSTRATION')


# ================================================================ SECTION 7: the zombie fish
@reg('G47')
def g47(cr, t, d):
    name_plate(cr, 'G47', t, d, 'Shawn Sitar', 'Fisheries biologist', 'Michigan Department of Natural Resources')


@reg('G48')
def g48(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, "BY MICHIGAN'S FIGURES", 200, 200, t, 0.0)
    fish(cr, 620, 520, 640, 0.36, LED, ramp(t, 0.2, 0.5))
    mono(cr, 'HEALTHY SISCOWET', 620, 720, 28, LED, 'center', t, 0.4)
    fish(cr, 1320, 520, 640, 0.17, RED, ramp(t, 0.8, 0.5), fill=0.12)
    mono(cr, 'A "ZOMBIE" FISH', 1320, 720, 28, RED, 'center', t, 1.0)
    head(cr, 'About a third of the fat', W / 2, 860, 70, YEL, 'center', t, 1.4)
    mono(cr, 'SIMPLIFIED DRAWING', W - 140, H - 70, 20, DIM, 'right', t, 1.0, bold=False)


@reg('G49')
def g49(cr, t, d):
    card(cr, 'G49', t, d, 'WHAT SCIENTISTS CALL THEM', ['"Zombie fish"'], cols=[RED], size=160)


def hundred(cr, gid, t, d, n, year, title, note=None):
    deep_bg(cr); corners(cr)
    kicker(cr, year, 200, 210, t, 0.0)
    x0, y0, s = 260, 300, 62
    for i in range(100):
        r, c = divmod(i, 10)
        x, y = x0 + c * s, y0 + r * s
        on = i < n
        st = 0.3 + (i / max(n, 1)) * 0.9 if on else 0.2
        a = ramp(t, st, 0.25)
        if a <= 0: continue
        fish(cr, x + 27, y + 24, 54, 0.2 if on else 0.36, RED if on else LED, a * (1 if on else 0.6), fill=0.75 if on else 0.2)
    head(cr, title, 1000, 520, 110, RED, 'left', t, 1.0)
    mono(cr, 'IN EVERY 100 SISCOWETS CAUGHT', 1006, 590, 28, LED, 'left', t, 1.3)
    if note: mono(cr, note, 1006, 640, 26, YEL, 'left', t, 1.6)
    mono(cr, 'MICHIGAN DEPARTMENT OF NATURAL RESOURCES', 1006, 900, 20, DIM, 'left', t, 1.0, bold=False)


@reg('G50')
def g50(cr, t, d):
    hundred(cr, 'G50', t, d, 3, '2015', 'About 3')


@reg('G51')
def g51(cr, t, d):
    hundred(cr, 'G51', t, d, 20, '2024', '20')


@reg('G52')
def g52(cr, t, d):
    hundred(cr, 'G52', t, d, 54, '2025', 'More than half', note='AT THE DEEPEST PART OF THE LAKE: 54')


@reg('G53')
def g53(cr, t, d):
    backdrop(cr, 'G53', t, d, 18, 0.40); corners(cr)
    for i, s in enumerate(('A famine?', 'A disease?', 'Something in the water?')):
        head(cr, s, W / 2, 420 + i * 140, 96, YEL if i == 2 else INKW, 'center', t, 0.15 + i * 0.5, italic=True, bold=False)
    mono(cr, 'NOBODY KNEW', W / 2, 900, 32, LED, 'center', t, 1.8)


# ================================================================ SECTION 8: the robot
@reg('G54')
def g54(cr, t, d):
    backdrop(cr, 'G54', t, d, 16, 0.42); corners(cr)
    kicker(cr, 'THE 2026 EXPEDITION', W / 2, 360, t, 0.0, 'center')
    head(cr, 'Inspired Planet', W / 2, 500, 100, INKW, 'center', t, 0.2)
    mono(cr, 'WITH', W / 2, 580, 30, LED, 'center', t, 0.5)
    head(cr, 'Great Lakes Now', W / 2, 690, 100, YEL, 'center', t, 0.7)
    mono(cr, "DETROIT'S PUBLIC TELEVISION STATION", W / 2, 760, 26, LED, 'center', t, 1.0, bold=False)


def robot_front(cr, x, y, s, a, arrows=0.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.set_source_rgba(*INKW, a); cr.set_line_width(4)
    rrect(cr, -160, -110, 320, 220, 18); cr.stroke()
    line(cr, -160, -40, 160, -40, INKW, a * 0.6, 3); line(cr, -160, 40, 160, 40, INKW, a * 0.6, 3)
    dot(cr, 0, 0, 46, LED, 0.25 * a); dot(cr, 0, 0, 46, LED, a, fill=False, width=4)
    for xx in (-110, 110): dot(cr, xx, -75, 14, YEL, a)
    pos = [(-200, -70), (-200, 70), (200, -70), (200, 70), (-120, -150), (120, -150), (-120, 150), (120, 150)]
    for i, (px, py) in enumerate(pos):
        aa = a * ramp(arrows, i * 0.12, 0.3) if arrows < 99 else a
        dot(cr, px, py, 22, YEL, aa, fill=False, width=4)
        dot(cr, px, py, 6, YEL, aa)
    cr.restore()


@reg('G55')
def g55(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, 'THE ROBOT, NAMED KIYI', 200, 200, t, 0.0)
    robot_front(cr, 800, 580, 1.25, ramp(t, 0.1, 0.4), arrows=t - 0.6)
    head(cr, '8 thrusters', 1240, 560, 100, YEL, 'left', t, 1.4)
    mono(cr, 'IT CAN MOVE IN ANY DIRECTION', 1246, 630, 26, LED, 'left', t, 1.7)
    mono(cr, 'SIMPLIFIED DRAWING', W - 140, H - 70, 20, DIM, 'right', t, 1.0, bold=False)


@reg('G56')
def g56(cr, t, d):
    deep_bg(cr); corners(cr)
    ys, yb = 230, 860
    line(cr, 160, ys, 1760, ys, LED, 0.9, 3)
    cr.set_source_rgb(0.18, 0.16, 0.14); cr.rectangle(160, yb, 1600, 70); cr.fill()
    cr.set_source_rgba(*INKW, 1); cr.move_to(330, ys); cr.line_to(470, ys); cr.line_to(450, ys + 30); cr.line_to(350, ys + 30); cr.close_path(); cr.fill()
    k = ramp(t, 0.3, 1.8)
    pts = [(400, ys + 30), (420, 520), (700, 780), (1100, 830), (1420, 840)]
    n = int(1 + k * 40)
    cr.set_source_rgba(*YEL, 1); cr.set_line_width(4); cr.move_to(*pts[0])
    path = []
    for i in range(41):
        f = i / 40; seg = f * (len(pts) - 1); j = min(int(seg), len(pts) - 2); u = seg - j
        path.append((pts[j][0] + (pts[j + 1][0] - pts[j][0]) * u, pts[j][1] + (pts[j + 1][1] - pts[j][1]) * u))
    for p in path[:n]: cr.line_to(*p)
    cr.stroke()
    ex, ey = path[n - 1]; robot_front(cr, ex, ey - 26, 0.18, 1.0, arrows=99)
    cr.set_source_rgba(*LED, 0.9); cr.set_line_width(3)
    cr.move_to(1700, ys); cr.line_to(1720, ys); cr.line_to(1720, yb); cr.line_to(1700, yb); cr.stroke()
    mono(cr, 'WATER ~1,330 FT', 1690, (ys + yb) / 2, 26, LED, 'right', t, 0.4)
    head(cr, 'A cable 750 meters long', 520, 410, 64, YEL, 'left', t, 1.0)
    mono(cr, 'ABOUT 2,400 FT · FIBRE OPTIC · LIVE PICTURES', 524, 466, 26, LED, 'left', t, 1.3)
    mono(cr, 'SIMPLIFIED DRAWING', W - 140, H - 70, 20, DIM, 'right', t, 1.0, bold=False)


@reg('G57')
def g57(cr, t, d):
    lake_map(cr, SUP_E, t); corners(cr)
    town(cr, SUP_E, MUN, 'MUNISING', t, 0.2, 'right')
    xa, ya = SUP_E.xy(*MUN); xb, yb = SUP_E.xy(*SITE)
    k = ramp(t, 0.6, 1.4)
    if k > 0: line(cr, xa, ya, xa + (xb - xa) * k, ya + (yb - ya) * k, YEL, 1, 4, [14, 10])
    site_area(cr, SUP_E, t, 1.8, a_max=0.8)
    kicker(cr, '6 JUNE 2026', 200, 200, t, 0.0)
    mono(cr, '35 MILES OUT', (xa + xb) / 2 + 30, (ya + yb) / 2, 28, YEL, 'left', t, 1.2)


@reg('G58')
def g58(cr, t, d):
    card(cr, 'G58', t, d, '6 JUNE 2026', ['Wind: 20 knots', 'Called off'], cols=[INKW, RED], size=120)


@reg('G59')
def g59(cr, t, d):
    backdrop(cr, 'G59', t, d, 18, 0.32); corners(cr)
    gauge(cr, 760, 560, 280, 40, 50, t, 0.1, 'THE PRESSURE AT THE SURFACE', '')
    head(cr, 'Would it', 1240, 520, 96, INKW, 'left', t, 1.6)
    head(cr, 'survive?', 1240, 620, 96, YEL, 'left', t, 1.8)


@reg('G60')
def g60(cr, t, d):
    backdrop(cr, 'G60', t, d, 18, 0.36); corners(cr)
    kicker(cr, 'THE REAL DIVE', W / 2, 360, t, 0.0, 'center')
    head(cr, 'Watch it on the', W / 2, 480, 90, INKW, 'center', t, 0.2)
    head(cr, 'Great Lakes Now channel', W / 2, 580, 90, YEL, 'center', t, 0.4)
    mono(cr, 'THE PICTURES IN THIS VIDEO ARE OUR OWN ILLUSTRATIONS', W / 2, 700, 28, LED, 'center', t, 0.9)


# ================================================================ SECTION 9: thirteen hundred feet
@reg('G61')
def g61(cr, t, d):
    dive_log(cr, 'G61', t, d, 330, 'The last sunlight', 'THE ROBOT SWITCHES ITS LIGHTS ON', entry='7 JUNE 2026 · DIVE LOG')


@reg('G62')
def g62(cr, t, d):
    def extra():
        y = 160 + 923 / 1330 * 760
        line(cr, 1600, y, 1700, y, PINK, ramp(t, 0.9, 0.4), 3, [8, 6])
        mono(cr, "LAKE MICHIGAN'S DEEPEST", 1590, y + 8, 20, PINK, 'right', t, 1.0)
    dive_log(cr, 'G62', t, d, 920, 'Deeper than Lake Michigan goes', 'PAST THE DEEPEST POINT OF THE SECOND-DEEPEST LAKE', entry='DIVE LOG', extra=extra)


@reg('G63')
def g63(cr, t, d):
    dive_log(cr, 'G63', t, d, 1150, 'The bottom', 'SAND, SILT AND ROCKS IN THE LIGHTS', entry='DIVE LOG · ABOUT')


@reg('G64')
def g64(cr, t, d):
    quote(cr, 'G64', t, d, 'Sorry, dudes. I know this is not ideal.', 'Zach Melnick', 'flying the robot, to the sculpins', size=96)


@reg('G65')
def g65(cr, t, d):
    deep_bg(cr); corners(cr)
    kicker(cr, 'WHY THE ROCK MATTERS', 200, 200, t, 0.0)
    rng = np.random.default_rng(4); rocks = []
    for i in range(26):
        rocks.append((560 + rng.uniform(-330, 330), 640 + rng.uniform(-120, 120), rng.uniform(48, 92)))
    a = ramp(t, 0.1, 0.5)
    for x, y, r in rocks:
        cr.save(); cr.translate(x, y); cr.scale(1, 0.72); cr.new_sub_path(); cr.arc(0, 0, r, 0, 2 * math.pi); cr.restore()
        cr.set_source_rgba(0.42, 0.40, 0.37, a); cr.fill_preserve(); cr.set_source_rgba(0.6, 0.58, 0.55, a); cr.set_line_width(2); cr.stroke()
    k = ramp(t, 1.0, 0.8)
    rng2 = np.random.default_rng(5)
    for i in range(int(60 * k)):
        x, y = 560 + rng2.uniform(-300, 300), 640 + rng2.uniform(-110, 110)
        dot(cr, x, y, 7, (1.0, 0.62, 0.30), 0.95)
    head(cr, 'A place to lay eggs', 1020, 560, 80, YEL, 'left', t, 1.4)
    mono(cr, 'LAKE TROUT LAY EGGS IN THE GAPS BETWEEN ROCKS', 1026, 624, 24, LED, 'left', t, 1.7)
    mono(cr, 'FOUND AT THE VERY BOTTOM', 1026, 670, 24, LED, 'left', t, 1.9)
    mono(cr, 'SIMPLIFIED DRAWING', W - 140, H - 70, 20, DIM, 'right', t, 1.0, bold=False)


@reg('G66')
def g66(cr, t, d):
    dive_log(cr, 'G66', t, d, 1280, 'A glint of metal', '45 MINUTES INTO THE DIVE', entry='DIVE LOG · NEARLY')


@reg('G67')
def g67(cr, t, d):
    action_card(cr, 'G67', t, d, 'LIKE', _thumb, sub='Not what you expected at the bottom?')


# ================================================================ SECTION 10: what it didn't find
@reg('G68')
def g68(cr, t, d):
    dive_log(cr, 'G68', t, d, None, 'The end of the cable', 'THE DIVE WAS OVER', entry='DIVE LOG', big='1 h 15 min')


@reg('G69')
def g69(cr, t, d):
    checklist(cr, 'G69', t, d, ['THE TIME CAPSULE'], [0.1])


@reg('G70')
def g70(cr, t, d):
    checklist(cr, 'G70', t, d, ['THE TIME CAPSULE', 'A KIYI'], [-9, 0.1])


@reg('G71')
def g71(cr, t, d):
    checklist(cr, 'G71', t, d, ['THE TIME CAPSULE', 'A KIYI', 'THE FAT TROUT'], [-9, -9, 0.1])


@reg('G72')
def g72(cr, t, d):
    quote(cr, 'G72', t, d, 'The food web is in pretty healthy condition, so it makes me wonder.', 'Shawn Sitar',
          'Michigan Department of Natural Resources', size=84)


@reg('G73')
def g73(cr, t, d):
    card(cr, 'G73', t, d, 'AS OF EARLY DECEMBER 2026', ['No report that the', 'capsule has been found'], cols=[INKW, YEL], size=100)


# ================================================================ SECTION 11: twenty thirty-seven
@reg('G74')
def g74(cr, t, d):
    backdrop(cr, 'G74', t, d, 18, 0.40); corners(cr)
    kicker(cr, 'THE ONLY THREE VISITS', 330, 300, t, 0.0)
    rows = [('1985', 'Val Klump, in the Sea Link submarine'), ('1986-87', 'The submarine leaves the time capsule'),
            ('2026', 'The robot Kiyi, live')]
    for i, (yr, s) in enumerate(rows):
        st = TT('G74', i, 0.2 + i * 0.7); y = 440 + i * 150
        mono(cr, yr, 330, y, 48, YEL, 'left', t, st)
        head(cr, s, 640, y, 64, INKW, 'left', t, st + 0.1)


@reg('G75')
def g75(cr, t, d):
    quote(cr, 'G75', t, d, '…in better condition than we received them.', 'Governor James Blanchard', 'the letter, waiting at the bottom', size=96)


@reg('G76')
def g76(cr, t, d):
    backdrop(cr, 'G76', t, d, 18, 0.40); corners(cr)
    kicker(cr, 'DUE BACK', W / 2, 330, t, 0.0, 'center')
    k = ramp(t, 0.3, 1.6)
    yr = int(round(2026 + 11 * ease_in_out(k)))
    head(cr, str(yr), W / 2, 560, 220, YEL, 'center', t, 0.1)
    head(cr, '11 years to find it', W / 2, 700, 90, INKW, 'center', t, 1.6)


@reg('G77')
def g77(cr, t, d):
    quote(cr, 'G77', t, d, 'The more I look at Lake Superior, I find more questions than answers.', 'Shawn Sitar',
          'Michigan Department of Natural Resources', size=84)


@reg('G78')
def g78(cr, t, d):
    backdrop(cr, 'G78', t, d, 18, 0.36); corners(cr)
    head(cr, 'What would you put', W / 2, 360, 96, INKW, 'center', t, 0.0)
    head(cr, 'in a time capsule', W / 2, 470, 96, INKW, 'center', t, 0.2)
    head(cr, 'at the bottom of Lake Superior?', W / 2, 580, 80, YEL, 'center', t, 0.4)
    a = ramp(t, 1.0, 0.4)
    bw, bh = 480, 120; x = W / 2 - bw / 2; y = 690
    rrect(cr, x, y, bw, bh, 60); cr.set_source_rgba(*YEL, 0.95 * a); cr.fill()
    _bubble(cr, x + 80, y + bh / 2, a)
    _font(cr, MONO, 46, True); cr.set_source_rgba(*DEEP, a); cr.move_to(x + 150, y + bh / 2 + 16); cr.show_text('COMMENT')


@reg('G79')
def g79(cr, t, d):
    backdrop(cr, 'G79', t, d, 4, 0.55)
    g = cairo.LinearGradient(0, 0, W * 0.62, 0)
    g.add_color_stop_rgba(0, DEEP[0], DEEP[1], DEEP[2], 0.92); g.add_color_stop_rgba(1, DEEP[0], DEEP[1], DEEP[2], 0)
    cr.set_source(g); cr.paint(); corners(cr)
    kicker(cr, 'END OF DIVE LOG 09', 170, 330, t, 0.2)
    head(cr, 'Thanks for', 140, 480, 120, INKW, 'left', t, 0.4)
    head(cr, 'watching', 140, 610, 120, INKW, 'left', t, 0.6)
    mono(cr, 'THE MOUNTAIN UNDER LAKE SUPERIOR  →', 146, 730, 30, YEL, 'left', t, 1.4)
    mono(cr, 'SUBSCRIBE FOR THE NEXT ONE', 146, 790, 28, LED, 'left', t, 2.0)
