"""Drawing kit for video 10's graphics (the Ironton and the Ohio). The graphics themselves are in video10.py.

The look is a SURVEY CHART, new for the channel: chart-dark blue, a chart neatline round the frame (a thin double
border with a scale of alternating bars), thin light headlines (Inter Display Light), mono data (JetBrains Mono),
quotes in a book serif (Bitstream Charter italic), and one accent, the bronze of a side-scan sonar picture.
Maps use the GSHHG coastlines (high detail for close views) with a labelled graticule, and wrecks are marked with
the nautical chart's own wreck symbol. Ships are drawn as simple line profiles from their descriptions.
Sonar pictures and the point cloud are drawn here and say so on screen: none of them is NOAA's real data.
"""
import math, os, json, re
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance
from style import W, H, ease_out, ease_in_out, ramp
import maps
from maps import View, LAKES, ISLANDS, STATES, COUNTRIES, _poly

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
V10 = os.path.join(ROOT, 'video-10')
GFXDIR = os.path.join(V10, 'graphics')

# ---------------------------------------------------------------- palette and type
WHITE = (0.94, 0.95, 0.93)       # chart white
PALE = (0.72, 0.81, 0.86)        # labels
BRONZE = (0.93, 0.66, 0.36)      # the sonar's bronze: the one accent
RED = (0.93, 0.42, 0.36)         # lost
DIM = (0.48, 0.56, 0.61)
NAVY = (0.020, 0.045, 0.068)
WATER = (0.070, 0.150, 0.205)
WATER2 = (0.095, 0.195, 0.255)
LANDC = (0.125, 0.128, 0.122)
LIGHT, SEMI, MONO, SERIF = 'Inter Display Light', 'Inter Display SemiBold', 'JetBrains Mono', 'Bitstream Charter'

G = {}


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
    if tr == 0: return cr.text_extents(s).x_advance
    return sum(cr.text_extents(ch).x_advance for ch in s) + tr * max(len(s) - 1, 0)


def _draw(cr, s, x, y, col, a, align, tr=0, shadow=True):
    w = _w(cr, s, tr)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    passes = ([((0, 0, 0), a * 0.5, 2)] if shadow else []) + [(col, a, 0)]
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


def head(cr, s, x, y, size, col=WHITE, align='left', t=None, start=0.0, fam=LIGHT, rise=12, tr=0):
    a = fade(t, start)
    if a <= 0: return 0
    _font(cr, fam, size)
    return _draw(cr, s, x, y + (1 - a) * rise, col, a, align, tr=tr)


def mono(cr, s, x, y, size, col=PALE, align='left', t=None, start=0.0, bold=True, tr=None, a_max=1.0):
    a = fade(t, start) * a_max
    if a <= 0: return 0
    _font(cr, MONO, size, bold=bold)
    return _draw(cr, s, x, y, col, a, align, tr=size * 0.1 if tr is None else tr)


def serif(cr, s, x, y, size, col=WHITE, align='left', t=None, start=0.0, italic=True, rise=10):
    a = fade(t, start)
    if a <= 0: return 0
    _font(cr, SERIF, size, italic=italic)
    return _draw(cr, s, x, y + (1 - a) * rise, col, a, align)


def wrap(cr, s, fam, size, max_w, bold=False, italic=False):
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
    k = ease_out(ramp(t, start, dur))
    if k <= 0: return
    line(cr, x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, col, a, width, dash)


def dot(cr, x, y, r, col, a=1.0, fill=True, width=2):
    cr.new_sub_path(); cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*col, a)
    if fill: cr.fill()
    else: cr.set_line_width(width); cr.stroke()


def ping(cr, x, y, t, col=BRONZE, r0=8, a=1.0):
    for off in (0.0, 0.9):
        ph = ((t + off) % 1.8) / 1.8
        dot(cr, x, y, r0 + 50 * ph, col, a * (1 - ph) * 0.8, fill=False, width=2.5)
    dot(cr, x, y, r0, col, a)


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def arrow(cr, pts, col, a=1.0, width=5, head_=20, progress=1.0, dash=None):
    """A polyline arrow drawn to `progress` of its length, with a head at its tip."""
    if progress <= 0 or a <= 0: return
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    L = sum(seg) * min(1, progress); acc = 0; out = [pts[0]]
    for i, s in enumerate(seg):
        if acc + s >= L:
            f = (L - acc) / s if s else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); break
        out.append(pts[i + 1]); acc += s
    cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_dash(dash or [])
    cr.move_to(*out[0])
    for p in out[1:]: cr.line_to(*p)
    cr.stroke(); cr.set_dash([])
    if len(out) >= 2:
        (x0, y0), (x1, y1) = out[-2], out[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        cr.move_to(x1 + math.cos(ang) * head_ * 0.4, y1 + math.sin(ang) * head_ * 0.4)
        cr.line_to(x1 - math.cos(ang - 0.45) * head_, y1 - math.sin(ang - 0.45) * head_)
        cr.line_to(x1 - math.cos(ang + 0.45) * head_, y1 - math.sin(ang + 0.45) * head_)
        cr.close_path(); cr.fill()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)


# ---------------------------------------------------------------- the picture behind each graphic
def _prev_images():
    p = os.path.join(V10, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V10, 'shots-untimed.json')
    try:
        plan = json.load(open(p))
    except Exception:
        return {}
    out, prev, by_cue = {}, ('video-10', 1), {}
    for s in plan:
        if s['kind'] == 'F': by_cue[s['cue']] = s['img']
    for s in plan:
        if s['kind'] == 'G': out[s['gid']] = prev
        elif re.match(r'V\d$', s['kind']): prev = ('video-%02d' % int(s['kind'][1]), s['img'])
        elif s['kind'].startswith('R:') and s['kind'][2:] in by_cue: prev = ('video-10', by_cue[s['kind'][2:]])
        elif s.get('img'): prev = ('video-10', s['img'])
    return out


BACK = _prev_images()
try:
    _TT = json.load(open(os.path.join(V10, 'gfx-times.json')))
except Exception:
    _TT = {}


def TT(gid, i, default):
    """When the i-th key phrase of a graphic is spoken (seconds after it starts), from gfx-times.json."""
    v = _TT.get(gid)
    return max(0.15, v[i]) if v and i < len(v) and v[i] is not None and v[i] > 0 else default


_SURF = {}


def _src(folder, n):
    return os.path.join(ROOT, folder, 'images', '%03d.jpg' % n)


def _bg(folder, n, blur, dark):
    d = os.path.join(V10, 'build', 'bg'); os.makedirs(d, exist_ok=True)
    out = os.path.join(d, 'v10-%s-%03d-%d-%d.png' % (folder[-2:], n, blur, int(dark * 100)))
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


