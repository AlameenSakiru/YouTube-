"""Video 18 graphics: "the countdown newsreel".

Why Is There a German U-Boat in Lake Michigan? The film borrows the look of a silent film of 1917 to 1921: hand-lettered
cards on dark slate, white-ink drawings that breathe a little, real film of 1917, real photographs and newspaper pages.
Cold blue belongs to the U-boat, warm amber to the steamer. A small plate in the corner counts the days she has left.
  card      chapter card (put in by build.py between the chapters)
  pic       a picture: the owner's Flow pictures (ILLUSTRATION) and real photographs (PHOTO)
  film      real film of 1917 (FC-FC-4219, National Archives): always labelled "U-35, another U-boat"
  news      a newspaper page: camera a > b, highlights, a reading line
  map       the Atlantic, the coast, the lakes or Chicago, with her route drawn as it is told
  boat, two, six, seven, days, crowd, sonar, area, depth, quote, atlas, end     our own drawings (DRAWING)
Coastlines: Natural Earth and the US Census Bureau, both public domain (tools/gfx/video18_geo.py).
Every frame says what it is: PHOTO, REAL FILM, NEWSPAPER, ILLUSTRATION or DRAWING.   Spec: "kind; key=value; ...".
"""
import os, json, math, functools, re
import numpy as np
import cairo
import cv2

cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V18 = os.path.join(ROOT, 'video-18')
W, H, FPS = 1920, 1080, 30
G = {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


SLATE = hexc('#232B34'); DARK = hexc('#0C1014'); INK = hexc('#F3EEE2'); INK2 = hexc('#BDBBB1'); INK3 = hexc('#7F848A')
COLD = hexc('#86BCE4'); COLDD = hexc('#2C4D68'); WARM = hexc('#E0A862'); WARMD = hexc('#6A4726'); RED = hexc('#E2583E')
WATER = hexc('#18212B'); LAND = hexc('#353F49'); PAPER = hexc('#EFE8D8')
HAND, SERIF, SANS, DISP = 'Federo', 'Sorts Mill Goudy', 'Inter', 'Inter Display'


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def out(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)


def spec(desc):
    parts = [p.strip() for p in desc.split(';')]; kv = {}
    for p in parts[1:]:
        if '=' in p: k, v = p.split('=', 1); kv[k.strip()] = v.strip()
    return parts[0], kv


def fl(kv, k, d): return float(kv.get(k, d))


# ---------------------------------------------------------------- text
def font(cr, fam, size, bold=False, it=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_ITALIC if it else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)


def tw(cr, s, ls=0): return sum(cr.text_extents(c).x_advance for c in s) + ls * max(0, len(s) - 1) if ls else cr.text_extents(s).x_advance


def text(cr, s, x, y, ls=0):
    if not ls: cr.move_to(x, y); cr.show_text(s)
    else:
        for c in s: cr.move_to(x, y); cr.show_text(c); x += cr.text_extents(c).x_advance + ls
    cr.new_path()                                           # or the next circle would be joined to the end of the word


def ctext(cr, s, cx, y, ls=0): text(cr, s, cx - tw(cr, s, ls) / 2, y, ls)
def rtext(cr, s, rx, y, ls=0): text(cr, s, rx - tw(cr, s, ls), y, ls)


def wrap(cr, s, width):
    o, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if tw(cr, t) > width and line: o.append(line); line = w
        else: line = t
    if line: o.append(line)
    return o


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); cr.close_path()


def lab(cr, s, x, y, size=28, a=1.0, c=INK, al='l', bold=True, ls=0, fam=SANS):
    font(cr, fam, size, bold); cr.set_source_rgba(*c, a); {'l': text, 'c': ctext, 'r': rtext}[al](cr, s, x, y, ls)


def hand(cr, s, x, y, size, a=1.0, c=INK, al='l'):
    """The lettering of the cards: drawn twice, a hair apart, so it looks inked and not printed."""
    font(cr, HAND, size); x -= {'l': 0, 'c': tw(cr, s) / 2, 'r': tw(cr, s)}[al]
    cr.set_source_rgba(*c, 0.45 * a); text(cr, s, x + size * 0.007, y + size * 0.004); cr.set_source_rgba(*c, a); text(cr, s, x, y)


# ---------------------------------------------------------------- the slate, and frames
@functools.lru_cache(None)
def slate_tex():
    r = np.random.default_rng(18); h, w = 1200, 2080; g = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
    n = g(r.normal(0, 1, (h, w)).astype(np.float32), 1.0); m = cv2.resize(g(r.normal(0, 1, (h // 8, w // 8)).astype(np.float32), 7), (w, h), interpolation=cv2.INTER_CUBIC)
    s = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=46, sigmaY=1.3)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = np.clip(1.10 - 0.42 * (((x - w * .46) / (w * .62)) ** 2 + ((y - h * .42) / (h * .72)) ** 2), 0.55, 1.10)
    a = (np.array(SLATE, np.float32) * 255)[None, None] * v[..., None] + (n / n.std() * 1.5 + m / m.std() * 2.2 + s / s.std() * 1.5)[..., None]
    return np.clip(a, 0, 255).astype(np.uint8)


def blit(cr, rgb):
    b = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGRA); cr.set_source_surface(cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0], b.shape[1] * 4), 0, 0); cr.paint()


def ground(cr, t=0.0, dx=0.0, flick=True):
    T = slate_tex(); x = int(80 + dx) % 160; k = 1 + (0.010 * math.sin(t * 31) + 0.008 * math.sin(t * 53 + 1) if flick else 0)
    blit(cr, cv2.convertScaleAbs(T[60:60 + H, x:x + W], alpha=k))


def dust(cr, t, a=1.0):
    """A few specks and one thin scratch, gone after a few frames, as on an old print."""
    f = int(t * 12); r = np.random.default_rng(1800 + f)
    for _ in range(int(r.integers(0, 4))):
        cr.set_source_rgba(*INK, float(r.uniform(.10, .32)) * a); cr.arc(float(r.uniform(40, W - 40)), float(r.uniform(40, H - 40)), float(r.uniform(1.2, 4.2)), 0, 7); cr.fill()
    if r.random() < .10: x = float(r.uniform(200, W - 200)); cr.set_source_rgba(*INK, .10 * a); cr.set_line_width(1.5); cr.move_to(x, 0); cr.line_to(x + 6, H); cr.stroke()


def tag(cr, kind, line='', a=1.0):
    if a <= 0 or not kind: return
    x, y = 56, H - 52; font(cr, SANS, 17, True); kw = tw(cr, kind, 1.6); font(cr, SANS, 18); lw = tw(cr, line, 0.2) if line else 0
    cr.set_source_rgba(*DARK, 0.80 * a); rrect(cr, x - 14, y - 26, kw + lw + (58 if line else 36), 40, 5); cr.fill()
    cr.set_source_rgba(*(WARM if kind == 'ILLUSTRATION' else INK2 if kind == 'DRAWING' else COLD), a); font(cr, SANS, 17, True); text(cr, kind, x + 4, y + 1, 1.6)
    if line: cr.set_source_rgba(*INK2, a); font(cr, SANS, 18); text(cr, line, x + kw + 26, y + 1, 0.2)


# ---------------------------------------------------------------- white ink
def boil(t): return int(t * 6) % 3


@functools.lru_cache(4096)
def _jit(n, seed, amp):
    r = np.random.default_rng(seed); q = r.normal(0, amp, (n + 8, 2)); k = np.hanning(7)[1:-1]; k /= k.sum()
    return np.c_[np.convolve(q[:, 0], k, 'same'), np.convolve(q[:, 1], k, 'same')][4:4 + n] * 2.0


def ink(cr, pts, lw=4, c=INK, a=1.0, t=0.0, seed=1, amp=1.0, close=False, fill=None, f=1.0, step=26):
    """A hand-drawn line: the points are walked in small steps and shaken a little; three drawings take turns, six times a second."""
    P = np.asarray(pts, float)
    if close: P = np.vstack([P, P[:1]])
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] <= 0 or a <= 0: return
    u = np.unique(np.r_[np.arange(0, d[-1], step), d]); q = np.c_[np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])] + _jit(len(u), seed * 7 + boil(t), amp)
    if close: q[-1] = q[0]
    if fill: cr.set_source_rgba(*fill); cr.move_to(*q[0]); [cr.line_to(*x) for x in q[1:]]; cr.close_path(); cr.fill()
    if lw <= 0: return
    m = len(q) if f >= 1 else max(1, int(len(q) * f)); cr.set_source_rgba(*c, a); cr.set_line_width(lw); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(*q[0]); [cr.line_to(*x) for x in q[1:m]]; cr.stroke()


def curve(pts, n=14):
    """Catmull-Rom through the points."""
    P = np.asarray(pts, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False): o.append(.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    return np.vstack(o + [P[-1]])


def sea(cr, x0, x1, y, t, n=3, a=1.0, c=INK, gap=30, lw=3.4, seed=70):
    """Short brush strokes for water, as on the cards of 1917."""
    r = np.random.default_rng(seed)
    for k in range(n):
        x = x0 + r.uniform(0, 90); yy = y + k * gap
        while x < x1:
            L = r.uniform(60, 230) * (1 + .25 * k); s = 5 + 2 * k; ph = t * .8 + x * .01
            if r.random() < .78 and x + L < x1 + 40: ink(cr, curve([(x, yy + 2 * math.sin(ph)), (x + L * .3, yy - s + 2 * math.sin(ph + 1)), (x + L * .62, yy + s * .4), (x + L, yy - 2)], 6), lw * (1 - .12 * k), c, a * (.85 - .18 * k), t, int(x + 31 * k), .8)
            x += L + r.uniform(24, 120)


# ---------------------------------------------------------------- ships in white ink. x, y = bow at the waterline; L = length in pixels; dir = 1: bow to the left
def _m(x, y, L, dir): return lambda P: [(x + (u if dir > 0 else 1 - u) * L, y - v * L) for u, v in P]


UB_HULL = [(0.004, .050), (0.0, .012), (.012, -.020), (.06, -.036), (.30, -.040), (.72, -.038), (.90, -.026), (.965, -.010), (1.0, .010), (.985, .018), (.80, .028), (.565, .031), (.555, .044), (.40, .048), (.20, .050)]
UB_TOWER = [(.452, .044), (.456, .108), (.468, .112), (.520, .112), (.532, .104), (.540, .040)]


def uboat(cr, x, y, L, t=0, a=1.0, dir=1, c=INK, body=None, lw=None, parts=('gun', 'scope', 'rail', 'num'), number='97', wl=True, wet=False):
    m = _m(x, y, L, dir); lw = lw or max(2.2, L * .0042); b = body or (*COLDD, .92 * a); amp = min(1.0, L / 900)
    if 'scope' in parts:
        for u, h in ((.486, .190), (.506, .176)): ink(cr, m([(u, .11), (u, h)]), lw * 1.5, c, a, t, 5, amp)
        ink(cr, m([(.486, .190), (.478, .190)]), lw * 1.5, c, a, t, 6, amp)
    ink(cr, m(UB_TOWER), lw, c, a, t, 3, amp, True, b); ink(cr, m(UB_HULL), lw, c, a, t, 2, amp, True, b)
    ink(cr, m(curve([(.10, -.004), (.30, .010), (.60, .010), (.86, -.006)], 6)), lw * .7, c, a * .75, t, 4, amp)            # the long tank along her side
    ink(cr, m([(.05, .036), (.40, .034)]), lw * .5, c, a * .55, t, 9, amp)
    if 'gun' in parts: ink(cr, m([(.405, .048), (.409, .074), (.421, .074), (.427, .048)]), lw * .9, c, a, t, 7, amp, True, b); ink(cr, m([(.415, .070), (.345, .080)]), lw * 1.6, c, a, t, 8, amp)
    if 'rail' in parts:
        ink(cr, m([(.505, .112), (.505, .136), (.552, .134), (.552, .10)]), lw * .55, c, a * .9, t, 10, amp); ink(cr, m([(.505, .124), (.552, .122)]), lw * .5, c, a * .8, t, 11, amp)
        ink(cr, m([(.01, .052), (.47, .140)]), lw * .4, c, a * .55, t, 12, amp * .4); ink(cr, m([(.53, .126), (.985, .020)]), lw * .4, c, a * .55, t, 13, amp * .4)
    ink(cr, m([(.962, -.012), (.975, -.044), (.996, -.040), (.992, .002)]), lw * .8, c, a, t, 14, amp, True, b)
    if 'num' in parts and number and L > 420: font(cr, SANS, L * .034, True); cr.set_source_rgba(*c, a); ctext(cr, number, *m([(.494, .068)])[0])
    if wl: ink(cr, m([(-.03, 0), (1.03, 0)]), lw * .5, c, a * .0, t, 15, amp)


ST_HULL = [(0.0, .118), (.012, .030), (.03, -.040), (.06, -.052), (.94, -.052), (.985, -.030), (1.0, .040), (1.004, .100), (.86, .078), (.55, .066), (.24, .074)]


def _stacks(cr, m, t, a, c, b, lw, amp, base, top, x0=.455, dx=.070, w=.033):
    for k in range(2):
        u = x0 + k * dx; ink(cr, m([(u, base), (u + .004, top), (u + w + .004, top), (u + w, base)]), lw, c, a, t, 40 + k, amp, True, b); ink(cr, m([(u + .003, top - .022), (u + w + .004, top - .022)]), lw * .8, c, a * .8, t, 42 + k, amp)


def smoke(cr, x, y, s, t, a=1.0, c=INK2, seed=3, lw=3):
    for k in range(4):
        u = (t * .22 + k / 4) % 1; r = s * (.18 + .55 * u); cx = x + s * 1.9 * u + 6 * math.sin(k + t); cy = y - s * .95 * u; q = [(cx + r * math.cos(v) * (1 + .18 * math.sin(3 * v + k)), cy + .72 * r * math.sin(v)) for v in np.linspace(.4, 5.6, 16)]
        ink(cr, q, lw * (1 - .4 * u), c, a * .8 * math.sin(math.pi * min(1, u + .08)), t, seed + k, .9)


def steamer(cr, x, y, L, t=0, a=1.0, dir=1, c=INK, body=None, lw=None, smk=True):
    """The Eastland as an excursion steamer: dark hull, light upper decks, two funnels close together."""
    m = _m(x, y, L, dir); lw = lw or max(2.2, L * .0038); b = body or (*WARMD, .95 * a); hi = (*INK, .16 * a); amp = min(1.0, L / 900)
    for u, h in ((.20, .330), (.80, .300)): ink(cr, m([(u, .10), (u - .006, h)]), lw * .9, c, a, t, 21, amp)
    ink(cr, m([(.194, .33), (.02, .12)]), lw * .35, c, a * .5, t, 22, .3); ink(cr, m([(.794, .30), (.99, .10)]), lw * .35, c, a * .5, t, 23, .3)
    _stacks(cr, m, t, a, c, b, lw, amp, .15, .272); ink(cr, m([(.10, .076), (.115, .114), (.93, .112), (.95, .080)]), lw * .8, c, a, t, 24, amp, True, hi); ink(cr, m([(.15, .114), (.16, .150), (.87, .148), (.885, .112)]), lw * .8, c, a, t, 25, amp, True, hi)
    ink(cr, m([(.165, .150), (.170, .188), (.245, .188), (.250, .150)]), lw * .8, c, a, t, 26, amp, True, hi)
    ink(cr, m(ST_HULL), lw, c, a, t, 20, amp, True, b)
    for k in range(20): u = .135 + k * .039; ink(cr, m([(u, .086), (u, .104)]), lw * .55, c, a * .75, t, 60 + k, amp * .5); ink(cr, m([(u + .03, .121), (u + .03, .140)]), lw * .5, c, a * .6, t, 90 + k, amp * .5) if k < 18 else None
    if smk: q = m([(.50, .285)])[0]; smoke(cr, q[0], q[1], L * .085 * 1, t, a)


def gunboat(cr, x, y, L, t=0, a=1.0, dir=1, c=INK, body=None, lw=None, smk=True, gun=True):
    """The same ship cut down: USS Wilmette, grey, guns fore and aft."""
    m = _m(x, y, L, dir); lw = lw or max(2.2, L * .0038); b = body or (*hexc('#55616B'), .95 * a); amp = min(1.0, L / 900)
    for u, h in ((.215, .330), (.775, .300)): ink(cr, m([(u, .09), (u - .004, h)]), lw * .9, c, a, t, 31, amp)
    _stacks(cr, m, t, a, c, b, lw, amp, .10, .232); ink(cr, m([(.255, .078), (.262, .136), (.375, .136), (.382, .078)]), lw * .8, c, a, t, 34, amp, True, b); ink(cr, m([(.262, .136), (.262, .160), (.352, .160), (.352, .136)]), lw * .6, c, a, t, 35, amp)
    ink(cr, m([(.61, .070), (.615, .106), (.72, .106), (.725, .072)]), lw * .8, c, a, t, 36, amp, True, b); ink(cr, m(ST_HULL), lw, c, a, t, 30, amp, True, b)
    for k in range(17):
        q = m([(.11 + k * .047, .030)])[0]; cr.set_source_rgba(*c, a * .8); cr.set_line_width(lw * .6); cr.new_sub_path(); cr.arc(*q, max(1.6, L * .0052), 0, 7); cr.stroke()
    if gun:
        for u, d in ((.115, -1), (.885, 1)): ink(cr, m([(u - .012, .090), (u - .008, .114), (u + .010, .114), (u + .014, .090)]), lw * .9, c, a, t, 37, amp, True, b); ink(cr, m([(u, .110), (u + d * .062, .122)]), lw * 1.7, c, a, t, 38, amp)
    if smk: q = m([(.50, .245)])[0]; smoke(cr, q[0], q[1], L * .080, t, a)


def freighter(cr, x, y, L, t=0, a=1.0, dir=1, c=INK, body=None, lw=None, seed=0):
    m = _m(x, y, L, dir); lw = lw or max(1.8, L * .009); b = body or (*hexc('#3A444E'), .95 * a); amp = .6
    ink(cr, m([(.24, .07), (.236, .30)]), lw * .8, c, a, t, 51 + seed, amp); ink(cr, m([(.78, .07), (.776, .28)]), lw * .8, c, a, t, 52 + seed, amp)
    ink(cr, m([(.50, .12), (.503, .245), (.555, .245), (.552, .12)]), lw, c, a, t, 53 + seed, amp, True, b); ink(cr, m([(.40, .06), (.405, .140), (.63, .140), (.635, .06)]), lw, c, a, t, 54 + seed, amp, True, b)
    ink(cr, m([(0, .115), (.02, -.045), (.96, -.045), (1.0, .02), (1.005, .100), (.90, .070), (.12, .070)]), lw, c, a, t, 50 + seed, amp, True, b)


# ---------------------------------------------------------------- pictures, real photographs, real film
_IMG = {}


def load(path):
    if path not in _IMG:
        im = cv2.imread(os.path.join(ROOT, path), cv2.IMREAD_COLOR)
        if im is None: raise SystemExit('no picture: ' + path)
        if len(_IMG) > 6: _IMG.pop(next(iter(_IMG)))
        _IMG[path] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return _IMG[path]


def tone(im, k):
    """cold / warm: a black-and-white picture in the colour of its ship; none: as it is."""
    if k not in ('cold', 'warm', 'grey'): return im
    g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY); u = np.arange(256, dtype=np.float32) / 255; s = {'cold': (.90, .985, 1.06), 'warm': (1.06, .975, .84), 'grey': (1.0, .99, .97)}[k]
    return cv2.LUT(cv2.merge([g, g, g]), np.dstack([np.clip(255 * (u ** (1 / x if x else 1)) * (.97 + .03 * x), 0, 255) for x in s]).astype(np.uint8).reshape(256, 1, 3))


def kenburns(im, t, d, z0, z1, fx0, fy0, fx1=None, fy1=None):
    f = ease(t / d) * .5 + (t / d) * .5 if d > 0 else 0; z = z0 * (z1 / z0) ** f; ih, iw = im.shape[:2]; s = max(W / iw, H / ih) * z; fx1 = fx0 if fx1 is None else fx1; fy1 = fy0 if fy1 is None else fy1
    cw, ch = W / s, H / s; cx = min(max((fx0 + (fx1 - fx0) * f) * iw, cw / 2), iw - cw / 2); cy = min(max((fy0 + (fy1 - fy0) * f) * ih, ch / 2), ih - ch / 2)
    if s < .5: h = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA) if (id(im), 'h') not in _HALF else _HALF[(id(im), 'h')]; _HALF[(id(im), 'h')] = h; im = h; s *= 2; cx /= 2; cy /= 2; cw /= 2; ch /= 2; cw, ch = W / s, H / s
    M = np.array([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]], np.float64)
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


_HALF = {}


@functools.lru_cache(None)
def vign():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((x - W / 2) / (W * .62)) ** 2 + ((y - H / 2) / (H * .68)) ** 2); v = np.clip(1.0 - .30 * np.clip(r - .52, 0, 1) ** 1.4, .5, 1)
    return cv2.merge([(v * 255).astype(np.uint8)] * 3)


def paint(cr, fr): blit(cr, cv2.multiply(fr, vign(), scale=1 / 255))


def missing(cr, name):
    cr.set_source_rgb(.26, .29, .32); cr.paint(); font(cr, DISP, 80, True); cr.set_source_rgba(1, 1, 1, .8); ctext(cr, 'FLOW PICTURE ' + name, W / 2, H / 2)


def pic(cr, t, d, kv):
    p = kv['file']
    if not os.path.exists(os.path.join(ROOT, p)): missing(cr, os.path.basename(p)[:3])
    else:
        key = p + '|' + kv.get('tone', '') + '|' + kv.get('crop', '')
        if key not in _TON:
            im = load(p)
            if kv.get('crop'): a, b, c, e = [float(x) for x in kv['crop'].split(',')]; h, w = im.shape[:2]; im = im[int(b * h):int(e * h), int(a * w):int(c * w)].copy()
            if len(_TON) > 5: k0 = next(iter(_TON)); _HALF.pop((id(_TON[k0]), 'h'), None); _TON.pop(k0)
            _TON[key] = tone(im, kv.get('tone'))
        im = _TON[key]; z0, z1 = [float(v) for v in kv.get('z', '1.02>1.10').split('>')]
        paint(cr, kenburns(im, t, d, z0, z1, fl(kv, 'fx', .5), fl(kv, 'fy', .5), fl(kv, 'fx1', fl(kv, 'fx', .5)), fl(kv, 'fy1', fl(kv, 'fy', .5))))
    if kv.get('ring'):                                      # a hand-drawn ring: x, y, rx, ry in frame fractions @ time
        q, _, a = kv['ring'].partition('@'); x, y, rx, ry = [float(v) for v in q.split(',')]; f = ease(seg(t, float(a or .8), float(a or .8) + .7)); n = 60
        if f > 0: ink(cr, [(x * W + rx * W * math.cos(u) * (1 + .02 * math.sin(3 * u)), y * H + ry * H * math.sin(u)) for u in np.linspace(-2.2, 4.3, n)], 7, COLD, 1, t, 77, 1.2, f=f)
    tag(cr, kv.get('kind', 'ILLUSTRATION'), kv.get('line', ''), ease(seg(t, .2, .7)))


_TON = {}
_CAP = {}
_LUT = {}


def film(cr, t, d, kv):
    """Real film of 1917. in = second in the clip file; the clips are cut and cleaned beforehand (video-18/film/*.mp4, 30 fps)."""
    p = os.path.join(V18, 'film', kv['clip'] + '.mp4'); n = int((fl(kv, 'in', 0) + t * fl(kv, 'sp', 1.0)) * FPS); c = _CAP.get(p)
    if c is None: _CAP.clear(); c = _CAP[p] = [cv2.VideoCapture(p), -1, None]; c.append(int(c[0].get(cv2.CAP_PROP_FRAME_COUNT)))
    n = min(max(0, n), c[3] - 1)
    if n != c[1]:
        if not c[1] < n <= c[1] + 4: c[0].set(cv2.CAP_PROP_POS_FRAMES, n); c[1] = n - 1
        while c[1] < n: ok, f = c[0].read(); c[1] += 1; c[2] = f if ok else c[2]
    # every frame gets the same blacks and whites (the old print flickers and fades), then a cool tone
    k = (p, kv.get('in')); g = cv2.cvtColor(c[2], cv2.COLOR_BGR2GRAY); q = np.percentile(g[60:-60:4, 60:-60:4], (1, 50, 99)); st = _LUT.get(k)
    if st is None or st[0] != n: _LUT[k] = st = (n, q if st is None or abs(n - st[0]) > 6 else .3 * st[1] + .7 * q)
    lo, md, hi = st[1]; u = np.clip((np.arange(256, dtype=np.float32) - lo) / max(40, hi - lo), 0, 1); m = min(.92, max(.35, (md - lo) / max(40, hi - lo))); u = u ** max(1.0, min(1.9, math.log(.70) / math.log(m))) * .90 + .03
    fr = cv2.LUT(cv2.merge([g, g, g]), np.dstack([np.clip(255 * u * x, 0, 255) for x in (.93, .985, 1.03)]).astype(np.uint8).reshape(256, 1, 3))
    z0, z1 = [float(v) for v in kv.get('z', '1.0>1.04').split('>')]; paint(cr, kenburns(fr, t, d, z0, z1, fl(kv, 'fx', .5), fl(kv, 'fy', .5)))
    dust(cr, t, .8); tag(cr, 'REAL FILM', kv.get('line', '1917. U-35, another U-boat. National Archives'), ease(seg(t, .2, .7)))