def backdrop(cr, gid, t, d, blur=16, dark=0.5, n=None):
    folder, img = ('video-10', n) if n else BACK.get(gid, ('video-10', 1))
    if not os.path.exists(_src(folder, img)):
        chart_bg(cr); return
    key = (folder, img, blur, dark)
    if key not in _SURF: _SURF[key] = cairo.ImageSurface.create_from_png(_bg(folder, img, blur, dark))
    z = 1.0 + 0.04 * (t / max(d, 0.1))
    cr.save(); cr.translate(W / 2, H / 2); cr.scale(z * W / 2112, z * H / 1188)
    cr.translate(-1056, -594); cr.set_source_surface(_SURF[key], 0, 0); cr.paint(); cr.restore()
    g = cairo.RadialGradient(W / 2, H * 0.52, 140, W / 2, H * 0.52, W * 0.72)
    g.add_color_stop_rgba(0, NAVY[0], NAVY[1], NAVY[2], 0.30); g.add_color_stop_rgba(1, NAVY[0], NAVY[1], NAVY[2], 0.74)
    cr.set_source(g); cr.paint()


def chart_bg(cr, grid=True, soundings=True):
    """Chart-dark blue with a faint grid and scattered depth soundings, like the open water of a chart."""
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.045, 0.095, 0.130); g.add_color_stop_rgb(1, 0.014, 0.032, 0.050)
    cr.set_source(g); cr.paint()
    if grid:
        cr.set_source_rgba(*PALE, 0.05); cr.set_line_width(1)
        for x in range(0, W + 1, 120): cr.move_to(x + 0.5, 0); cr.line_to(x + 0.5, H)
        for y in range(0, H + 1, 120): cr.move_to(0, y + 0.5); cr.line_to(W, y + 0.5)
        cr.stroke()
    if soundings:
        rng = np.random.default_rng(10)
        _font(cr, MONO, 15)
        for x, y, v in zip(rng.uniform(90, W - 90, 70), rng.uniform(90, H - 90, 70), rng.integers(40, 330, 70)):
            cr.set_source_rgba(*PALE, 0.10); cr.move_to(x, y); cr.show_text(str(int(v)))


def neat(cr, a=1.0, m=56):
    """The chart neatline: the signature of this video's graphics. Two thin borders and a scale of bars between."""
    gap = 12
    cr.set_line_width(1.6); cr.set_source_rgba(*WHITE, 0.34 * a)
    cr.rectangle(m, m, W - 2 * m, H - 2 * m); cr.stroke()
    cr.set_line_width(1.0); cr.set_source_rgba(*WHITE, 0.26 * a)
    cr.rectangle(m + gap, m + gap, W - 2 * (m + gap), H - 2 * (m + gap)); cr.stroke()
    cr.set_source_rgba(*WHITE, 0.16 * a)
    step = 64
    for k, x in enumerate(range(m + gap, W - m - gap - step + 1, step)):
        if k % 2 == 0:
            cr.rectangle(x, m, step, gap); cr.rectangle(x, H - m - gap, step, gap)
    for k, y in enumerate(range(m + gap, H - m - gap - step + 1, step)):
        if k % 2 == 0:
            cr.rectangle(m, y, gap, step); cr.rectangle(W - m - gap, y, gap, step)
    cr.fill()


def kicker(cr, s, x, y, t=None, start=0.0, align='left', col=BRONZE, size=26):
    a = fade(t, start)
    if a <= 0: return
    _font(cr, MONO, size, True)
    tr = size * 0.14
    w = _w(cr, s, tr)
    xl = x if align == 'left' else x - w / 2 if align == 'center' else x - w
    line(cr, xl - 54, y - size * 0.36, xl - 16, y - size * 0.36, col, a, 2)
    if align == 'center': line(cr, xl + w + 16, y - size * 0.36, xl + w + 54, y - size * 0.36, col, a, 2)
    _draw(cr, s, xl, y, col, a, 'left', tr=tr)


def note(cr, s, t=None, start=0.6, x=None, y=None, align='right'):
    """A small honest note bottom right (APPROXIMATE, DRAWN ILLUSTRATION ...)."""
    mono(cr, s, W - 110 if x is None else x, H - 104 if y is None else y, 20, DIM, align, t, start, bold=False)


# ---------------------------------------------------------------- building blocks
def card(cr, gid, t, d, kick, lines, sub=None, cols=None, size=118, y0=None, blur=16, dark=0.46, step=0.22, fam=LIGHT,
         sub_col=PALE, chart=False):
    if chart: chart_bg(cr)
    else: backdrop(cr, gid, t, d, blur, dark)
    neat(cr)
    n = len(lines); lh = size * 1.12
    y0 = y0 or (H / 2 - (n - 1) * lh / 2 + size * 0.34)
    if kick: kicker(cr, kick, W / 2, y0 - size - 30, t, 0.0, 'center')
    for i, s in enumerate(lines):
        head(cr, s, W / 2, y0 + i * lh, size, (cols[i] if cols else WHITE), 'center', t, 0.12 + i * step, fam=fam)
    if sub:
        for k, s in enumerate([sub] if isinstance(sub, str) else sub):
            mono(cr, s, W / 2, y0 + (n - 1) * lh + 96 + k * 52, 30, sub_col, 'center', t, 0.4 + n * step + k * 0.3)


def quote(cr, gid, t, d, q, who, role=None, size=74, max_w=1380, src=None):
    backdrop(cr, gid, t, d, 18, 0.40); neat(cr)
    lines = wrap(cr, q, SERIF, size, max_w, italic=True)
    lh = size * 1.28; y0 = H / 2 - (len(lines) - 1) * lh / 2 - 34
    a = fade(t, 0.0)
    _font(cr, SERIF, 190, italic=True)
    _draw(cr, '“', W / 2, y0 - size * 0.85, BRONZE, 0.9 * a, 'center', shadow=False)
    for i, s in enumerate(lines):
        serif(cr, s, W / 2, y0 + i * lh, size, WHITE, 'center', t, 0.1 + i * 0.16)
    yy = y0 + (len(lines) - 1) * lh + 112
    grow(cr, W / 2 - 50, yy - 44, W / 2 + 50, yy - 44, t, 0.5, 0.4, BRONZE, 1, 2)
    mono(cr, who.upper(), W / 2, yy, 30, BRONZE, 'center', t, 0.6)
    if role: mono(cr, role.upper(), W / 2, yy + 46, 24, PALE, 'center', t, 0.8, bold=False)
    if src: mono(cr, src.upper(), W / 2, yy + (88 if role else 46), 22, DIM, 'center', t, 1.0, bold=False)