# ---------------------------------------------------------------- a newspaper page on the slate
@functools.lru_cache(maxsize=8)
def page_levels(name):
    im = cv2.cvtColor(cv2.imread(os.path.join(V18, 'papers', name + '.jpg')), cv2.COLOR_BGR2RGB); lv = [im]
    for _ in range(3): lv.append(cv2.resize(lv[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return lv


def news(cr, t, d, kv):
    """a, b = x, y, width of the view in page fractions, at the start and at m1; hl = under|box|ring: x0,y0,x1,y1 @ time."""
    lv = page_levels(kv['p']); ph, pw = lv[0].shape[:2]; a = [float(x) for x in kv['a'].split(',')]; b = [float(x) for x in kv.get('b', kv['a']).split(',')]
    f = seg(t, fl(kv, 'm0', 0), fl(kv, 'm1', d)); f = ease(f) * .75 + f * .25; w = a[2] * (b[2] / a[2]) ** f; g = (a[2] - w) / (a[2] - b[2]) if abs(a[2] - b[2]) > 1e-3 else f; cx, cy = a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g
    s = W / (w * pw); r = math.radians(fl(kv, 'r', -.7)); k = 0; q = s
    while q < .72 and k < 3: k += 1; q *= 2
    A = lambda z: np.array([[z * math.cos(r), -z * math.sin(r), W / 2 - z * (cx * pw * (s / z)) * math.cos(r) + z * (cy * ph * (s / z)) * math.sin(r)], [z * math.sin(r), z * math.cos(r), H / 2 - z * (cx * pw * (s / z)) * math.sin(r) - z * (cy * ph * (s / z)) * math.cos(r)]])
    M = A(s); T = slate_tex()[60:60 + H, 80:80 + W]; Mq = M.copy(); Mq[:, :2] *= 2 ** k; pg = lv[k]; fr = T.copy(); c = np.array([[0, 0], [pw, 0], [pw, ph], [0, ph]], float) @ M[:, :2].T + M[:, 2]
    sh = np.zeros((H // 4, W // 4), np.uint8); cv2.fillPoly(sh, [np.round((c + [14, 18]) / 4).astype(np.int32)], 150, cv2.LINE_AA); sh = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 5), (W, H)); fr = cv2.multiply(fr, cv2.merge([255 - sh] * 3), scale=1 / 255)
    cv2.warpAffine(pg, Mq, (W, H), fr, flags=cv2.INTER_CUBIC if q > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT); paint(cr, fr)
    P = lambda x, y: tuple(M @ [x * pw, y * ph, 1])
    for h in [x for x in kv.get('hl', '').split('|') if x]:
        knd, rest = h.split(':', 1); v, _, t0 = rest.partition('@'); v = [float(x) for x in v.split(',')]; t0 = float(t0 or .8); e = ease(seg(t, t0, t0 + .7))
        if e <= 0: continue
        if knd == 'under': ink(cr, [P(v[0], v[1]), P(v[2], v[3])], 7, RED, .95, t, 81, 1.4, f=e)
        if knd == 'box':
            q0, q1, q2, q3 = P(v[0], v[1]), P(v[0] + (v[2] - v[0]) * e, v[1]), P(v[0] + (v[2] - v[0]) * e, v[3]), P(v[0], v[3]); cr.set_operator(cairo.OPERATOR_MULTIPLY); cr.set_source_rgba(1.0, .86, .45, .85); cr.move_to(*q0); [cr.line_to(*z) for z in (q1, q2, q3)]; cr.close_path(); cr.fill(); cr.set_operator(cairo.OPERATOR_OVER)
        if knd == 'ring': (x0, y0), (x1, y1) = P(v[0], v[1]), P(v[2], v[3]); ink(cr, [((x0 + x1) / 2 + (x1 - x0) / 2 * math.cos(u), (y0 + y1) / 2 + (y1 - y0) / 2 * math.sin(u)) for u in np.linspace(-2.2, 4.3, 60)], 7, RED, .95, t, 82, 1.4, f=e)
    if kv.get('read'): strip(cr, kv['read'], ease(seg(t, fl(kv, 'rat', .9), fl(kv, 'rat', .9) + .5)), kv.get('who', ''), fl(kv, 'rs', 50), kv.get('ry'))
    tag(cr, 'NEWSPAPER', kv.get('line', ''), ease(seg(t, .2, .7)))


def strip(cr, s, a, who='', size=50, y=None, width=1420):
    """A reading line: the words of the page in clear type, on a dark plate with white ink rules, like a card."""
    if a <= 0: return
    font(cr, SERIF, size); L = wrap(cr, s, width); lh = size * 1.22; h = len(L) * lh + (84 if who else 58); w = max(max(tw(cr, x) for x in L) + 130, 520); x = (W - w) / 2; y = float(y) if y else H - 116 - h; y += (1 - a) * 16
    cr.set_source_rgba(*DARK, .93 * a); rrect(cr, x, y, w, h, 4); cr.fill(); cr.set_source_rgba(*INK, .55 * a); cr.set_line_width(2); rrect(cr, x + 9, y + 9, w - 18, h - 18, 2); cr.stroke(); cr.set_source_rgba(*INK, a)
    for i, l in enumerate(L): ctext(cr, l, W / 2, y + 34 + (i + .74) * lh)
    if who: lab(cr, who.upper(), W / 2, y + h - 24, 18, a, COLD, 'c', ls=2)


# ---------------------------------------------------------------- the plate that counts her days
def plate(cr, x, y, left, date, a=1.0, roll=0.0, c=COLD, head='DAYS LEFT', prev=None, s=1.0):
    """A small dark plate: DAYS LEFT, the number on flaps, the date. roll: 0..1 while the number turns over."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, s); w, h = 236, 176; cr.set_source_rgba(*DARK, .86 * a); rrect(cr, 0, 0, w, h, 6); cr.fill(); cr.set_source_rgba(*INK, .30 * a); cr.set_line_width(1.6); rrect(cr, 6, 6, w - 12, h - 12, 3); cr.stroke()
    lab(cr, head, w / 2, 36, 17, a, c, 'c', ls=2.4); S = str(left).rjust(3)[-3:]; P = str(prev if prev is not None else left).rjust(3)[-3:]
    for i in range(3):
        x0 = 27 + i * 62; cr.set_source_rgba(*hexc('#1D252D'), a); rrect(cr, x0, 48, 58, 82, 4); cr.fill(); cr.save(); rrect(cr, x0, 48, 58, 82, 4); cr.clip(); font(cr, DISP, 72, True); ch = S[i]
        if P[i] != S[i] and roll < 1:
            q = ease(min(1, roll * 1.6 - i * .12)); dy = 86 * q; cr.set_source_rgba(*INK, a); ctext(cr, P[i], x0 + 29, 115 + dy) if P[i] != ' ' else None; ctext(cr, ch, x0 + 29, 115 - 86 + dy) if ch != ' ' else None
        elif ch != ' ': cr.set_source_rgba(*INK, a); ctext(cr, ch, x0 + 29, 115)
        cr.set_source_rgba(*DARK, .8 * a); cr.rectangle(x0, 88, 58, 2); cr.fill(); cr.restore()
    lab(cr, date, w / 2, 157, 19, a, INK2, 'c', ls=.6); cr.restore()


# ---------------------------------------------------------------- maps: white ink on slate
@functools.lru_cache(None)
def geo():
    z = np.load(os.path.join(V18, 'geo.npz')); o = {}
    for k in ('lake', 'sea'): i = np.r_[0, np.cumsum(z[k + '_n'])]; o[k] = [z[k + '_xy'][i[j]:i[j + 1]] for j in range(len(i) - 1)]
    o['isle'] = list(z['lake_isle']); return o


VIEWS = {'usa': (-94, 41.5, 66, 0), 'england': (.6, 52.3, 15, 0), 'shore': (-87.35, 42.05, 2.7, 0), 'out': (-73.5, 45.2, 32, 0), 'atlantic': (-35, 47.0, 86, 0), 'coast': (-68.5, 44.0, 24, 0), 'lakes': (-83.6, 45.0, 20.4, 0), 'east': (-75.2, 44.6, 13, 0), 'michigan': (-85.9, 43.95, 12.6, 0), 'chicago': (-87.25, 42.05, 3.4, 0)}     # lon, lat, degrees of longitude across the frame


class View:
    def __init__(s, lon, lat, span): s.k = W / math.radians(span); s.x0 = math.radians(lon); s.y0 = s.my(lat)
    @staticmethod
    def my(lat): return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    def __call__(s, lon, lat): return (W / 2 + (math.radians(lon) - s.x0) * s.k, H / 2 - (s.my(lat) - s.y0) * s.k)
    def arr(s, q): r = np.radians(q.astype(float)); return np.c_[W / 2 + (r[:, 0] - s.x0) * s.k, H / 2 - (np.log(np.tan(np.pi / 4 + r[:, 1] / 2)) - s.y0) * s.k]


def view_at(kv, t, d):
    a = VIEWS[kv.get('v', 'lakes')]; b = VIEWS[kv['v2']] if kv.get('v2') else None; f = ease(seg(t, fl(kv, 'z0', 0), fl(kv, 'z1', d))) if b else 0; dr = 1 - .035 * (t / max(d, .1))
    if not b: return View(a[0], a[1], a[2] * dr)
    w = a[2] * (b[2] / a[2]) ** f; g = (a[2] - w) / (a[2] - b[2]) if a[2] != b[2] else f; return View(a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, w * dr)


def coast(cr, V, t, a=1.0, lakes=True, sea_=True):
    g = geo(); R = []
    if sea_:
        for q in g['sea']: R.append((V.arr(q), LAND))
    if lakes:
        for q, i in zip(g['lake'], g['isle']): R.append((V.arr(q), LAND if i else WATER))
    for P, col in R:
        if P[:, 0].max() < -60 or P[:, 0].min() > W + 60 or P[:, 1].max() < -60 or P[:, 1].min() > H + 60: continue
        cr.move_to(*P[0]); [cr.line_to(*x) for x in P[1:]]; cr.close_path(); cr.set_source_rgba(*col, a); cr.fill_preserve(); cr.set_source_rgba(*INK, .62 * a); cr.set_line_width(2.2); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()


# her journey. Routes are drawn by hand between known ports: approximate, and labelled so.
WAY = {
    'harwich': (1.30, 51.94), 'newyork': (-74.02, 40.69), 'halifax': (-63.55, 44.63), 'quebec': (-71.20, 46.82), 'montreal': (-73.53, 45.50), 'kingston': (-76.45, 44.20), 'detroit': (-83.03, 42.325), 'harborbeach': (-82.62, 43.85),
    'mackinac': (-84.73, 45.83), 'milwaukee': (-87.86, 43.03), 'racine': (-87.75, 42.73), 'chicago': (-87.58, 41.89), 'station': (-87.80, 42.31), 'park': (-87.60, 41.875), 'branch': (-87.68, 41.935), 'ontario': (-77.9, 43.62), 'superior': (-87.6, 47.6), 'eastland': (-87.61, 41.86), 'sunk': (-87.18, 42.15), 'ps': (-88, 47.6), 'hamburg': (9.95, 53.54), 'porthuron': (-82.41, 42.99)}
ROUTE = {
    'atlantic': [(1.30, 51.94), (1.2, 50.9), (-1.5, 50.2), (-6.0, 48.6), (-14, 44.5), (-25.6, 38.6), (-38, 38.4), (-52, 39.3), (-64, 40.0), (-72.4, 40.35), (-73.95, 40.52), (-74.02, 40.69)],
    'coast': [(-74.02, 40.69), (-73.9, 40.45), (-71.5, 40.65), (-69.3, 41.0), (-66.3, 42.7), (-64.3, 43.9), (-63.45, 44.40), (-63.55, 44.63)],
    'river': [(-63.55, 44.63), (-63.3, 44.35), (-61.6, 44.9), (-60.0, 45.8), (-59.9, 47.2), (-61.2, 48.2), (-63.6, 49.3), (-65.8, 49.4), (-67.6, 48.85), (-69.0, 48.15), (-70.2, 47.3), (-71.2, 46.82), (-72.5, 46.33), (-73.53, 45.50), (-74.7, 45.03), (-75.5, 44.70), (-76.3, 44.20)],
    'stlaw': [(-71.2, 46.82), (-72.5, 46.33), (-73.53, 45.50), (-74.7, 45.03), (-75.5, 44.70), (-76.3, 44.20), (-77.0, 43.75), (-77.7, 43.62)],
    'lakes': [(-76.3, 44.20), (-77.0, 43.70), (-78.6, 43.50), (-79.25, 43.22), (-79.25, 42.88), (-80.2, 42.62), (-81.6, 42.15), (-82.6, 41.86), (-83.10, 42.05), (-83.10, 42.27), (-83.03, 42.325)],
    'huron': [(-83.03, 42.325), (-82.86, 42.42), (-82.50, 42.62), (-82.45, 42.95), (-82.38, 43.10), (-82.50, 43.80), (-82.62, 43.85)],
    'michigan': [(-82.62, 43.85), (-82.60, 44.10), (-83.0, 44.90), (-83.6, 45.55), (-84.73, 45.83), (-85.4, 45.75), (-86.3, 45.00), (-87.0, 44.1), (-87.70, 43.15), (-87.86, 43.03), (-87.72, 42.80), (-87.75, 42.73), (-87.62, 42.40), (-87.58, 41.89)],
    'last': [(-87.58, 41.89), (-87.45, 41.98), (-87.18, 42.15)],
    'superior': [(-84.73, 45.83), (-84.2, 45.95), (-84.0, 46.15), (-84.35, 46.5), (-84.9, 46.55), (-86.0, 46.9), (-88.0, 47.6), (-90.0, 47.3), (-91.8, 46.9)],
    'home': [(-87.58, 41.89), (-87.4, 42.6), (-87.0, 44.1), (-86.3, 45.0), (-85.4, 45.75), (-84.73, 45.83), (-83.6, 45.55), (-83.0, 44.9), (-82.5, 43.8), (-82.42, 43.0), (-82.6, 42.5), (-83.1, 42.2), (-82.6, 41.86), (-81.6, 42.15), (-80.2, 42.62), (-79.25, 42.88), (-79.25, 43.22), (-78.6, 43.5), (-77.0, 43.7), (-76.3, 44.2), (-75.5, 44.7), (-73.53, 45.5), (-71.2, 46.82), (-69.0, 48.15), (-65.8, 49.4), (-61.2, 48.2), (-59.6, 47.0)]}


def path(cr, V, name, f, t, c=COLD, a=1.0, lw=6, dash=False):
    """The route up to the fraction f; returns where she is."""
    P = V.arr(curve(ROUTE[name], 10)); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = d[-1] * min(1, max(0, f)); k = int(np.searchsorted(d, L)); e = np.array([np.interp(L, d, P[:, 0]), np.interp(L, d, P[:, 1])]); q = np.vstack([P[:max(1, k)], e])
    if len(q) > 1 and L > 0:
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_dash([2, lw * 2.4] if dash else [])
        for w, col, al in ((lw + 6, DARK, .75), (lw, c, 1)): cr.move_to(*q[0]); [cr.line_to(*x) for x in q[1:]]; cr.set_source_rgba(*col, al * a); cr.set_line_width(w); cr.stroke()
        cr.set_dash([])
    return e


def dot(cr, x, y, t, c=COLD, a=1.0, r=11, ring=True):
    if ring: u = (t * .7) % 1; cr.set_source_rgba(*c, a * (1 - u) * .7); cr.set_line_width(3); cr.arc(x, y, r + 34 * u, 0, 7); cr.stroke()
    cr.set_source_rgba(*DARK, a); cr.arc(x, y, r + 4, 0, 7); cr.fill(); cr.set_source_rgba(*c, a); cr.arc(x, y, r, 0, 7); cr.fill()


def place_(cr, V, spec_, t):
    """name,label,time,side(l|r|t|b),size"""
    q = (spec_.split(',') + ['', '0', 'r', '34'])[:5] if spec_.count(',') < 4 else spec_.split(','); n, l, t0, side = q[0], q[1], float(q[2] or 0), q[3] or 'r'; size = float(q[4] or 34); a = ease(seg(t, t0, t0 + .4))
    if a <= 0: return
    x, y = V(*WAY[n]); cr.set_source_rgba(*DARK, a); cr.arc(x, y, 11, 0, 7); cr.fill(); cr.set_source_rgba(*INK, a); cr.arc(x, y, 7, 0, 7); cr.fill(); font(cr, HAND, size); w = tw(cr, l); xx, yy = {'r': (x + 24, y + size * .32), 'l': (x - 24 - w, y + size * .32), 't': (x - w / 2, y - 24), 'b': (x - w / 2, y + 24 + size * .7)}[side]
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (3, 3)): cr.set_source_rgba(*DARK, .8 * a); text(cr, l, xx + dx, yy + dy)
    hand(cr, l, xx, yy, size, a)


NAMES = {'atlantic': [('Atlantic Ocean', -40, 45.6, 62)], 'coast': [('Atlantic Ocean', -61.8, 41.6, 50)], 'east': [('Lake Ontario', -77.75, 43.52, 30), ('St. Lawrence', -74.55, 46.45, 32)],
         'lakes': [('Superior', -87.7, 47.75, 42), ('Michigan', -87.05, 43.7, 42), ('Huron', -82.35, 44.75, 42), ('Erie', -81.1, 42.12, 34), ('Ontario', -77.75, 43.55, 34)], 'michigan': [('Lake', -86.98, 44.02, 40), ('Michigan', -86.98, 43.72, 40)], 'chicago': [('Lake Michigan', -86.95, 42.45, 50)]}


def map_(cr, t, d, kv):
    ground(cr, t); V = view_at(kv, t, d); coast(cr, V, t); nv = kv.get('names', kv.get('v2', kv.get('v', 'lakes')))
    for n, lo, la, sz in NAMES.get(nv, []): x, y = V(lo, la); hand(cr, n, x, y, sz * fl(kv, 'ns', 1), .42 * (min(1, max(0, (38 - math.degrees(W / V.k)) / 10)) if nv == 'lakes' else 1), INK2, 'c')     # the lakes get their names once the map is close enough
    e = None
    for r in [x for x in kv.get('r', '').split('|') if x]:                   # r = name@from-to | name (already sailed)
        n, _, w = r.partition('@'); a, b = re.fullmatch(r'(-?[\d.]+)(?:-(-?[\d.]+))?', w).groups() if w else (0, 0); f = ease(seg(t, float(a), float(b or float(a) + 3))) if w else 1.0
        if f > 0: e = path(cr, V, n, f, t, a=1.0 if w else .55, lw=7 if w else 5)
    if kv.get('stops'):                                     # n@from-to : the stops of the tour, one after another
        n, _, w = kv['stops'].partition('@'); a, _, b = w.partition('-'); P = np.vstack([V.arr(curve(ROUTE[k], 10)) for k in ('huron', 'michigan')]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = int(n); r_ = np.random.default_rng(24)
        for i in range(n):
            q = seg(t, float(a) + (float(b) - float(a)) * i / n, float(a) + (float(b) - float(a)) * i / n + .25); u = D[-1] * (.02 + .97 * (i + .3 * r_.uniform(-1, 1)) / n)
            if q > 0: x, y = np.interp(u, D, P[:, 0]), np.interp(u, D, P[:, 1]); cr.set_source_rgba(*DARK, q); cr.new_path(); cr.arc(x, y, 13, 0, 7); cr.fill(); cr.set_source_rgba(*WARM, q); cr.arc(x, y, 5 + 4 * (2 - q), 0, 7); cr.fill()
    for p in [x for x in kv.get('p', '').split('|') if x]: place_(cr, V, p, t)
    if kv.get('x'):                                         # name@time : a place she never reached
        n, _, a = kv['x'].partition('@'); x, y = V(*WAY[n]); q = ease(seg(t, float(a), float(a) + .4))
        for k, (dx, dy) in enumerate(((1, 1), (1, -1))): ink(cr, [(x - 70 * dx, y - 70 * dy), (x + 70 * dx, y + 70 * dy)], 11, RED, 1 if q > 0 else 0, t, 780 + k, 1.6, f=min(1, max(0, q * 2 - k)))
    if kv.get('ringat'):                                    # name,radius@time : a wide, vague ring (never an exact place)
        n, _, a = kv['ringat'].partition('@'); n, r_ = n.split(','); x, y = V(*WAY[n]); q = ease(seg(t, float(a), float(a) + .8)); cr.new_path(); cr.set_source_rgba(*COLD, .16 * q); cr.arc(x, y, float(r_), 0, 7); cr.fill(); ink(cr, [(x + float(r_) * math.cos(u), y + float(r_) * math.sin(u)) for u in np.linspace(-1.6, 4.8, 60)], 5, COLD, q, t, 783, 2.2, f=q)
    if e is not None and not kv.get('nodot'): dot(cr, *e, t)
    if kv.get('big'): a = ease(seg(t, fl(kv, 'at', .5), fl(kv, 'at', .5) + .5)); hand(cr, kv['big'], fl(kv, 'bx', W / 2), fl(kv, 'by', 940), fl(kv, 'bs', 74), a, INK, kv.get('al', 'c'))
    if kv.get('sub'): a = ease(seg(t, fl(kv, 'sat', .9), fl(kv, 'sat', .9) + .5)); lab(cr, kv['sub'], fl(kv, 'bx', W / 2), fl(kv, 'by', 940) + 52, 28, a, INK2, kv.get('al', 'c'))
    tag(cr, 'DRAWING', kv.get('line', 'Route approximate'), ease(seg(t, .2, .7)))


# ---------------------------------------------------------------- small drawings for the cards
def periscope(cr, x, y, s, t, a=1.0):
    ink(cr, [(x, y + 420 * s), (x, y - 60 * s), (x + 8 * s, y - 86 * s), (x + 30 * s, y - 98 * s), (x + 66 * s, y - 98 * s), (x + 66 * s, y - 58 * s), (x + 40 * s, y - 56 * s), (x + 40 * s, y + 420 * s)], 4.4, INK, a, t, 201, 1, True, (*COLDD, .95 * a))
    ink(cr, [(x + 72 * s, y - 80 * s), (x + 560 * s, y - 210 * s)], 2, COLD, a * .55, t, 202, .5); ink(cr, [(x + 72 * s, y - 76 * s), (x + 560 * s, y + 60 * s)], 2, COLD, a * .55, t, 203, .5)


def skyline(cr, x0, y, w, t, a=1.0, c=INK, seed=5, hmax=170, lw=3.2, fill=None):
    r = np.random.default_rng(seed); P = [(x0, y)]; x = x0
    while x < x0 + w - 20:
        b = float(r.uniform(26, 62)); u = 1 - abs((x - x0) / w - .5) * 1.5; h = hmax * float(r.uniform(.28, 1.0)) * max(.25, u); b = min(b, x0 + w - x); P += [(x, y - h), (x + b, y - h)] if r.random() > .3 else [(x, y - h * .85), (x + b * .5, y - h * 1.12), (x + b, y - h * .85)]; x += b
    ink(cr, P + [(x0 + w, y)], lw, c, a, t, seed + 210, .8, True, fill or (*hexc('#222A32'), .96 * a), step=40)


def lighthouse(cr, x, y, s, t, a=1.0):
    ink(cr, [(x - 34 * s, y), (x - 22 * s, y - 190 * s), (x + 22 * s, y - 190 * s), (x + 34 * s, y)], 4, INK, a, t, 220, 1, True, (*hexc('#39434D'), a)); ink(cr, [(x - 30 * s, y - 190 * s), (x + 30 * s, y - 190 * s)], 5, INK, a, t, 221)
    ink(cr, [(x - 17 * s, y - 194 * s), (x - 17 * s, y - 230 * s), (x, y - 252 * s), (x + 17 * s, y - 230 * s), (x + 17 * s, y - 194 * s)], 3.6, INK, a, t, 222, .8, True, (*WARM, .85 * a))
    for d in (-1, 1): ink(cr, [(x + d * 26 * s, y - 214 * s), (x + d * 190 * s, y - 258 * s)], 2, WARM, a * .6, t, 223); ink(cr, [(x + d * 26 * s, y - 210 * s), (x + d * 190 * s, y - 176 * s)], 2, WARM, a * .6, t, 224)


def signpost(cr, x, y, s, t, a=1.0):
    ink(cr, [(x, y), (x, y - 430 * s)], 9 * s, INK, a, t, 230, 1.2)
    for k, (n, w, d) in enumerate((('CHERRY AVE', 330, 1), ('WEED ST', 270, -1))):
        yy = y - (372 - k * 86) * s; x0 = x - 36 * s if d > 0 else x + 36 * s - w * s; ink(cr, [(x0, yy), (x0 + w * s, yy), (x0 + w * s, yy + 66 * s), (x0, yy + 66 * s)], 4, INK, a, t, 231 + k, 1, True, (*DARK, a)); lab(cr, n, x0 + w * s / 2, yy + 46 * s, 36 * s, a, INK, 'c', ls=3)


def hourglass(cr, x, y, s, t, a=1.0, f=.72):
    g = curve([(-80, -190), (-74, -110), (-14, -10), (-14, 10), (-74, 110), (-80, 190)], 10); L = [(x + u * s, y + v * s) for u, v in g]; R = [(x - u * s, y + v * s) for u, v in g]
    h = 175 * f; cr.set_source_rgba(*WARM, .85 * a); cr.move_to(x - 78 * s, y + 188 * s); cr.line_to(x + 78 * s, y + 188 * s); cr.line_to(x + 40 * s, y + (188 - h) * s); cr.line_to(x - 40 * s, y + (188 - h) * s); cr.close_path(); cr.fill(); q = 150 * (1 - f); cr.move_to(x - (q * .52 + 8) * s, y - (q + 12) * s); cr.line_to(x + (q * .52 + 8) * s, y - (q + 12) * s); cr.line_to(x, y - 6 * s); cr.close_path(); cr.fill()
    ink(cr, [(x, y - 4 * s), (x, y + (188 - h) * s)], 3, WARM, a, t, 243, .5); ink(cr, L, 4.4, INK, a, t, 240); ink(cr, R, 4.4, INK, a, t, 241)
    for v in (-192, 192): ink(cr, [(x - 108 * s, y + v * s), (x + 108 * s, y + v * s)], 12 * s, INK, a, t, 242 + v)


def sailor(cr, x, y, s, t, a=1.0, lean=0.0, arm=0.0, c=INK, body=None, seed=0):
    """A sailor seen from behind: round white hat, dark jumper."""
    b = body or (*hexc('#2B3A4A'), a); L = lean * s
    ink(cr, [(x - 20 * s, y), (x - 14 * s, y - 92 * s), (x + 14 * s, y - 92 * s), (x + 20 * s, y), (x + 5 * s, y), (x, y - 70 * s), (x - 5 * s, y)], 3, c, a, t, 270 + seed, .8, True, b)
    ink(cr, [(x - 17 * s, y - 90 * s), (x - 27 * s + L, y - 168 * s), (x + 27 * s + L, y - 168 * s), (x + 17 * s, y - 90 * s)], 3, c, a, t, 271 + seed, .8, True, b)
    if arm: ink(cr, [(x + 22 * s + L, y - 160 * s), (x + (22 + arm * .6) * s + L, y - 140 * s), (x + (22 + arm) * s + L, y - 150 * s)], 11 * s, b[:3], a, t, 272 + seed); ink(cr, [(x + 22 * s + L, y - 166 * s), (x + (22 + arm) * s + L, y - 156 * s)], 3, c, a, t, 273 + seed)
    cr.set_source_rgba(*hexc('#C9B59C'), a); cr.new_path(); cr.arc(x + L * 1.2, y - 188 * s, 15 * s, 0, 7); cr.fill(); ink(cr, [(x - 21 * s + L * 1.2, y - 194 * s), (x - 17 * s + L * 1.2, y - 212 * s), (x + 17 * s + L * 1.2, y - 212 * s), (x + 21 * s + L * 1.2, y - 194 * s)], 3, c, a, t, 274 + seed, .6, True, (*INK, a))


def deckgun(cr, x, y, s, t, a=1.0, smk=0.0):
    """A four-inch deck gun and two of its crew."""
    g, h = (*hexc('#46525C'), a), (*hexc('#5E6B76'), a); sailor(cr, x - 150 * s, y, 1.28 * s, t, a, .0, 74, seed=0)
    ink(cr, [(x - 88 * s, y), (x - 80 * s, y - 16 * s), (x + 80 * s, y - 16 * s), (x + 88 * s, y)], 4, INK, a, t, 249, .8, True, g); ink(cr, [(x - 52 * s, y - 16 * s), (x - 30 * s, y - 128 * s), (x + 30 * s, y - 128 * s), (x + 52 * s, y - 16 * s)], 4.2, INK, a, t, 250, 1, True, g)
    cr.save(); cr.translate(x, y - 158 * s); cr.rotate(-.13)
    ink(cr, [(-104 * s, -30 * s), (-104 * s, 30 * s), (-70 * s, 36 * s), (112 * s, 27 * s), (112 * s, 16 * s), (560 * s, 9 * s), (572 * s, 13 * s), (572 * s, -13 * s), (560 * s, -9 * s), (112 * s, -16 * s), (112 * s, -27 * s), (-70 * s, -36 * s)], 4.2, INK, a, t, 251, .8, True, h); ink(cr, [(-70 * s, -36 * s), (-70 * s, 36 * s)], 3, INK, a, t, 252, .5); ink(cr, [(112 * s, -27 * s), (112 * s, 27 * s)], 3, INK, a, t, 253, .5); cr.restore()
    ink(cr, [(x + 26 * s * math.cos(u) + 6 * s, y - 88 * s + 26 * s * math.sin(u)) for u in np.linspace(0, 6.28, 20)], 3.6, INK, a, t, 254, .6); sailor(cr, x + 118 * s, y, 1.28 * s, t, a, -14, 0, seed=8)
    if smk > 0: [smoke(cr, x + (590 + 40 * k) * s, y - (236 + 10 * k) * s, 110 * s * smk, t + k * .8, a, INK, 260 + 7 * k, 3.4) for k in range(3)]


CARDS = {2: ('A promise', 'Hamburg, 1918'), 3: ('Through a|German periscope', 'April 1919'), 4: ('The pirate|of the sea', 'May 1919'), 5: ('Seven ships', ''), 6: ('Worth going|miles to see', 'July 1919'), 7: ('Cherry Avenue|and Weed Street', 'Chicago, 1920'),
         8: ('The answer', '1921'), 9: ('The other name', ''), 10: ('The seventh|of June', 'Lake Michigan, 1921'), 11: ('Seventy-one years', '1921 to 1992'), 12: ('Two ships', '')}


def card(cr, t, d, kv):
    """A chapter card, as in a silent film: a drawing low on the left, the title in hand lettering."""
    n = int(kv['n']); T, sub = CARDS[n]; ground(cr, t); a = ease(seg(t, .05, .45)); tt = t + n * 3
    if n == 2: sea(cr, 60, 1080, 800, tt, 3, a); uboat(cr, 130, 780, 860, tt, a, parts=('gun', 'scope', 'rail', 'num'))
    if n == 3: periscope(cr, 260, 620, 1.0, tt, a); skyline(cr, 560, 830, 560, tt, a); sea(cr, 420, 1180, 850, tt, 3, a)
    if n == 4: uboat(cr, 130, 780, 860, tt, a); sea(cr, 60, 1080, 800, tt, 3, a); [ink(cr, [(210 + k * 44, 650 - 5 * k + 10 * math.sin(k)), (226 + k * 44, 684 - 5 * k), (244 + k * 44, 650 - 6 * k)], 3, [COLD, WARM, INK][k % 3], a, tt, 300 + k, .8, True, (*[COLD, WARM, INK][k % 3], .55 * a)) for k in range(6)]
    if n == 5: [freighter(cr, 110 + (k % 4) * 250 + (125 if k > 3 else 0), 690 + (k // 4) * 160, 205, tt, a, seed=10 * k) for k in range(7)]; sea(cr, 60, 1120, 700, tt, 1, a); sea(cr, 60, 1120, 862, tt, 2, a)
    if n == 6: sea(cr, 60, 1120, 832, tt, 3, a); lighthouse(cr, 330, 800, 1.35, tt, a); ink(cr, [(90, 806), (560, 806), (560, 834), (90, 834)], 4, INK, a, tt, 310, 1, True, (*hexc('#333D46'), a)); uboat(cr, 600, 822, 470, tt, a, parts=('gun', 'scope', 'rail'))
    if n == 7: signpost(cr, 520, 940, 1.35, tt, a)
    if n == 8: hourglass(cr, 520, 660, 1.45, tt, a, .86)
    if n == 9: gunboat(cr, 100, 830, 1000, tt, a); sea(cr, 40, 1160, 838, tt, 3, a)
    if n == 10: deckgun(cr, 330, 950, 1.12, tt, a, .8); ink(cr, [(60, 954), (1160, 954)], 5, INK, a, tt, 320)
    if n == 11:
        [ink(cr, [(60, 470 + 88 * k), (1100, 470 + 88 * k)], 2.2, COLD, a * (.55 - .1 * k), tt, 330 + k, 1.6) for k in range(4)]; uboat(cr, 180, 872, 780, tt, a * .92, parts=('rail',), body=(*COLDD, .8)); ink(cr, curve([(60, 900), (300, 908), (640, 898), (1100, 910)]), 4.4, INK, a, tt, 340)
    if n == 12: uboat(cr, 150, 520, 640, tt, a); sea(cr, 90, 860, 532, tt, 1, a); steamer(cr, 150, 900, 915, tt, a, smk=False); sea(cr, 90, 1130, 910, tt, 2, a)
    L = T.split('|'); sz = 150 if max(map(len, L)) < 14 else 122; font(cr, HAND, sz); w = max(tw(cr, x) for x in L); x = W - 110 - w if w > 700 else 1120; y = 330 - (len(L) - 1) * sz * .5; b = ease(seg(t, .20, .65))
    for i, l in enumerate(L): hand(cr, l, x, y + i * sz * 1.12, sz, b)
    if sub: hand(cr, sub, x + 4, y + (len(L) - 1) * sz * 1.12 + 84, 52, ease(seg(t, .45, .9)), COLD)
    dust(cr, t)


# ---------------------------------------------------------------- our diagrams
def boat(cr, t, d, kv):
    """The U-boat from the side. mode: size (185 feet, 32 men, 14 mines) | strip (her parts are taken off at s1..s4)."""
    ground(cr, t); m = kv.get('mode', 'size'); x, y, L = 250, 640, 1420
    if m == 'plain': uboat(cr, x, y + 40, L, t); sea(cr, 60, W - 60, y + 54, t, 3)
    elif m == 'other':
        a, b = ease(seg(t, .2, .7)), ease(seg(t, fl(kv, 's1', 2), fl(kv, 's1', 2) + .6)); k = 4.6; uboat(cr, 200, 370, 185 * k, t, a); sea(cr, 140, 1200, 378, t, 1, a); hand(cr, 'UC-97', 1240, 330, 72, a, COLD); lab(cr, '185 feet. First World War', 1244, 380, 30, a, INK2)
        uboat(cr, 200, 800, 252 * k, t, b, number='505', parts=('scope', 'rail', 'num'), body=(*hexc('#4A5258'), .95 * b)); sea(cr, 140, 1420, 808, t, 2, b, seed=76); hand(cr, 'U-505', 1420, 700, 72, b, INK); lab(cr, '252 feet. Second World War', 1424, 750, 30, b, INK2); lab(cr, 'This is the one in the museum', 1424, 792, 30, b, WARM)
    elif m == 'size':
        uboat(cr, x, y, L, t); sea(cr, 60, W - 60, y + 14, t, 3); M = _m(x, y, L, 1)
        a = ease(seg(t, fl(kv, 's1', .5), fl(kv, 's1', .5) + .5)); y0 = y + 190; ink(cr, [(x, y0), (x + L, y0)], 3.4, COLD, a, t, 401, .8, f=a); [ink(cr, [(q, y0 - 18), (q, y0 + 18)], 3.4, COLD, a, t, 402) for q in (x, x + L)]; hand(cr, '185 feet', W / 2, y0 + 72, 66, a, INK, 'c')
        b = ease(seg(t, fl(kv, 's2', 2), fl(kv, 's2', 2) + .5)); hand(cr, '32 men', 1370, 330, 74, b); [ink(cr, [(1376 + (i % 16) * 21, 366 + (i // 16) * 34), (1376 + (i % 16) * 21, 388 + (i // 16) * 34)], 7, INK2, b * .9, t, 410 + i, .5) for i in range(32)]
        c = ease(seg(t, fl(kv, 's3', 3.4), fl(kv, 's3', 3.4) + .5)); hand(cr, '14 mines', 300, 330, 74, c); [(cr.set_source_rgba(*COLD, c), cr.arc(316 + i * 27, 384, 10, 0, 7), cr.fill()) for i in range(14)]
        if c > 0:
            for i in range(6): u = .10 + i * .036; ink(cr, M([(u, .048), (u - .022, -.034)]), 6, COLD, c, t, 430 + i, .5)
    else:
        T = [fl(kv, 's%d' % i, v) for i, v in ((1, 1.0), (2, 2.0), (3, 3.0), (4, 4.0))]; gone = [ease(seg(t, q, q + .8)) for q in T]; parts = [p for p, g in (('scope', gone[2]),) if g <= 0] + ['rail']
        uboat(cr, x, y, L, t, parts=tuple(parts), body=(*(np.array(COLDD) * (1 - .35 * gone[0]) + np.array(DARK) * .35 * gone[0]), .92)); sea(cr, 60, W - 60, y + 14, t, 3); M = _m(x, y, L, 1)
        def part(k, u, v, label, lx, draw):
            g = gone[k]; yy = -g * (250 if k != 2 else 150); cr.save(); cr.translate(0, yy); draw(1 - .15 * g); cr.restore()
            if g > 0: px, py = M([(u, v)])[0]; hand(cr, label, px, py + yy - 74, 48, g, INK, 'c')
        part(0, .72, .02, 'engines', 0, lambda a: [ink(cr, M([(.66 + j * .055, -.022), (.66 + j * .055, .026), (.705 + j * .055, .026), (.705 + j * .055, -.022)]), 4, WARM, a, t, 440 + j, .8, True, (*WARMD, a)) for j in range(2)])
        part(1, .33, .0, 'pumps', 0, lambda a: ink(cr, [(M([(.33, 0)])[0][0] + 30 * math.cos(u), M([(.33, 0)])[0][1] + 30 * math.sin(u)) for u in np.linspace(0, 6.2, 22)], 4, WARM, a, t, 446, .8, True, (*WARMD, a)))
        part(2, .496, .19, 'periscopes', 0, lambda a: [ink(cr, M([(u, .11), (u, h)]), 8, INK, a, t, 5) for u, h in ((.486, .19), (.506, .176))] if gone[2] > 0 else None)
        part(3, .20, .0, 'radio', 0, lambda a: ink(cr, M([(.18, -.012), (.18, .022), (.225, .022), (.225, -.012)]), 4, WARM, a, t, 448, .8, True, (*WARMD, a)))
    tag(cr, 'DRAWING', kv.get('line', 'Our drawing. Simplified'), ease(seg(t, .2, .7)))


SIX = ['UC-97', 'U-111', 'U-117', 'U-140', 'UB-88', 'UB-148']


def six(cr, t, d, kv):
    """Six U-boats came over; five go down in the ocean, one is left. go = when the five sink; hi = when ours lights up."""
    ground(cr, t); yb = 560; sea(cr, 40, W - 40, yb + 20, t, 2, 1); go = fl(kv, 'go', 99); hi = fl(kv, 'hi', 99); t1 = fl(kv, 't1', .3)
    cr.set_source_rgba(*COLDD, .16); cr.rectangle(0, yb + 6, W, H - yb); cr.fill()
    for k in range(6):
        ours = k == 5; n = SIX[0] if ours else SIX[k + 1]; a = ease(seg(t, t1 + k * .22, t1 + k * .22 + .4)); x = 84 + k * 300; g = 0 if ours else ease(seg(t, go + k * .30, go + k * .30 + 1.7)); y = yb + 6 + g * 400; al = a * (1 - .55 * g); lit = ease(seg(t, hi, hi + .5)) if ours else 0
        cr.save(); cr.translate(x + 125, y); cr.rotate(-.10 * math.sin(math.pi * min(1, g * 1.1))); cr.translate(-x - 125, -y); uboat(cr, x, y, 250, t, al, parts=('gun', 'rail'), body=(*(COLD if lit > .5 else COLDD), al * .95), lw=2.6); cr.restore(); hand(cr, n, x + 125, y - 72 if not lit else y - 78, 36 + 10 * lit, al, COLD if lit > .3 else INK, 'c')
    if kv.get('big'): a = ease(seg(t, fl(kv, 'at', .6), fl(kv, 'at', .6) + .5)); hand(cr, kv['big'], W / 2, 250, fl(kv, 'bs', 92), a, INK, 'c')
    if kv.get('sub'): a = ease(seg(t, fl(kv, 'sat', 1.2), fl(kv, 'sat', 1.2) + .5)); hand(cr, kv['sub'], W / 2, 330, 48, a, COLD, 'c')
    tag(cr, 'DRAWING', kv.get('line', ''), ease(seg(t, .2, .7)))


def seven(cr, t, d, kv):
    """The seven ships she was said to have sunk. n1.. = appear one by one from t1; x = when the claim is struck out."""
    ground(cr, t); t1, sp = fl(kv, 't1', .4), fl(kv, 'sp', .28); x = fl(kv, 'x', 99); out_ = ease(seg(t, x, x + .5))
    for k in range(7):
        a = ease(seg(t, t1 + k * sp, t1 + k * sp + .3)); xx = 130 + (k % 4) * 430 + (215 if k > 3 else 0); yy = 470 + (k // 4) * 270; freighter(cr, xx, yy, 340, t, a * (1 - .72 * out_), seed=10 * k); sea(cr, xx - 30, xx + 380, yy + 6, t, 1, a * (1 - .6 * out_), seed=80 + k)
        if a > 0: hand(cr, str(k + 1), xx + 170, yy + 78, 44, a * (1 - .7 * out_), COLD, 'c')
        if out_ > 0: ink(cr, [(xx + 10, yy + 30), (xx + 330, yy - 100)], 8, RED, .95, t, 500 + k, 1.6, f=ease(seg(t, x + k * .07, x + k * .07 + .3)))
    if kv.get('big'): a = ease(seg(t, fl(kv, 'at', .3), fl(kv, 'at', .3) + .4)); hand(cr, kv['big'], W / 2, 230, fl(kv, 'bs', 100), a * (1 - ease(seg(t, x, x + .2)) if kv.get('big2') else 1), INK, 'c')
    if kv.get('big2'): hand(cr, kv['big2'], W / 2, 230, fl(kv, 'bs', 100), ease(seg(t, x + .2, x + .55)), INK, 'c')     # one title goes, then the other comes
    tag(cr, 'DRAWING', kv.get('line', ''), ease(seg(t, .2, .7)))


def two(cr, t, d, kv):
    """The two ships. mode: birth (Hamburg and Chicago, 25 days apart) | side (side by side, to scale) | name (the letters change)."""
    m = kv['mode']; ground(cr, t); T = [fl(kv, 's%d' % i, v) for i, v in ((1, .3), (2, 1.6), (3, 3.0), (4, 4.6))]; A = [ease(seg(t, q, q + .6)) for q in T]
    if m == 'birth':
        for k, (x0, col) in enumerate(((0, WARMD), (W / 2, COLDD))): cr.set_source_rgba(*col, .30 * A[k]); cr.rectangle(x0, 0, W / 2, H); cr.fill()
        ink(cr, [(W / 2, 60), (W / 2, H - 60)], 3, INK, .7, t, 600, 1); gunboat(cr, 120, 640, 720, t, A[0]); sea(cr, 60, 900, 646, t, 2, A[0]); hand(cr, 'Chicago', 480, 220, 80, A[0], WARM, 'c'); hand(cr, '20 February 1918', 480, 800, 56, A[0], INK, 'c'); lab(cr, 'She gets a new name', 480, 850, 28, A[0], INK2, 'c')
        uboat(cr, 1080, 640, 720, t, A[1]); sea(cr, 1020, 1860, 646, t, 2, A[1], seed=71); hand(cr, 'Hamburg', 1440, 220, 80, A[1], COLD, 'c'); hand(cr, '17 March 1918', 1440, 800, 56, A[1], INK, 'c'); lab(cr, 'She is launched', 1440, 850, 28, A[1], INK2, 'c'); a = A[2]
        if a > 0: cr.set_source_rgba(*DARK, .95 * a); rrect(cr, W / 2 - 190, 380, 380, 108, 6); cr.fill(); cr.set_source_rgba(*INK, .6 * a); cr.set_line_width(2); rrect(cr, W / 2 - 182, 388, 364, 92, 3); cr.stroke(); hand(cr, '25 days apart', W / 2, 452, 52, a, INK, 'c')
    if m == 'side':
        s = 3.55; uboat(cr, W / 2 - 185 * s / 2, 380, 185 * s, t, A[0]); sea(cr, 300, W - 300, 388, t, 1, A[0]); go = 1 - .93 * ease(seg(t, fl(kv, 'gone', 99), fl(kv, 'gone', 99) + 1.6)); steamer(cr, W / 2 - 265 * s / 2, 930, 265 * s, t, A[1] * go, smk=False); sea(cr, 260, W - 260, 940, t, 2, A[1], seed=73)
        hand(cr, kv.get('l1', 'Built for war'), 120, 210, 62, A[0], COLD); hand(cr, kv.get('l2', 'Built for summer days'), 120, 575, 60, A[1] * go, WARM)
        if kv.get('n1'): hand(cr, kv['n1'], W - 120, 210, 62, A[2], INK, 'r')
        if kv.get('n2'): hand(cr, kv['n2'], W - 120, 575, 60, A[3], INK, 'r')
        if kv.get('lit'): b = ease(seg(t, float(kv['lit']), float(kv['lit']) + .6)); hand(cr, 'Still here', W - 120, 210, 62, b, COLD, 'r')
    if m == 'name':
        f = A[1]; k = 1 - f; gunboat(cr, 330, 780, 1260, t, k) if k > .02 else None; steamer(cr, 330, 780, 1260, t, f) if f > .02 else None; sea(cr, 80, W - 80, 790, t, 3); hand(cr, kv.get('n1', 'Wilmette'), W / 2, 250, 150, A[0] * max(0, 1 - 2.4 * f), INK, 'c'); hand(cr, kv.get('n2', 'Eastland'), W / 2, 250, 150, max(0, 2.4 * f - 1.4), WARM, 'c')
    tag(cr, 'DRAWING', kv.get('line', 'Simplified'), ease(seg(t, .2, .7)))


def days(cr, t, d, kv):
    """The big countdown. n = days left, date; or from > n rolls down between m0 and m1. mode=late: past zero."""
    ground(cr, t); a = ease(seg(t, .1, .5)); n0, n1 = fl(kv, 'from', fl(kv, 'n', 0)), fl(kv, 'n', 0); f = ease(seg(t, fl(kv, 'm0', .4), fl(kv, 'm1', 1.8))); v = n0 + (n1 - n0) * f; n = int(round(v)); S = str(n).rjust(3); w, h, g = 330, 470, 26; x0 = (W - 3 * w - 2 * g) / 2; y0 = 260; hot = kv.get('c') == 'red'
    hand(cr, kv.get('head', 'Days left'), W / 2, 178, 84, a, RED if hot else COLD, 'c')
    for i in range(3):
        x = x0 + i * (w + g); cr.set_source_rgba(*DARK, .95 * a); rrect(cr, x, y0, w, h, 14); cr.fill(); cr.set_source_rgba(*INK, .28 * a); cr.set_line_width(2.4); rrect(cr, x + 8, y0 + 8, w - 16, h - 16, 9); cr.stroke(); font(cr, DISP, 420, True); cr.set_source_rgba(*INK, a); ctext(cr, S[i], x + w / 2, y0 + 388) if S[i] != ' ' else None; cr.set_source_rgba(*SLATE, a); cr.rectangle(x, y0 + h / 2 - 3, w, 6); cr.fill()
    if kv.get('date'): hand(cr, kv['date'], W / 2, 838, 74, ease(seg(t, fl(kv, 'dt', .5), fl(kv, 'dt', .5) + .5)), INK, 'c')
    if kv.get('sub'): lab(cr, kv['sub'], W / 2, 900, 32, ease(seg(t, fl(kv, 'sat', 1.2), fl(kv, 'sat', 1.2) + .5)), INK2, 'c')
    dust(cr, t); tag(cr, 'DRAWING', kv.get('line', ''), ease(seg(t, .2, .7)))


def crowd(cr, t, d, kv):
    """5,000 visitors a day against a crew of 32: one mark is ten people."""
    ground(cr, t); r = np.random.default_rng(55); n = 500; f = ease(seg(t, fl(kv, 't1', .4), fl(kv, 't2', 3.4))); m = int(n * f)
    for i in range(m): x, y = 130 + (i % 50) * 33.4 + float(r.uniform(-4, 4)), 470 + (i // 50) * 44 + float(r.uniform(-4, 4)); cr.set_source_rgba(*INK2, .85); cr.arc(x, y - 13, 5, 0, 7); cr.fill(); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x, y - 3); cr.line_to(x, y + 11); cr.stroke()
    hand(cr, 'About 5,000 visitors a day', 130, 220, 96, ease(seg(t, .2, .7))); a = ease(seg(t, fl(kv, 's2', 4), fl(kv, 's2', 4) + .5)); uboat(cr, 1290, 330, 470, t, a, parts=('gun', 'rail', 'scope')); hand(cr, 'Built for 32', 1525, 210 - 40, 58, a, COLD, 'c'); lab(cr, 'Each figure is ten people', 134, 276, 28, ease(seg(t, .6, 1.1)), INK2); tag(cr, 'DRAWING', kv.get('line', 'Numbers from the Navy\u2019s history'), ease(seg(t, .2, .7)))


def sonar(cr, t, d, kv):
    """1967: the sound bounces off a layer of cold water and never reaches the bottom."""
    ground(cr, t); y0, y1, y2 = 250, 560, 930; [(cr.set_source_rgba(*c), cr.rectangle(0, a, W, b - a), cr.fill()) for c, a, b in (((*COLDD, .30), y0, y1), ((*COLDD, .62), y1, y2), ((*LAND, 1), y2, H))]; sea(cr, 40, W - 40, y0 + 4, t, 1); gunboat(cr, 640, y0, 430, t, smk=True, gun=False)
    L = ease(seg(t, fl(kv, 's1', 1.4), fl(kv, 's1', 1.4) + .8)); ink(cr, curve([(40, y1), (500, y1 + 12), (1000, y1 - 10), (1500, y1 + 10), (W - 40, y1)]), 4.4, COLD, L, t, 701, 1.6, f=L); hand(cr, 'a layer of colder water', W - 120, y1 - 30, 48, L, COLD, 'r'); uboat(cr, 1080, y2 - 14, 480, t, .85, parts=('rail',)); ink(cr, [(40, y2), (W - 40, y2)], 4.4, INK, 1, t, 702, 1.6)
    s1, cold = fl(kv, 's2', 2.4), fl(kv, 's1', 1.4) + .4; cx, cy = 850, y0 + 40
    for k in range(max(0, int((t - s1) / 1.5) - 2), int(max(0, t - s1) / 1.5) + 1):
        t0 = s1 + k * 1.5; u = t - t0
        if u < 0: continue
        for m in range(3):
            r = (u - m * .13) * 400
            if r <= 0 or r > 900: continue
            hit = t0 + (y1 - cy) / 400 > cold; al = max(0, .95 - r / (760 if hit else 900)); cr.new_path(); cr.set_line_width(4)
            if not hit or r < y1 - cy: cr.set_source_rgba(*INK, al if r < y2 - cy else 0); cr.arc(cx, cy, r, math.pi * .30, math.pi * .70); cr.stroke()
            else: cr.set_source_rgba(*WARM, al); cr.arc_negative(cx, 2 * y1 - cy, r, -math.pi * .34, -math.pi * .66); cr.stroke()
    tag(cr, 'DRAWING', kv.get('line', 'Not to scale'), ease(seg(t, .2, .7)))


def area(cr, t, d, kv):
    """1992: a hundred and forty square miles of lake bed, searched strip by strip; found at f1."""
    ground(cr, t); n = 14; x0, y0, s = 300, 170, 66; f = seg(t, fl(kv, 't1', .5), fl(kv, 'f1', 4.0)); m = int(140 * f); hit = 103
    for i in range(140):
        c, r = i % n, i // n; c = c if r % 2 == 0 else n - 1 - c; x, y = x0 + c * s, y0 + r * s; on = i < m; cr.set_source_rgba(*(COLDD if on else LAND), .85 if on else .55); cr.rectangle(x + 2, y + 2, s - 4, s - 4); cr.fill()
        if i == m and f < 1: cr.set_source_rgba(*INK, .9); cr.rectangle(x + 2, y + 2, s - 4, s - 4); cr.fill()
    r = hit // n; c = hit % n; c = c if r % 2 == 0 else n - 1 - c; a = ease(seg(t, fl(kv, 'f1', 4.0), fl(kv, 'f1', 4.0) + .4))
    if a > 0: x, y = x0 + (c + .5) * s, y0 + (r + .5) * s; uboat(cr, x - 24, y + 4, 48, t, a, parts=(), lw=2, body=(*COLD, a)); ink(cr, [(x + 52 * math.cos(u), y + 52 * math.sin(u)) for u in np.linspace(-2.2, 4.3, 50)], 7, RED, a, t, 710, 1.4)
    hand(cr, '140', 1330, 380, 190, ease(seg(t, .2, .7))); hand(cr, 'square miles', 1336, 460, 62, ease(seg(t, .4, .9)), COLD); lab(cr, 'Each square is one square mile.', 1340, 530, 28, ease(seg(t, .7, 1.2)), INK2); lab(cr, 'The place marked is not the real one.', 1340, 572, 28, a, INK2); tag(cr, 'DRAWING', kv.get('line', ''), ease(seg(t, .2, .7)))


def depth(cr, t, d, kv):
    """150 to 300 feet, depending on who you ask."""
    ground(cr, t); y0, k = 210, 2.35; cr.set_source_rgba(*COLDD, .45); cr.rectangle(0, y0, W, 300 * k); cr.fill(); sea(cr, 40, W - 40, y0 + 2, t, 1); gunboat(cr, 210, y0, 250, t, smk=False, gun=False)
    for f, tt, who, x in ((150, fl(kv, 's1', .8), 'New York Tribune, 1921', 480), (300, fl(kv, 's2', 1.8), 'a television report', 1240)):
        a = ease(seg(t, tt, tt + .7)); y = y0 + f * k; ink(cr, [(x, y0), (x, y0 + f * k * a)], 5, COLD, 1 if a > 0 else 0, t, 720 + f, 1); ink(cr, [(x - 200, y), (x + 460, y)], 4.4, INK, a, t, 721 + f, 1.4, f=a); hand(cr, f'{f} feet', x + 26, y - 26, 76, a); lab(cr, who, x + 330, y - 34, 26, a, INK2) if f == 150 else lab(cr, who, x + 334, y - 34, 26, a, INK2)
    tag(cr, 'DRAWING', kv.get('line', 'Depths as reported'), ease(seg(t, .2, .7)))


def quote(cr, t, d, kv):
    """Somebody's own words, on a card."""
    ground(cr, t); sz = fl(kv, 'qs', 84); font(cr, SERIF, sz, it=True); L = []; at = fl(kv, 'at', .3)
    for p in kv['q'].split('|'): L += wrap(cr, p, fl(kv, 'qw', 1420))
    y0 = H / 2 - (len(L) - 1) * sz * .62 + sz * .10; a = ease(seg(t, at, at + .5)); font(cr, SERIF, sz, it=True); cr.set_source_rgba(*INK, a)
    for i, l in enumerate(L): ctext(cr, l, W / 2, y0 + i * sz * 1.24)
    b = ease(seg(t, at + .5, at + 1)); ink(cr, [(W / 2 - 90, y0 + (len(L) - 1) * sz * 1.24 + 62), (W / 2 + 90, y0 + (len(L) - 1) * sz * 1.24 + 62)], 4, COLD, b, t, 730)
    if kv.get('who'): lab(cr, kv['who'], W / 2, y0 + (len(L) - 1) * sz * 1.24 + 122, 32, b, INK2, 'c')
    dust(cr, t)
    if kv.get('line'): tag(cr, kv.get('kind', 'NEWSPAPER'), kv['line'], ease(seg(t, .2, .7)))


def date(cr, t, d, kv):
    """One date or one line, large, in the hand of the cards."""
    ground(cr, t); L = kv['big'].split('|'); sz = fl(kv, 'bs', 190); a = ease(seg(t, fl(kv, 'at', .15), fl(kv, 'at', .15) + .5)); y = H / 2 + 40 - (len(L) - 1) * sz * .55 - (40 if kv.get('sub') else 0); c = {'cold': COLD, 'warm': WARM, 'red': RED}.get(kv.get('c'), INK)
    for i, l in enumerate(L): hand(cr, l, W / 2, y + i * sz * 1.1, sz, a, c, 'c')
    if kv.get('sub'): hand(cr, kv['sub'], W / 2, y + (len(L) - 1) * sz * 1.1 + 110, 62, ease(seg(t, fl(kv, 'sat', .7), fl(kv, 'sat', .7) + .5)), COLD, 'c')
    dust(cr, t)


def war(cr, t, d, kv):
    """The war as a bar, and how little of it she had. s1 = the bar, s2 = launched, s3 = ready, s4 = never joined / joined."""
    ground(cr, t); X = lambda y: 170 + (y - 1914.5) / (1919.0 - 1914.5) * 1580; T = [fl(kv, 's%d' % i, v) for i, v in ((1, .3), (2, 1.2), (3, 3.2), (4, 6.0))]; A = [ease(seg(t, q, q + .6)) for q in T]; y = 520
    cr.set_source_rgba(*LAND, A[0]); rrect(cr, X(1914.59), y, (X(1918.86) - X(1914.59)) * out(seg(t, T[0], T[0] + 1.2)), 90, 6); cr.fill(); ink(cr, [(X(1914.59), y), (X(1918.86), y), (X(1918.86), y + 90), (X(1914.59), y + 90)], 4, INK, A[0], t, 800, 1, True); hand(cr, 'The First World War', X(1916.4), y + 62, 54, A[0], INK, 'c')
    for k in range(1915, 1919): lab(cr, str(k), X(k), y + 140, 28, A[0], INK2, 'c'); ink(cr, [(X(k), y + 92), (X(k), y + 108)], 3, INK2, A[0], t, 801 + k)
    for k, (yr, up, l1, l2) in enumerate(((1918.21, 1, 'Launched', 'March 1918'), (1918.72, 0, 'Finished', 'September 1918'))):
        a = A[1 + k]; x = X(yr); y1 = y - 150 if up else y + 230; ink(cr, [(x, y - 4 if up else y + 94), (x, y1)], 5, COLD, a, t, 810 + k, .8, f=a); hand(cr, l1, x - 16 if up else x, y1 - 66 if up else y1 + 66, 62, a, COLD, 'r' if up else 'c'); lab(cr, l2, x - 16 if up else x, y1 - 22 if up else y1 + 108, 30, a, INK2, 'r' if up else 'c')
    if A[2] > 0: cr.set_source_rgba(*COLD, .55 * A[2]); cr.rectangle(X(1918.72), y + 3, X(1918.86) - X(1918.72), 84); cr.fill()
    if A[3] > 0: hand(cr, kv.get('n1', 'Never joined the fleet'), 170, 850, 56, A[3], INK); lab(cr, kv.get('w1', 'says the Navy\u2019s history'), 172, 896, 28, A[3], INK2)
    b = ease(seg(t, fl(kv, 's5', 99), fl(kv, 's5', 99) + .6))
    if b > 0: hand(cr, kv.get('n2', 'Joined that September'), 830, 850, 56, b, INK); lab(cr, kv.get('w2', 'say others'), 832, 896, 28, b, INK2)
    tag(cr, 'DRAWING', kv.get('line', ''), ease(seg(t, .2, .7)))


def answer(cr, t, d, kv):
    """The answer to the title in three steps, each at its word."""
    ground(cr, t); T = [fl(kv, 's%d' % i, v) for i, v in ((1, 1), (2, 4), (3, 6))]
    for k, (l1, l2) in enumerate((('A promise', 'The Navy had said that she would be destroyed.'), ('No engines', 'They were taken out in Chicago.'), ('No way back', 'The sea was more than a thousand miles off.'))):
        a = ease(seg(t, T[k], T[k] + .6)); y = 250 + k * 280
        if a <= 0: continue
        hand(cr, str(k + 1), 210, y + 34, 150, a, COLD, 'c'); hand(cr, l1, 330, y, 96, a); lab(cr, l2, 334, y + 56, 34, a, INK2, bold=False)
        cr.save(); cr.translate(0, 0)
        if k == 0: hourglass(cr, 1560, y - 10, .52, t, a, .9)
        if k == 1: uboat(cr, 1290, y + 30, 520, t, a, parts=('rail',)); [ink(cr, [(1690 + j * 34, y - 116), (1690 + j * 34, y - 78), (1718 + j * 34, y - 78), (1718 + j * 34, y - 116)], 4, WARM, a, t, 830 + j, .8, True, (*WARMD, a)) for j in range(2)]
        if k == 2: ink(cr, curve([(1300, y + 30), (1380, y - 60), (1500, y - 30), (1600, y - 90), (1760, y - 70)]), 5, COLD, a, t, 840, 1.6, f=a); [ink(cr, [(1530 - 34 * q, y - 88), (1530 + 34 * q, y - 20)], 9, RED, a, t, 841 + q, 1.2) for q in (-1, 1)]
        cr.restore()
    tag(cr, 'DRAWING', '', ease(seg(t, .2, .7)))


def dial(cr, t, d, kv):
    """The engine telegraph: the bridge moves the pointer, the engine room obeys."""
    ground(cr, t); cx, cy, r = 700, 520, 330; L = ['FULL', 'HALF', 'SLOW', 'STOP', 'SLOW', 'HALF', 'FULL']; ink(cr, [(cx - 60, cy + r - 10), (cx - 46, 1010), (cx + 46, 1010), (cx + 60, cy + r - 10)], 5, INK, 1, t, 850, 1, True, (*WARMD, 1))
    for q, w, f in ((r, 8, (*WARMD, 1)), (r - 34, 4, (*hexc('#E9E1CF'), 1))): ink(cr, [(cx + q * math.cos(u), cy + q * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 60)], w, INK, 1, t, 851 + q, 1, True, f)
    for k, l in enumerate(L):
        u = math.radians(-180 + k * 30); x, y = cx + (r - 92) * math.cos(u), cy + (r - 92) * math.sin(u); cr.save(); cr.translate(x, y); cr.rotate(u + math.pi / 2); lab(cr, l, 0, 10, 28, 1, DARK, 'c'); cr.restore()
        if k < 6: v = u + math.radians(15); ink(cr, [(cx + 130 * math.cos(v), cy + 130 * math.sin(v)), (cx + (r - 40) * math.cos(v), cy + (r - 40) * math.sin(v))], 2.4, DARK, .7, t, 860 + k, .5)
    a0, a1 = -90, -150; f = ease(seg(t, fl(kv, 's1', .8), fl(kv, 's1', .8) + .5)); g = ease(seg(t, fl(kv, 's1', .8) + 1.5, fl(kv, 's1', .8) + 2.1)); u = math.radians(a0 + (a1 - a0) * f + (90 + 30 - 30) * g * .66); ink(cr, [(cx, cy), (cx + (r - 128) * math.cos(u), cy + (r - 128) * math.sin(u))], 16, RED, 1, t, 870, .5); cr.set_source_rgba(*DARK, 1); cr.new_path(); cr.arc(cx, cy, 26, 0, 7); cr.fill()
    hand(cr, 'The engine telegraph', 1130, 440, 74, ease(seg(t, .2, .7))); lab(cr, 'It carried orders', 1134, 506, 34, ease(seg(t, .5, 1)), INK2, bold=False); lab(cr, 'down to the engine room.', 1134, 552, 34, ease(seg(t, .5, 1)), INK2, bold=False); tag(cr, 'DRAWING', 'Simplified, with English words', ease(seg(t, .2, .7)))


def sign(cr, t, d, kv):
    ground(cr, t); signpost(cr, 960, 1040, 2.1, t, ease(seg(t, .05, .4))); tag(cr, 'DRAWING', '', ease(seg(t, .2, .7)))


def letter(cr, t, d, kv):
    """If you had wanted to write to her that winter."""
    ground(cr, t); a = out(seg(t, .1, .7)); cr.save(); cr.translate(W / 2, H / 2 + 10 + (1 - a) * 300); cr.rotate(math.radians(-2.2)); w, h = 1180, 700
    for i in range(7): cr.set_source_rgba(0, 0, 0, .06 * a); rrect(cr, -w / 2 - i + 12, -h / 2 - i + 16, w + 2 * i, h + 2 * i, 5); cr.fill()
    cr.set_source_rgba(*PAPER, a); rrect(cr, -w / 2, -h / 2, w, h, 4); cr.fill(); cr.set_source_rgba(*hexc('#C9BFA8'), a); cr.set_line_width(2); cr.move_to(-w / 2, -h / 2); cr.line_to(0, -h / 2 + 250); cr.line_to(w / 2, -h / 2); cr.stroke() if False else cr.new_path()
    cr.set_source_rgba(*hexc('#A8402E'), a); cr.rectangle(w / 2 - 190, -h / 2 + 44, 140, 168); cr.fill(); cr.set_source_rgba(*PAPER, a); cr.set_line_width(4); cr.rectangle(w / 2 - 180, -h / 2 + 54, 120, 148); cr.stroke(); hand(cr, '2', w / 2 - 120, -h / 2 + 150, 84, a, PAPER, 'c'); lab(cr, 'CENTS', w / 2 - 120, -h / 2 + 184, 20, a, PAPER, 'c')
    for k in range(4): ink(cr, curve([(w / 2 - 420, -h / 2 + 90 + k * 30), (w / 2 - 330, -h / 2 + 78 + k * 30), (w / 2 - 240, -h / 2 + 96 + k * 30), (w / 2 - 130, -h / 2 + 84 + k * 30)]), 4, DARK, .55 * a, t, 880 + k, .8)
    T = fl(kv, 's1', .9)
    for i, (l, sz) in enumerate((('German Submarine UC-97', 78), ('Cherry Avenue and Weed Street', 66), ('Chicago, Illinois', 66))):
        b = ease(seg(t, T + i * .55, T + i * .55 + .5)); hand(cr, l, -430, 40 + i * 98, sz, a * b, hexc('#22364A'))
    cr.restore(); tag(cr, 'DRAWING', 'The address is from a Chicago history', ease(seg(t, .2, .7)))


def print_(cr, t, d, kv):
    """A smaller photograph, shown as a print on the slate, so it stays sharp."""
    ground(cr, t); im = tone(load(kv['file']), kv.get('tone')); w = fl(kv, 'w', 1180) * (1 + .035 * t / max(d, .1)); h = w * im.shape[0] / im.shape[1]; x, y = fl(kv, 'x', W / 2), fl(kv, 'y', H / 2 - 16); cr.save(); cr.translate(x, y); cr.rotate(math.radians(fl(kv, 'rot', -.8))); b = 22
    for i in range(8): cr.set_source_rgba(0, 0, 0, .06); rrect(cr, -w / 2 - b - i + 12, -h / 2 - b - i + 16, w + 2 * b + 2 * i, h + 2 * b + 2 * i, 4); cr.fill()
    cr.set_source_rgba(*PAPER, 1); cr.rectangle(-w / 2 - b, -h / 2 - b, w + 2 * b, h + 2 * b); cr.fill(); cr.restore(); paste(cr, im, x, y, w, 1, fl(kv, 'rot', -.8), 0)
    if kv.get('cap'): hand(cr, kv['cap'], fl(kv, 'cx', x), fl(kv, 'cy', y + h / 2 + 96), fl(kv, 'cs', 54), ease(seg(t, .5, 1)), INK, kv.get('al', 'c'))
    tag(cr, kv.get('kind', 'PHOTO'), kv.get('line', ''), ease(seg(t, .2, .7)))


def pano(cr, t, d, kv):
    """A long panorama: the camera walks along it."""
    ground(cr, t); im = tone(load(kv['file']), kv.get('tone')); h = fl(kv, 'h', 620); s = h / im.shape[0]; w = im.shape[1] * s; f = ease(t / d) * .4 + (t / d) * .6; x0 = -(w - W) * (fl(kv, 'a', 0) + (fl(kv, 'b', 1) - fl(kv, 'a', 0)) * f); y0 = (H - h) / 2 - 20; M = np.array([[s, 0, x0], [0, s, 0]], np.float64); fr = cv2.warpAffine(im, M, (W, int(h)), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); b = cv2.cvtColor(fr, cv2.COLOR_RGB2BGRA)
    cr.set_source_surface(cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, W, int(h), W * 4), 0, y0); cr.paint(); ink(cr, [(-20, y0), (W + 20, y0)], 4, INK, .8, t, 890, 1); ink(cr, [(-20, y0 + h), (W + 20, y0 + h)], 4, INK, .8, t, 891, 1); tag(cr, kv.get('kind', 'PHOTO'), kv.get('line', ''), ease(seg(t, .2, .7)))


def desk(cr, t, d, kv):
    """The newspapers we read, laid down one by one."""
    ground(cr, t)
    for i, (n, x, y, w, r) in enumerate((('sun-1919-04-28-p18', 430, 560, 620, -5), ('herald-1921-06-19-p55', 1500, 560, 600, 5), ('tribune-1921-06-08-p1', 960, 590, 680, -.8))):
        a = out(seg(t, .1 + i * .5, .6 + i * .5))
        if a > 0: paste(cr, page_levels(n)[1], x, y - (1 - a) * 90, w * (1 + .04 * (1 - a)), min(1, a * 2), r + 3 * (1 - a))
    tag(cr, 'NEWSPAPERS', 'The Sun, 1919. New York Tribune and New York Herald, 1921', ease(seg(t, .2, .7)))


def radio(cr, t, d, kv):
    ground(cr, t); x, y = 620, 620; a = ease(seg(t, .05, .4)); ink(cr, [(x - 330, y + 220), (x - 330, y - 170), (x + 330, y - 170), (x + 330, y + 220)], 6, INK, a, t, 910, 1.4, True, (*WARMD, a)); q = [(x - 170 + 105 * math.cos(u), y + 20 + 105 * math.sin(u)) for u in np.linspace(0, 6.28, 40)]; ink(cr, q, 5, INK, a, t, 911, 1, True, (*DARK, a))
    for k in range(5): ink(cr, [(x - 250 + abs(k - 2) * 12, y - 40 + k * 30), (x - 90 - abs(k - 2) * 12, y - 40 + k * 30)], 3, INK2, a, t, 912 + k)
    ink(cr, [(x + 10, y - 90), (x + 280, y - 90), (x + 280, y - 10), (x + 10, y - 10)], 4, INK, a, t, 920, .8, True, (*hexc('#E9DFC6'), a)); u = x + 40 + 200 * (.5 + .3 * math.sin(t * 1.3)); ink(cr, [(u, y - 84), (u, y - 16)], 4, RED, a, t, 921)
    for k in (0, 1): ink(cr, [(x + 80 + k * 130 + 34 * math.cos(v), y + 110 + 34 * math.sin(v)) for v in np.linspace(0, 6.28, 24)], 4, INK, a, t, 922 + k, .8, True, (*DARK, a))
    for k in range(3): f = (t * .8 + k / 3) % 1; ink(cr, [(x + 330 + (40 + 110 * f) * math.cos(v), y + 20 + (60 + 170 * f) * math.sin(v)) for v in np.linspace(-.6, .6, 16)], 5, COLD, a * (1 - f), t, 925 + k, 1)
    b = ease(seg(t, fl(kv, 's1', 1), fl(kv, 's1', 1) + .5)); hand(cr, kv.get('big', '\u201cNever found\u201d'), 1440, 570, 104, b, INK, 'c'); lab(cr, kv.get('sub', 'A public radio station in Michigan, November 2024'), 1440, 636, 26, b, INK2, 'c'); tag(cr, 'DRAWING', '', ease(seg(t, .2, .7)))


def fake(cr, t, d, kv):
    """The story of 2016 on a phone, and what was wrong with it."""
    ground(cr, t); a = out(seg(t, .05, .5)); x, y, w, h = 300, 110 + (1 - a) * 200, 470, 830; cr.set_source_rgba(*DARK, a); rrect(cr, x, y, w, h, 46); cr.fill(); ink(cr, [(x + 26, y + 4), (x + w - 26, y + 4), (x + w - 3, y + 30), (x + w - 3, y + h - 30), (x + w - 26, y + h - 4), (x + 26, y + h - 4), (x + 3, y + h - 30), (x + 3, y + 30)], 6, INK, a, t, 930, 1, True)
    cr.set_source_rgba(*hexc('#E8EAEC'), a); cr.rectangle(x + 28, y + 70, w - 56, h - 140); cr.fill(); cr.set_source_rgba(*hexc('#5C7488'), a); cr.rectangle(x + 28, y + 150, w - 56, 270); cr.fill(); cr.save(); cr.rectangle(x + 28, y + 150, w - 56, 270); cr.clip(); uboat(cr, x + 60, y + 330, 520, t, a * .9, parts=('rail', 'scope'), body=(*hexc('#33424E'), a)); sea(cr, x + 20, x + w, y + 340, t, 2, a * .8); cr.restore(); lab(cr, 'SHARED 2016', x + 48, y + 122, 24, a, hexc('#4A545C'))
    for i, l in enumerate(('Nazi submarine', 'found at the', 'bottom of', 'Lake Ontario!')): lab(cr, l, x + 48, y + 484 + i * 58, 46, a, DARK, fam=DISP)
    q = ease(seg(t, fl(kv, 'st', .4), fl(kv, 'st', .4) + .18))
    if q > 0: cr.save(); cr.translate(x + w / 2 + 10, y + 420); cr.rotate(-.22); k = 1.5 - .5 * q; cr.scale(k, k); cr.set_source_rgba(*RED, q); cr.set_line_width(11); rrect(cr, -190, -78, 380, 156, 12); cr.stroke(); font(cr, DISP, 124, True); ctext(cr, 'FAKE', 0, 44); cr.restore()
    for i, (l1, l2, tt) in enumerate((('The photograph', 'A Russian submarine', fl(kv, 's1', 5)), ('The boat in the story', 'Never existed', fl(kv, 's2', 8)))): b = ease(seg(t, tt, tt + .5)); lab(cr, l1, 960, 380 + i * 230, 34, b, INK2); hand(cr, l2, 956, 470 + i * 230, 92, b)
    tag(cr, 'DRAWING', 'Fact-checked by Lead Stories, February 2016', ease(seg(t, .2, .7)))


def fish(cr, t, d, kv):
    """August 1943: the old gunboat takes a president fishing."""
    ground(cr, t); y = 560; cr.set_source_rgba(*COLDD, .35); cr.rectangle(0, y, W, H - y); cr.fill(); b = 4 * math.sin(t * 1.4); gunboat(cr, 520, y + b, 900, t); sea(cr, 40, W - 40, y + 6, t, 1); ink(cr, [(1362, y - 116 + b), (1560, y - 230 + b)], 6, WARM, 1, t, 940, .8); q = math.sin(t * 2.2); ink(cr, curve([(1560, y - 230 + b), (1590, y - 60), (1600 + 8 * q, y + 170)]), 2.4, INK, .9, t, 941, .4)
    for k, (fx_, fy_, sc) in enumerate(((1620, y + 200, 1.3), (1180, y + 330, .8), (700, y + 260, .9))):
        xx = fx_ + (0 if k == 0 else 40 * math.sin(t * .6 + k)); ink(cr, [(xx, fy_), (xx + 36 * sc, fy_ - 20 * sc), (xx + 84 * sc, fy_ - 6 * sc), (xx + 112 * sc, fy_ - 24 * sc), (xx + 108 * sc, fy_ + 22 * sc), (xx + 84 * sc, fy_ + 6 * sc), (xx + 36 * sc, fy_ + 20 * sc)], 3.4, INK, 1 if k == 0 else .6, t, 945 + k, .8, True, (*(WARM if k == 0 else COLDD), .9))
    hand(cr, 'August 1943', 130, 190, 84, ease(seg(t, .2, .7))); lab(cr, 'President Roosevelt goes fishing', 134, 244, 32, ease(seg(t, fl(kv, 's1', 1), fl(kv, 's1', 1) + .5)), INK2); tag(cr, 'DRAWING', 'According to the Wisconsin Marine Historical Society', ease(seg(t, .2, .7)))


def harbor(cr, t, d, kv):
    """Harbor Beach, July 1919: a small town walks out along the pier to see her. n = how many people, z = how close."""
    ground(cr, t); z = fl(kv, 'z', 1.0) * (1 + .03 * t / max(d, .1)); cr.save(); cr.translate(W / 2, 700); cr.scale(z, z); cr.translate(-W / 2, -700); y = 760
    cr.set_source_rgba(*COLDD, .30); cr.rectangle(-200, y + 40, W + 400, 600); cr.fill(); ink(cr, curve([(-100, y - 10), (160, y - 60), (420, y - 24), (560, y + 20)]), 4, INK, .8, t, 960, 1.4)
    for k, (hx, hw) in enumerate(((60, 90), (190, 74), (310, 84))): hy = y - 50 - 8 * (k == 1); ink(cr, [(hx, hy + 40), (hx, hy - 20), (hx + hw / 2, hy - 58), (hx + hw, hy - 20), (hx + hw, hy + 40)], 3.6, INK, 1, t, 962 + k, .9, True, (*hexc('#39434D'), 1))
    ink(cr, [(250, y + 6), (1760, y + 6), (1760, y + 58), (250, y + 58)], 4.4, INK, 1, t, 966, 1, True, (*hexc('#333D46'), 1)); [ink(cr, [(x, y + 58), (x, y + 120)], 6, INK2, .8, t, 970 + i, .8) for i, x in enumerate(range(330, 1760, 150))]
    lighthouse(cr, 1640, y + 4, 1.55, t); uboat(cr, 900, y + 96, 700, t, 1, parts=('gun', 'scope', 'rail', 'num')); sea(cr, 40, W - 40, y + 128, t, 3); r = np.random.default_rng(9); n = int(fl(kv, 'n', 70))
    for i in range(n):
        x = 270 + ((r.uniform(0, 1) * 1220 + t * r.uniform(16, 40)) % 1220); yy = y + 2 + r.uniform(-5, 7); h = r.uniform(38, 52) * (.72 if r.random() < .22 else 1); b = 2 * math.sin(t * 7 + i); c = [INK, INK2, WARM, COLD][int(r.integers(0, 4))]
        w = math.sin(t * 7 + i) * h * .10; cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.new_path(); cr.set_source_rgba(*c, .95); cr.set_line_width(h * .10)
        for q in (w, -w): cr.move_to(x, yy - h * .42 + b); cr.line_to(x + q, yy); cr.stroke()
        cr.set_line_width(h * .24); cr.move_to(x, yy - h * .42 + b); cr.line_to(x, yy - h * .66 + b); cr.stroke(); cr.set_source_rgba(*hexc('#D9C3A6'), 1); cr.arc(x, yy - h * .90 + b, h * .115, 0, 7); cr.fill(); cr.set_source_rgba(*INK, .95); cr.set_line_width(h * .065); cr.move_to(x - h * .17, yy - h * .97 + b); cr.line_to(x + h * .17, yy - h * .97 + b); cr.stroke(); cr.rectangle(x - h * .09, yy - h * 1.09 + b, h * .18, h * .11); cr.fill()
    cr.restore()
    if kv.get('big'): hand(cr, kv['big'], W / 2 - 60, 250, 120, ease(seg(t, .3, .8)), INK, 'c'); hand(cr, kv.get('sub', ''), W / 2 - 60, 330, 58, ease(seg(t, .6, 1.1)), COLD, 'c')
    tag(cr, 'DRAWING', kv.get('line', 'Harbor Beach, Michigan, July 1919'), ease(seg(t, .2, .7)))


def steam(cr, t, d, kv):
    """The passenger steamer, as built."""
    ground(cr, t); steamer(cr, 330, 780, 1260, t, ease(seg(t, .1, .6))); sea(cr, 80, W - 80, 790, t, 3); hand(cr, kv.get('big', 'Port Huron, 1903'), 130, 200, 92, ease(seg(t, .3, .8)), WARM); lab(cr, kv.get('sub', ''), 134, 256, 34, ease(seg(t, .7, 1.2)), INK2); tag(cr, 'DRAWING', 'Simplified', ease(seg(t, .2, .7)))


def over(cr, t, d, kv):
    """Words over any picture: cap (hand lettering, low on the left), ask (subscribe, like)."""
    if kv.get('cap') and kv['_kind'] != 'print':
        L = kv['cap'].split('|'); sz = fl(kv, 'cs', 84); a = ease(seg(t, fl(kv, 'cat', .4), fl(kv, 'cat', .4) + .5)); y0 = fl(kv, 'cy', H - 150 - (len(L) - 1) * sz * 1.08); g = cairo.LinearGradient(0, y0 - sz * 2.2, 0, H)
        for o, v in ((0, 0), (.45, .62), (1, .80)): g.add_color_stop_rgba(o, *DARK, v * a)
        cr.set_source(g); cr.rectangle(0, y0 - sz * 2.2, W, H); cr.fill()
        for i, l in enumerate(L): hand(cr, l, 64 if kv.get('ca') != 'c' else W / 2, y0 + i * sz * 1.08, sz, a, INK, kv.get('ca', 'l'))
        tag(cr, kv.get('kind', {'pic': 'ILLUSTRATION', 'film': 'REAL FILM'}.get(kv['_kind'], '')), kv.get('line', '1917. U-35, another U-boat. National Archives' if kv['_kind'] == 'film' else ''), a)
    if kv.get('ask'):
        a = ease(seg(t, fl(kv, 'aat', .7), fl(kv, 'aat', .7) + .5)) * (1 - ease(seg(t, d - .5, d))); s_ = kv['ask']; font(cr, HAND, 58); w = tw(cr, s_) + 150; x, y = W / 2 - w / 2, 830; cr.set_source_rgba(*DARK, .92 * a); rrect(cr, x, y, w, 112, 6); cr.fill(); cr.set_source_rgba(*INK, .5 * a); cr.set_line_width(2); rrect(cr, x + 8, y + 8, w - 16, 96, 3); cr.stroke(); p = ease(seg(t, fl(kv, 'aat', .7) + .7, fl(kv, 'aat', .7) + 1.2)); ink(cr, [(x + 40, y + 40), (x + 74, y + 40), (x + 74, y + 74), (x + 40, y + 74)], 4, INK, a, t, 950, .8, True)
        if p > 0: ink(cr, [(x + 44, y + 56), (x + 58, y + 70), (x + 90, y + 30)], 8, WARM, a, t, 951, .8, f=p)
        hand(cr, s_, x + 106, y + 76, 58, a)


# ---------------------------------------------------------------- the Atlas, the QR code, the end screen
@functools.lru_cache(None)
def qr_matrix():
    import segno
    return [[bool(c) for c in row] for row in segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m').matrix]


def draw_qr(cr, x0, y0, size, a):
    m = qr_matrix(); n = len(m); q = 3; c = size / (n + 2 * q); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill(); cr.set_source_rgba(0, 0, 0, a)
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            if v: cr.rectangle(x0 + (j + q) * c, y0 + (i + q) * c, c + .4, c + .4)
    cr.fill()


def paste(cr, im, x, y, w, a=1.0, rot=0.0, sh=1.0):
    """A sheet of paper laid on the frame, x, y = its centre."""
    s = w / im.shape[1]; q = im if s > .62 else cv2.resize(im, None, fx=max(s, .02) * 1.0, fy=max(s, .02) * 1.0, interpolation=cv2.INTER_AREA); z = w / q.shape[1]; h = q.shape[0] * z; cr.save(); cr.translate(x, y); cr.rotate(math.radians(rot))
    for i in range(7): cr.set_source_rgba(0, 0, 0, .065 * a * sh); rrect(cr, -w / 2 - i + 10, -h / 2 - i + 14, w + 2 * i, h + 2 * i, 3 + i); cr.fill()
    cr.scale(z, z); b = cv2.cvtColor(q, cv2.COLOR_RGB2BGRA); cr.set_source_surface(cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0], b.shape[1] * 4), -q.shape[1] / 2, -q.shape[0] / 2); cr.paint_with_alpha(a); cr.restore()


def shade(cr, y0, y1, a):
    g = cairo.LinearGradient(0, y0, 0, y1); g.add_color_stop_rgba(0, *DARK, 0); g.add_color_stop_rgba(1, *DARK, a); cr.set_source(g); cr.rectangle(0, y0, W, H - y0); cr.fill()


def atlas(cr, t, d, kv):
    """The real wall map; the camera goes down to Lake Michigan; her page slides in; then the code. pg, qr = times."""
    im = load('video-18/atlas/wall-map.jpg'); f = ease(seg(t, fl(kv, 'z0', .7), fl(kv, 'z1', 4.4))); z = .85 * (2.75 / .85) ** f; cx = .5 + (.445 - .5) * f; cy = .5 + (.72 - .5) * f; ih, iw = im.shape[:2]; s = W / iw * 1.0 * z; M = np.array([[s, 0, W / 2 - cx * iw * s], [0, s, H / 2 - cy * ih * s]], np.float64)
    if s < .75: k = ('atlas', 'h'); _HALF.setdefault(k, cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); im = _HALF[k]; M[:, :2] *= 2
    fr = slate_tex()[60:60 + H, 80:80 + W].copy(); cv2.warpAffine(im, M, (W, H), fr, flags=cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_TRANSPARENT); blit(cr, fr)
    p, q = fl(kv, 'pg', 5.4), fl(kv, 'qr', 7.8); a = out(seg(t, p, p + .7)); b = ease(seg(t, q, q + .5))
    if a > 0: x0, y0 = W / 2 + (.345 - cx) * iw * (W / iw) * z, H / 2 + (.835 - cy) * ih * (W / iw) * z; cr.set_source_rgba(*DARK, .38 * a); cr.paint(); paste(cr, load('video-18/atlas/page-53.jpg'), 800 + (1 - a) * 1500, 130 + 763, 1180, 1, .5 - 1.5 * (1 - a)); shade(cr, 700, 798, ease(seg(t, p - .5, p))); hand(cr, 'Fifty wrecks, and now a U-boat', 800, 940, 84, a, INK, 'c')      # the story stays covered: it would give the secret away
    if b > 0: cr.set_source_rgba(*DARK, .94 * b); rrect(cr, 1428, 150, 456, 660, 8); cr.fill(); draw_qr(cr, 1446, 168, 420, b); hand(cr, 'The Great Lakes', 1656, 654, 42, b, INK, 'c'); hand(cr, 'Shipwreck Atlas', 1656, 704, 42, b, INK, 'c'); lab(cr, 'First line under this video', 1656, 766, 27, b, WARM, 'c')
    tag(cr, 'OUR ATLAS', 'Fifty wrecks on one map', ease(seg(t, .2, .7)) * (1 - a))


def end(cr, t, d, kv):
    """The last twenty seconds: a white-ink frame for the next film, and the code."""
    ground(cr, t); a = ease(seg(t, .2, .8)); bw, bh, bx, by = 880, 495, W - 110 - 880, 150; cr.set_source_rgba(*DARK, .9 * a); rrect(cr, bx - 12, by - 12, bw + 24, bh + 24, 8); cr.fill()
    ink(cr, [(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh)], 5, INK, a, t, 900, 1.4, True); hand(cr, kv.get('next', 'The ship full of new cars'), bx + bw / 2, by + bh + 86, 56, a, INK, 'c')
    hand(cr, 'Watch next', 110, 236, 92, a, COLD); draw_qr(cr, 114, 300, 400, a); hand(cr, 'The Great Lakes', 114, 770, 48, a); hand(cr, 'Shipwreck Atlas', 114, 826, 48, a); lab(cr, 'Fifty wrecks on one map. The link is', 116, 880, 25, a, INK2, bold=False); lab(cr, 'the first line under this video.', 116, 914, 25, a, INK2, bold=False)
    uboat(cr, bx + 30 - 14 * ((t * .5) % 40), 940, 470, t, a * .9, parts=('gun', 'rail', 'scope')); sea(cr, bx - 60, W - 60, 948, t, 2, a * .9)


# ---------------------------------------------------------------- putting it together
SHOTS = {'card': card, 'pic': pic, 'film': film, 'news': news, 'map': map_, 'boat': boat, 'six': six, 'seven': seven, 'two': two, 'days': days, 'crowd': crowd, 'sonar': sonar, 'area': area, 'depth': depth, 'quote': quote, 'atlas': atlas, 'end': end,
         'date': date, 'war': war, 'answer': answer, 'dial': dial, 'sign': sign, 'letter': letter, 'print': print_, 'pano': pano, 'desk': desk, 'radio': radio, 'fake': fake, 'fish': fish, 'steam': steam, 'harbor': harbor}
NOPLATE = ('card', 'days', 'atlas', 'end', 'quote', 'date', 'answer')
# when the plate changes: section, words, days left, date on the plate, heading. None = the plate goes away.
EVENTS = [(2, 'that was day one', 366, '23 MARCH 1919'), (3, 'on the third of april', 355, '3 APRIL 1919'), (3, 'two days short of new york', 333, '25 APRIL 1919'), (3, 'on sunday the twenty seventh', 331, '27 APRIL 1919'), (3, 'two days later the german boats', 329, '29 APRIL 1919'), (3, 'in early may', 320, 'EARLY MAY 1919'),
          (4, 'in the middle of may', 312, 'MID-MAY 1919'), (4, 'by the time she came up', 268, '29 JUNE 1919'), (5, 'none of it was true', None, ''), (6, 'on the ninth of july', 258, '9 JULY 1919'), (6, 'in august she turned south', 221, 'AUGUST 1919'), (6, 'she got there in the last week', 211, 'LATE AUGUST 1919'),
          (7, 'in the winter of nineteen twenty', 68, 'WINTER 1920'), (7, 'in march of nineteen twenty her year', 0, '23 MARCH 1920'), (8, 'she got one more summer', None, ''), (10, 'the u boat had been towed', 24, '7 JUNE 1921', 'BEFORE THE LAST DAY'), (11, 'almost at once', None, '')]
PLATE = []


def corner(cr, T, a=1.0):
    e = None; prev = None
    for q in PLATE:
        if q[0] <= T: prev = e; e = q
    if not e or (e[1] is None and T - e[0] > .4): return
    show = e if e[1] is not None else prev
    if show is None: return
    first = prev is None or prev[1] is None; u = T - e[0]; a *= ease(u / .4) if first and e[1] is not None else 1 - ease(u / .4) if e[1] is None else 1
    red = show[1] == 0; plate(cr, 56, 46, show[1], show[2], a, min(1, u / .9) if e[1] is not None and not first else 1.0, RED if red or len(show) > 3 and show[3] else COLD, show[3] if len(show) > 3 and show[3] and False else 'DAYS LEFT', None if first else prev[1])


def render_spec(desc, key, T0=0.0):
    kind, kv = spec(desc); kv['_kind'] = kind; fn = SHOTS[kind]; np_ = kind in NOPLATE or kv.get('plate') == 'no'

    def go(cr, t, d):
        cr.new_path(); fn(cr, t, d, kv); over(cr, t, d, kv)
        if not np_: corner(cr, T0 + t)
    return go


def _find(words, p, k0=0, n=1):
    p = p.split(); c = 0
    for k in range(k0, len(words) - len(p) + 1):
        if words[k:k + len(p)] == p:
            c += 1
            if c == n: return k
    raise KeyError(' '.join(p))


def _when(tl, al, sec, k):
    """The film second at which word k of a section is spoken."""
    s = next(q for q in tl['sections'] if q['sec'] == sec); x = al[str(sec)]['start'][k]; b = [(at, e) for at, e, kk in s['inserts'] if kk <= k]
    if b: x = max(x, max(at for at, _ in b))
    return s['start'] + x + sum(e for _, e in b)


def sync(desc, shot, tl, al):
    """Replace every ~word_word(#n)(+x) by the moment that phrase is spoken, in seconds from the start of the shot."""
    if '~' not in desc: return desc
    words = al[str(shot['sec'])]['words']; k0 = shot.get('word', 0)

    def f(m):
        try: k = _find(words, m[1].replace('_', ' '), k0, int(m[2] or 1))
        except KeyError: raise KeyError((shot.get('gid'), m[0]))
        return '%.2f' % max(.05, _when(tl, al, shot['sec'], k) - shot['T'] + float(m[3] or 0))
    return re.sub(r"~([a-z']+(?:_[a-z']+)*)(?:#(\d))?([+-][\d.]+)?", f, desc)


_DESC = {}


def fx(g):
    """Quiet sounds for a shot: [(seconds, kind)], from the same word-synced spec as the picture."""
    kind, kv = spec(_DESC[g['gid']]); d = g['dur_final']; ev = []; T0 = g['T']
    if kind in ('card', 'film'): ev.append((0.0, 'projector:%.2f' % d))
    if kind == 'news': ev.append((0.0, 'paper')); ev += [(float(h.partition('@')[2] or .8), 'pencil') for h in kv.get('hl', '').split('|') if h]
    if kind == 'days': ev += [(fl(kv, 'm0', .4), 'flap')] if kv.get('from') else [(.1, 'flap')]
    if kind not in NOPLATE: ev += [(e[0] - T0, 'flap') for e in PLATE if e[1] is not None and T0 <= e[0] < T0 + d]
    if kind == 'map' or kv.get('ring'): ev.append((float(kv['ring'].partition('@')[2] or .8) if kv.get('ring') else .3, 'pencil'))
    if kind == 'boat' and kv.get('mode') == 'strip': ev += [(fl(kv, 's%d' % i, i), 'knock') for i in (1, 2, 3, 4)]
    if kind == 'seven': ev += [(fl(kv, 't1', .4) + i * fl(kv, 'sp', .28), 'tick') for i in range(7)] + ([(fl(kv, 'x', 0), 'pencil')] if kv.get('x') else [])
    if kind == 'six' and kv.get('go'): ev += [(fl(kv, 'go', 0) + i * .3, 'knock') for i in range(5)]
    if kind == 'atlas': ev += [(fl(kv, 'pg', 5.4), 'paper')]
    if kind == 'area': ev.append((fl(kv, 'f1', 4), 'ping'))
    if kind == 'sonar': ev += [(fl(kv, 's2', 2.4) + i * 3.0, 'ping') for i in range(5)]
    for q in [x for x in kv.get('gun', '').split(',') if x]: ev.append((float(q), 'gun'))
    return [(t, k) for t, k in ev if 0 <= t < d - .05]


def _build():
    a = os.path.join(V18, 'voice', 'word-timings.json'); p = os.path.join(os.environ.get('BUILD_DIR', os.path.join(V18, 'build')), 'timeline.json')
    if not (os.path.exists(a) and os.path.exists(p)): return
    al, tl = json.load(open(a)), json.load(open(p)); PLATE.clear()
    for e in EVENTS: PLATE.append((_when(tl, al, e[0], _find(al[str(e[0])]['words'], e[1])), e[2], e[3], e[4] if len(e) > 4 else ''))
    for s in tl['shots']:
        if s.get('kind') == 'G': d = sync(s['desc'], s, tl, al); _DESC[s['gid']] = d; G[s['gid']] = render_spec(d, s['gid'], s['T'])


_build()