def name_card(cr, gid, t, d, name, facts, kick='VESSEL', drawing=None, dark=0.42, size=112):
    """A chart label: the name in wide-spaced light capitals, facts in mono, an optional line drawing below."""
    backdrop(cr, gid, t, d, 14, dark); neat(cr)
    y = 330 if drawing else 500
    kicker(cr, kick, W / 2, y - size - 26, t, 0.0, 'center')
    head(cr, name.upper(), W / 2, y, size, WHITE, 'center', t, 0.1, tr=size * 0.12)
    grow(cr, W / 2 - 160, y + 44, W / 2 + 160, y + 44, t, 0.3, 0.5, BRONZE, 1, 2)
    for k, s in enumerate(facts):
        mono(cr, s, W / 2, y + 108 + k * 50, 30, PALE if k else BRONZE, 'center', t, 0.4 + k * 0.25)
    if drawing: drawing(ramp(t, 0.5, 0.8))


def question(cr, gid, t, d, lines, size=104, last_col=BRONZE):
    backdrop(cr, gid, t, d, 20, 0.36); neat(cr)
    n = len(lines); lh = size * 1.15; y0 = H / 2 - (n - 1) * lh / 2 + size * 0.34
    for i, s in enumerate(lines):
        head(cr, s, W / 2, y0 + i * lh, size, last_col if i == n - 1 else WHITE, 'center', t, 0.1 + i * 0.22)


def timeline(cr, gid, t, d, y0, y1, marks, span=None, kick=None, big=None, dark=0.42):
    """marks: (year, label, col, start). span: (year_a, year_b, label, start), drawn as a bracket."""
    backdrop(cr, gid, t, d, 16, dark); neat(cr)
    x0, x1 = 230, W - 230
    X = lambda yr: x0 + (yr - y0) / (y1 - y0) * (x1 - x0)
    if kick: kicker(cr, kick, W / 2, 260, t, 0.0, 'center')
    grow(cr, x0, 610, x1, 610, t, 0.05, 0.7, PALE, 0.7, 2)
    k_t = ramp(t, 0.05, 0.7)
    for yr in range(int(math.ceil(y0 / 10) * 10), y1 + 1, 10):
        x = X(yr)
        if (x - x0) / (x1 - x0) <= k_t: line(cr, x, 610, x, 622, PALE, 0.5, 1.5)
    for yr, lab, col, st in marks:
        a = ramp(t, st, 0.4)
        if a <= 0: continue
        x = X(yr)
        dot(cr, x, 610, 9, col, a)
        mono(cr, str(yr), x, 684, 40, col, 'center', t, st)
        for k, s in enumerate(lab.split('\n')):
            mono(cr, s, x, 734 + k * 38, 24, PALE, 'center', t, st + 0.1, bold=False)
    if span:
        a_, b_, lab, st = span
        k = ease_in_out(ramp(t, st, 0.9))
        if k > 0:
            xa, xb = X(a_), X(a_) + (X(b_) - X(a_)) * k
            cr.set_source_rgba(*BRONZE, 0.95); cr.set_line_width(3)
            cr.move_to(xa, 560); cr.line_to(xa, 536); cr.line_to(xb, 536); cr.line_to(xb, 560); cr.stroke()
            head(cr, lab, (X(a_) + X(b_)) / 2, 490, big or 104, BRONZE, 'center', t, st + 0.45)


def depth_col(cr, t, depth, start=0.0, x=1600, max_ft=320, label=None, y0=200, y1=900, col=BRONZE):
    """A sounding line: the surface at the top, feet down the side, a lead weight falling to `depth`."""
    Y = lambda ft: y0 + ft / max_ft * (y1 - y0)
    a = ramp(t, start, 0.4)
    if a <= 0: return
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, 0.13, 0.30, 0.38, 0.55 * a); g.add_color_stop_rgba(1, 0.01, 0.03, 0.05, 0.75 * a)
    cr.set_source(g); cr.rectangle(x - 150, y0, 300, y1 - y0); cr.fill()
    line(cr, x - 170, y0, x + 170, y0, PALE, 0.9 * a, 2)
    step = 50 if max_ft <= 400 else 100
    if max_ft <= 60: step = 10
    for ft in range(0, max_ft + 1, step):
        line(cr, x - 150, Y(ft), x - 136, Y(ft), PALE, 0.6 * a, 1.5)
        mono(cr, '%d' % ft, x - 162, Y(ft) + 7, 18, PALE, 'right', bold=False, a_max=a)
    mono(cr, 'FEET', x - 162, y0 - 18, 18, PALE, 'right', bold=False, a_max=a)
    k = ease_in_out(ramp(t, start + 0.2, 1.4))
    yy = Y(depth * k)
    line(cr, x, y0, x, yy, WHITE, 0.8 * a, 1.5)
    cr.set_source_rgba(*col, a); cr.move_to(x - 9, yy - 16); cr.line_to(x + 9, yy - 16); cr.line_to(x + 12, yy + 6)
    cr.line_to(x - 12, yy + 6); cr.close_path(); cr.fill()
    if label and k >= 0.999: mono(cr, label, x + 30, yy + 8, 24, col, 'left', t, start + 1.5)
    return Y


# ---------------------------------------------------------------- ships, in profile (simple, from descriptions)
def _hull(cr, x0, y, L, fb, dr, sheer=0.012, bow_rake=0.04):
    """A wooden hull, bow to the right: deck from stern (x0) to bow (x0+L), waterline at y."""
    cr.move_to(x0 + 0.015 * L, y - fb)
    cr.curve_to(x0 + 0.35 * L, y - fb + sheer * L * 0.4, x0 + 0.70 * L, y - fb + sheer * L * 0.2, x0 + L, y - fb - sheer * L)
    cr.curve_to(x0 + L - bow_rake * L * 0.3, y - fb * 0.2, x0 + L - bow_rake * L, y + dr * 0.6, x0 + L - bow_rake * L * 1.9, y + dr)
    cr.line_to(x0 + 0.07 * L, y + dr)
    cr.curve_to(x0 + 0.02 * L, y + dr * 0.6, x0, y, x0 + 0.015 * L, y - fb)
    cr.close_path()


def schooner(cr, x0, y, L, a=1.0, col=WHITE, sails=0.0, yawl=False, bowsprit=True, deckhouse=True, rake=0.04, fill=0.12,
             lw=2.5, masts=3, tow_eye=False):
    """A three-masted wooden schooner (or schooner barge) in profile, bow right. sails 0..1 sets the gaff sails."""
    if a <= 0: return {}
    fb, dr = 0.05 * L, 0.035 * L
    _hull(cr, x0, y, L, fb, dr)
    cr.set_source_rgba(*col, a * fill); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.stroke()
    deck = lambda x: y - fb + (0.0 if x < x0 + 0.7 * L else -0.012 * L * (x - x0 - 0.7 * L) / (0.3 * L))
    out = {'bow': (x0 + L, y - fb - 0.012 * L), 'stern': (x0 + 0.015 * L, y - fb), 'deck_y': y - fb}
    if bowsprit:
        bx, by = out['bow']
        line(cr, bx, by, bx + 0.16 * L, by - 0.05 * L, col, a, lw)
        out['bowsprit'] = (bx + 0.16 * L, by - 0.05 * L)
    if deckhouse:
        cr.set_source_rgba(*col, a * fill * 1.5); cr.rectangle(x0 + 0.07 * L, y - fb - 0.035 * L, 0.11 * L, 0.035 * L); cr.fill_preserve()
        cr.set_source_rgba(*col, a); cr.set_line_width(lw * 0.8); cr.stroke()
    pos = [0.76, 0.52, 0.28][:masts]
    hts = [0.50, 0.53, 0.48][:masts]
    out['masts'] = []
    for p, hm in zip(pos, hts):
        mx = x0 + p * L; my = deck(mx); top = my - hm * L
        line(cr, mx, my, mx + rake * hm * L * -0.25, top, col, a, lw * 1.2)
        out['masts'].append((mx, my, mx + rake * hm * L * -0.25, top))
        # boom and gaff
        bx1 = mx - 0.20 * L; gy = my - hm * L * 0.62; px, py = mx - 0.17 * L, gy - 0.07 * L
        line(cr, mx, my - 0.03 * L, bx1, my - 0.035 * L, col, a * 0.9, lw * 0.8)
        line(cr, mx - 0.004 * L, gy, px, py, col, a * 0.9, lw * 0.8)
        if sails > 0:
            cr.move_to(mx - 0.006 * L, my - 0.04 * L); cr.line_to(bx1 + 0.004 * L, my - 0.045 * L)
            cr.line_to(px, py + 0.004 * L); cr.line_to(mx - 0.008 * L, gy + 0.004 * L); cr.close_path()
            cr.set_source_rgba(*col, a * 0.22 * sails); cr.fill_preserve()
            cr.set_source_rgba(*col, a * 0.7 * sails); cr.set_line_width(lw * 0.6); cr.stroke()
    # rigging: stays from mast tops to the deck ends
    cr.set_source_rgba(*col, a * 0.45); cr.set_line_width(max(1, lw * 0.45))
    tops = [(m[2], m[3]) for m in out['masts']]
    if tops:
        if bowsprit: cr.move_to(*tops[0]); cr.line_to(*out['bowsprit'])
        for (ax, ay), (bx, by) in zip(tops, tops[1:]): cr.move_to(ax, ay); cr.line_to(bx, by + 0.04 * L)
        cr.move_to(*tops[-1]); cr.line_to(x0 + 0.03 * L, y - fb)
        cr.stroke()
    if sails > 0 and bowsprit:
        fx, fy = tops[0]; bx, by = out['bowsprit']
        cr.move_to(fx, fy + 0.04 * L); cr.line_to(bx - 0.01 * L, by + 0.004 * L); cr.line_to(out['bow'][0] + 0.02 * L, out['bow'][1] - 0.01 * L)
        cr.close_path(); cr.set_source_rgba(*col, a * 0.18 * sails); cr.fill()
    if yawl:
        out['yawl'] = small_boat(cr, x0 - 0.10 * L, y - 0.004 * L, 0.085 * L, a, col, lw * 0.8)
    if tow_eye:
        out['tow_bow'] = (x0 + L - 0.02 * L, y - fb * 0.5)
        out['tow_stern'] = (x0 + 0.02 * L, y - fb * 0.4)
    return out


def small_boat(cr, x0, y, L, a=1.0, col=WHITE, lw=2.0):
    """A small open rowboat in profile (the yawl), bow right."""
    cr.move_to(x0, y - 0.18 * L); cr.line_to(x0 + L, y - 0.24 * L)
    cr.curve_to(x0 + L * 0.95, y - 0.02 * L, x0 + L * 0.85, y + 0.12 * L, x0 + L * 0.7, y + 0.13 * L)
    cr.line_to(x0 + 0.12 * L, y + 0.13 * L); cr.curve_to(x0 + 0.03 * L, y + 0.06 * L, x0, y - 0.05 * L, x0, y - 0.18 * L)
    cr.close_path(); cr.set_source_rgba(*col, a * 0.14); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.stroke()
    return {'bow': (x0 + L, y - 0.24 * L), 'stern': (x0, y - 0.18 * L)}


def steamer(cr, x0, y, L, a=1.0, col=WHITE, smoke=0.0, t=0.0, fill=0.12, lw=2.5, kind='ohio'):
    """A wooden steamer of the 1870s to 1890s in profile, bow right: pilothouse right at the bow, a long flat deck
    with hatches, cabins and one tall smokestack at the stern, two short masts (the Ohio; the Kershaw looked alike)."""
    if a <= 0: return {}
    fb, dr = 0.045 * L, 0.04 * L
    _hull(cr, x0, y, L, fb, dr, sheer=0.008, bow_rake=0.03)
    cr.set_source_rgba(*col, a * fill); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.stroke()
    dy = y - fb
    # pilothouse at the bow
    px = x0 + 0.86 * L
    cr.rectangle(px, dy - 0.075 * L, 0.07 * L, 0.075 * L); cr.set_source_rgba(*col, a * fill * 1.6); cr.fill_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(lw * 0.8); cr.stroke()
    for k in range(3):
        cr.rectangle(px + 0.008 * L + k * 0.021 * L, dy - 0.064 * L, 0.014 * L, 0.018 * L)
    cr.set_source_rgba(*col, a * 0.8); cr.fill()
    # hatches
    for k in range(7):
        hx = x0 + 0.30 * L + k * 0.075 * L
        cr.rectangle(hx, dy - 0.012 * L, 0.04 * L, 0.012 * L)
    cr.set_source_rgba(*col, a * 0.55); cr.fill()
    # after cabins and the stack
    cr.rectangle(x0 + 0.04 * L, dy - 0.05 * L, 0.20 * L, 0.05 * L); cr.set_source_rgba(*col, a * fill * 1.6); cr.fill_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(lw * 0.8); cr.stroke()
    sx = x0 + 0.15 * L
    cr.rectangle(sx, dy - 0.24 * L, 0.03 * L, 0.19 * L); cr.set_source_rgba(*col, a * 0.85); cr.fill()
    # two short masts
    for p, hm in ((0.80, 0.22), (0.27, 0.20)):
        mx = x0 + p * L
        line(cr, mx, dy - (0.075 * L if p > 0.5 else 0.05 * L), mx, dy - hm * L, col, a, lw)
    if smoke > 0:
        for k in range(9):
            ph = (t * 0.5 + k / 9.0) % 1.0
            cx = sx + 0.015 * L - ph * 0.25 * L; cy = dy - 0.25 * L - ph * 0.10 * L
            dot(cr, cx, cy, 0.012 * L + ph * 0.035 * L, (0.6, 0.62, 0.64), a * smoke * 0.35 * (1 - ph))
    return {'bow': (x0 + L, dy), 'stern': (x0 + 0.015 * L, dy), 'deck_y': dy, 'tow_stern': (x0 + 0.02 * L, dy + 0.01 * L),
            'stack': (sx + 0.015 * L, dy - 0.24 * L)}


def towline(cr, p, q, col=BRONZE, a=1.0, sag=30, width=2.5, progress=1.0, dash=None):
    if a <= 0 or progress <= 0: return
    (x0, y0), (x1, y1) = p, q
    n = 40; pts = []
    for i in range(int(n * min(1, progress)) + 1):
        f = i / n
        pts.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f + sag * math.sin(math.pi * f)))
    cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_dash(dash or [])
    cr.move_to(*pts[0])
    for pt in pts[1:]: cr.line_to(*pt)
    cr.stroke(); cr.set_dash([])


def waterline(cr, y, x0=120, x1=W - 120, a=1.0, t=0.0, amp=5, col=PALE):
    cr.set_source_rgba(*col, 0.55 * a); cr.set_line_width(2)
    cr.move_to(x0, y)
    for x in range(int(x0), int(x1) + 1, 8):
        cr.line_to(x, y + amp * math.sin(x / 38.0 + t * 1.6))
    cr.stroke()


def top_ship(cr, x, y, ang, L, col=WHITE, a=1.0, fill=0.3):
    """A ship seen from above: a pointed hull shape, pointing along `ang` (radians, 0 = right)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    cr.move_to(L / 2, 0); cr.curve_to(L * 0.3, -L * 0.13, -L * 0.4, -L * 0.13, -L / 2, -L * 0.09)
    cr.line_to(-L / 2, L * 0.09); cr.curve_to(-L * 0.4, L * 0.13, L * 0.3, L * 0.13, L / 2, 0); cr.close_path()
    cr.set_source_rgba(*col, a * fill); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(2); cr.stroke()
    cr.restore()


def wind_arrows(cr, t, box, ang, a=1.0, n=14, col=PALE, seed=4, length=90):
    """Streaks of wind blowing across a box (x0, y0, x1, y1) toward angle `ang` (radians, screen)."""
    if a <= 0: return
    x0, y0, x1, y1 = box
    rng = np.random.default_rng(seed)
    pts = list(zip(rng.uniform(0, 1, n), rng.uniform(0, 1, n), rng.uniform(0, 1, n)))
    ca, sa = math.cos(ang), math.sin(ang)
    for fx, fy, ph0 in pts:
        ph = (t * 0.45 + ph0) % 1.0
        al = a * math.sin(math.pi * ph) * 0.9
        cx = x0 + fx * (x1 - x0) + ca * (ph - 0.5) * length * 2.2
        cy = y0 + fy * (y1 - y0) + sa * (ph - 0.5) * length * 2.2
        arrow(cr, [(cx - ca * length / 2, cy - sa * length / 2), (cx + ca * length / 2, cy + sa * length / 2)], col, al, 3, 12)


# ---------------------------------------------------------------- maps
_HI = None


def hi_data():
    global _HI
    if _HI is None:
        raw = maps._load('gshhs', 'h')
        _HI = ([a for lvl, a in raw if lvl == 2 and len(a) > 12], [a for lvl, a in raw if lvl == 3])
    return _HI


def _lakes_for(v):
    return hi_data() if v.scale >= 420 else (LAKES, ISLANDS)


def lake_clip(cr, v):
    lakes, isl = _lakes_for(v)
    cr.new_path()
    for a in lakes: _poly(cr, v.pts(a))
    cr.clip()


def chart_map(cr, v, t=0.0, grat=None, a_grat=1.0, borders=True, lake_labels=(), dim=1.0):
    """Land, lakes, islands and a labelled graticule, in the survey-chart colours."""
    lakes, isl = _lakes_for(v)
    cr.set_source_rgb(*LANDC); cr.paint()
    if borders:
        cr.set_line_width(1.1); cr.set_source_rgba(0.26, 0.27, 0.26, 1)
        for a in STATES:
            p = v.pts(a); cr.move_to(*p[0])
            for q in p[1:]: cr.line_to(*q)
            cr.stroke()
        cr.set_dash([8, 6]); cr.set_line_width(1.4); cr.set_source_rgba(*PALE, 0.30)
        for a in COUNTRIES:
            p = v.pts(a); cr.move_to(*p[0])
            for q in p[1:]: cr.line_to(*q)
            cr.stroke()
        cr.set_dash([])
    for a in lakes:
        _poly(cr, v.pts(a)); cr.set_source_rgb(*WATER); cr.fill_preserve()
        cr.set_source_rgba(*PALE, 0.62); cr.set_line_width(1.5); cr.stroke()
    for a in isl:
        _poly(cr, v.pts(a)); cr.set_source_rgb(*LANDC); cr.fill_preserve()
        cr.set_source_rgba(*PALE, 0.45); cr.set_line_width(1.0); cr.stroke()
    # graticule, labelled at the edge like a chart
    if grat is None:
        grat = 5.0 if v.scale < 60 else 1.0 if v.scale < 300 else 0.25 if v.scale < 1200 else 0.1
    lat_lo = v.lat - (H / 2) / v.scale; lat_hi = v.lat + (H / 2) / v.scale
    lon_lo = v.lon - (W / 2) / v.kx; lon_hi = v.lon + (W / 2) / v.kx
    cr.set_source_rgba(*PALE, 0.13 * a_grat); cr.set_line_width(1)
    la = math.ceil(lat_lo / grat) * grat
    labs = []
    while la < lat_hi:
        y = v.xy(la, v.lon)[1]; cr.move_to(0, y); cr.line_to(W, y); labs.append(('lat', la, y)); la += grat
    lo = math.ceil(lon_lo / grat) * grat
    while lo < lon_hi:
        x = v.xy(v.lat, lo)[0]; cr.move_to(x, 0); cr.line_to(x, H); labs.append(('lon', lo, x)); lo += grat
    cr.stroke()
    for kind, val, p in labs:
        s = (_deg(val) + ('N' if kind == 'lat' else 'W')) if kind == 'lat' else (_deg(-val) + 'W')
        if kind == 'lat' and 120 < p < H - 120: mono(cr, s, 84, p - 6, 15, PALE, 'left', bold=False, tr=1, a_max=0.55 * a_grat)
        if kind == 'lon' and 160 < p < W - 160: mono(cr, s, p + 6, H - 84, 15, PALE, 'left', bold=False, tr=1, a_max=0.55 * a_grat)
    for name, (la_, lo_) in lake_labels:
        x, y = v.xy(la_, lo_)
        _font(cr, LIGHT, 30); _draw(cr, name, x, y, PALE, 0.7, 'center', tr=7, shadow=False)
    g = cairo.RadialGradient(W / 2, H / 2, 200, W / 2, H / 2, W * 0.78)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.42 + (1 - dim) * 0.4)
    cr.set_source(g); cr.paint()
    if dim < 1:
        cr.set_source_rgba(*NAVY, 1 - dim); cr.paint()


def _deg(x):
    d = int(math.floor(x + 1e-9)); m = int(round((x - d) * 60))
    if m == 60: d += 1; m = 0
    return '%d°' % d if m == 0 else '%d°%02d′' % (d, m)


def wreck_sym(cr, x, y, s=1.0, col=BRONZE, a=1.0, ring=False, dashed=True):
    """The nautical chart's wreck symbol: a line crossed by three short strokes, in a dotted ring if dangerous."""
    if a <= 0: return
    cr.set_source_rgba(*col, a); cr.set_line_width(3 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.move_to(x - 22 * s, y); cr.line_to(x + 22 * s, y)
    for dx in (-10, 0, 10):
        cr.move_to(x + dx * s, y - 9 * s); cr.line_to(x + dx * s, y + 9 * s)
    cr.stroke(); cr.set_line_cap(cairo.LINE_CAP_BUTT)
    if ring:
        cr.set_dash([3 * s, 5 * s] if dashed else []); cr.set_line_width(2 * s)
        cr.new_sub_path(); cr.arc(x, y, 34 * s, 0, 2 * math.pi); cr.stroke(); cr.set_dash([])


def area(cr, x, y, rx, ry, col=BRONZE, a=1.0, fill=0.14, dash=(10, 7), rot=0.0):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(rx, ry)
    cr.new_sub_path(); cr.arc(0, 0, 1, 0, 2 * math.pi); cr.restore()
    cr.set_source_rgba(*col, a * fill); cr.fill_preserve()
    cr.set_source_rgba(*col, a * 0.95); cr.set_line_width(2.5); cr.set_dash(list(dash) if dash else []); cr.stroke(); cr.set_dash([])


def town(cr, v, ll, name, t, start, align='left', col=WHITE, size=26, r=6, dy=9):
    a = ramp(t, start, 0.4)
    if a <= 0: return
    x, y = v.xy(*ll); dot(cr, x, y, r, col, a)
    mono(cr, name, x + (16 if align == 'left' else -16 if align == 'right' else 0), y + dy, size, col, align, t, start)


def label_box(cr, s, x, y, t, start, col=BRONZE, size=28, align='left', sub=None):
    """A short chart label on a dark backing, so it reads over any map."""
    a = ramp(t, start, 0.4)
    if a <= 0: return
    _font(cr, MONO, size, True); tr = size * 0.1
    w = _w(cr, s, tr)
    if sub:
        _font(cr, MONO, size * 0.75, False); w = max(w, _w(cr, sub, size * 0.075)); _font(cr, MONO, size, True)
    xl = x if align == 'left' else x - w / 2 if align == 'center' else x - w
    hh = size * (2.3 if sub else 1.4)
    cr.set_source_rgba(*NAVY, 0.78 * a); rrect(cr, xl - 16, y - size * 1.05, w + 32, hh, 6); cr.fill()
    _draw(cr, s, xl, y, col, a, 'left', tr=tr, shadow=False)
    if sub:
        _font(cr, MONO, size * 0.75, False); _draw(cr, sub, xl, y + size * 1.0, PALE, a, 'left', tr=size * 0.075, shadow=False)


def route(cr, v, lls, t, start, dur, col=BRONZE, a=1.0, width=4, dash=(14, 9), head_=18, ship=True):
    pts = [v.xy(*p) for p in lls]
    k = ease_in_out(ramp(t, start, dur))
    if k <= 0: return None
    arrow(cr, pts, col, a, width, head_ if k > 0.97 else 0.01, k, list(dash) if dash else None)
    return pts


def poly_ll(cr, v, lls):
    p = [v.xy(*q) for q in lls]
    cr.move_to(*p[0])
    for q in p[1:]: cr.line_to(*q)
    cr.close_path()


# ---------------------------------------------------------------- places (degrees; wreck positions are approximate)
PRESQUE = (45.357, -83.493)      # the Presque Isle lighthouse
ALPENA = (45.062, -83.432)
COLLIDE = (45.43, -83.40)        # a few miles north of the lighthouse (NOAA 2023); approximate
OHIO_AT = (45.43, -83.39)        # approximate: NOAA does not publish the positions
IRONTON_AT = (45.53, -83.29)     # approximate: downwind (north) of the collision, after more than an hour adrift
DULUTH, MARQUETTE, SOO = (46.78, -92.10), (46.54, -87.40), (46.50, -84.35)
MILWAUKEE, BUFFALO, OGDENSBURG = (43.04, -87.91), (42.88, -78.88), (44.69, -75.49)
MICH_ISLAND = (46.87, -90.48)
MOONLIGHT_AT = (46.87, -90.34)   # about seven miles east of Michigan Island
CLEVELAND = (41.50, -81.69)

# shipping lanes, roughly along the water
UP_LAKES = [(41.75, -81.9), (41.95, -82.9), (42.30, -83.08), (42.45, -82.75), (42.75, -82.47), (43.05, -82.42),
            (43.60, -82.30), (44.30, -82.40), (45.00, -82.95), (45.40, -83.30), (45.75, -83.55), (45.95, -83.85),
            (46.10, -83.95), (46.30, -84.10), (46.50, -84.35), (46.62, -84.75), (46.75, -85.60), (46.75, -86.70), MARQUETTE]
DOWN_LAKES = [DULUTH, (46.95, -91.30), (47.10, -90.20), (47.05, -88.80), (46.80, -86.80), (46.70, -85.40), (46.60, -84.75),
              (46.50, -84.35), (46.30, -84.10), (46.10, -83.95), (45.95, -83.85), (45.75, -83.55), (45.40, -83.30),
              (45.00, -82.95), (44.30, -82.40), (43.60, -82.30), (43.05, -82.42), (42.75, -82.47), (42.45, -82.75),
              (42.30, -83.08), (42.00, -82.80), (42.30, -81.20), (42.65, -80.10), (42.88, -79.25), (43.20, -79.20),
              (43.45, -78.40), (43.70, -77.20), (44.05, -76.40), (44.35, -75.90), OGDENSBURG]
RACE = [BUFFALO, (42.65, -80.10), (42.30, -81.20), (42.00, -82.80), (42.30, -83.08), (42.45, -82.75), (42.75, -82.47),
        (43.05, -82.42), (43.60, -82.30), (44.30, -82.40), (45.00, -82.95), (45.45, -83.40), (45.80, -84.30), (45.82, -84.75),
        (45.75, -85.40), (45.10, -86.70), (44.30, -87.20), (43.50, -87.60), MILWAUKEE]

# Thunder Bay National Marine Sanctuary, simplified: 2000 (Alpena County's waters, out to 83 degrees west) and
# 2014 (from Presque Isle County to Alcona County, out to the Canadian border). Land is drawn over the inland part.
SANCT_2000 = [(45.205, -83.75), (45.205, -83.00), (44.857, -83.00), (44.857, -83.60)]
SANCT_2014 = [(45.62, -84.10), (45.62, -82.62), (45.30, -82.45), (44.51, -82.32), (44.51, -83.60)]
SURVEY_2017 = [(45.36, -83.44), (45.50, -83.48), (45.53, -83.27), (45.39, -83.23)]     # about 100 square miles
BOX_2019 = [(45.47, -83.40), (45.56, -83.38), (45.57, -83.27), (45.48, -83.29)]
BOX_2019_BIG = [(45.47, -83.42), (45.58, -83.40), (45.59, -83.22), (45.48, -83.24)]
BOXV = View(45.51, -83.33, 2600)

HURON = View(44.75, -82.45, 262)
HURON_N = View(45.15, -83.0, 520)
PI = View(45.42, -83.42, 1500)
PI_WIDE = View(45.36, -83.45, 900)
SANCT = View(45.12, -83.12, 520)
UPPER = View(45.0, -84.4, 150)
ROUTE_E = View(44.85, -83.6, 128)
MICH = View(43.55, -86.9, 330)
APOSTLE = View(46.86, -90.62, 1150)
THREE = View(45.2, -84.3, 150)


def sea_glyph(cr, v, ll, s, t, start, col=BRONZE):
    a = ramp(t, start, 0.5)
    x, y = v.xy(*ll)
    wreck_sym(cr, x, y, s, col, a, ring=True)
    return x, y


# ---------------------------------------------------------------- drawn sonar pictures (not NOAA's data)
_SONAR = {}


def _bronze(v):
    """0..1 intensity -> the bronze colour map of a side-scan sonar display."""
    v = np.clip(v, 0, 1)[..., None]
    lo = np.array([0.02, 0.012, 0.004]); mid = np.array([0.55, 0.33, 0.12]); hi = np.array([1.0, 0.86, 0.60])
    return np.where(v < 0.55, lo + (mid - lo) * (v / 0.55), mid + (hi - mid) * ((v - 0.55) / 0.45))


def sonar_image(kind, w=1500, h=640):
    """A drawn side-scan sonar picture: the track down the middle (dark water column), the lake floor either side
    as speckled bronze, and on one side a wreck with its bright hull and the long dark acoustic shadows of its masts.
    kind: 'ohio' (two masts, pilothouse at the bow) or 'ironton' (three masts). Returns a cairo surface."""
    key = (kind, w, h)
    if key in _SONAR: return _SONAR[key]
    rng = np.random.default_rng(7 if kind == 'ohio' else 8)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    nad = w * 0.5
    r = np.abs(x - nad)                                    # slant range from the track
    lo = np.asarray(Image.fromarray((rng.random((h // 40 + 2, w // 40 + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    mid = np.asarray(Image.fromarray((rng.random((h // 9 + 2, w // 9 + 2)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    floor = 0.30 + 0.22 * lo + 0.10 * mid
    gain = np.clip((r - 60) / 140, 0, 1) * (1 - 0.35 * (r / nad))
    img = floor * gain
    img[r < 60] = 0.03
    # the wreck: right-hand channel, lying along the track direction (vertical in the picture)
    cx, cy = nad + 330, h * 0.5
    L = h * 0.62 if kind == 'ironton' else h * 0.66
    hw = 26
    yy = (y - cy) / (L / 2); xx = (x - cx) / hw
    hull = (np.abs(yy) < 1) & (np.abs(xx) < np.sqrt(np.clip(1 - yy ** 4, 0, 1)))
    img[hull] = 0.82 + 0.15 * rng.random(hull.sum())
    rim = (np.abs(yy) < 1.03) & (np.abs(xx) < 1.15 * np.sqrt(np.clip(1 - (yy / 1.03) ** 4, 0, 1))) & ~hull
    img[rim] = 0.98
    # acoustic shadow behind the hull (away from the track)
    sh = (np.abs(yy) < 0.96) & (x > cx + hw) & (x < cx + hw + 70 * np.sqrt(np.clip(1 - yy ** 4, 0, 1)))
    img[sh] = 0.05
    masts = [-0.55, 0.0, 0.5] if kind == 'ironton' else [-0.62, 0.55]
    for m in masts:
        my = cy + m * L / 2
        band = (np.abs(y - my) < 3.5) & (x > cx + hw) & (x < cx + hw + 330)
        img[band] = 0.03
        img[(np.abs(y - my) < 5) & (np.abs(x - cx) < 6)] = 1.0
    if kind == 'ohio':
        ph = (np.abs(y - (cy - 0.86 * L / 2)) < 16) & (np.abs(x - cx) < 18)
        img[ph] = 1.0
        img[(np.abs(y - (cy - 0.86 * L / 2)) < 14) & (x > cx + hw) & (x < cx + hw + 110)] = 0.04
    img = img * (0.75 + 0.5 * rng.random((h, w)))       # speckle
    img = np.clip(img, 0, 1)
    rgb = (_bronze(img) * 255).astype(np.uint8)
    im = Image.fromarray(rgb, 'RGB').filter(ImageFilter.GaussianBlur(0.8)).convert('RGBA')
    d = os.path.join(V10, 'build', 'bg'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, 'sonar-%s-%d.png' % (kind, os.getpid())); im.save(p)
    s = cairo.ImageSurface.create_from_png(p); os.remove(p)
    _SONAR[key] = s
    return s


def sonar_panel(cr, kind, t, start, x, y, w, h, reveal_dur=1.8):
    """Show a drawn sonar picture as it is recorded: lines appear from the top like a sonar's waterfall."""
    s = sonar_image(kind)
    k = ease_out(ramp(t, start, reveal_dur))
    if k <= 0: return
    cr.save()
    cr.rectangle(x, y, w, h * k); cr.clip()
    cr.translate(x, y); cr.scale(w / s.get_width(), h / s.get_height()); cr.set_source_surface(s, 0, 0); cr.paint()
    cr.restore()
    cr.set_source_rgba(*PALE, 0.5); cr.set_line_width(1.5); cr.rectangle(x, y, w, h); cr.stroke()
    if k < 1: line(cr, x, y + h * k, x + w, y + h * k, BRONZE, 0.9, 2)


# ---------------------------------------------------------------- a drawn point cloud of a schooner (not NOAA's)
def _cloud_points(n_hull=2600, seed=3):
    rng = np.random.default_rng(seed)
    pts, cls = [], []
    L, B, D = 190.0, 34.0, 13.0
    # hull surface: x along the ship, y across, z up; deck at z=0, keel at -D
    u = rng.uniform(-1, 1, n_hull); v = rng.uniform(0, 1, n_hull); side = rng.choice([-1, 1], n_hull)
    half = B / 2 * np.sqrt(np.clip(1 - np.abs(u) ** 3.2, 0, 1))
    yv = side * half * (1 - 0.55 * v ** 2); zv = -D * v
    pts.append(np.stack([u * L / 2, yv, zv], 1)); cls += [0] * n_hull
    nd = 900
    u = rng.uniform(-0.97, 0.97, nd); w_ = rng.uniform(-1, 1, nd)
    half = B / 2 * np.sqrt(np.clip(1 - np.abs(u) ** 3.2, 0, 1))
    pts.append(np.stack([u * L / 2, w_ * half, np.zeros(nd) + rng.normal(0, 0.3, nd)], 1)); cls += [1] * nd
    for mx, hm in ((52, 98), (0, 104), (-50, 94)):
        k = 160
        z = rng.uniform(0, hm, k)
        pts.append(np.stack([np.full(k, mx) + rng.normal(0, 0.4, k), rng.normal(0, 0.4, k), z], 1)); cls += [2] * k
    k = 70
    f = rng.uniform(0, 1, k)
    pts.append(np.stack([L / 2 + f * 32, rng.normal(0, 0.3, k), f * 9], 1)); cls += [2] * k
    for (ax, az), (bx, bz) in (((52, 98), (L / 2 + 32, 9)), ((52, 90), (0, 70)), ((0, 98), (-50, 70)), ((-50, 90), (-L / 2, 2))):
        k = 90; f = rng.uniform(0, 1, k)
        pts.append(np.stack([ax + (bx - ax) * f, rng.normal(0, 0.3, k), az + (bz - az) * f], 1)); cls += [3] * k
    # the lake floor round her
    k = 1400
    gx = rng.uniform(-150, 150, k); gy = rng.uniform(-80, 80, k)
    pts.append(np.stack([gx, gy, np.full(k, -D) + rng.normal(0, 0.6, k)], 1)); cls += [4] * k
    return np.concatenate(pts), np.array(cls)


_CLOUD = None


def point_cloud(cr, t, cx, cy, scale, yaw, a=1.0, reveal=1.0):
    """Draw the drawn point cloud of a three-masted schooner sitting upright on the floor, seen from above and aside."""
    global _CLOUD
    if _CLOUD is None: _CLOUD = _cloud_points()
    P, C = _CLOUD
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    x = P[:, 0] * cyaw - P[:, 1] * syaw; y = P[:, 0] * syaw + P[:, 1] * cyaw; z = P[:, 2]
    pitch = 0.42
    yy = y * math.cos(pitch) - z * math.sin(pitch); depth = y * math.sin(pitch) + z * math.cos(pitch)
    sx = cx + x * scale; sy = cy + yy * scale * 0.9 - z * scale * 0.55
    order = np.argsort(-depth)
    n_show = int(len(P) * reveal)
    rng = np.random.default_rng(5); vis = rng.random(len(P)) < reveal if reveal < 1 else np.ones(len(P), bool)
    for i in order:
        if not vis[i]: continue
        c = C[i]
        h = (z[i] + 13) / 117.0
        col = (0.55 + 0.45 * h, 0.40 + 0.5 * h, 0.22 + 0.55 * h) if c != 4 else (0.30, 0.24, 0.18)
        al = a * (0.85 if c in (2, 3) else 0.6 if c != 4 else 0.35)
        cr.set_source_rgba(*col, al); cr.rectangle(sx[i] - 1.4, sy[i] - 1.4, 2.8, 2.8); cr.fill()


# ---------------------------------------------------------------- little icons
def anchor_icon(cr, x, y, s, col=WHITE, a=1.0, lw=4):
    """An old stock anchor, ring at the top."""
    cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.new_sub_path(); cr.arc(x, y - 1.05 * s, 0.12 * s, 0, 2 * math.pi); cr.stroke()
    cr.move_to(x, y - 0.93 * s); cr.line_to(x, y + 0.85 * s); cr.stroke()
    cr.move_to(x - 0.45 * s, y - 0.72 * s); cr.line_to(x + 0.45 * s, y - 0.72 * s); cr.stroke()
    cr.move_to(x - 0.7 * s, y + 0.25 * s); cr.curve_to(x - 0.6 * s, y + 0.9 * s, x + 0.6 * s, y + 0.9 * s, x + 0.7 * s, y + 0.25 * s); cr.stroke()
    for sx in (-1, 1):
        cr.move_to(x + sx * 0.7 * s, y + 0.25 * s); cr.line_to(x + sx * 0.82 * s, y + 0.08 * s); cr.line_to(x + sx * 0.56 * s, y + 0.2 * s)
        cr.close_path(); cr.fill()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)


def anchor_points(s, n, seed=1):
    """Points lying on the anchor drawing (for mussels)."""
    rng = np.random.default_rng(seed); out = []
    while len(out) < n:
        k = rng.integers(0, 3)
        if k == 0: out.append((rng.normal(0, 0.04) * s, rng.uniform(-0.9, 0.85) * s))
        elif k == 1: out.append((rng.uniform(-0.45, 0.45) * s, -0.72 * s + rng.normal(0, 0.03) * s))
        else:
            f = rng.uniform(0, 1); px = (-0.7 + 1.4 * f) * s
            py = (0.25 + 0.65 * 4 * f * (1 - f) * 0.75) * s
            out.append((px, py + rng.normal(0, 0.03) * s))
    return out


def comment_button(cr, x, y, a, label='COMMENT'):
    bw, bh = 470, 112
    rrect(cr, x - bw / 2, y, bw, bh, 56); cr.set_source_rgba(*BRONZE, 0.96 * a); cr.fill()
    cr.set_source_rgba(*NAVY, a); cr.set_line_width(6)
    bx, by = x - bw / 2 + 74, y + bh / 2
    rrect(cr, bx - 26, by - 22, 52, 36, 9); cr.stroke()
    cr.move_to(bx - 10, by + 14); cr.line_to(bx - 15, by + 27); cr.line_to(bx + 3, by + 14); cr.stroke()
    _font(cr, MONO, 44, True); cr.set_source_rgba(*NAVY, a)
    cr.move_to(bx + 66, by + 15); cr.show_text(label)


def image_panel(cr, path, x, y, w, a=1.0, shadow=True, key=None):
    """An image file (JPEG/PNG) placed at x, y, w wide. Returns the drawn height."""
    k = key or path
    if k not in _SURF:
        im = Image.open(path).convert('RGB')
        d = os.path.join(V10, 'build', 'bg'); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, 'img-%s-%d.png' % (os.path.basename(path).split('.')[0], os.getpid())); im.save(p)
        _SURF[k] = cairo.ImageSurface.create_from_png(p); os.remove(p)
    s = _SURF[k]; sc = w / s.get_width(); h = s.get_height() * sc
    if a <= 0: return h
    if shadow:
        cr.set_source_rgba(0, 0, 0, 0.45 * a); rrect(cr, x + 10, y + 14, w, h, 6); cr.fill()
    cr.save(); cr.translate(x, y); cr.scale(sc, sc); cr.set_source_surface(s, 0, 0); cr.paint_with_alpha(a); cr.restore()
    return h
