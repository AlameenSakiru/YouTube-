"""Video 20 graphics: "the walk".

We Drained Green Bay. Here's What Was Hidden at the Bottom. One tiny walker in a yellow raincoat crosses the empty bay in a day and
a night, and the light goes with them: morning in Death's Door, gold at the empty place, dusk, night, a pale morning at the city.
  fly       a flight over NOAA's real depths (video20_land.py); the water level can fall or rise; path, places, depth numbers
  flat      the same ground from above, with places, routes, areas
  pic       a painting (ILLUSTRATION, the owner's Flow pictures), full frame, with words or the water that would be over your head
  (more kinds further down: chap, ruler, lines, rivercut, lift, bars, cal, fates, doc, route, atlas, end)
Spec: "kind; key=value; ...". ~word_word = the moment these words are spoken (seconds from the start of the shot).
Every frame says what it is: REAL DEPTHS (NOAA), ILLUSTRATION, DRAWING, or the document it quotes.
"""
import os, json, math, functools, re
import numpy as np
import cairo
import cv2
import video20_land as L
import video20_draw as D
from video20_base import ease, out, seg, on, mix, spec, fl, font, tw, text, wrap, rrect, poly, pixels, blit, hexc, load, kenburns, _find, _when, sync

cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V20 = os.path.join(ROOT, 'video-20')
W, H, FPS = 1920, 1080, 30
G = {}
CREAM = hexc('#FBF3E2'); INK = hexc('#1D1A17'); YEL = hexc('#FFC928'); YELD = hexc('#C98A12'); LAKE = hexc('#2D7F8E'); LAKED = hexc('#0F3B48'); RED = hexc('#C2452D'); MUD = hexc('#9A8468'); NIGHT = hexc('#0E1524'); PAPER = hexc('#F1E6CF')
HEAD, SEMI, ITAL, DISP, BODY, BOLD = 'Caslon20 Bold', 'Caslon20', 'Caslon20 Italic', 'Caslon20 Display', 'Alegreya20 Medium', 'Alegreya20 Bold'

# ---------------------------------------------------------------- places and ways (positions of wrecks are approximate areas)
PLACE = {'door': (45.295, -86.965), 'pilot': (45.2842, -86.9190), 'empty': (45.212, -87.400), 'jennibel': (45.130, -87.420), 'hackley': (45.078, -87.460), 'newman': (45.050, -87.488), 'brown': (44.968, -87.550), 'city': (44.545, -87.990),
         'washington': (45.380, -86.900), 'rock': (45.412, -86.822), 'chambers': (45.187, -87.357), 'green': (45.0590, -87.4977), 'escanaba': (45.745, -87.055), 'menominee': (45.100, -87.605), 'peshtigo': (45.054, -87.749), 'oconto': (44.892, -87.850), 'eggharbor': (45.047, -87.290), 'suamico': (44.710, -88.000), 'sturgeon': (44.880, -87.400)}
WALK = [PLACE['door'], (45.320, -87.040), (45.295, -87.160), PLACE['empty'], PLACE['jennibel'], PLACE['hackley'], PLACE['newman'], PLACE['brown'], (44.80, -87.72), (44.66, -87.90), (44.575, -87.975), PLACE['city']]
RIVER = [(45.760, -87.015), (45.700, -87.040), (45.660, -87.054), (45.620, -87.059), (45.580, -87.062), (45.540, -87.060), (45.505, -87.045), (45.475, -87.020), (45.450, -86.985), (45.440, -86.940), (45.440, -86.880), (45.446, -86.830), (45.436, -86.795), (45.405, -86.778), (45.380, -86.745), (45.360, -86.700)]


def miles(a, b): return math.hypot((b[0] - a[0]) * L.KY, (b[1] - a[1]) * L.KX) / 1609.344


def along(P, step=.12):
    """Points every step miles along a line of places: (mile, lat, lon)."""
    o, m = [], 0.0
    for a, b in zip(P, P[1:]):
        d = miles(a, b); n = max(1, int(d / step)); o += [(m + d * i / n, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]; m += d
    return o + [(m, *P[-1])]


def smooth(P, n=8):
    """A softer line through the same places."""
    Q = [P[0]] + list(P) + [P[-1]]; o = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = (np.array(Q[i + k]) for k in (-1, 0, 1, 2))
        for j in range(n): t = j / n; o.append(tuple(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    return o + [P[-1]]


WAY = along(smooth(WALK)); RIV = along(smooth(RIVER), .25)


def mile_of(name): p = PLACE[name]; return min(WAY, key=lambda q: miles(q[1:], p))[0]


# ---------------------------------------------------------------- words on pictures
def shade(cr, x, y, w, h, a=.5, r=1.0):
    """A soft dark cloud behind words, so that they can be read on any picture."""
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, .04, .05, .07, a); g.add_color_stop_rgba(.55, .04, .05, .07, a * .62); g.add_color_stop_rgba(1, .04, .05, .07, 0)
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.scale(max(1, w * .75) * r, max(1, h * 1.05) * r); cr.set_source(g); cr.arc(0, 0, 1, 0, 7); cr.fill(); cr.restore()


def put(cr, s, x, y, size, fam=HEAD, c=CREAM, a=1.0, al='l', ls=0, sh=.55):
    """One line of text with a soft shadow; gives its width."""
    if a <= 0 or not s: return 0
    s = s.replace("'", '’'); font(cr, fam, size); w = tw(cr, s, ls); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]
    if sh > 0:
        for dx, dy, k in ((0, size * .035 + 1, .55), (0, size * .07 + 2, .30), (size * .03, size * .05, .25)): cr.set_source_rgba(.03, .04, .06, sh * k * a); text(cr, s, x0 + dx, y + dy, ls)
    cr.set_source_rgba(*c, a); text(cr, s, x0, y, ls); return w


def para(cr, s, x, y, size, width, fam=BODY, c=CREAM, a=1.0, lh=1.28, al='l', sh=.55):
    font(cr, fam, size); Q = [q for part in s.split('|') for q in wrap(cr, part, width)]
    for i, l in enumerate(Q): put(cr, l, x, y + i * size * lh, size, fam, c, a, al, sh=sh)
    return y + len(Q) * size * lh


def tag(cr, kind, line='', a=1.0):
    """Every frame says what it is."""
    if a <= 0 or not kind: return
    cr.save(); cr.identity_matrix(); tag_(cr, kind, line, a); cr.restore()                          # the label stands still, also when the drawing comes closer


def tag_(cr, kind, line, a):
    x, y = 50, H - 74; font(cr, BOLD, 23); kw = tw(cr, kind, 1.6); font(cr, BODY, 25); lw = tw(cr, line) if line else 0; rrect(cr, x, y, kw + 32 + (lw + 26 if line else 0), 44, 8); cr.set_source_rgba(.05, .06, .08, .62 * a); cr.fill()
    put(cr, kind, x + 16, y + 30, 23, BOLD, YEL, a, ls=1.6, sh=0); line and put(cr, line, x + kw + 34, y + 30, 25, BODY, CREAM, a, sh=0)


@functools.lru_cache(1)
def canvas():
    """The weave of a canvas and darker corners, over every flight and painting, so that they look like one film."""
    r = np.random.default_rng(1871); n = r.normal(0, 1, (H, W)).astype(np.float32); a = cv2.GaussianBlur(n, (0, 0), sigmaX=2.6, sigmaY=.6); b = cv2.GaussianBlur(n, (0, 0), sigmaX=.6, sigmaY=2.6); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 + .008 * a / a.std() + .008 * b / b.std() - .22 * np.clip(np.hypot((x - W / 2) / (W * .62), (y - H / 2) / (H * .68)) - .60, 0, 1); return np.repeat((np.clip(v, 0, 1.1) * 200).astype(np.uint8)[..., None], 3, 2)


def weave(im): return cv2.multiply(im, canvas(), scale=1 / 200)


_S, _C = 1.17, 1.09
_VIV = np.float32([[_C * ((1 - _S) * w + (_S if i == j else 0)) for j, w in enumerate((.30, .59, .11))] + [128 * (1 - _C) - 2] for i in range(3)])


def vivid(im):
    """A little more contrast and colour for the landscapes: they are seen on small screens."""
    return cv2.transform(im, _VIV)


# ---------------------------------------------------------------- flights
def rng(s):
    """'1.2-4' -> [1.2, 4]; a first number below zero is allowed: '-1-.1'."""
    m = re.match(r'^\s*(-?[\d.]+)-(-?[\d.]+)\s*$', s); return [float(m[1]), float(m[2])] if m else [float(s), float(s) + .01]


def key(s):
    """lat,lon,height,heading,horizon,fov - or easier: @place,km,heading,height,row,fov = stand so many km before a place, so that it is seen at this row (share of the picture's height)."""
    s = s.strip()
    if not s.startswith('@'): return [float(v) for v in s.split(',')]
    v = s[1:].split(','); la, lo = PLACE[v[0].strip()] if v[0].strip() in PLACE else tuple(float(q) for q in v[0].split('/')); km, hd, z, ty, fv = [float(q) for q in v[1:6]]; f = W / 2 / math.tan(math.radians(fv) / 2); a = math.radians(hd)
    return [la - km * 1000 * math.cos(a) / L.KY, lo - km * 1000 * math.sin(a) / L.KX, z, hd, ty - f * (z - spot(la, lo)) / (km * 1000) / H, fv]


@functools.lru_cache(64)
def spot(la, lo):
    """Drawn height of the empty ground at a place."""
    _z, h = L.ground(); x, y = L.xy(la, lo); return float(h[int(-y / L.CELL), int(x / L.CELL)])


def camera(kv, t, d):
    """a > b (> c): lat, lon, height, heading, horizon, field of view."""
    K = [key(kv[k]) for k in 'abc' if k in kv]
    if len(K) == 1: q = K[0]
    else:
        f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))) if kv.get('ease', '1') == '1' else seg(t, 0, d); f *= len(K) - 1; i = min(len(K) - 2, int(f)); u = f - i; p, r = K[i], list(K[i + 1])
        r[3] = p[3] + (r[3] - p[3] + 180) % 360 - 180; q = [a + (b - a) * u for a, b in zip(p, r)]
    x, y = L.xy(q[0], q[1]); return dict(x=x, y=y, z=q[2], head=q[3], hor=q[4], fov=q[5], near=fl(kv, 'near', 250))


def level_at(kv, t, d):
    """lv = 0 > -60 @ 2.0-9.0 (metres; the deepest place of the bay is at -49)."""
    if 'lv' not in kv: return -60.0
    v, _, w = kv['lv'].partition('@'); p = [float(q) for q in v.split('>')]
    if len(p) == 1: return p[0]
    s0, s1 = rng(w) if w else (0, d); f = seg(t, s0, s1); f = f * f * (3 - 2 * f) * .75 + .25 * f; return p[0] + (p[1] - p[0]) * f


def window(s, t, d, w=.5):
    """'1.2' = from there on; '1.2-4.0' = from there until there: gives 0..1."""
    a, _, b = s.partition('-'); return on(t, float(a), w) * (1 - on(t, float(b), w) if b else 1)


def line_on(cr, at, P, m0, m1, c, w, a=1.0, dash=None):
    """A line on the ground from mile m0 to m1; hidden behind hills."""
    pts = [(at(la, lo, 90), m) for m, la, lo in P if m0 <= m <= m1]; run = []
    def flush():
        if len(run) > 1:
            for wd, col, al in ((w + 5, INK, .28 * a), (w, c, a)):
                cr.set_source_rgba(*col, al); cr.set_line_width(wd); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_dash(dash or []); cr.move_to(*run[0]); [cr.line_to(*q) for q in run[1:]]; cr.stroke(); cr.set_dash([])
    for p, m in pts:
        if p and p[3]: run.append(p[:2])
        else: flush(); run = []
    flush()


def steps_on(cr, at, m0, m1, a=1.0, gap=.42):
    """The walker's footprints: small dots, bigger when they are near."""
    for m, la, lo in WAY:
        if not m0 <= m <= m1 or (m / gap) % 1 > .12 / gap: continue
        p = at(la, lo, 40)
        if p and p[3]: r = min(9, max(2.2, 60000 / max(p[2], 1) * .55)) if p[2] else 4.5; cr.set_source_rgba(*INK, .30 * a); cr.arc(p[0] + 1, p[1] + 2, r * 1.15, 0, 7); cr.fill(); cr.set_source_rgba(*YEL, .92 * a); cr.arc(p[0], p[1], r, 0, 7); cr.fill()


def walker(cr, at, m, a=1.0, glow=False, t=0.0):
    q = min(WAY, key=lambda w: abs(w[0] - m)); p = at(q[1], q[2], 60)
    if not p or not (-50 < p[0] < W + 50): return None
    x, y = p[:2]; r = min(26, max(11, 260000 / p[2])) if p[2] else 15
    if glow:
        g = cairo.RadialGradient(x, y, 0, x, y, r * 15); k = .85 + .15 * math.sin(t * 7.1) * math.sin(t * 2.3); g.add_color_stop_rgba(0, 1, .80, .42, .75 * a * k); g.add_color_stop_rgba(.25, 1, .66, .28, .34 * a * k); g.add_color_stop_rgba(1, 1, .5, .15, 0); cr.save(); cr.translate(0, y * .45); cr.scale(1, .55); cr.set_operator(cairo.OPERATOR_SCREEN); cr.set_source(g); cr.arc(x, y, r * 15, 0, 7); cr.fill(); cr.restore(); cr.set_operator(cairo.OPERATOR_OVER)
    e = (t * .7) % 1; cr.set_source_rgba(*YEL, .55 * (1 - e) * a); cr.set_line_width(4); cr.arc(x, y, r * (1 + 1.6 * e), 0, 7); cr.stroke(); cr.set_source_rgba(*INK, .5 * a); cr.arc(x, y + 2, r + 4, 0, 7); cr.fill(); cr.set_source_rgba(*CREAM, a); cr.arc(x, y, r + 2.5, 0, 7); cr.fill(); cr.set_source_rgba(*YEL, a); cr.arc(x, y, r - 1.5, 0, 7); cr.fill(); return x, y, r


def labels(cr, kv, at, t, d):
    """labs = Name,place or lat/lon,when,dx,dy,size | ...: a name with a thin line down to its place."""
    for q in kv.get('labs', '').split('|'):
        if not q: continue
        v = [w.strip() for w in q.split(',')]; n, pl, when = v[0], v[1], v[2]; dark = n.startswith('~'); n = n.lstrip('~'); dx, dy = (float(v[3]) if len(v) > 3 else 0), (float(v[4]) if len(v) > 4 else -90); sz = float(v[5]) if len(v) > 5 else 46; a = window(when, t, d)
        if a <= 0: continue
        la, lo = PLACE[pl] if pl in PLACE else tuple(float(w) for w in pl.split('/')); p = at(la, lo, 60)
        if not p or not (-200 < p[0] < W + 200 and -200 < p[1] < H + 200): continue
        x, y = p[:2]; tx, ty = x + dx, y + dy; k = ease(a); L_ = n.split('^'); font(cr, ITAL, sz); w = max(tw(cr, l) for l in L_); al = 'c' if abs(dx) < 60 else ('l' if dx > 0 else 'r'); x0 = tx - {'l': 0, 'c': w / 2, 'r': w}[al]; h = sz * 1.1 * len(L_); up = dy < 0
        dark or shade(cr, x0 - 20, ty - sz if up or (dx == 0 and dy == 0) else ty - sz * .2, w + 40, h + 10, .34 * a); cr.set_source_rgba(*CREAM, 0 if dark or (dx == 0 and dy == 0) else .85 * a); cr.set_line_width(2.6); cr.move_to(x, y); ye = ty + 14 + (len(L_) - 1) * sz * 1.1 if up else ty - sz * .95; cr.line_to(x + (tx - x) * k * .92, y + (ye - y) * k); cr.stroke(); cr.arc(x, y, 6.5, 0, 7); cr.fill()
        for i, l in enumerate(L_): put(cr, l, tx, ty + i * sz * 1.1, sz, ITAL, LAKED if dark else CREAM, a, al, sh=0 if dark else .55)


def words(cr, kv, t, d):
    """big = one|two lines (or ^); bs = when; sub = a smaller line; bx, by = where; cap, ct = a short caption with a date."""
    if kv.get('cap') and kv.get('_kind') != 'card':
        a = window(kv.get('ct', '.4'), t, d); x, y, sz = fl(kv, 'cx', 100), fl(kv, 'cy', 178), fl(kv, 'cz', 84); font(cr, HEAD, sz); ink = kv.get('_kind') == 'chart'; a > 0 and (ink or shade(cr, x - 30, y - sz, tw(cr, kv['cap']) + 60, sz * 1.2, .45 * a), put(cr, kv['cap'], x, y, sz, HEAD, INK if ink else CREAM, a, sh=0 if ink else .9))
    if kv.get('big'):
        a = window(kv.get('bs', '.3'), t, d); sz = fl(kv, 'bz', 110); x, y = fl(kv, 'bx', 110), fl(kv, 'by', 760); al = kv.get('bal', 'l'); T = kv['big'].replace('^', '|').split('|'); font(cr, HEAD, sz); w = max(tw(cr, l) for l in T); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]
        if a > 0:
            shade(cr, x0 - 40, y - sz, w + 80, sz * 1.12 * len(T) + (70 if kv.get('sub') else 0), .55 * a); [put(cr, l, x, y + i * sz * 1.08, sz, HEAD, YEL if kv.get('bc') == 'y' else CREAM, a, al) for i, l in enumerate(T)]
            kv.get('sub') and para(cr, kv['sub'], x, y + (len(T) - 1) * sz * 1.08 + 74, fl(kv, 'sz', 48), fl(kv, 'sw', 1500), ITAL, CREAM, a * on(t, float(kv.get('ss', kv.get('bs', '.3').partition('-')[0])) + .25), al=al)


def gauge(cr, kv, t, d, lev=None):
    """The water that would stand over your head: head = feet, or the falling level of a draining flight."""
    if lev is None and 'head' not in kv: return
    a = on(t, fl(kv, 'hs', .4), .6); x, y0, y1 = W - 150, 180, 860; ft = -lev * 3.2808 if lev is not None else None
    if lev is None: v = kv['head'].split('>'); h0 = fl(kv, 'hs', .4); u = ease(seg(t, h0, float(kv['he']) if 'he' in kv else h0 + fl(kv, 'hd', 1.6))); ft = float(v[0]) + (float(v[-1]) - float(v[0])) * u if len(v) > 1 else float(v[0]) * u
    k = min(1, ft / 165); y = y0 + (y1 - y0) * k; g = cairo.LinearGradient(x - 230, 0, W, 0); g.add_color_stop_rgba(0, .04, .05, .07, 0); g.add_color_stop_rgba(1, .04, .05, .07, .46 * a); cr.set_source(g); cr.rectangle(x - 230, 0, W - x + 230, H); cr.fill(); cr.set_source_rgba(*CREAM, .75 * a); cr.set_line_width(3); cr.move_to(x, y0); cr.line_to(x, y1); cr.stroke()
    for f in range(0, 161, 20): q = y0 + (y1 - y0) * f / 165; cr.move_to(x - (14 if f % 40 else 22), q); cr.line_to(x, q); cr.stroke(); f % 40 == 0 and f and put(cr, str(f), x - 34, q + 9, 27, BODY, CREAM, .8 * a * min(1, abs(q - y) / 60), 'r', sh=.3)
    put(cr, kv.get('hl', 'lake level'), x + 6, y0 - 22, 30, ITAL, CREAM, a, 'c'); cr.set_source_rgba(*LAKE, .85 * a); cr.set_line_width(13); cr.move_to(x + 9, y0 if lev is None else y); cr.line_to(x + 9, y if lev is None else y1); cr.stroke(); cr.set_source_rgba(*YEL, a); cr.move_to(x + 4, y); cr.line_to(x + 34, y - 15); cr.line_to(x + 34, y + 15); cr.close_path(); cr.fill()
    round(ft) and put(cr, '%d ft' % round(ft), x - 34, y + 17, 52, HEAD, YEL, a, 'r')


@functools.lru_cache(1)
def soundings():
    """Real depths from the grid at evenly spread places, as they stand on a chart: (lat, lon, feet, order)."""
    z, _ = L.ground(); r = np.random.default_rng(20); o = []; bay = np.array([L.xy(*p) for p in ((44.50, -88.05), (45.75, -87.45), (45.95, -87.05), (45.90, -86.60), (45.55, -86.62), (45.36, -86.80), (45.25, -87.02), (44.90, -87.38), (44.50, -87.90))], np.float32).reshape(-1, 1, 2)
    for i in range(12000):
        la, lo = r.uniform(44.52, 45.92), r.uniform(-88, -86.6); x, y = L.xy(la, lo); v = z[min(z.shape[0] - 1, int(-y / L.CELL)), min(z.shape[1] - 1, int(x / L.CELL))]
        if v < -1.2 and cv2.pointPolygonTest(bay, (float(x), float(y)), False) > 0 and all(abs(la - q[0]) * 111 + abs(lo - q[1]) * 78 > 3.4 for q in o): o.append((la, lo, round(-float(v) * 3.2808)))
    return o


def fly(cr, t, d, kv):
    lev = level_at(kv, t, d); im, at = L.view(camera(kv, t, d), kv.get('light', 'morning'), lev, steps=int(fl(kv, 'steps', 900))); blit(cr, weave(vivid(im)))
    if 'num' in kv:                                         # num = 1.0-6.0,8.0: the depth numbers appear between these seconds and go away after the third
        v = kv['num'].split(','); a, b = rng(v[0]); go_ = 1 - on(t, float(v[1]), .8) if len(v) > 1 else 1; S = soundings()
        for i, (la, lo, f) in enumerate(S):
            k = on(t, a + (b - a) * ((i * 37) % len(S)) / len(S), .4) * go_
            if k > 0:
                p = at(la, lo, 0)
                if p and p[3] and p[2] < 92000: sz = min(42, 36 * 60000 / p[2]); put(cr, str(f), p[0], p[1] + sz * .3, sz, SEMI, CREAM, .95 * k * min(1, max(0, (92000 - p[2]) / 22000)), 'c', sh=.7)
    if 'river' in kv: v = kv['river'].split('@'); m = [float(q) for q in v[0].split('-')]; s = rng(v[1]); f = seg(t, s[0], s[1]); line_on(cr, at, RIV, m[0], m[0] + (m[1] - m[0]) * f, hexc('#7FE0E8'), fl(kv, 'rw', 7), .92)
    if 'path' in kv:                                        # path = from-to@start-end (miles along the way): footprints and the walker
        v = kv['path'].split('@'); m = [float(q) if re.match(r'^[\d.]+$', q) else mile_of(q) for q in v[0].split('>')]; s = rng(v[1]) if len(v) > 1 else (0, d); f = ease(seg(t, *s)); mm = m[0] + (m[-1] - m[0]) * f; steps_on(cr, at, 0, mm, fl(kv, 'pa', 1)); walker(cr, at, mm, on(t, .1), kv.get('light') in ('night', 'dusk'), t)
    way_on(cr, kv, at, t); 'fire' in kv and fire_on(cr, at, kv, t); labels(cr, kv, at, t, d); ring_on(cr, kv, at, t, d); 'lamp' in kv and lamp_on(cr, kv, at, t); 'head' in kv and gauge(cr, kv, t, d); lev > -59.9 and 'lv' in kv and kv.get('g', '1') == '1' and gauge(cr, kv, t, d, lev)
    'last' in kv and last_light(cr, kv, t)
    if 'rain' in kv: k = on(t, float(kv['rain']), .9); k > 0 and (cr.set_source_rgba(.02, .03, .05, .22 * k), cr.paint(), rain_(cr, t, .42 * k, 230, H, .34))
    words(cr, kv, t, d)
    'notag' in kv or tag(cr, 'REAL DEPTHS', kv.get('line', 'NOAA · drawn 38 times deeper than they are'), on(t, .2))


def plume_on(cr, kv, at, t, km):
    """A stain that comes out of the Fox River and spreads through the lower bay (a sign for the chemicals, not a measurement)."""
    a = seg(t, float(kv['plume']), float(kv['plume']) + 3.2); r = np.random.default_rng(5); k = W / km
    for i in range(90):
        u = r.uniform(0, 1) ** .8; la, lo = 44.545 + .20 * u + r.normal(0, .010 + .028 * u), -87.985 + .13 * u + r.normal(0, .010 + .036 * u); e = ease(seg(a, u * .75, u * .75 + .25)); p = at(la, lo); e > 0 and D.puff(cr, p[0], p[1], (1.2 + 2.6 * u) * k * (.5 + .5 * e), hexc('#C7772B'), .30 * e, i)


def shallow(im, v, kv, t):
    """sh = 70@when: everything in the bay that is shallower than this many feet is painted yellow."""
    if 'sh' not in kv: return im
    f, _, w = kv['sh'].partition('@'); a = on(t, float(w or 0), .9)
    if a <= 0: return im
    z, _h = L.ground(); x, y = L.xy(v[0], v[1]); p = v[2] * 1000 / W / L.CELL; M = np.float32([[p, 0, x / L.CELL - .5 - p * W / 2], [0, p, -y / L.CELL - .5 - p * H / 2]]); q = cv2.warpAffine(z, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); b = cv2.warpAffine(bay_mask(), M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    ft = -q * 3.2808; m = np.clip((ft - .5) / 1.5, 0, 1) * np.clip((float(f) - ft) / 2 + .5, 0, 1) * (b > 127); sw = np.clip((a * 1.25 - (np.arange(H)[::-1, None] / H)) / .25, 0, 1); m = (m * sw)[..., None] * .62; return np.clip(im + (np.float32(YEL) * 255 - im) * m, 0, 255).astype(np.uint8)


BAY = ((44.52, -88.06), (44.75, -88.06), (45.00, -87.75), (45.35, -87.45), (45.62, -87.30), (45.76, -87.12), (45.95, -87.10), (45.92, -86.94), (45.72, -86.94), (45.63, -86.80), (45.60, -86.69), (45.52, -86.70), (45.42, -86.80), (45.385, -86.88), (45.30, -86.95), (45.285, -87.00), (45.20, -87.10), (45.12, -87.20), (45.00, -87.28), (44.86, -87.36), (44.80, -87.45), (44.66, -87.72), (44.52, -87.92))


@functools.lru_cache(1)
def bay_mask():
    z, _h = L.ground(); m = np.zeros(z.shape, np.uint8); P = [L.xy(*p) for p in BAY]; cv2.fillPoly(m, [np.int32([(x / L.CELL, -y / L.CELL) for x, y in P])], 255); return m


def way_on(cr, kv, at, t):
    """way = lat/lon,lat/lon,...@start-end: a dotted yellow line that grows, with a small ship or nothing at its tip."""
    for q in kv.get('way', '').split('|'):
        if not q: continue
        P, _, w = q.partition('@'); P = along([PLACE[p.strip()] if p.strip() in PLACE else tuple(float(u) for u in p.split('/')) for p in P.split(',')], .25); s = rng(w); m = P[-1][0] * ease(seg(t, s[0], s[1])); line_on(cr, at, P, 0, m, YEL, fl(kv, 'ww', 6), .95, [2, 15])


def ring_on(cr, kv, at, t, d):
    """ring = place,when,size: a circle drawn round a place; pin = the same with a filled point."""
    for q in kv.get('ring', '').split('|'):
        if not q: continue
        v = q.split(','); la, lo = PLACE[v[0]] if v[0] in PLACE else tuple(float(u) for u in v[0].split('/')); s0 = v[1].split('-'); a = on(t, float(s0[0]), .7) * (1 - on(t, float(s0[1]), .4) if len(s0) > 1 else 1); p = at(la, lo, 40); r = float(v[2]) if len(v) > 2 else 46
        if a <= 0 or not p: continue
        fl_ = .52 if p[2] else 1.0; k = 1 + .05 * math.sin(t * 3); cr.save(); cr.translate(*p[:2]); cr.scale(r * k, r * k * fl_); cr.new_path(); cr.arc(0, 0, 1, -1.4, -1.4 + 6.4 * a); cr.restore(); cr.set_source_rgba(*INK, .4 * a); cr.set_line_width(11); cr.stroke_preserve(); cr.set_source_rgba(*YEL, a); cr.set_line_width(6); cr.stroke()


@functools.lru_cache(1)
def west():
    """The west shore of the bay from the grid: (lat, lon) every few hundred metres."""
    z, _h = L.ground(); o = []
    for la in np.arange(44.62, 45.42, .008):
        r = int(-L.xy(la, 0)[1] / L.CELL); c0 = int(L.xy(la, -88.0)[0] / L.CELL); w = np.flatnonzero(z[r, c0:c0 + 900] < -.3)
        if len(w): o.append((la, L.LON0 + (c0 + w[0] - 3) * L.CELL / L.KX))
    return o


def fire_on(cr, at, kv, t):
    """The red line along the west shore."""
    a = on(t, fl(kv, 'fire', .3), 2.0); P = [q for q in west() if fl(kv, 'f0', 44.70) <= q[0] <= fl(kv, 'f1', 45.22)]; r = np.random.default_rng(1871); cr.set_operator(cairo.OPERATOR_SCREEN)
    for i, (la, lo) in enumerate(P):
        for j in range(4):
            u, v, w, ph = r.uniform(-.004, .004), r.uniform(-.034, .004), r.uniform(.5, 1.4), r.uniform(0, 6.3); p = at(la + u, lo + v, 120)
            if not p or not p[3]: continue
            k = a * (.55 + .45 * math.sin(t * (3 + w) + ph)) * w; R = max(5, min(60, 900000 / max(p[2], 1))) * w; g = cairo.RadialGradient(p[0], p[1] - R * .3, 0, p[0], p[1] - R * .3, R); g.add_color_stop_rgba(0, 1, .72, .30, .8 * k); g.add_color_stop_rgba(.3, 1, .36, .08, .45 * k); g.add_color_stop_rgba(1, .7, .08, 0, 0); cr.set_source(g); cr.arc(p[0], p[1] - R * .3, R, 0, 7); cr.fill()
    cr.set_operator(cairo.OPERATOR_OVER)


def last_light(cr, kv, t):
    """last = x,y,scale,when: a little ship of 1679 far out on the night lake; at 'when' her lantern goes out and she is gone."""
    v = [float(q) for q in kv['last'].split(',')]; go = seg(t, v[3], v[3] + 1.5); a = on(t, .1, .5) * (1 - ease(go)); al = on(t, .1, .5) * (1 - ease(seg(t, v[3] - .1, v[3] + .7)))
    if a <= 0: return
    fl_ = .86 + .10 * math.sin(t * 9.1) + .07 * math.sin(t * 14.7 + 1); cr.save(); cr.translate(v[0] + 15 * t, v[1] + 3.5 * math.sin(t * 1.5)); cr.scale(v[2], v[2])
    r = np.random.default_rng(1679); cr.set_operator(cairo.OPERATOR_SCREEN)
    for i in range(15): yy = 10 + i * 8.5; w = (15 - i * .5) * r.uniform(.5, 1.2); xx = -57 + 5 * math.sin(t * 2.3 + i * 1.7) * (1 + i * .12); cr.set_source_rgba(1, .72, .32, .85 * al * fl_ * (1 - i / 15.5)); cr.rectangle(xx - w / 2, yy, w, 2.6); cr.fill()
    cr.set_operator(cairo.OPERATOR_OVER); cr.rotate(.055 * math.sin(t * 1.5 + .8)); ink = hexc('#050912'); sail = hexc('#222C44')
    cr.set_source_rgba(*sail, .96 * a)
    for x0, x1, y0, y1, b in ((-25, 13, -72, -42, 4), (-19, 9, -96, -76, 3), (20, 48, -62, -36, 4)): cr.move_to(x0 + 3, y0); cr.line_to(x1 - 3, y0); cr.curve_to(x1 + b, (y0 + y1) / 2, x1 + b, y1 - 4, x1, y1); cr.line_to(x0, y1); cr.curve_to(x0 + b, y1 - 4, x0 + b, (y0 + y1) / 2, x0 + 3, y0); cr.fill()
    cr.set_source_rgba(*ink, a); cr.set_line_width(2.4); [(cr.move_to(x, -8), cr.line_to(x, -h)) for x, h in ((-6, 106), (34, 80))]; cr.move_to(52, -14); cr.line_to(90, -31); cr.stroke(); cr.set_line_width(1.1); [(cr.move_to(*p), cr.line_to(*q)) for p, q in (((-6, -104), (34, -78)), ((34, -78), (90, -31)), ((-6, -104), (-52, -26)))]; cr.stroke()
    cr.move_to(-66, -30); cr.line_to(-46, -26); cr.line_to(-34, -13); cr.line_to(40, -12); cr.line_to(58, -19); cr.line_to(50, 7); cr.line_to(-54, 7); cr.close_path(); cr.fill()
    cr.set_operator(cairo.OPERATOR_SCREEN)
    for R, k in ((130, .40), (46, .85), (12, 1.0)): g = cairo.RadialGradient(-57, -36, 0, -57, -36, R); g.add_color_stop_rgba(0, 1, .88, .56, k * al * fl_); g.add_color_stop_rgba(1, 1, .55, .15, 0); cr.set_source(g); cr.arc(-57, -36, R, 0, 7); cr.fill()
    cr.set_operator(cairo.OPERATOR_OVER); cr.restore()


def lamp_on(cr, kv, at, t):
    """lamp = place,when,size: the light of a lighthouse, with a beam that goes round."""
    for q in kv['lamp'].split('|'):
        v = q.split(','); la, lo = PLACE[v[0]] if v[0] in PLACE else tuple(float(u) for u in v[0].split('/')); a = on(t, float(v[1]), .8); p = at(la, lo, 90); R = float(v[2]) if len(v) > 2 else 200
        if a <= 0 or not p: continue
        cr.save(); cr.translate(p[0], p[1]); cr.set_operator(cairo.OPERATOR_SCREEN); g = cairo.RadialGradient(0, 0, 0, 0, 0, R); g.add_color_stop_rgba(0, 1, .95, .75, .95 * a); g.add_color_stop_rgba(.12, 1, .85, .50, .60 * a); g.add_color_stop_rgba(1, 1, .7, .3, 0); cr.set_source(g); cr.arc(0, 0, R, 0, 7); cr.fill(); an = t * .9
        for o in (0, math.pi): x = math.cos(an + o); k = abs(math.sin(an + o)); g = cairo.LinearGradient(0, 0, x * R * 4, 0); g.add_color_stop_rgba(0, 1, .92, .66, .55 * a * (1 - .6 * k)); g.add_color_stop_rgba(1, 1, .85, .5, 0); cr.set_source(g); poly(cr, [(0, -4), (x * R * 4, -R * .32), (x * R * 4, R * .32), (0, 4)]); cr.fill()
        cr.set_operator(cairo.OPERATOR_OVER); cr.restore()


def flat(cr, t, d, kv):
    """v = lat,lon,km > lat,lon,km: the ground from above."""
    A = [key(q) for q in kv['v'].split('>')]; f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))); v = [x + (y - x) * f for x, y in zip(A[0], A[-1])] if len(A) > 1 else A[0]; lev = level_at(kv, t, d); im, at = L.flat(v[0], v[1], v[2], kv.get('light', 'morning'), lev); im = shallow(im, v, kv, t); blit(cr, weave(vivid(im))); 'plume' in kv and plume_on(cr, kv, at, t, v[2])
    if 'river' in kv: q = kv['river'].split('@'); m = [float(x) for x in q[0].split('-')]; s = rng(q[1]); line_on(cr, at, RIV, m[0], m[0] + (m[1] - m[0]) * seg(t, *s), hexc('#7FE0E8'), fl(kv, 'rw', 8), .92)
    if 'path' in kv: q = kv['path'].split('@'); m = [float(x) if re.match(r'^[\d.]+$', x) else mile_of(x) for x in q[0].split('>')]; s = rng(q[1]) if len(q) > 1 else (0, d); mm = m[0] + (m[-1] - m[0]) * ease(seg(t, *s)); steps_on(cr, at, 0, mm, 1, fl(kv, 'pg', .9)); walker(cr, at, mm, on(t, .1), kv.get('light') in ('night', 'dusk'), t)
    if 'burn' in kv:
        v = kv['burn'].split(','); e = on(t, float(v[1]), 1.4); x, y = at(*PLACE[v[0]])[:2]; rr = np.random.default_rng(7); cr.set_operator(cairo.OPERATOR_SCREEN)
        for i in range(44): q = .6 + .4 * math.sin(t * rr.uniform(3, 7) + i); xx, yy, R = x + rr.normal(0, 70), y + rr.normal(0, 60), rr.uniform(30, 120); g_ = cairo.RadialGradient(xx, yy, 0, xx, yy, R); g_.add_color_stop_rgba(0, 1, .66, .22, .50 * q * e); g_.add_color_stop_rgba(.4, 1, .30, .06, .26 * q * e); g_.add_color_stop_rgba(1, .7, .05, 0, 0); cr.set_source(g_); cr.arc(xx, yy, R, 0, 7); cr.fill()
        cr.set_operator(cairo.OPERATOR_OVER)
    way_on(cr, kv, at, t); labels(cr, kv, at, t, d); ring_on(cr, kv, at, t, d); words(cr, kv, t, d); tag(cr, 'REAL DEPTHS', kv.get('line', 'NOAA'), on(t, .2))


SHOTS = dict(fly=fly, flat=flat)


# ---------------------------------------------------------------- the paintings
@functools.lru_cache(12)
def picture(name):
    p = name if os.path.isabs(name) else os.path.join(ROOT, name)
    if os.path.exists(p): return load(name)
    im = np.empty((1080, 1920, 3), np.uint8); im[:] = (70, 74, 70); cv2.putText(im, 'PICTURE ' + os.path.basename(name), (560, 560), 0, 2.2, (240, 210, 90), 5); return im


def painted(kv, t, d, z='1.02>1.10'):
    q = [float(v) for v in kv.get('z', z).split('>')]; fx, fy = fl(kv, 'fx', .5), fl(kv, 'fy', .5); return kenburns(picture(kv['file']), t, d, q[0], q[-1], fx, fy, fl(kv, 'fx2', fx), fl(kv, 'fy2', fy))


def pic(cr, t, d, kv):
    """file = a painting; z = 1.02>1.10; fx, fy (> fx2, fy2) = where the camera looks; big, sub, cap = words; head = feet of water over your head."""
    fr = weave(painted(kv, t, d)); blit(cr, fr)
    words(cr, kv, t, d); 'head' in kv and gauge(cr, kv, t, d); tag(cr, 'ILLUSTRATION', kv.get('line', 'Painted for this film'), on(t, .2))


def back(cr, kv, t, d, t0=0.0):
    """What a quotation stands on: a painting, a flight, or water. It is bright until the words come (t0), then it steps back."""
    if 'file' in kv: fr = painted(kv, t, d, '1.05>1.12')
    elif 'a' in kv: fr = vivid(L.view(camera(kv, t, d), kv.get('light', 'morning'), level_at(kv, t, d), steps=700)[0])
    else: fr = D.stage(-40, 1400, kv.get('light', 'day'), kv.get('sea', 'dark'), floor=False)
    k = on(t, t0 - .7, .8) if t0 > 1.2 and ('file' in kv or 'a' in kv) else 1.0; b = fl(kv, 'blur', 5) * k; fr = cv2.GaussianBlur(fr, (0, 0), b) if b > .4 else fr; blit(cr, weave(cv2.convertScaleAbs(fr, alpha=1 - (1 - fl(kv, 'dim', .42)) * k))); return k


def say(cr, t, d, kv):
    """q = line@when|line@when ...: words somebody really said or wrote; who = who, where, when. A * at the start of a line: ours, not quoted."""
    Q = [v.partition('@') for v in kv['q'].replace('&semi', ';').split('|')]; T0 = [float(w) for _l, _a, w in Q if w]; t0 = T0[0] if T0 else .1; bk = back(cr, kv, t, d, t0); sz = fl(kv, 'sz', 96); lh = sz * 1.24; y0 = fl(kv, 'y', 540 - lh * (len(Q) - 1) / 2 + sz * .2); x = fl(kv, 'x', 190); a0 = on(t, max(.1, t0 - .5)); cr.set_source_rgba(*YEL, a0); cr.rectangle(x - 54, y0 - sz * .82, 7, (lh * (len(Q) - 1) + sz * 1.08) * ease(seg(t, max(.1, t0 - .5), max(.1, t0 - .5) + 1.1))); cr.fill(); w0 = .1
    for i, (l, _, w) in enumerate(Q):
        w0 = float(w) if w else w0 + .25; a = on(t, w0, .45); own = l.startswith('*'); hot = l.startswith('!'); l = l.lstrip('*!'); a > 0 and put(cr, l, x + 14 * (1 - a), y0 + i * lh, sz * (.62 if own else 1), BODY if own else ITAL, mix(CREAM, YEL, .0 if own else 0) if not hot else YEL, a * (.85 if own else 1))
    yb = y0 + lh * (len(Q) - 1) + sz * 1.05; kv.get('who') and put(cr, kv['who'], x, yb + 26, 42, BODY, YEL, on(t, max(fl(kv, 'ws', .8), t0 - .3)))
    tag(cr, kv.get('kind', 'QUOTED'), kv.get('line', ''), on(t, .3))


def two(cr, t, d, kv):
    """Two paintings side by side, each with its own words: f1, l1, s1 and f2, l2, s2 (lines with |)."""
    page_(cr)
    for i in (1, 2):
        a = ease(seg(t, fl(kv, f's{i}', .1), fl(kv, f's{i}', .1) + .7)); x = 0 if i == 1 else W // 2 + 5; w = W // 2 - 5; im = picture(kv[f'f{i}']); fr = kenburns(im, t, d, 1.25, 1.36, fl(kv, f'x{i}', .5), .5, size=(w, H)); k = .30 + .70 * a; fr = cv2.convertScaleAbs(fr, alpha=k); g = cairo.LinearGradient(0, 560, 0, H); blit(cr, fr, x, 0); g.add_color_stop_rgba(0, .03, .04, .06, 0); g.add_color_stop_rgba(1, .03, .04, .06, .82); cr.set_source(g); cr.rectangle(x, 560, w, H - 560); cr.fill()
        for j, l in enumerate(kv[f'l{i}'].split('|')): b = on(t, fl(kv, f's{i}', .1) + .3 + j * .5); put(cr, l, x + 70, 820 + j * 92, 84 if j else 70, HEAD if j else ITAL, YEL if j else CREAM, b)
    tag(cr, 'ILLUSTRATION', 'Painted for this film', on(t, .2))


def page_(cr, c=NIGHT): cr.set_source_rgb(*c); cr.paint()


# ---------------------------------------------------------------- the painted cross-section
@functools.lru_cache(40)
def ground_(*a, **k): return weave(D.stage(*a, **k))


def measure(cr, x, y0, y1, label, a=1.0, side=1, size=62, c=YEL):
    """An upright measure with ticks and its number."""
    if a <= 0: return
    y1 = y0 + (y1 - y0) * a
    for w, col, al in ((12, INK, .45), (6, c, 1)): cr.set_source_rgba(*col, al); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_BUTT); cr.move_to(x, y0); cr.line_to(x, y1); [(cr.move_to(x - 16, q), cr.line_to(x + 16, q)) for q in (y0, y1)]; cr.stroke()
    put(cr, label, x + side * 34, (y0 + y1) / 2 + size * .33, size, HEAD, c, a, 'l' if side > 0 else 'r', sh=.8)


MID = [PLACE['city'], (44.66, -87.86), (44.80, -87.70), (44.95, -87.535), (45.06, -87.420), (45.13, -87.420), (45.205, -87.405), (45.29, -87.22), (45.325, -87.05), (45.295, -86.965)]


@functools.lru_cache(1)
def middle():
    """Miles from the river mouth and real depth in feet along the middle of the bay."""
    z, _h = L.ground(); P = along(smooth(MID), .25); o = [(m, -float(z[int(-L.xy(la, lo)[1] / L.CELL), int(L.xy(la, lo)[0] / L.CELL)]) * 3.2808) for m, la, lo in P]; m, f = np.array(o).T; f = np.maximum(f, 0); return m, np.convolve(np.pad(f, 12, 'edge'), np.ones(25) / 25, 'valid')


def ruler(cr, t, d, kv):
    """The standing ship slides along the real floor of the bay, from the city to the open part: m = from>to miles, go = when. s70 = her measure; out, under = words."""
    a, b = [float(v) for v in kv.get('m', '14>50').split('>')]; g = rng(kv.get('go', '1-%.2f' % d)); m = a + (b - a) * ease(seg(t, *g)); M, F = middle(); S = 4.6; yw = 420; ppm = 52.0; X = np.arange(0, W + 1, 12); ft = np.interp(m + (X - 900) / ppm, M, F, left=0, right=float(F[-1])); im = ground_(yw, 1500, kv.get('light', 'day'), floor=False); blit(cr, im); D.beams(cr, t, yw, .13)
    k = float(np.interp(m, M, F)); D.schooner(cr, 900, yw + k * S + 3, S, look='drowned', t=t); D.motes(cr, t, yw, 40, .35)
    cr.move_to(0, H); [cr.line_to(x, yw + f * S) for x, f in zip(X, ft)]; cr.line_to(W, H); cr.close_path(); q = cairo.LinearGradient(0, yw + 40, 0, H); q.add_color_stop_rgb(0, *mix(MUD, (1, 1, 1), .10)); q.add_color_stop_rgb(.35, *mix(MUD, INK, .30)); q.add_color_stop_rgb(1, *mix(MUD, INK, .72)); cr.set_source(q); cr.fill(); cr.set_source_rgba(*hexc('#E9D7AC'), .75); cr.set_line_width(5); cr.move_to(0, yw + ft[0] * S); [cr.line_to(x, yw + f * S) for x, f in zip(X, ft)]; cr.stroke()
    x0 = 900 - (m - 0) * ppm; land = 900 + (0 - m) * ppm
    if land > -50: cr.rectangle(0, 0, land, H); cr.set_source_rgb(*hexc('#4B5334')); cr.fill()
    D.surface(cr, t, yw); e = on(t, fl(kv, 's70', .5)); measure(cr, 1310, yw + k * S, yw + k * S - 70 * S, '70 feet', e, 1, 70)
    for key_, y in (('out', 250), ('under', 250)):
        if key_ in kv: T, _, w = kv[key_].partition('@'); e_ = window(w, t, d); e_ > 0 and shade(cr, 90, 150, 900, 230, .5 * e_); [put(cr, l, 130, y + i * 88, 78, HEAD, CREAM, window(w, t, d), sh=.8) for i, l in enumerate(T.split('^'))]
    put(cr, '%d feet deep here' % round(k), 130, yw + 76, 46, ITAL, CREAM, on(t, fl(kv, 'dp', .8)), sh=.8); tag(cr, 'DRAWING', 'Her height and the floor to scale. Depths: NOAA', on(t, .2))


def lines(cr, t, d, kv):
    """The survey boats from above: straight lines 200 yards apart, and a ship between two of them, all to scale. s2 = the measure, s3 = the ship."""
    im = ground_(-60, 1500, 'day', None, False, 12, False); blit(cr, im); cr.set_source_rgba(.02, .08, .11, .35); cr.paint(); S = .92; gap = 600 * S; y0 = 238; r = np.random.default_rng(3); z = 1 + .035 * t / max(d, 1); cr.save(); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2)
    for i in range(-1, 3):
        y = y0 + i * gap; v = -1.2 + .5 * (i + 1); x = -200 + 430 * max(0, t - v) if i % 2 == 0 else W + 200 - 430 * max(0, t - v); xs = np.arange(40, W, 74) if i % 2 == 0 else np.arange(W - 40, 0, -74); cr.set_source_rgba(*CREAM, .30); cr.set_line_width(2); cr.move_to(-90 if i % 2 == 0 else W + 90, y); cr.line_to(max(-90, min(W + 90, x)), y); cr.stroke()
        for q in xs:
            if (q < x - 40) if i % 2 == 0 else (q > x + 40): put(cr, str(int(100 + 8 * r.random() + 3 * math.sin(q / 300))), q, y + 10, 27, SEMI, CREAM, .92, 'c', sh=.5)
        if -200 < x < W + 200: s = 1 if i % 2 == 0 else -1; cr.save(); cr.translate(x, y); cr.scale(s, 1); cr.set_source_rgba(1, 1, 1, .30); poly(cr, [(-150, -26), (0, 0), (-150, 26)]); cr.fill(); cr.set_source_rgb(*hexc('#F2EBD8')); cr.move_to(-34, -11); cr.curve_to(0, -14, 26, -8, 42, 0); cr.curve_to(26, 8, 0, 14, -34, 11); cr.close_path(); cr.fill(); cr.set_source_rgb(*RED); cr.rectangle(-16, -6, 22, 12); cr.fill(); cr.restore()
    e = on(t, fl(kv, 's3', 4), .8); yc = y0 + gap / 2 + 10
    if e > 0:
        cr.save(); cr.translate(1130, yc); cr.rotate(-.22); k = S * 1.0; L_ = 113 * k; g = cairo.RadialGradient(0, 0, 0, 0, 0, 260); g.add_color_stop_rgba(0, 1, .9, .6, .20 * e); g.add_color_stop_rgba(1, 1, .9, .6, 0); cr.set_source(g); cr.arc(0, 0, 260, 0, 7); cr.fill(); b = 25 * k; cr.set_source_rgba(*hexc('#8C7B5B'), e); cr.move_to(-L_ / 2, -b * .36); cr.curve_to(-L_ * .2, -b * .56, L_ * .24, -b * .56, L_ / 2, 0); cr.curve_to(L_ * .24, b * .56, -L_ * .2, b * .56, -L_ / 2, b * .36); cr.close_path(); cr.fill_preserve(); cr.set_source_rgba(*INK, e); cr.set_line_width(2.4); cr.stroke(); cr.set_source_rgba(*INK, e)
        for q in (-.16, .18): cr.arc(q * L_, 0, 3.4, 0, 7); cr.fill()
        cr.set_line_width(3); cr.move_to(L_ / 2, 0); cr.line_to(L_ * .72, 0); cr.stroke(); cr.restore(); put(cr, 'a ship', 1130, yc + 100, 58, ITAL, CREAM, e, 'c', sh=.9)
    q = on(t, fl(kv, 's2', 2), .8)
    if q > 0: x = 420; cr.set_source_rgba(*YEL, q); cr.set_line_width(6); cr.move_to(x, y0 + 34); cr.line_to(x, y0 + 34 + (gap - 68) * q); cr.stroke(); [poly(cr, [(x - 15, y0 + 34 + s * 22 + (gap - 68) * j), (x + 15, y0 + 34 + s * 22 + (gap - 68) * j), (x, y0 + 34 + (gap - 68) * j)]) or cr.fill() for j, s in ((0, 1), (1, -1))]; put(cr, '200 yards', x + 40, yc + 22, 76, HEAD, YEL, q, sh=.9)
    cr.restore(); tag(cr, 'DRAWING', 'From above, to scale. The numbers are examples', on(t, .2))


# ---------------------------------------------------------------- the old chart
@functools.lru_cache(1)
def contours():
    """Lines of equal depth as curves in metres east and north: {feet: [points]}."""
    z, _h = L.ground(); q = cv2.GaussianBlur(np.where(z > 0, 3.0, z), (0, 0), 1.6); o = {}
    for ft in (0, 18, 36, 60, 90, 120):
        m = (q < -ft / 3.2808 - (.15 if ft == 0 else 0)).astype(np.uint8); m = cv2.resize(m * 255, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); C, _ = cv2.findContours((cv2.GaussianBlur(m, (0, 0), 1.6) > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); o[ft] = [np.c_[c[:, 0, 0] * L.CELL / 2, -c[:, 0, 1] * L.CELL / 2].astype(np.float32) for c in (cv2.approxPolyDP(c, 1.0, True) for c in C if len(c) > (60 if ft else 26))]
    return o


@functools.lru_cache(1)
def many():
    """Three layers of depth numbers for the chart, wide to close."""
    z, _h = L.ground(); r = np.random.default_rng(8); m = bay_mask(); o = []; T = []
    for km, n in ((5.0, 2600), (1.9, 16000)):
        o_ = []; cell = {}
        for _ in range(n):
            i, j = int(r.integers(0, z.shape[0])), int(r.integers(0, z.shape[1])); v = z[i, j]
            if v > -1.2 or not m[i, j]: continue
            x, y = (j + .5) * L.CELL, -(i + .5) * L.CELL; c = (int(x / 1000 / km), int(y / 1000 / km))
            if any(math.hypot(x - a, y - b) < km * 1000 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for a, b in cell.get((c[0] + dx, c[1] + dy), [])): continue
            if any(math.hypot(x - a, y - b) < km * 800 for q in o for a, b, _v in q): continue
            cell.setdefault(c, []).append((x, y)); o_.append((x, y, round(-float(v) * 3.2808)))
        o.append(o_)
    return o


def chart(cr, t, d, kv):
    """v = lat,lon,km > lat,lon,km: the bay as an old chart. num = when the number at the empty place is ringed; none = when 'nothing else' is said."""
    A = [key(q) for q in kv['v'].split('>')]; f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))); a, b = A[0], A[-1]; km = a[2] * (b[2] / a[2]) ** f; g = f if a[2] == b[2] else (a[2] - km) / (a[2] - b[2]); la, lo = a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g; cx, cy = L.xy(la, lo); k = W / (km * 1000); P = lambda x, y: (W / 2 + (x - cx) * k, H / 2 - (y - cy) * k)
    SEA_, LAND_, IK = hexc('#F3EBD6'), hexc('#DDC58D'), hexc('#2A2620'); cr.set_source_rgb(*LAND_); cr.paint(); C = contours(); w0 = max(1.3, min(3.2, 60 / km))
    for ft, col in ((0, hexc('#C9DAD0')), (18, hexc('#DCE5D6')), (36, SEA_), (60, None), (90, None), (120, None)):
        cr.new_path()
        for q in C[ft]:
            q2 = np.c_[W / 2 + (q[:, 0] - cx) * k, H / 2 - (q[:, 1] - cy) * k]
            if q2[:, 0].max() < -20 or q2[:, 0].min() > W + 20 or q2[:, 1].max() < -20 or q2[:, 1].min() > H + 20: continue
            cr.move_to(*q2[0]); [cr.line_to(*p) for p in q2[1:]]; cr.close_path()
        cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        if col: cr.set_source_rgb(*col); cr.fill_preserve()
        cr.set_source_rgba(*IK, .95 if ft == 0 else .38); cr.set_line_width(w0 * (1.25 if ft == 0 else .6)); cr.set_dash([] if ft in (0, 60) else [9, 6]); cr.stroke(); cr.set_dash([])
    ex, ey = P(*L.xy(*PLACE['empty'])); cr.set_source_rgba(*IK, .22); cr.set_line_width(1.2)
    for q in np.arange(44.5, 46.01, .25): y = P(0, L.xy(q, 0)[1])[1]; cr.move_to(0, y); cr.line_to(W, y); cr.stroke()
    for q in np.arange(-88.5, -85.9, .25): x = P(L.xy(0, q)[0], 0)[0]; cr.move_to(x, 0); cr.line_to(x, H); cr.stroke()
    names = []
    for q in kv.get('labs', '').split('|'):
        if q: n, pl, when, dx, dy, sz = [v.strip() for v in q.split(',')]; la, lo = PLACE[pl] if pl in PLACE else tuple(float(v) for v in pl.split('/')); X, Y = P(*L.xy(la, lo)); font(cr, ITAL, float(sz)); w = tw(cr, n, 1.5); names.append((n, X + float(dx), Y + float(dy), float(sz), float(when), w))
    cr.save(); cr.rectangle(44, 44, W - 88, H - 88); cr.clip()
    for i, lay in enumerate(many()):
        al = 1 if i == 0 else ease(seg(70 / km, .9, 1.9)); sz = min(46, max(23, 30 * (70 / km) ** .45))
        if al <= 0: continue
        for x, y, v in lay:
            X, Y = P(x, y)
            if 40 < X < W - 40 and 60 < Y < H - 96 and not ('cap' in kv and X < 620 and Y < 250) and math.hypot(X - ex, Y - ey) > (sz * 2.6 if km < 60 else 0) and not any(abs(X - nx) < nw / 2 + sz and -ns * .95 - sz * .3 < Y - ny < ns * .3 + sz * .3 for _n, nx, ny, ns, _w, nw in names): put(cr, str(v), X, Y + sz * .3, sz, SEMI, IK, .88 * al, 'c', sh=0)
    if km < 60: put(cr, '114', ex, ey + 20, min(60, 34 * (70 / km) ** .45), HEAD, IK, 1, 'c', sh=0)
    if 'river' in kv:
        v = kv['river'].split(','); q = seg(t, float(v[0]), float(v[0]) + 2.6); X = [P(*L.xy(la, lo)) for m_, la, lo in RIV if m_ < 40]; n_ = int(len(X) * q); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_source_rgba(*hexc('#1F6F86'), .85); cr.set_line_width(9); cr.set_dash([46, 34]); n_ > 1 and (poly(cr, X[:n_], False), cr.stroke()); cr.set_dash([]); e = out(seg(t, float(v[1]), float(v[1]) + .4)) if len(v) > 1 else 0; e > 0 and put(cr, '?', X[len(X) // 3][0] + 150, X[len(X) // 3][1] + 70, 230, HEAD, hexc('#1F6F86'), e, 'c', sh=0)
    a = on(t, fl(kv, 'num', 1e9), .8)
    if a > 0: cr.set_source_rgba(*RED, a); cr.set_line_width(8); cr.new_path(); cr.arc(ex, ey, 74, -1.4, -1.4 + 6.4 * a); cr.stroke()
    cr.restore(); [put(cr, n, X, Y, sz, ITAL, IK, on(t, w_), 'c', ls=1.5, sh=0) for n, X, Y, sz, w_, _w in names]
    printed_(cr); words(cr, {**kv}, t, d); cr.set_source_rgba(*IK, .8); cr.set_line_width(3); cr.rectangle(26, 26, W - 52, H - 52); cr.stroke(); cr.set_line_width(9); cr.rectangle(38, 38, W - 76, H - 76); cr.stroke(); tag(cr, 'MAP', kv.get('line', 'Drawn by us from NOAA’s depths, in feet. The place is approximate'), on(t, .2))


@functools.lru_cache(1)
def old_paper():
    """Stains, folds and grain of an old sheet: what it takes away from the colours."""
    n = D.fuzz((H, W), 260, 200, 3) * .012 + D.fuzz((H, W), 60, 50, 4) * .008 + D.fuzz((H, W), 3, 2, 5) * .010; y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = .975 + n - .10 * np.clip(np.hypot((x - W / 2) / (W * .6), (y - H / 2) / (H * .66)) - .62, 0, 1)
    for c in (W / 3, 2 * W / 3): v -= .035 * np.exp(-np.abs(x - c) / 5) + .018 * np.exp(-np.abs(x - c) / 60)
    v -= .03 * np.exp(-np.abs(y - H / 2) / 5); b = np.clip(v * 255, 0, 255).astype(np.uint8); return cv2.merge([cv2.convertScaleAbs(b, alpha=.965), b, b, np.full((H, W), 255, np.uint8)])


def printed_(cr): a, s = pixels(cr); cv2.multiply(a, old_paper(), a, scale=1 / 255); s.mark_dirty()


# ---------------------------------------------------------------- October
def small_ship(cr, x, y, s, c=CREAM, a=1.0, down=0.0):
    """A tiny schooner as a sign; down = 0 afloat .. 1 on the bottom (tilted, no sails)."""
    cr.save(); cr.translate(x, y); cr.rotate(.22 * down); cr.scale(s, s); cr.set_source_rgba(*c, a); cr.move_to(-30, 0); cr.line_to(33, -4); cr.line_to(26, 11); cr.line_to(-25, 11); cr.close_path(); cr.fill(); cr.set_line_width(2.6); cr.move_to(-9, 0); cr.line_to(-9, -46); cr.move_to(12, 0); cr.line_to(12, -50); cr.move_to(30, -3); cr.line_to(47, -13); cr.stroke()
    if down < 1: cr.set_source_rgba(*c, a * (1 - down) * .85); [poly(cr, P) or cr.fill() for P in ([(-11, -5), (-31, -8), (-24, -32), (-11, -42)], [(10, -6), (-6, -7), (-2, -33), (10, -44)], [(15, -46), (44, -13), (15, -8)])]
    cr.restore()


def small_steamer(cr, x, y, s, c=CREAM, a=1.0, down=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(.22 * down); cr.scale(s, s); cr.set_source_rgba(*c, a); cr.move_to(-34, -2); cr.line_to(36, -5); cr.line_to(29, 11); cr.line_to(-29, 11); cr.close_path(); cr.fill(); cr.rectangle(-24, -15, 44, 12); cr.rectangle(8, -26, 12, 12); cr.rectangle(-10, -38, 8, 24); cr.fill(); cr.restore()


def cal(cr, t, d, kv):
    """A page of October. days = 3,Hackley 1903,when|8,...: a ship goes down on that day."""
    blit(cr, ground_(-60, 1500, 'dusk', 'dusk', False, 21, False)); cr.set_source_rgba(.02, .03, .05, .30); cr.paint(); x0, y0, w, h = 330, 226, 180, 152; put(cr, kv.get('top', 'October'), x0, 176, 132, DISP, CREAM, on(t, .05)); 'sub' in kv and put(cr, kv['sub'], x0 + 1260, 172, 52, ITAL, CREAM, on(t, fl(kv, 'ss', .5)), 'r'); days = {}
    for q in kv.get('days', '').split('|'):
        if q: v = q.split(','); days.setdefault(int(v[0]), []).append((v[1].strip(), float(v[2]), len(v) > 3))
    for i in range(31):
        x, y = x0 + (i % 7) * w, y0 + (i // 7) * h; a = on(t, .05 + i * .012, .3); J = days.get(i + 1, []); hit = max([on(t, q[1], .35) for q in J], default=0); cr.set_source_rgba(*mix(CREAM, YEL, hit), (.10 + .82 * hit) * a); rrect(cr, x + 5, y + 5, w - 10, h - 10, 6); cr.fill(); put(cr, str(i + 1), x + 20, y + 46, 38, SEMI, mix(CREAM, INK, hit), a * (.75 + .25 * hit), sh=0 if hit > .5 else .4)
        for j, (n, s_, st_) in enumerate(J):
            e = ease(seg(t, s_, s_ + .7))
            if e > 0: k = .92 if len(J) == 1 else .66; xx = x + (w * .60 if len(J) == 1 else w * (.36 + .36 * j)); (small_steamer if st_ else small_ship)(cr, xx, y + 78 - 26 * (1 - e), k, INK, e, .9 * ease(seg(t, s_ + .3, s_ + 1.2)))
            n and put(cr, n, x + (w / 2 if len(J) == 1 else w * (.28 + .44 * j)), y + h - 20, 27 if len(J) == 1 else 25, BOLD, INK, e, 'c', sh=0)
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'The dates are real'), on(t, .2))


# ---------------------------------------------------------------- the big lakes (outlines: Natural Earth and the U.S. Census Bureau, public domain)
LW, LE, LN, LS = -94.0, -73.5, 50.0, 40.4; PXD = 190.0


def merc(la): return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))


@functools.lru_cache(1)
def lakes_():
    """A painted map of the lakes in Mercator: woods, blue water that gets darker away from the shore, a pale edge."""
    p = os.path.join(V20, 'build', 'lakes.png'); w, h = int((LE - LW) * PXD), int((merc(LN) - merc(LS)) * PXD)
    if not os.path.exists(p):
        z = np.load(os.path.join(ROOT, 'video-18', 'geo.npz')); I = np.r_[0, np.cumsum(z['lake_n'])]; m = np.zeros((h, w), np.uint8)
        for k, isle in enumerate(z['lake_isle']): q = z['lake_xy'][I[k]:I[k + 1]].astype(float); P = np.c_[(q[:, 0] - LW) * PXD, (merc(LN) - np.degrees(np.log(np.tan(np.pi / 4 + np.radians(q[:, 1]) / 2)))) * PXD]; cv2.fillPoly(m, [np.round(P * 16).astype(np.int32)], 0 if isle else 255, cv2.LINE_AA, 4)
        d = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) / PXD * 78; n = L.noise; s = (h, w); g = n(s, 4, 1) * .5 + n(s, 16, 2) * .45 + n(s, 70, 3) * .55 + n(s, 2, 4) * .3; ramp = lambda v, xs, cs: np.dstack([np.interp(v, xs, [c[k] for c in cs]) for k in range(3)]).astype(np.float32)
        land = ramp(g, [-1.7, -.7, 0, .8, 1.7], [(40, 52, 36), (62, 72, 44), (88, 84, 50), (118, 94, 54), (146, 122, 80)]) * (1 + .05 * n(s, 9, 9))[..., None]; wat = ramp(d + 2 * n(s, 60, 7), [0, 6, 22, 60, 110], [(96, 158, 158), (56, 122, 134), (32, 90, 108), (20, 66, 86), (14, 52, 72)]); k = (m / 255.0)[..., None]; im = land * (1 - k) + wat * k; e = np.clip(1 - np.abs(cv2.GaussianBlur(m, (0, 0), 1.2).astype(np.float32) - 127) / 90, 0, 1)[..., None]; im = im + (np.float32((236, 220, 180)) - im) * e * .55
        os.makedirs(os.path.dirname(p), exist_ok=True); cv2.imwrite(p + f'.{os.getpid()}.png', np.clip(im, 0, 255).astype(np.uint8)[:, :, ::-1], [16, 2]); os.replace(p + f'.{os.getpid()}.png', p)
    im = cv2.imread(p)[:, :, ::-1].copy(); return im, cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)


def lakes(cr, t, d, kv):
    """v = lat,lon,width in degrees > ...; way = lat/lon,...@a-b(@kind); labs; quest = lat/lon@when|...; ice = when."""
    A = [key(q) for q in kv['v'].split('>')]; f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))); a, b = A[0], A[-1]; sp = a[2] * (b[2] / a[2]) ** f * (1 - .02 * t / max(d, 1)); g = f if a[2] == b[2] else min(1, max(0, (a[2] - a[2] * (b[2] / a[2]) ** f) / (a[2] - b[2]))); la, lo = a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g; k = W / sp; im, half = lakes_(); cx, cy = (lo - LW) * PXD, (merc(LN) - merc(la)) * PXD; q = k / PXD; src = im
    if q < .55: src = half; cx, cy, q = cx / 2, cy / 2, q * 2
    M = np.float32([[q, 0, W / 2 - q * cx], [0, q, H / 2 - q * cy]]); fr = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); blit(cr, weave(fr)); P = lambda la_, lo_: (W / 2 + (lo_ - lo) * k, H / 2 - (merc(la_) - merc(la)) * k); 'dark' in kv and (cr.set_source_rgba(.04, .02, .04, float(kv['dark'])), cr.paint())
    at = lambda la_, lo_, up=0: (*P(la_, lo_), 0.0, True)
    if 'ice' in kv:
        e = on(t, float(kv['ice']), .8); r = np.random.default_rng(6)
        if e > 0:
            x0, y0 = P(46.95, -83.95); R0 = 1.15 * k; n = 60; B = [(x0 + R0 * math.cos(q) * (1.0 + .16 * math.sin(3 * q + 1) + .07 * math.sin(7 * q) + .04 * math.sin(17 * q)) * (.6 + .4 * e), y0 + R0 * .92 * math.sin(q) * (1.0 + .12 * math.sin(2 * q) + .06 * math.sin(9 * q + 2)) * (.6 + .4 * e)) for q in np.linspace(0, 6.283, n * 4)[:-1]]; poly(cr, B); g_ = cairo.RadialGradient(x0, y0, R0 * .2, x0, y0, R0 * 1.2); g_.add_color_stop_rgba(0, 1, 1, 1, .97 * e); g_.add_color_stop_rgba(1, .80, .90, .93, .95 * e); cr.set_source(g_); cr.fill_preserve(); cr.set_source_rgba(*hexc('#8FB9C6'), .9 * e); cr.set_line_width(5); cr.stroke_preserve(); cr.save(); cr.clip()
            for i in range(90): x, y = x0 + r.normal(0, .5) * R0, y0 + r.normal(0, .5) * R0; cr.set_source_rgba(*hexc('#A9CBD5'), .5 * e); cr.set_line_width(r.uniform(1.5, 4)); q = r.uniform(-.5, .5); m = r.uniform(20, 120); cr.move_to(x, y); cr.line_to(x + m * math.cos(q), y + m * math.sin(q)); cr.stroke()
            cr.restore()
    for z_ in kv.get('way', '').split('|'):
        if not z_: continue
        P_, _, w = z_.partition('@'); w, _, st = w.partition('@'); pts = [PLACE[p.strip()] if p.strip() in PLACE else tuple(float(u) for u in p.split('/')) for p in P_.split(',')]; Q = along(smooth(pts, 10), 2.0); s = rng(w); m = Q[-1][0] * ease(seg(t, *s)); c = hexc('#7FE0E8') if st == 'river' else YEL; line_on(cr, at, Q, 0, m, c, 13 if st == 'river' else 8, .95, None if st == 'river' else [2, 18])
        if m > 0 and st == 'river': i = min(range(len(Q)), key=lambda j: abs(Q[j][0] - m)); j = max(0, i - 6); (x1, y1), (x0, y0) = P(*Q[i][1:]), P(*Q[j][1:]); an = math.atan2(y1 - y0, x1 - x0); cr.set_source_rgba(*c, 1); poly(cr, [(x1 + 34 * math.cos(an), y1 + 34 * math.sin(an)), (x1 + 22 * math.cos(an + 2.2), y1 + 22 * math.sin(an + 2.2)), (x1 + 22 * math.cos(an - 2.2), y1 + 22 * math.sin(an - 2.2))]); cr.fill()
    for z_ in kv.get('quest', '').split('|'):
        if z_: p, _, w = z_.partition('@'); la_, lo_ = [float(u) for u in p.split('/')]; e = out(seg(t, float(w), float(w) + .45)); x, y = P(la_, lo_); put(cr, '?', x, y + 42 - 24 * (1 - e), 118, HEAD, YEL, e, 'c', sh=.9)
    for z_ in kv.get('burn', '').split('|'):
        if not z_: continue
        p, _, w = z_.partition('@'); la_, lo_ = [float(u) for u in p.split('/')]; e = on(t, float(w), .8); x, y = P(la_, lo_); cr.set_operator(cairo.OPERATOR_SCREEN); r = np.random.default_rng(7)
        for i in range(26): q = .6 + .4 * math.sin(t * r.uniform(3, 7) + i); xx, yy, R = x + r.normal(0, 26), y + r.normal(0, 20), r.uniform(26, 90); g_ = cairo.RadialGradient(xx, yy, 0, xx, yy, R); g_.add_color_stop_rgba(0, 1, .66, .22, .55 * q * e); g_.add_color_stop_rgba(.4, 1, .30, .06, .28 * q * e); g_.add_color_stop_rgba(1, .7, .05, 0, 0); cr.set_source(g_); cr.arc(xx, yy, R, 0, 7); cr.fill()
        cr.set_operator(cairo.OPERATOR_OVER)
    labels(cr, kv, at, t, d); ring_on(cr, kv, at, t, d); words(cr, kv, t, d); tag(cr, 'MAP', kv.get('line', 'Shores: Natural Earth, U.S. Census Bureau'), on(t, .2))


# ---------------------------------------------------------------- the river on the floor, cut across
def cut(cr, t, d, kv):
    """A real cut through the floor at 45.61 degrees north, below Escanaba: heights drawn 20 times bigger. s1 = the width, s2 = the building."""
    z, _h = L.ground(); la = fl(kv, 'la', 45.62); LO = np.linspace(-87.0855, -87.0305, 420); r = int(-L.xy(la, 0)[1] / L.CELL); X_ = np.array([L.xy(la, q)[0] for q in LO]); ft = np.interp(X_ / L.CELL - .5, np.arange(z.shape[1]), -z[r] * 3.2808); ft = np.convolve(np.pad(ft, 3, 'edge'), np.ones(7) / 7, 'valid'); mi = (X_ - X_[0]) / 1609.344; zoom = 1 + .06 * t / max(d, 1); kx = W / mi[-1]; ky = 20 * kx / 5280; y0 = 300
    sx, sy = mi * kx, y0 + ft * ky; blit(cr, ground_(-10, 1500, kv.get('light', 'gold'), None, True, 31, False)); cr.save(); cr.translate(W * .42, 620); cr.scale(zoom, zoom); cr.translate(-W * .42, -620); w = on(t, fl(kv, 'wet', 1e9), 2.0); yw = y0 + (130 - 42 * w) * ky
    if w > 0: cr.rectangle(0, yw, W, 700); q = cairo.LinearGradient(0, yw, 0, yw + 160); q.add_color_stop_rgb(0, *hexc('#4C9AA0')); q.add_color_stop_rgb(1, *hexc('#1B5460')); cr.set_source(q); cr.fill()
    cr.move_to(-60, H + 80); [cr.line_to(x, y) for x, y in zip(np.r_[-60, sx, W + 60], np.r_[sy[0], sy, sy[-1]])]; cr.line_to(W + 60, H + 80); cr.close_path(); q = cairo.LinearGradient(0, y0, 0, H); q.add_color_stop_rgb(0, *mix(MUD, CREAM, .30)); q.add_color_stop_rgb(.4, *mix(MUD, INK, .25)); q.add_color_stop_rgb(1, *mix(MUD, INK, .70)); cr.set_source(q); cr.fill_preserve(); cr.save(); cr.clip()
    for i in range(1, 16): cr.set_source_rgba(*INK, .10); cr.set_line_width(3); cr.new_path(); [cr.line_to(x, y0 + 60 + i * 44 + 9 * math.sin(x / 260 + i) + 4 * math.sin(x / 71 + 2 * i)) for x in range(-60, W + 61, 20)]; cr.stroke()
    cr.restore(); cr.set_source_rgba(*hexc('#F1DDAE'), .9); cr.set_line_width(5); cr.new_path(); [cr.line_to(x, y) for x, y in zip(sx, sy)]; cr.stroke(); i0 = int(np.argmax(np.diff(ft))); i1 = int(np.argmax(ft)); deep = np.flatnonzero(ft > ft[i1] - 32); xl, xr = sx[deep[0]], sx[deep[-1]]; bed_ = float(np.max(sy))
    b = ease(seg(t, fl(kv, 's2', 1e9), fl(kv, 's2', 1e9) + 1.1))
    if b > 0:
        bh, bw = 90 * ky, 150; x = xl + 34; y = float(np.interp(x + 75, sx, sy)) + 6; cr.save(); cr.rectangle(x - 10, y - bh * b - 6, bw + 20, bh * b + 8); cr.clip(); cr.set_source_rgb(*hexc('#B5573C')); cr.rectangle(x, y - bh, bw, bh); cr.fill(); cr.set_source_rgb(*hexc('#8E3F2B')); cr.rectangle(x + bw * .72, y - bh, bw * .28, bh); cr.fill(); cr.set_source_rgb(*hexc('#F3DDA2'))
        for i in range(8): [cr.rectangle(x + 14 + j * 32, y - bh + 7 + i * bh / 8, 17, bh / 8 - 13) for j in range(4)]; cr.fill()
        cr.restore(); put(cr, 'eight stories', x + bw + 26, y - bh * .45, 58, HEAD, CREAM, b, sh=.9)
    a = on(t, fl(kv, 's1', 1e9), .8)
    if a > 0: yb = min(H - 120, bed_ + 74); cr.set_source_rgba(*YEL, a); cr.set_line_width(6); cr.move_to(xl, yb); cr.line_to(xl + (xr - xl) * a, yb); [(cr.move_to(q, yb - 18), cr.line_to(q, yb + 18)) for q in (xl, xl + (xr - xl) * a)]; cr.stroke(); put(cr, 'about a mile', (xl + xr) / 2, yb + 72, 66, HEAD, YEL, a, 'c', sh=.9)
    cr.restore(); words(cr, kv, t, d); tag(cr, 'REAL DEPTHS', 'NOAA · below Escanaba, heights drawn 20 times bigger', on(t, .2))


# ---------------------------------------------------------------- Pilot Island from above
def boat_top(cr, x, y, L_, rot, c='#8C6B45', a=1.0, masts=2):
    cr.save(); cr.translate(x, y); cr.rotate(rot); b = L_ * .23; cr.set_source_rgba(0, .05, .08, .30 * a); cr.move_to(-L_ / 2 + 8, -b * .36 + 12); cr.curve_to(-L_ * .2, -b * .56 + 12, L_ * .24, -b * .56 + 12, L_ / 2 + 8, 12); cr.curve_to(L_ * .24, b * .56 + 12, -L_ * .2, b * .56 + 12, -L_ / 2 + 8, b * .36 + 12); cr.close_path(); cr.fill()
    def shape(k): cr.move_to(-L_ / 2 * k, -b * .36 * k); cr.curve_to(-L_ * .2 * k, -b * .56 * k, L_ * .24 * k, -b * .56 * k, L_ / 2 * k, 0); cr.curve_to(L_ * .24 * k, b * .56 * k, -L_ * .2 * k, b * .56 * k, -L_ / 2 * k, b * .36 * k); cr.close_path()
    shape(1); cr.set_source_rgba(*mix(hexc(c), INK, .5), a); cr.fill(); shape(.93); cr.set_source_rgba(*hexc(c), a); cr.fill(); cr.set_source_rgba(*INK, .35 * a); cr.set_line_width(1.6)
    for q in np.linspace(-b * .4, b * .4, 7): cr.move_to(-L_ * .42, q); cr.line_to(L_ * .40, q * .6); cr.stroke()
    cr.set_source_rgba(*mix(hexc(c), INK, .75), a); [cr.rectangle(q * L_ - 13, -9, 26, 18) for q in (-.30, -.02, .20)]; cr.fill(); cr.set_source_rgba(*hexc('#D9BE8C'), a)
    for q in ((-.16, .16) if masts == 2 else (-.24, .02, .26)): cr.arc(q * L_, 0, 6, 0, 7); cr.fill()
    cr.set_line_width(5); cr.move_to(L_ / 2, 0); cr.line_to(L_ * .68, 0); cr.stroke(); cr.restore()


@functools.lru_cache(4)
def rock_ground(snow):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); n = D.fuzz((H, W), 150, 150, 41) * 46 + D.fuzz((H, W), 46, 46, 42) * 15 + D.fuzz((H, W), 12, 12, 43) * 4; r = np.hypot((x - 640) / 1.25, (y - 520)) + n; ramp = lambda v, xs, cs: np.dstack([np.interp(v, xs, [c[k] for c in cs]) for k in range(3)]).astype(np.float32)
    im = ramp(r, [150, 205, 235, 262, 300, 400, 620, 1000], [(62, 72, 44), (86, 86, 52), (150, 138, 104), (196, 186, 156), (112, 164, 156), (58, 122, 128), (24, 78, 94), (13, 52, 68)]); f = np.clip(1 - np.abs(r - 268) / 9, 0, 1)[..., None]; im = im + (244 - im) * f * .8; tr = (r < 190) * np.clip(D.fuzz((H, W), 14, 14, 44), 0, 2)[...]; im *= (1 - .22 * tr)[..., None]; im *= (1 + .03 * D.fuzz((H, W), 60, 14, 45) * (r > 280))[..., None]
    if snow: im = im * .72 + np.float32((58, 66, 74)) * .28
    return weave(np.clip(im, 0, 255).astype(np.uint8))


def rock(cr, t, d, kv):
    """Three ships on one rock: s1 Forest, s2 Gilmore, s3 Nichols; snow = the third night."""
    snow = 'snow' in kv; z = 1 + .05 * t / max(d, 1); cr.save(); cr.translate(W * .45, H * .5); cr.scale(z, z); cr.translate(-W * .45, -H * .5); blit(cr, rock_ground(snow)); x, y = 600, 470; cr.set_source_rgba(0, 0, 0, .35); cr.rectangle(x - 46, y - 30, 118, 78); cr.fill(); cr.set_source_rgb(*hexc('#8A3A29')); cr.rectangle(x - 56, y - 42, 118, 40); cr.fill(); cr.set_source_rgb(*hexc('#6A2B1F')); cr.rectangle(x - 56, y - 2, 118, 38); cr.fill(); cr.set_source_rgb(*hexc('#C77A5E')); cr.rectangle(x - 56, y - 4, 118, 4); cr.fill(); cr.set_source_rgb(*hexc('#E9DFC6')); cr.rectangle(x - 18, y - 28, 40, 40); cr.fill(); cr.set_source_rgb(*INK); cr.arc(x + 2, y - 8, 15, 0, 7); cr.fill(); cr.set_source_rgb(*hexc('#FFE9A8')); cr.arc(x + 2, y - 8, 9, 0, 7); cr.fill(); k = .6 + .4 * math.sin(t * 2.2); g = cairo.RadialGradient(x + 2, y - 8, 0, x + 2, y - 8, 190); g.add_color_stop_rgba(0, 1, .9, .55, .75 * k); g.add_color_stop_rgba(1, 1, .8, .4, 0); cr.set_operator(cairo.OPERATOR_SCREEN); cr.set_source(g); cr.arc(x + 2, y - 8, 190, 0, 7); cr.fill(); cr.set_operator(cairo.OPERATOR_OVER)
    S = ((1, 1052, 610, -2.75, 1700, 330, '#7E6644', 'Forest', '28 October 1891'), (2, 1010, 742, -2.62, 1560, 1180, '#94754A', 'Gilmore', '17 October 1892'), (3, 1150, 498, -2.9, 1820, 120, '#A3805A', 'Nichols', '28 October 1892'))
    for i, x1, y1, r1, xs, ys, c, n, dt in S:
        s_ = fl(kv, f's{i}', 1e9); e = out(seg(t, s_ - 1.1, s_ + .5)); e = 1 if s_ < -5 else e
        if e <= 0: continue
        sh = 5 * math.exp(-max(0, t - s_ - .4) * 3) * math.sin(t * 40) if t > s_ + .4 else 0; boat_top(cr, xs + (x1 - xs) * e + sh, ys + (y1 - ys) * e, 300 if i != 3 else 340, r1 + .5 * (1 - e), c, 1, 2 if i != 3 else 3)
        a = on(t, s_ + .3) if s_ > -5 else 1; tx, ty = {1: (1330, 612), 2: (1240, 872), 3: (1430, 420)}[i]; put(cr, n, tx, ty, 70, HEAD, CREAM, a, sh=.9); put(cr, dt, tx, ty + 56, 46, ITAL, YEL, a, sh=.9)
    if snow:
        r = np.random.default_rng(5); cr.set_source_rgba(1, 1, 1, .8)
        for i in range(330): v = r.uniform(120, 300); x = (r.uniform(0, W) - v * t * 1.1) % (W + 60); y = (r.uniform(0, H) + v * t * .75) % (H + 40); cr.new_path(); cr.arc(x, y, r.uniform(1.5, 4.2), 0, 7); cr.fill()
    cr.restore(); put(cr, 'Pilot Island', 110, 170, 92, DISP, CREAM, on(t, .1), sh=.9); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Simplified. The places of the ships are approximate'), on(t, .2))


def fleet(cr, t, d, kv):
    """About two dozen ships lost (s1), and in the nineteenth century not one sailor (s2)."""
    blit(cr, ground_(-60, 1500, 'dusk', 'storm', False, 17, False)); s1, s2 = fl(kv, 's1', .6), fl(kv, 's2', 5); r = np.random.default_rng(2)
    for i in range(24): x, y = 270 + (i % 8) * 197, 250 + (i // 8) * 170; e = on(t, .1 + i * .03); u = ease(seg(t, s1 + .4 + i * .10, s1 + 1.3 + i * .10)); small_ship(cr, x + 6 * math.sin(t * .55 + i * 1.7) * u, y + 26 * u + 4 * math.sin(t * 1.4 + i) * (1 - u) + 4 * math.sin(t * .8 + i * .9) * u, 1.5, CREAM, e * (1 - .62 * u), u)
    put(cr, 'About 24 sailing ships lost, 1837 to 1914', 960, 780, 70, HEAD, CREAM, on(t, s1), 'c', sh=.9); put(cr, 'Sailors lost here in the whole 19th century: none', 960, 890, 70, HEAD, YEL, on(t, s2), 'c', sh=.9); tag(cr, 'DRAWING', 'Numbers: Wisconsin Historical Society', on(t, .2))


# ---------------------------------------------------------------- the ships in the water
def crew(cr, P, a=1.0, s=1.0, c=INK):
    """Tiny people as simple signs, seen from far away."""
    for x, y in P: cr.set_source_rgba(*c, a); cr.arc(x, y - 23 * s, 5.2 * s, 0, 7); cr.fill(); cr.set_line_width(8.5 * s); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x, y - 13 * s); cr.line_to(x, y - 4 * s); cr.stroke(); cr.set_line_width(4 * s); cr.move_to(x, y - 4 * s); cr.line_to(x - 3 * s, y + 4 * s); cr.move_to(x, y - 4 * s); cr.line_to(x + 3 * s, y + 4 * s); cr.stroke()


def tug(cr, x, y, s, a=1.0, flip=False, t=0.0):
    cr.save(); cr.translate(x, y); cr.scale(-s if flip else s, s); cr.set_source_rgba(*hexc('#2B2A28'), a); cr.move_to(-62, -8); cr.curve_to(-20, -4, 30, -6, 66, -20); cr.line_to(58, 14); cr.line_to(-54, 14); cr.close_path(); cr.fill(); cr.set_source_rgba(*hexc('#B9472F'), a); cr.rectangle(-55, 6, 113, 8); cr.fill(); cr.set_source_rgba(*hexc('#E4D9BE'), a); cr.rectangle(-20, -32, 52, 25); cr.rectangle(6, -50, 24, 19); cr.fill(); cr.set_source_rgba(*hexc('#33444A'), a); [cr.rectangle(q, -26, 7, 9) for q in (-15, -3, 9, 21)]; cr.rectangle(11, -45, 14, 8); cr.fill(); cr.set_source_rgba(*hexc('#1F1C1A'), a); cr.rectangle(-12, -64, 11, 33); cr.fill(); cr.restore()
    for i in range(7): u = ((t * .35 + i / 7) % 1); D.puff(cr, x + (6 if flip else -6) * s - u * 150 * s * (1 if not flip else -1), y - 68 * s - u * 80 * s, (16 + 50 * u) * s, (.20, .20, .21), .62 * (1 - u) * a, i)


def roll_(cr, x, y, s, k, **kw):
    """The schooner turned about her long axis: k = 1 upright, 0 on her side, -1 upside down. y = the waterline."""
    cr.save(); cr.translate(x, y); cr.scale(1, k if abs(k) > .05 else .05 * (1 if k >= 0 else -1)); D.schooner(cr, 0, 6 * s, s, **kw); cr.restore()


def turn(cr, t, d, kv):
    """The Jennibel, 1881: s1 the squall rolls her over, s2 the tug tows her upside down, s3 she fills and sinks and turns upright again."""
    s1, s2, s3 = fl(kv, 's1', 1), fl(kv, 's2', 4), fl(kv, 's3', 8); yw, yf, S = 300, 1000, 4.1; storm = on(t, s1 - .8, .8) * (1 - on(t, s2 - 1, 1.5)); blit(cr, ground_(yw, yf, 'gold' if t < s1 - .9 else 'storm')); D.beams(cr, t, yw, .08); u1 = ease(seg(t, s1, s1 + 1.0)); tow = seg(t, s2, s3) if s3 > s2 else 0; u3 = seg(t, s3, s3 + 3.4); x = 700 + 330 * ease(tow); k = math.cos(math.pi * u1); y = yw + 4
    if u3 > 0: k = -math.cos(math.pi * ease(seg(u3, .30, .92))); y = yw + 4 + (yf - 6 * S - yw - 2) * ease(u3); x += 60 * u3
    kw = dict(L=95, look='wood', yards=False, sails=1 - ease(seg(t, s1 + .4, s1 + 1.2)) if t < s1 + 1.2 else 0, t=t)
    if t < s1 + 1.0: kw['sails'] = 1.0 if t < s1 + .55 else 0
    roll_(cr, x, y, S, k, **kw)
    if u3 <= 0 and t > s1 + 1.0 and t < s2 + 1.4: a = on(t, s1 + 1.1); crew(cr, [(x + q, yw - 26 + abs(q) * .02) for q in (-90, -52, -10, 38, 84)], a * (1 - on(t, s2 + .8, .5)), 1.15)
    if t > s2 - 1.6: e = ease(seg(t, s2 - 1.6, s2)); xt = W + 200 - (W + 200 - 1300) * e + 330 * ease(tow) + 500 * ease(seg(t, s3 + .6, s3 + 4)); u3 < .06 and t > s2 and D.chain(cr, x + 46 * S, yw + 6, xt - 90, yw - 14, 4, sag=26); tug(cr, xt, yw - 6, 1.75, 1, False, t)
    D.over(cr, 0, W, yw, 'gold' if t < s1 - .9 else 'storm', .34, t); D.motes(cr, t, yw, 40, .3)
    if storm > 0:
        r = np.random.default_rng(3); cr.set_line_width(2.4)
        for i in range(150): v = r.uniform(900, 1500); xx = (r.uniform(0, W) + v * t) % (W + 200) - 100; yy = (r.uniform(0, yw) + v * .32 * t) % yw; cr.set_source_rgba(.95, .97, .95, .38 * storm); cr.new_path(); cr.move_to(xx, yy); cr.line_to(xx - 44, yy - 14); cr.stroke()
    if u3 > .55:
        r = np.random.default_rng(8)
        for i in range(26): q = (r.uniform(0, 1) + t * .5) % 1; cr.set_source_rgba(.9, .97, .97, .4 * (1 - q)); cr.arc(x + r.uniform(-150, 150), yf - 80 - q * 520, r.uniform(2, 6), 0, 7); cr.fill()
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'The Jennibel, 1881. Simplified'), on(t, .2))


def crane_barge(cr, x, y, s=1.0, a=1.0):
    """A salvage barge with a derrick; the tip of its boom is given back."""
    cr.set_source_rgba(*hexc('#3A3F41'), a); cr.move_to(x - 330 * s, y - 26 * s); cr.line_to(x + 330 * s, y - 26 * s); cr.line_to(x + 300 * s, y + 34 * s); cr.line_to(x - 300 * s, y + 34 * s); cr.close_path(); cr.fill(); cr.set_source_rgba(*hexc('#A5432D'), a); cr.rectangle(x - 308 * s, y + 14 * s, 616 * s, 12 * s); cr.fill(); cr.set_source_rgba(*hexc('#C9B27A'), a); cr.rectangle(x - 290 * s, y - 86 * s, 130 * s, 60 * s); cr.fill(); cr.set_source_rgba(*hexc('#26343A'), a); [cr.rectangle(x - 276 * s + i * 38 * s, y - 72 * s, 22 * s, 22 * s) for i in range(3)]; cr.fill()
    tip = (x + 40 * s, y - 226 * s); base = (x - 130 * s, y - 28 * s); cr.set_line_width(5 * s); cr.set_source_rgba(*hexc('#D59B32'), a)
    for o in (-9, 9): cr.move_to(base[0] + o * s, base[1]); cr.line_to(tip[0] + o * .5 * s, tip[1]); cr.stroke()
    cr.set_line_width(2.6 * s); n = 9
    for i in range(n): u, v = i / n, (i + 1) / n; q = -9 if i % 2 else 9; cr.move_to(base[0] + (tip[0] - base[0]) * u + q * s, base[1] + (tip[1] - base[1]) * u); cr.line_to(base[0] + (tip[0] - base[0]) * v - q * s, base[1] + (tip[1] - base[1]) * v); cr.stroke()
    return tip


def crane(cr, t, d, kv):
    """Two cables, one crane. 1964, at night: s1 cables, s2 the pull, s3 the stern tears off. ship = hackley: 1981, the mud holds her."""
    hk = kv.get('ship') == 'hackley'; li = kv.get('light', 'night'); s1, s2, s3 = fl(kv, 's1', .8), fl(kv, 's2', 3), fl(kv, 's3', 6); yw, yf, S = 285, 940, 6.4 if hk else 5.4; im = ground_(yw, yf, li, 'dark' if hk else None); blit(cr, im); D.beams(cr, t, yw, .05); pull = seg(t, s2, min(s3, s2 + 2.5)); live = t < s3; sh = 2.2 * math.sin(t * 31) * pull * live; x = 1000; brk = ease(seg(t, s3, s3 + .7)); h_ = 34 if hk else 40; xb, xs = x + h_ * S, x - h_ * S; tip = crane_barge(cr, 1000, yw - 6 + 5 * pull * (t < s3 + .1), 1.05); a = ease(seg(t, s1, s1 + 1.0)); yt = yf - (8 if hk else 12) * S
    if a > 0: D.chain(cr, tip[0], tip[1], tip[0] + (xb - tip[0]) * a, tip[1] + (yt - tip[1]) * a, 6); D.chain(cr, tip[0], tip[1], tip[0] + (xs - tip[0] - 60 * brk) * a, tip[1] + (yt - tip[1] - 190 * brk) * a, 6)
    if hk: D.steamer(cr, x, yf + 8 - 3 * pull + sh, S, look='drowned', cabins=False)
    else: D.schooner(cr, x, yf + 2 - 3 * pull * live + sh, S, look='drowned', L=95, yards=False, inside=('wood', 1), broken=brk * .9)
    r = np.random.default_rng(4)
    if brk > 0:
        for i in range(60): q = seg(t, s3, s3 + 2.6); an = r.uniform(-2.9, -.2); v = r.uniform(40, 260) * out(q); D.puff(cr, xs + 70 + v * math.cos(an), yf - 26 + v * math.sin(an) * .7, r.uniform(30, 105) * (.4 + q), mix(MUD, INK, .35), .42 * (1 - q), an)
    if hk and pull > 0:
        for i in range(26): u = (t * .5 + r.random()) % 1; D.puff(cr, x + r.uniform(-300, 300), yf - 20 - 90 * u, 30 + 70 * u, mix(MUD, INK, .35), .30 * (1 - u) * pull, i)
        put(cr, 'The mud held her.', x, yf + 92, 70, HEAD, YEL, on(t, s2 + .8), 'c', sh=.9)
    D.mound(cr, x, 1000 if hk else 900, yf, 26 if hk else 22, im); D.surface(cr, t, yw, light=li); D.motes(cr, t, yw, 50, .3); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'The Jennibel, August 1964. Simplified'), on(t, .2))


def size(cr, t, d, kv):
    """The Hackley on the lake and her length. s1 = 79 feet, s2 = her nickname."""
    li = kv.get('light', 'gold'); yw, S = 690, 13.0; blit(cr, ground_(yw, 1500, li, None, False, 9, False)); bob = 3 * math.sin(t * 1.1); x = 1010 + 40 * (t / max(d, 1) - .5); D.steamer(cr, x, yw + 4.2 * S + bob, S, rot=.006 * math.sin(t * .9))
    for i in range(12): u = ((t * .16 + i / 12) % 1); D.puff(cr, x - 55 - u * 700, yw + bob - 425 - u * 170 - 14 * math.sin(u * 9 + i), 34 + 170 * u, (.17, .16, .17), .75 * (1 - u) ** 1.2, i)
    D.over(cr, 0, W, yw, li, .80, t); a = on(t, fl(kv, 's1', 1e9), .9)
    if a > 0: x0, x1, y = x - 39.5 * S, x + 39.5 * S, yw + 128; cr.set_source_rgba(*YEL, a); cr.set_line_width(6); cr.move_to(x0, y); cr.line_to(x0 + (x1 - x0) * a, y); [(cr.move_to(q, y - 17), cr.line_to(q, y + 17)) for q in (x0, x0 + (x1 - x0) * a)]; cr.stroke(); put(cr, '79 feet', (x0 + x1) / 2, y + 84, 82, HEAD, YEL, a, 'c', sh=.9)
    if 's2' in kv: put(cr, '“the Egg Harbor Express”', 110, 200, 96, ITAL, CREAM, on(t, float(kv['s2'])), sh=.9)
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'The Erie L. Hackley. Simplified; her length is real'), on(t, .2))


def echo(cr, t, d, kv):
    """A paper strip from a sonar that was left running: the floor goes by, then something stands on it. s1 = the mark."""
    page_(cr, hexc('#1A2226')); x0, y0, w, h = 110, 190, 1700, 640; s1 = fl(kv, 's1', 3); v = 260.0; r = np.random.default_rng(12); cr.set_source_rgba(0, 0, 0, .5); cr.rectangle(x0 + 12, y0 + 14, w, h); cr.fill(); cr.save(); cr.rectangle(x0, y0, w, h); cr.clip(); cr.set_source_rgb(*hexc('#E6D9BE')); cr.paint(); off = v * t; hit = v * s1 + w * .10
    for i in range(int(off // 85), int((off + w) // 85) + 2): cr.set_source_rgba(*INK, .10); cr.set_line_width(2); q = x0 + i * 85 - off; cr.move_to(q, y0); cr.line_to(q, y0 + h); cr.stroke()
    n = lambda q: 14 * math.sin(q / 190) + 7 * math.sin(q / 61) + 4 * math.sin(q / 23)
    for q in range(0, w, 3):
        X = q + off - w * .82 + w * .10; fy = y0 + 455 + n(X); u = (X - hit + w * .10); bump = 0
        if 0 < u < 260: bump = 96 * (min(1, u / 14) * min(1, (260 - u) / 14)) * (.82 + .18 * math.sin(u / 9)) + (60 if 96 < u < 128 else 0)
        if q > w * .82: continue
        k = .55 + .45 * abs(math.sin(X * 12.9898) * 43758.5453 % 1); cr.set_source_rgba(.13, .10, .09, .80 * k); cr.rectangle(x0 + q, fy - bump, 3, 26 + bump); cr.fill()
        for j in range(3): cr.set_source_rgba(.13, .10, .09, .20 * k / (j + 1)); cr.rectangle(x0 + q, fy + 26 + j * 44, 3, 40); cr.fill()
        if math.sin(X * 78.233) * 1e4 % 1 > .86: cr.set_source_rgba(.13, .10, .09, .25); cr.rectangle(x0 + q, y0 + 30 + (math.sin(X * 3.71) * 1e4 % 1) * 380, 3, 3); cr.fill()
    cr.set_source_rgba(.13, .10, .09, .75); cr.rectangle(x0, y0 + 20, w * .82, 7); cr.fill(); cr.set_source_rgba(*RED, .85); cr.rectangle(x0 + w * .82, y0, 4, h); cr.fill(); cr.restore(); a = on(t, fl(kv, 's2', s1 + 1.6), .6)
    if a > 0: xm = x0 + (hit - w * .10 + 130 - off + w * .82 - w * .10); cr.save(); cr.translate(xm, y0 + 405); cr.scale(210, 130); cr.new_path(); cr.arc(0, 0, 1, -1.4, -1.4 + 6.4 * a); cr.restore(); cr.set_source_rgba(*RED, a); cr.set_line_width(9); cr.stroke()
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Not the real recording'), on(t, .2))


def stand(cr, t, d, kv):
    """She stands on the floor and the years go by: y = 1864>1967@from-to; look = dark; also: 19 = the depth line of nineteen fathoms."""
    yw, yf, S = 165, 940, 6.6; li = kv.get('light', 'day'); cr.save(); z_ = [float(q) for q in kv.get('z', '1').split('>')]; z_ = z_[0] + (z_[-1] - z_[0]) * t / max(d, .1); zx, zy = fl(kv, 'zx', 1130), fl(kv, 'zy', 800); z_ > 1.001 and (cr.translate(W / 2 + (zx - W / 2) * 0, H / 2), cr.scale(z_, z_), cr.translate(-min(max(zx, W / 2 / z_), W - W / 2 / z_), -min(max(zy, H / 2 / z_), H - H / 2 / z_))); blit(cr, ground_(yw, yf, li, kv.get('sea'))); D.beams(cr, t, yw, .13 if kv.get('sea') != 'dark' else .07); D.schooner(cr, 1130, yf + 6, S, look='drowned', marks=True, t=t); D.surface(cr, t, yw, light=li); D.motes(cr, t, yw, 70, .5); cr.restore()
    for k_, l_ in (('ms', 'both masts still up'), ('mk', 'her loading marks')):
        a = on(t, fl(kv, k_, 1e9))
        if a <= 0: continue
        if k_ == 'ms':
            for q in (72, 38): xx = 1130 + (q - 52.5) * S; cr.set_source_rgba(*YEL, .85 * a); cr.set_line_width(5); cr.move_to(xx - 26, yf - 12 * S); cr.line_to(xx - 26, yf - 12 * S - (58 * S - 20) * a); cr.stroke()
            put(cr, l_, 560, yf - 46 * S, 72, HEAD, YEL, a, 'c', sh=.9)
        else: cr.new_path(); cr.set_source_rgba(*YEL, a); cr.set_line_width(6); cr.arc(1130 + 45 * S, yf - 5.4 * S, 62, -1.4, -1.4 + 6.4 * a); cr.stroke(); put(cr, l_, W - 60, yf - 15.5 * S, 60, HEAD, YEL, a, 'r', sh=.9)
    if 'y' in kv: v, _, w_ = kv['y'].partition('@'); a, b = [float(q) for q in v.split('>')]; s = rng(w_); f = seg(t, *s); f = f * f * (3 - 2 * f); put(cr, '%d' % round(a + (b - a) * f), 120, 560, 230, HEAD, CREAM, on(t, .1), sh=.9); put(cr, 'years under water: %d' % round((b - a) * f), 126, 650, 58, ITAL, YEL, on(t, s[0]), sh=.9)
    if 'f19' in kv: a = on(t, float(kv['f19']), 1.2); measure(cr, 560, yw, yf, '19 fathoms', a, -1, 74); put(cr, '114 feet', 526, (yw + yf) / 2 + 96, 52, ITAL, CREAM, a, 'r', sh=.9)
    words(cr, kv, t, d); 'notag' in kv or tag(cr, 'DRAWING', kv.get('line', 'Her height and the depth to scale'), on(t, .2))


def dig(cr, t, d, kv):
    """The mud goes out through a pipe: m = full>empty share, s1 = the pipe's size, n = when the 3,300 dives are counted."""
    yw, yf, S = 205, 950, 9.2; m = [float(q) for q in kv.get('m', '1>.55').split('>')]; f = m[0] + (m[-1] - m[0]) * seg(t, .5, d); blit(cr, ground_(yw, yf, 'day', 'dark')); D.beams(cr, t, yw, .06); x = 1000; D.schooner(cr, x, yf + 4, S, look='drowned', masts=(1, 1), rig=.4, top=62, inside=('mud', f)); D.surface(cr, t, yw)
    cr.set_source_rgb(*hexc('#5C6A5A')); cr.move_to(700, yw - 74); cr.line_to(1240, yw - 74); cr.line_to(1240, yw - 92); cr.line_to(1300, yw - 92); cr.line_to(1300, yw + 16); cr.line_to(730, yw + 16); cr.close_path(); cr.fill(); cr.set_source_rgb(*hexc('#46524A')); cr.rectangle(700, yw - 74, 600, 12); cr.fill(); cr.set_source_rgb(*hexc('#A9643A')); cr.rectangle(880, yw - 118, 130, 46); cr.fill(); cr.set_source_rgb(*hexc('#2E3230')); cr.arc(905, yw - 74, 13, 0, 7); cr.arc(985, yw - 74, 13, 0, 7); cr.fill(); P = [(960, yw - 100), (1060, yw - 128), (1120, yw - 70), (1128, yw + 120), (1112, yf - 230), (1080, yf - 60 - 36 * f)]; Q = np.array(smooth(P, 14))
    for w_, c in ((30, INK), (24, hexc('#7F8C86')), (8, hexc('#C3CDC6'))): cr.set_source_rgb(*c); cr.set_line_width(w_); cr.set_line_join(cairo.LINE_JOIN_ROUND); poly(cr, [tuple(q) for q in Q], False); cr.stroke()
    n_ = len(Q)
    for i in range(16): u = 1 - (t * .30 + i / 16) % 1; q = Q[int(u * (n_ - 1))]; cr.set_source_rgba(*hexc('#8E7A5C'), .95); cr.arc(q[0], q[1], 6.5, 0, 7); cr.fill()
    r = np.random.default_rng(3); cr.set_line_width(24); cr.set_source_rgb(*hexc('#7F8C86')); cr.move_to(880, yw - 98); cr.line_to(700, yw - 118); cr.stroke()
    for i in range(70): u = (t * 1.1 + r.random()) % 1; cr.set_source_rgba(*mix(hexc('#8E7A5C'), INK, r.uniform(0, .35)), .85 * (1 - u * .5)); cr.arc(700 - 260 * u * r.uniform(.7, 1.1), yw - 118 + 330 * u * u * r.uniform(.8, 1.1), r.uniform(3, 9), 0, 7); cr.fill()
    xd, yd = 1010, yf - 80 - 42 * f; g = cairo.RadialGradient(xd + 20, yd, 0, xd + 20, yd, 210); g.add_color_stop_rgba(0, 1, .92, .66, .50); g.add_color_stop_rgba(1, 1, .8, .5, 0); cr.set_operator(cairo.OPERATOR_SCREEN); cr.set_source(g); cr.arc(xd + 20, yd, 210, 0, 7); cr.fill(); cr.set_operator(cairo.OPERATOR_OVER); cr.set_source_rgb(*hexc('#12181A')); cr.save(); cr.translate(xd, yd); cr.rotate(.12 * math.sin(t * 2.4)); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.arc(0, -14, 12, 0, 7); cr.fill(); cr.set_line_width(21); cr.move_to(-6, 6); cr.line_to(-40, 26); cr.stroke(); cr.set_line_width(10); cr.move_to(-40, 26); cr.line_to(-78, 22 + 6 * math.sin(t * 5)); cr.move_to(-40, 28); cr.line_to(-76, 40 - 6 * math.sin(t * 5)); cr.move_to(0, 4); cr.line_to(38, 20 + 5 * math.sin(t * 3)); cr.stroke(); cr.set_source_rgb(*hexc('#C9A53B')); cr.rectangle(-34, -10, 28, 13); cr.fill(); cr.restore(); s_ = np.random.default_rng(2)
    for i in range(12): u = (t * .22 + i / 12) % 1; cr.set_source_rgba(.88, .96, .97, .5 * (1 - u)); cr.arc(xd + 6 + 16 * math.sin(u * 14 + i), yd - 24 - u * (yd - yw - 40), 4 + 7 * u, 0, 7); cr.fill()
    if 's1' in kv: a = on(t, float(kv['s1'])); put(cr, '8 inches wide', 1180, 420, 66, HEAD, YEL, a, sh=.9)
    if 'n' in kv: a = on(t, float(kv['n'])); put(cr, '{:,}'.format(int(3300 * out(seg(t, float(kv['n']), float(kv['n']) + 1.6)))), 90, 470, 190, HEAD, YEL, a, sh=.9); put(cr, 'dives, by volunteers', 96, 548, 56, ITAL, CREAM, a, sh=.9)
    D.motes(cr, t, yw, 60, .4); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Simplified'), on(t, .2))


def lift(cr, t, d, kv):
    """1969. look = tunnels: six tunnels under the hull and a cable through each (s1, s2); look = cranks: hand winches (s1), 100 turns = 5 inches (s2), up=from>to feet."""
    yw, yf, S = 215, 930, 7.6; cr_ = kv.get('look', 'tunnels') == 'cranks'; blit(cr, ground_(yw, yf, 'gold' if cr_ else 'day', 'dark' if not cr_ else None)); D.beams(cr, t, yw, .09); s1, s2 = fl(kv, 's1', .8), fl(kv, 's2', 3); up = 0.0
    if 'up' in kv: v, _, w_ = kv['up'].partition('@'); a, b = [float(q) for q in v.split('>')]; up = a + (b - a) * ease(seg(t, *(rng(w_) if w_ else (0, d))))
    x = 1010; y = yf - 26 - up * S; X6 = [x + q * S for q in (-40, -25, -10, 6, 21, 36)]
    if not cr_:
        D.mound(cr, x, 150 * S, yf, 44, ground_(yw, yf, 'day', 'dark'))
    if cr_:
        cr.set_source_rgb(*hexc('#4A4F50')); cr.rectangle(x - 54 * S, yw - 34, 108 * S, 52); cr.fill(); cr.set_source_rgb(*hexc('#A5432D')); cr.rectangle(x - 54 * S, yw + 4, 108 * S, 9); cr.fill(); cr.set_source_rgb(*hexc('#6C7272')); cr.rectangle(x - 54 * S, yw - 34, 108 * S, 7); cr.fill()
    y1 = (yw - 40) if cr_ else -20; a2 = ease(seg(t, s2, s2 + 1.4)) if not cr_ else 1
    if a2 > 0: [D.chain(cr, q, y1, q, y1 + (y + 8 - y1) * a2, 5) for q in X6]
    D.schooner(cr, x, y + 4, S, look='drowned', masts=(0, 0), rig=0, yards=False)
    if a2 >= 1:
        for q in X6: cr.set_source_rgb(*hexc('#C9B892')); cr.set_line_width(5); cr.move_to(q, y - 12 * S); cr.line_to(q, y + 8); cr.stroke()
    if not cr_:
        D.mound(cr, x, 170 * S, yf, 34, ground_(yw, yf, 'day', 'dark'))
        for i, q in enumerate(X6):
            a = ease(seg(t, s1 + i * .28, s1 + i * .28 + .5))
            if a > 0:
                cr.new_path(); cr.save(); cr.translate(q, yf - 14); cr.scale(27 * a, 17 * a); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.set_source_rgb(*hexc('#0A0E10')); cr.fill_preserve(); cr.set_source_rgba(*CREAM, .7); cr.set_line_width(3); cr.stroke(); put(cr, str(i + 1), q, yf + 62, 50, HEAD, YEL, a, 'c', sh=.9); r = np.random.default_rng(i)
                for j in range(12): u = (t * 1.3 + r.random()) % 1; D.puff(cr, q + r.uniform(-14, 14) * (1 + 2 * u), yf - 20 - 90 * u, 14 + 46 * u, mix(MUD, CREAM, .1), .42 * (1 - u) * (t < s2 + .4), i + j)
    else:
        for i, q in enumerate(X6):
            an = t * 3.4 + i * .9 if t > s1 else i * .9; cr.set_source_rgb(*hexc('#2B2E2F')); cr.rectangle(q - 17, yw - 74, 34, 42); cr.fill(); cr.set_source_rgb(*hexc('#8C8F86')); cr.arc(q, yw - 62, 15, 0, 7); cr.fill(); hx, hy = q + 25 * math.cos(an), yw - 62 + 25 * math.sin(an); cr.set_source_rgb(*hexc('#E2C15A')); cr.set_line_width(6); cr.move_to(q, yw - 62); cr.line_to(hx, hy); cr.stroke(); cr.arc(hx, hy, 6, 0, 7); cr.fill()
            for o in (-1, 1): px_ = q + o * 46; cr.set_source_rgb(*hexc('#17222B')); cr.arc(px_, yw - 88 + 2 * math.sin(an + o), 8, 0, 7); cr.fill(); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(14); cr.move_to(px_, yw - 72); cr.line_to(px_ + o * 2, yw - 48); cr.stroke(); cr.set_line_width(5); cr.move_to(px_, yw - 70); cr.line_to(hx, hy); cr.stroke()
        D.surface(cr, t, yw, light='gold'); a = on(t, s2)
        if a > 0: put(cr, '100 turns', 96, 560, 96, HEAD, CREAM, a, sh=.9); put(cr, '= 5 inches', 96, 668, 96, HEAD, YEL, on(t, s2 + .6), sh=.9)
        if 's3' in kv: put(cr, '17 hours', 96, 800, 76, HEAD, CREAM, on(t, float(kv['s3'])), sh=.9)
    D.motes(cr, t, yw, 50, .35); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Simplified. Her masts had been taken out before'), on(t, .2))


def bars(cr, t, d, kv):
    """Her whole life as one line, to scale: 18 years afloat, 105 under water (s1), 25 in the air (s2)."""
    blit(cr, ground_(-60, 1500, 'dusk', 'dusk', False, 27, False)); cr.set_source_rgba(.02, .03, .05, .35); cr.paint(); x0, w, y, h = 120, 1680, 470, 150; k = w / (1994 - 1846); s0, s1, s2 = fl(kv, 's0', .1), fl(kv, 's1', 1), fl(kv, 's2', 4)
    for a, b, s_, c, big, sub, al in ((1846, 1864, s0, '#D8C79C', '18', 'afloat', 'l'), (1864, 1969, s1, '#2D7F8E', '105 years', 'in dark, cold water', 'c'), (1969, 1994, s2, '#C2552F', '25 years', 'in the air', 'r')):
        f = ease(seg(t, s_, s_ + 1.2)); xa, xb = x0 + (a - 1846) * k, x0 + (b - 1846) * k
        if f <= 0: continue
        cr.set_source_rgb(*hexc(c)); cr.rectangle(xa, y, (xb - xa) * f, h); cr.fill(); cr.set_source_rgba(1, 1, 1, .10); cr.rectangle(xa, y, (xb - xa) * f, 14); cr.fill(); xm = {'l': xa, 'c': (xa + xb) / 2, 'r': xb}[al]; put(cr, big, xm, y - 40, 104 if al != 'l' else 84, HEAD, CREAM if al != 'r' else YEL, on(t, s_ + .4), al, sh=.9); put(cr, sub, xm, y + h + 74, 56, ITAL, CREAM, on(t, s_ + .6), al, sh=.9)
        if al == 'r':
            r = np.random.default_rng(6); q = seg(t, s_ + 1.0, d); cr.save(); cr.new_path(); cr.rectangle(xa, y, (xb - xa) * f, h); cr.clip()
            for i in range(int(170 * q)): cr.set_source_rgba(*hexc('#2A130C'), .85); cr.new_path(); cr.arc(xa + (r.beta(2.2, 1.0)) * (xb - xa), y + r.uniform(0, h), r.uniform(4, 19), 0, 7); cr.fill()
            cr.restore()
    for yr, al in ((1846, 'l'), (1864, 'c'), (1969, 'c'), (1994, 'r')): put(cr, str(yr), x0 + (yr - 1846) * k + (24 if yr == 1864 else 0), y + h + 160, 40, BOLD, CREAM, .8 * on(t, s0), al, sh=.4)
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'The Alvin Clark, drawn to scale'), on(t, .2))


def fates(cr, t, d, kv):
    """Three ships people tried to lift. s1 the Jennibel, s2 the Hackley, s3 the Alvin Clark; h = both still here, g = she is gone."""
    yw, yf = 96, 800; blit(cr, ground_(yw, yf, 'day')); D.beams(cr, t, yw, .11); S = 5.1; s1, s2, s3, h_, g_ = fl(kv, 's1', .5), fl(kv, 's2', 2), fl(kv, 's3', 6), fl(kv, 'h', 4), fl(kv, 'g', 8); gone = ease(seg(t, g_, g_ + 1.6)); X = (350, 960, 1560)
    D.schooner(cr, X[0], yf + 4, S, look='drowned', L=95, masts=(0, 0), rig=0, yards=False, broken=.9 * ease(seg(t, s1, s1 + .8))); D.steamer(cr, X[1], yf + 4, S * 1.2, look='drowned', cabins=False, rudder=t < s2 + .2); D.schooner(cr, X[2], yf + 4, S, look='drowned', masts=(0, 0), rig=0, yards=False, a=1 - gone)
    if gone > .3: a = ease(seg(gone, .3, 1)); cr.new_path(); cr.set_source_rgba(*CREAM, .6 * a); cr.set_line_width(4); cr.set_dash([14, 12]); cr.save(); cr.translate(X[2], yf + 4); cr.scale(S, -S); cr.translate(-52.5, 0); D.hull_path(cr, 105, 13); cr.restore(); cr.stroke(); cr.set_dash([])
    for x, n, yr, s_, l in ((X[0], 'Jennibel', '1964', s1, 'She broke.'), (X[1], 'Hackley', '1981', s2, 'She wouldn’t come.'), (X[2], 'Alvin Clark', '1969', s3, 'She came up whole.')): a = on(t, s_); put(cr, yr, x, 250, 54, BODY, CREAM, .9 * a, 'c', sh=.8); put(cr, n, x, 338, 88, HEAD, CREAM, a, 'c', sh=.9); put(cr, l, x, 416, 56, ITAL, CREAM, a, 'c', sh=.9)
    for x, l, s_, c in ((X[0], 'still here', h_, YEL), (X[1], 'still here', h_, YEL), (X[2], 'gone', g_, hexc('#FF8A63'))): put(cr, l, x, 950, 92, HEAD, c, on(t, s_), 'c', sh=.9)
    D.surface(cr, t, yw); D.motes(cr, t, yw, 50, .4); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Simplified'), on(t, .2))


SHOTS.update(pic=pic, say=say, two=two, ruler=ruler, lines=lines, chart=chart, cal=cal, lakes=lakes, cut=cut, rock=rock, fleet=fleet)
SHOTS.update(turn=turn, crane=crane, size=size, echo=echo, stand=stand, dig=dig, lift=lift, bars=bars, fates=fates)


# ---------------------------------------------------------------- more scenes
def rain_(cr, t, a=.4, n=170, y1=H, slant=.32, seed=3):
    r = np.random.default_rng(seed); cr.set_line_width(2.4)
    for i in range(n): v = r.uniform(900, 1500); xx = (r.uniform(0, W) + v * t) % (W + 200) - 100; yy = (r.uniform(0, y1) + v * slant * t) % y1; cr.set_source_rgba(.95, .97, .95, a); cr.new_path(); cr.move_to(xx, yy); cr.line_to(xx - 46, yy - 46 * slant); cr.stroke()


def jen(cr, t, d, kv):
    """The Jennibel today, with the water gone: upright, leaning, her stern torn off, firewood in the hold. s1 = 95 feet, s2 = the firewood is named."""
    air = kv.get('wet', '0') == '0'; li = kv.get('light', 'dusk'); yf, S = 850, 12.6; blit(cr, ground_(-60 if not air else 300, yf, li, None, air, 6)); z = 1 + .05 * t / max(d, 1); cr.save(); cr.translate(W / 2, yf); cr.scale(z, z); cr.translate(-W / 2, -yf); x = 1010; cr.set_source_rgba(.02, .03, .05, .35); cr.save(); cr.translate(x - 20, yf + 14); cr.scale(700, 26); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.fill(); D.schooner(cr, x, yf + 12, S, look='wood' if air else 'drowned', L=95, masts=(0, 0), rig=0, yards=False, inside=('wood', 1), broken=1.0, rot=-.022); D.mound(cr, x, 1320, yf + 10, 20, ground_(-60 if not air else 300, yf, li, None, air, 6))
    a = on(t, fl(kv, 's1', 1e9), .9)
    if a > 0: x0, x1, y = x - 47.5 * S, x + 47.5 * S, yf - 262; cr.set_source_rgba(*YEL, a); cr.set_line_width(6); cr.move_to(x0, y); cr.line_to(x0 + (x1 - x0) * a, y); [(cr.move_to(q, y - 17), cr.line_to(q, y + 17)) for q in (x0, x0 + (x1 - x0) * a)]; cr.stroke(); put(cr, '95 feet', (x0 + x1) / 2, y - 34, 82, HEAD, YEL, a, 'c', sh=.9)
    b = on(t, fl(kv, 's2', 1e9)); b > 0 and put(cr, 'still full of firewood', x + 40, yf + 104, 66, ITAL, CREAM, b, 'c', sh=.9)
    cr.restore(); not air and (D.beams(cr, t, 0, .12), D.motes(cr, t, 0, 60, .4)); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'The Jennibel today. Simplified'), on(t, .2))


def medals(cr, t, d, kv):
    """Silver from the government (s1), gold from New York (s2)."""
    blit(cr, ground_(-60, 1500, 'dusk', 'dusk', False, 51, False)); cr.set_source_rgba(.02, .03, .05, .30); cr.paint()
    for x, s_, c0, c1, rb, l1, l2 in ((640, fl(kv, 's1', .3), '#F1F2EE', '#8D9596', '#2D5E8E', 'silver', 'for lifesaving'), (1280, fl(kv, 's2', 2), '#FFE08A', '#B07A16', '#A8402C', 'gold', 'from New York')):
        a = out(seg(t, s_, s_ + .7))
        if a <= 0: continue
        sw = .05 * math.sin(t * 1.7 + x) * math.exp(-max(0, t - s_) * .5); cr.save(); cr.translate(x, 60 - 500 * (1 - a)); cr.rotate(sw); cr.set_source_rgb(*hexc(rb)); poly(cr, [(-62, 0), (62, 0), (44, 300), (-44, 300)]); cr.fill(); cr.set_source_rgba(1, 1, 1, .35); poly(cr, [(-14, 0), (14, 0), (10, 300), (-10, 300)]); cr.fill(); g = cairo.RadialGradient(-60, 390, 10, 0, 450, 190); g.add_color_stop_rgb(0, *hexc(c0)); g.add_color_stop_rgb(1, *hexc(c1)); cr.set_source(g); cr.arc(0, 450, 165, 0, 7); cr.fill(); cr.set_source_rgba(*INK, .35); cr.set_line_width(5); cr.arc(0, 450, 146, 0, 7); cr.stroke(); cr.set_source_rgba(*INK, .55); poly(cr, [(-13, 386), (13, 386), (24, 484), (-24, 484)]); cr.fill(); cr.rectangle(-19, 378, 38, 7); cr.rectangle(-10, 354, 20, 22); poly(cr, [(-15, 353), (15, 353), (0, 336)]); cr.fill(); cr.set_line_width(6); [(cr.move_to(-104, 508 + i * 20), cr.curve_to(-50, 494 + i * 20, 50, 522 + i * 20, 104, 508 + i * 20)) for i in range(3)]; cr.stroke(); cr.restore(); put(cr, l1, x, 790, 96, HEAD, CREAM, a, 'c', sh=.9); put(cr, l2, x, 862, 54, ITAL, CREAM, a, 'c', sh=.9)
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Not the real medals'), on(t, .2))


def wheel(cr, t, d, kv):
    """The steering wheel in the pilothouse, the squall outside: it is pulled over (s1) and does not hold (s2)."""
    blit(cr, ground_(700, 1500, 'storm', None, False, 19, False)); tilt = .05 * math.sin(t * 1.3); D.surface(cr, t * 1.6, 700, light='storm', amp=16); rain_(cr, t, .5, 220, 760); cr.set_source_rgb(*hexc('#2B1F16')); cr.rectangle(0, 0, W, 96); cr.rectangle(0, 800, W, 280); [cr.rectangle(x, 0, 46, H) for x in (0, 610, 1264, 1874)]; cr.fill(); cr.set_source_rgba(*hexc('#8A6642'), .55); cr.rectangle(0, 800, W, 10); cr.rectangle(0, 88, W, 8); cr.fill(); s1, s2 = fl(kv, 's1', .6), fl(kv, 's2', 3); u = ease(seg(t, s1, s1 + 1.6)); an = -1.15 * u + (1.0 * ease(seg(t, s2, s2 + .7))) + .035 * math.sin(t * 23) * u; cr.save(); cr.translate(960, 640); cr.rotate(an + tilt); cw = hexc('#7A4E2C'); cd = hexc('#3B2415')
    for i in range(8): cr.save(); cr.rotate(i * math.pi / 4); cr.set_source_rgb(*cd); rrect(cr, -17, -418, 34, 402, 12); cr.fill(); cr.set_source_rgb(*cw); rrect(cr, -12, -414, 20, 396, 9); cr.fill(); cr.set_source_rgb(*hexc('#C39A5E')); rrect(cr, -14, -420, 28, 86, 13); cr.fill(); cr.restore()
    for r_, w, c in ((292, 58, cd), (292, 44, cw), (302, 7, hexc('#B68654')), (268, 5, hexc('#C9A050'))): cr.new_path(); cr.arc(0, 0, r_, 0, 7); cr.set_source_rgb(*c); cr.set_line_width(w); cr.stroke()
    for r_, c in ((76, cd), (66, cw), (30, hexc('#C9A050')), (13, cd)): cr.new_path(); cr.arc(0, 0, r_, 0, 7); cr.set_source_rgb(*c); cr.fill()
    cr.restore(); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Not her real wheel'), on(t, .2))


def squall(cr, t, d, kv):
    """A small steamer goes down. ship = hackley or brown; s1 she fills, s2 her cabins are torn off (or the bang), s3 she is gone; boat = a lifeboat gets away at this moment; night."""
    li = 'night' if 'night' in kv else 'storm'; yw, S = 600, 9.6; blit(cr, ground_(yw, 1500, li, None, False, 23, False)); s1, s2, s3 = fl(kv, 's1', .6), fl(kv, 's2', 3), fl(kv, 's3', 7); u, v, w = ease(seg(t, s1, s2)), seg(t, s2, s2 + 3.2), ease(seg(t, s3, s3 + 3.0)); x = 980; bob = 9 * math.sin(t * 1.6); rot = .05 * math.sin(t * 1.25) - .16 * u - .30 * w; y = yw + 4.2 * S + bob + 34 * u + 470 * w
    if w < 1: D.freighter(cr, x, y, S * .82, rot=rot, cabins=t < s2 + .12) if kv.get('ship') == 'brown' else D.steamer(cr, x, y, S, rot=rot, cabins=t < s2 + .12, look='white')
    r = np.random.default_rng(6)
    if t > s2:
        for i in range(26):
            T = t - s2; vx, vy = r.uniform(-330, 420), r.uniform(-520, -160); x0, y0 = x + r.uniform(-260, 260), yw - r.uniform(60, 210); px_ = x0 + vx * min(T, 1.6) + 16 * max(0, T - 1.6); py_ = min(y0 + vy * T + 480 * T * T, yw + 6 + 7 * math.sin(t * 1.7 + i) + r.uniform(0, 60)); k = r.uniform(.6, 1.5); cr.save(); cr.translate(px_, py_); cr.rotate(r.uniform(-1, 1) * (1 if py_ < yw - 20 else .12) + T * r.uniform(-3, 3) * (py_ < yw - 20)); cr.set_source_rgb(*mix(hexc('#D9D2BF'), hexc('#7C705C'), r.uniform(0, .6))); cr.rectangle(-46 * k, -9 * k, 92 * k, 18 * k); cr.fill()
            if i % 3 == 0: cr.set_source_rgb(*hexc('#31424A')); cr.rectangle(-26 * k, -5 * k, 15 * k, 10 * k); cr.rectangle(6 * k, -5 * k, 15 * k, 10 * k); cr.fill()
            cr.restore()
    if 'bang' in kv and s2 <= t < s2 + 2.4:
        q = (t - s2) / 2.4; [D.puff(cr, x + r.uniform(-240, 240) * (1 + q), yw - 90 - 330 * q * r.uniform(.4, 1.2), (70 + 200 * q) * r.uniform(.6, 1.2), (.90, .90, .86), .55 * (1 - q), i) for i in range(16)]
    D.over(cr, 0, W, yw, li, .86, t * 1.4)
    if 'boat' in kv:
        e = ease(seg(t, float(kv['boat']), float(kv['boat']) + 4)); bx_, by_ = x - 330 - 380 * e, yw + 26 + 7 * math.sin(t * 1.9); a = on(t, float(kv['boat']) - .4); cr.set_source_rgba(*hexc('#D9C9A2'), a); cr.move_to(bx_ - 88, by_ - 22); cr.line_to(bx_ + 88, by_ - 24); cr.line_to(bx_ + 64, by_ + 14); cr.line_to(bx_ - 62, by_ + 14); cr.close_path(); cr.fill(); crew(cr, [(bx_ + q, by_ - 26) for q in (-52, -26, 2, 30, 54)], a, .95, hexc('#101820'))
    'night' in kv or rain_(cr, t, .42, 200, H, .30); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Simplified'), on(t, .2))


def finder(cr, t, d, kv):
    """A fish finder's screen: the bottom goes by, a shape with arms stands on it; then a child's crayon makes an octopus of it (s2)."""
    page_(cr, hexc('#10171B')); x0, y0, w, h = 230, 96, 1460, 800; cr.set_source_rgb(*hexc('#2A3135')); rrect(cr, x0 - 46, y0 - 46, w + 92, h + 92, 46); cr.fill(); cr.save(); cr.rectangle(x0, y0, w, h); cr.clip(); g = cairo.LinearGradient(0, y0, 0, y0 + h); g.add_color_stop_rgb(0, *hexc('#0C3A66')); g.add_color_stop_rgb(1, *hexc('#0A2342')); cr.set_source(g); cr.paint(); s1 = fl(kv, 's1', 1.6); off = 210 * min(t, s1); xc = x0 + w * .52; yb = y0 + 610; cr.set_source_rgba(.6, .8, 1, .16); cr.set_line_width(2)
    for i in range(1, 6): cr.move_to(x0, y0 + i * 130); cr.line_to(x0 + w, y0 + i * 130); cr.stroke()
    n = lambda q: 13 * math.sin(q / 170) + 6 * math.sin(q / 53); sx = xc + 210 * s1 - off
    for q in range(0, w, 6): y = yb + n(q + off); cr.set_source_rgb(*hexc('#E8622C')); cr.rectangle(x0 + q, y, 6, 22); cr.fill(); cr.set_source_rgb(*hexc('#F2B33A')); cr.rectangle(x0 + q, y + 22, 6, 34); cr.fill(); cr.set_source_rgb(*hexc('#7E3D1B')); cr.rectangle(x0 + q, y + 56, 6, 400); cr.fill()
    r = np.random.default_rng(4); arms = [(-250, 60, -140), (-178, 128, -96), (-104, 172, -60), (-36, 196, -20), (36, 200, 22), (104, 170, 62), (178, 126, 98), (252, 58, 142)]
    for wd, c in ((34, '#E8622C'), (17, '#F2B33A')):
        for a, hgt, b in arms: cr.set_source_rgba(*hexc(c), .92); cr.set_line_width(wd * .72); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.new_path(); cr.move_to(sx + a, yb + 8); cr.curve_to(sx + a - 6, yb - hgt * .5, sx + a * .8, yb - hgt * .92, sx + b, yb - hgt); cr.stroke()
    for i in range(int(t * 2) + 3): q = x0 + (r.uniform(0, w) - off * .7) % w; y = y0 + r.uniform(90, 420); cr.set_source_rgba(*hexc('#7FD6A0'), .75); cr.set_line_width(6); cr.new_path(); cr.arc(q, y + 24, 27, math.pi * 1.2, math.pi * 1.8); cr.stroke()
    cr.restore(); u = seg(t, fl(kv, 's2', 1e9), fl(kv, 's2', 1e9) + 2.0)
    if u > 0:
        P = [[(sx - 150 + 150 * (1 - math.cos(q)) , yb - 205 - 165 * math.sin(q)) for q in np.linspace(0, math.pi, 30)]] + [[(sx + b * 1.05 + (a * 1.32 - b * 1.05) * v + 20 * math.sin(v * 9 + a), yb - 200 + (236 - 20 * (abs(a) < 60)) * v) for v in np.linspace(0, 1, 26)] for a, _h, b in arms] + [[(sx - 60 + 24 * math.cos(q), yb - 268 + 28 * math.sin(q)) for q in np.linspace(0, 6.4, 20)], [(sx + 60 + 24 * math.cos(q), yb - 268 + 28 * math.sin(q)) for q in np.linspace(0, 6.4, 20)], [(sx - 48 + 96 * v, yb - 222 + 24 * math.sin(math.pi * v)) for v in np.linspace(0, 1, 14)]]; tot = sum(len(p) for p in P); k = int(u * tot); rr = np.random.default_rng(1)
        for p in P:
            m = min(len(p), k); k -= m
            if m > 1:
                for o in range(3): cr.set_source_rgba(*mix(YEL, hexc('#FF7FB0'), .85), .62); cr.set_line_width(9); cr.set_line_join(cairo.LINE_JOIN_ROUND); poly(cr, [(a + rr.normal(0, 2.6), b + rr.normal(0, 2.6)) for a, b in p[:m]], False); cr.stroke()
    put(cr, '14.5 ft' if 'dep' in kv else '', x0 + 40, y0 + 92, 78, BOLD, CREAM, .9, sh=0); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Not the real screen'), on(t, .2))


def tv(cr, t, d, kv):
    """An old television: the name the whole country knew. s1 = the name comes."""
    page_(cr, hexc('#17120E')); g = cairo.RadialGradient(960, 470, 100, 960, 470, 1100); g.add_color_stop_rgba(0, .55, .42, .28, .55); g.add_color_stop_rgba(1, .1, .07, .05, 0); cr.set_source(g); cr.paint(); x, y, w, h = 330, 90, 1260, 800; cr.set_source_rgba(0, 0, 0, .45); rrect(cr, x + 16, y + 22, w, h, 40); cr.fill(); g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *hexc('#8A5A33')); g.add_color_stop_rgb(1, *hexc('#4E301A')); cr.set_source(g); rrect(cr, x, y, w, h, 40); cr.fill(); sx, sy, sw, sh_ = x + 50, y + 50, 900, 700; cr.set_source_rgb(*hexc('#15110E')); rrect(cr, sx - 16, sy - 16, sw + 32, sh_ + 32, 70); cr.fill(); cr.save(); rrect(cr, sx, sy, sw, sh_, 64); cr.clip(); z = .5; cr.save(); cr.translate(sx - 120, sy + 30); cr.scale(.60, .60); blit(cr, ground_(165, 940, 'day', 'dark')); D.schooner(cr, 960, 946, 6.6, look='drowned', t=t); D.beams(cr, t, 165, .10); cr.restore(); cr.restore()
    M_ = cr.get_matrix(); U = (sx, sy, sw, sh_); sx, sy, sw, sh_ = int(round(M_.xx * sx + M_.x0)), int(round(M_.yy * sy + M_.y0)), int(round(M_.xx * sw / 2)) * 2, int(round(M_.yy * sh_ / 2)) * 2      # the old picture tube, also when the drawing comes closer
    s = cr.get_target(); s.flush(); a = np.ndarray((H, W, 4), np.uint8, s.get_data()); q = a[sy:sy + sh_, sx:sx + sw, :3]; m = (q.astype(np.float32) @ np.float32([.20, .55, .25])); n = np.random.default_rng(int(t * 30)).normal(0, 9, (sh_ // 2, sw // 2)).astype(np.float32); m = m * 1.65 + 26 + cv2.resize(n, (sw, sh_), interpolation=cv2.INTER_NEAREST); m *= .90 + .10 * np.sin(np.arange(sh_) * 2.1)[:, None]; yy, xx = np.mgrid[0:sh_, 0:sw]; m *= 1 - .45 * np.clip(np.hypot((xx - sw / 2) / (sw * .62), (yy - sh_ / 2) / (sh_ * .62)) - .55, 0, 1); mask = np.zeros((sh_, sw), np.uint8); cv2.rectangle(mask, (0, 0), (sw, sh_), 255, -1); R = int(round(64 * M_.xx))
    for cx_, cy_ in ((0, 0), (sw, 0), (0, sh_), (sw, sh_)): cv2.rectangle(mask, (cx_ - R, cy_ - R), (cx_ + R, cy_ + R), 0, -1)
    for cx_, cy_ in ((R, R), (sw - R, R), (R, sh_ - R), (sw - R, sh_ - R)): cv2.circle(mask, (cx_, cy_), R, 255, -1)
    gm = np.clip(m, 0, 255)[..., None]; k = (mask / 255.0)[..., None]; q[:] = np.clip(q * (1 - k) + gm * np.float32((1.0, .99, .93)) * k, 0, 255).astype(np.uint8); sx, sy, sw, sh_ = U; s.mark_dirty(); e = on(t, fl(kv, 's1', 1), .4); shade(cr, sx + 60, sy + 420, sw - 120, 200, .6 * e); put(cr, 'The Mystery Ship', sx + sw / 2, sy + 500, 92, HEAD, CREAM, e, 'c', sh=.9); put(cr, 'from Nineteen Fathoms', sx + sw / 2, sy + 588, 64, HEAD, CREAM, on(t, fl(kv, 's1', 1) + .5, .4), 'c', sh=.9); cr.set_source_rgb(*hexc('#D8C39A'))
    for i, yk in enumerate((230, 390)): cr.new_path(); cr.arc(x + 1108, y + yk, 54, 0, 7); cr.fill()
    cr.set_source_rgb(*hexc('#3A2413')); [(cr.save(), cr.translate(x + 1108, y + yk), cr.rotate(r_), cr.rectangle(-5, -48, 10, 44), cr.fill(), cr.restore()) for yk, r_ in ((230, .7), (390, -1.1))]; [cr.rectangle(x + 1032, y + 500 + i * 24, 152, 9) for i in range(8)]; cr.fill(); cr.set_source_rgb(*hexc('#2A1A0E')); cr.rectangle(x + 120, y + h, 40, 90); cr.rectangle(x + w - 160, y + h, 40, 90); cr.fill(); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Our picture on the screen. The name is real'), on(t, .2))


def sail(cr, t, d, kv):
    """The Alvin Clark under full sail; name = when her name comes."""
    li = kv.get('light', 'gold'); yw, S = 760, 8.4; blit(cr, ground_(yw, 1500, li, None, False, 29, False)); b = 5 * math.sin(t * 1.2); x = 1180 + 90 * (t / max(d, 1) - .5); D.schooner(cr, x, yw + 5.4 * S + b, S, look='wood', sails=1, t=t, rot=.012 * math.sin(t * 1.1)); D.over(cr, 0, W, yw, li, .82, t); cr.set_source_rgba(1, 1, .96, .5)
    for i in range(9): q = (t * .8 + i / 9) % 1; cr.new_path(); cr.arc(x + 50 * S - q * 940, yw + 16 + 13 * math.sin(i * 2.1), 14 * (1 - q) + 2, 0, 7); cr.fill()
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'The Alvin Clark. Simplified'), on(t, .2))


def rise(cr, t, d, kv):
    """Four cranes in the river at Marinette: s1 they take the weight, s2 the bowsprit comes out; pump = the water is pumped out; go = the cables are let go and she floats."""
    yw, S = 640, 9.0; blit(cr, ground_(yw, 1000, 'day', None, False, 13)); X4 = [1000 + q * S for q in (-40, -14, 12, 38)]; go_ = seg(t, fl(kv, 'go', 1e9), fl(kv, 'go', 1e9) + 1.2); up = -96 + 96 * ease(seg(t, fl(kv, 's1', .6), fl(kv, 's2', 4) + 2.0)) if 'pump' not in kv else 0; b = (3 * math.sin(t * 1.1) if go_ > 0 else 0); y = yw + 62 - up * .9 + b; rot = -.10 * (1 - ease(seg(t, fl(kv, 's2', 4), fl(kv, 's2', 4) + 2.4))) if 'pump' not in kv else 0
    D.schooner(cr, 1000, y, S, look='drowned', masts=(0, 0), rig=0, yards=False, rot=rot)
    for i, q in enumerate(X4):
        tip = (q, 96 + 6 * math.sin(i)); bx_ = q + (-150 if i < 2 else 150); cr.set_source_rgb(*hexc('#C98B2C' if i % 2 else '#B5532F')); cr.new_path(); cr.set_line_width(9); cr.move_to(bx_ - 9, yw - 26); cr.line_to(*tip); cr.move_to(bx_ + 9, yw - 26); cr.line_to(*tip); cr.stroke(); cr.set_line_width(4); [(cr.move_to(bx_ - 8 + (tip[0] - bx_) * k_, yw - 26 + (tip[1] - yw + 26) * k_), cr.line_to(bx_ + 8 + (tip[0] - bx_) * (k_ + .07), yw - 26 + (tip[1] - yw + 26) * (k_ + .07))) for k_ in np.arange(.04, .92, .08)]; cr.stroke(); cr.set_source_rgb(*hexc('#3F4A4C')); cr.rectangle(bx_ - 74, yw - 30, 148, 40); cr.fill(); cr.set_source_rgb(*hexc('#C9B27A')); cr.rectangle(bx_ - 30, yw - 66, 60, 38); cr.fill(); cr.set_source_rgb(*hexc('#2A3437')); cr.rectangle(bx_ - 20, yw - 58, 40, 16); cr.fill(); D.chain(cr, tip[0], tip[1], q, tip[1] + (y - 10 * S - tip[1]) * (1 - .55 * go_), 5)
        if go_ < .05: cr.set_source_rgb(*hexc('#C9B892')); cr.set_line_width(5); cr.move_to(q, y - 10 * S); cr.line_to(q, y); cr.stroke()
    if 'pump' in kv and go_ < .3:
        r = np.random.default_rng(3)
        for sx in (720, 1290):
            for i in range(46): u = (t * 1.2 + r.random()) % 1; cr.set_source_rgba(.86, .95, .97, .75 * (1 - .6 * u)); cr.new_path(); cr.arc(sx - 170 * u * r.uniform(.8, 1.15), yw - 62 + 250 * u * u * r.uniform(.6, 1), r.uniform(3, 8), 0, 7); cr.fill()
    D.over(cr, 0, W, yw, 'day', .62, t); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Simplified'), on(t, .2))


def pay(cr, t, d, kv):
    """Who paid for an old ship: a whole country (s1) and one man (s2)."""
    blit(cr, ground_(-60, 1500, 'dusk', 'dusk', False, 37, False)); cr.set_source_rgba(.02, .03, .05, .30); cr.paint(); s1, s2 = fl(kv, 's1', .5), fl(kv, 's2', 4)
    a = on(t, .1); D.galleon(cr, 480, 392, 1.75, on(t, .3)); small_ship(cr, 1440, 384, 1.9, CREAM, on(t, fl(kv, 'n2', s2))); put(cr, 'The Vasa, Sweden', 480, 200, 78, HEAD, CREAM, a, 'c', sh=.9); put(cr, 'The Alvin Clark', 1440, 200, 78, HEAD, CREAM, on(t, fl(kv, 'n2', s2)), 'c', sh=.9); cr.set_source_rgba(*CREAM, .3); cr.set_line_width(3); cr.move_to(960, 130); cr.line_to(960, 900); cr.stroke()
    for i in range(96): e = on(t, s1 + i * .014, .3); crew(cr, [(120 + (i % 16) * 48, 488 + (i // 16) * 68)], e, 1.35, CREAM)
    e = on(t, s2 + .2, .5); crew(cr, [(1440, 660)], e, 2.6, YEL); put(cr, 'a whole country', 480, 920, 62, ITAL, CREAM, on(t, s1 + .6), 'c', sh=.9); put(cr, 'one man', 1440, 920, 62, ITAL, YEL, e, 'c', sh=.9); words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'Who paid to keep the ship'), on(t, .2))


SHOTS.update(jen=jen, medals=medals, wheel=wheel, squall=squall, finder=finder, tv=tv, sail=sail, rise=rise, pay=pay)


# ---------------------------------------------------------------- our Atlas, the chapter pages, the end
def qr(cr, x0, y0, size, a=1.0):
    import segno
    m = [[bool(c) for c in row] for row in segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m').matrix]; n = len(m); c = size / (n + 6); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill(); cr.set_source_rgba(*INK, a)
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            if v: cr.rectangle(x0 + (j + 3) * c, y0 + (i + 3) * c, c + .4, c + .4)
    cr.fill()


@functools.lru_cache(6)
def small(name, w, x0=0.0, y0=0.0, x1=1.0, y1=1.0):
    im = picture(name); h_, w_ = im.shape[:2]; im = im[int(y0 * h_):int(y1 * h_), int(x0 * w_):int(x1 * w_)]; return cv2.resize(im, (w, int(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA)


def atlas(cr, t, d, kv):
    """Her page and the wall map on the dark water; then the code, large. mp = the map goes to her place, qr = the code comes."""
    blit(cr, ground_(-60, 1500, 'dusk', 'dusk', False, 33, False)); cr.set_source_rgba(.02, .03, .05, .25); cr.paint(); q = out(seg(t, fl(kv, 'qr', 6), fl(kv, 'qr', 6) + .7)); f = ease(seg(t, fl(kv, 'mp', 2.5), fl(kv, 'mp', 2.5) + 2.6)); a = out(seg(t, .05, .8)); p = small('video-20/atlas/page-36.jpg', 720, 0, 0, 1, .66); cr.save(); cr.translate(90, 86 + 1000 * (1 - a)); cr.rotate(-.022); cr.set_source_rgba(0, 0, 0, .40); cr.rectangle(14, 16, p.shape[1], p.shape[0]); cr.fill(); blit(cr, p, 0, 0); cr.restore()
    x, y, w, h = 880, 86, 950, 634; b = out(seg(t, .35, 1.1)); im = picture('video-20/atlas/wall-map.jpg'); z = 1 + 4.4 * f; fx, fy = .5 + (.3633 - .5) * min(1, f * 1.2), .5 + (.469 - .5) * min(1, f * 1.2); cr.save(); cr.translate(1300 * (1 - b), 0); cr.set_source_rgba(0, 0, 0, .40); cr.rectangle(x + 14, y + 16, w, h); cr.fill(); blit(cr, kenburns(im, 1, 1, z, z, fx, fy, size=(w, h)), x, y); cr.set_source_rgb(*CREAM); cr.set_line_width(10); cr.rectangle(x, y, w, h); cr.stroke(); g = on(t, fl(kv, 'mp', 2.5) + 2.3); g > 0 and (cr.new_path(), cr.set_source_rgba(*RED, g), cr.set_line_width(9), cr.arc(x + w / 2, y + h / 2, 96, -1.5, -1.5 + 6.4 * g), cr.stroke()); cr.restore()
    if q > 0: Y = 566 + 600 * (1 - q); cr.set_source_rgba(0, 0, 0, .45); cr.rectangle(714, Y + 14, 1140, 448); cr.fill(); cr.set_source_rgb(*PAPER); cr.rectangle(700, Y, 1140, 448); cr.fill(); cr.set_source_rgb(*YEL); cr.rectangle(700, Y, 1140, 10); cr.fill(); qr(cr, 720, Y + 24, 408); put(cr, 'Great Lakes', 1172, Y + 126, 74, HEAD, INK, 1, sh=0); put(cr, 'Shipwreck Atlas', 1172, Y + 214, 74, HEAD, INK, 1, sh=0); put(cr, 'The wall map and the book', 1176, Y + 300, 46, ITAL, INK, 1, sh=0); put(cr, 'The link is under this video', 1176, Y + 372, 46, BOLD, RED, 1, sh=0)
    tag(cr, 'OUR ATLAS', 'Her page and the wall map', on(t, .2) * (1 - q))


# chapter pages: a flight (or a drawing) at the place and hour of the walk, the title, and one line: when, where, how much water
CARDS = {
    2: ('fly; light=morning; lv=0; g=0; a=44.38,-87.98,11500,26,.16,50; b=44.42,-87.95,11000,26,.16,50', 'Taking out the water', ''),
    3: ('fly; light=gold; lv=0; g=0; a=45.17,-86.62,5200,318,.24,54; b=45.19,-86.64,5000,317,.24,54', 'One gun', '18 September 1679'),
    4: ('fly; light=morning; lv=-30; g=0; a=45.83,-87.01,9000,186,.16,56; b=45.80,-87.01,8600,186,.16,56', 'A river on the floor', ''),
    5: ('fly; light=morning; a=@door,15,292,3000,.47,52; b=@door,13.5,292,2800,.47,52; path=0>.7@0-3', 'Death’s Door', 'half past nine in the morning'),
    6: ('fly; light=dusk; lv=0; g=0; a=@pilot,9,306,1300,.46,50; b=@pilot,8.2,306,1250,.46,50', 'Three ships on one rock', 'Pilot Island, in October'),
    7: ('fly; light=gold; a=@empty,26,246,4200,.44,50; b=@empty,24,246,4000,.44,50; path=7>empty@0-3.0', 'A net between two masts', 'five in the afternoon'),
    8: ('fly; light=night; a=@hackley,15,208,2300,.46,50; b=@hackley,13.5,208,2200,.46,50; path=jennibel>hackley@0-2.8', 'The Egg Harbor Express', 'a quarter past eight, and dark'),
    9: ('fly; light=noon; lv=0; g=0; a=@green,9.5,316,1300,.46,50; b=@green,8.6,316,1250,.46,50', 'The Green Bay octopus', 'Green Island, August 2023'),
    10: ('fly; light=smoke; lv=0; g=0; fire=-3; a=44.97,-87.26,5400,294,.20,58; b=44.975,-87.275,5300,294,.20,58', 'The night of the smoke', '8 October 1871'),
    11: ('fly; light=night; a=@brown,17,212,2700,.46,50; b=@brown,15.5,212,2600,.46,50; path=newman>brown@0-3.0', 'The long night to the city', 'south, three miles an hour'),
    12: ('fly; light=gold; a=@empty,22,24,4000,.45,50; b=@empty,20,24,3800,.45,50; ring=empty,.1,80', 'Five in the afternoon', '29 June 1864'),
    13: ('stand; sea=dark; f19=.3', 'Nineteen fathoms', ''),
    14: ('moon', 'The week of the Moon', 'July 1969'),
    15: ('dock; light=dusk', 'What the air did', ''),
    16: ('fly; light=morning; lv=-34>-26; g=0; a=45.30,-86.72,9500,300,.13,58; b=45.29,-86.70,9800,300,.13,58', 'Putting the water back', ''),
}


def moon(cr, t, d, kv):
    """Evening on the bay in July 1969: a half moon, its light on the water, the barge lying at anchor."""
    yw = 690; blit(cr, ground_(yw, 1500, 'night', None, False, 14, False)); x, y = 1380, 250; g = cairo.RadialGradient(x, y, 30, x, y, 420); g.add_color_stop_rgba(0, .82, .88, 1, .34); g.add_color_stop_rgba(1, .8, .88, 1, 0); cr.set_operator(cairo.OPERATOR_SCREEN); cr.set_source(g); cr.arc(x, y, 420, 0, 7); cr.fill(); cr.set_operator(cairo.OPERATOR_OVER); R = 74; cr.new_path(); cr.arc(x, y, R, -math.pi / 2, math.pi / 2); cr.save(); cr.translate(x, y); cr.scale(.12, 1); cr.arc_negative(0, 0, R, math.pi / 2, -math.pi / 2); cr.restore(); cr.close_path(); cr.set_source_rgb(*hexc('#F1EBD6')); cr.fill_preserve(); cr.save(); cr.clip(); [(cr.new_path(), cr.set_source_rgba(.55, .55, .52, .30), cr.arc(x + a, y + b, r_, 0, 7), cr.fill()) for a, b, r_ in ((26, -22, 17), (40, 14, 12), (18, 34, 14), (14, 4, 8))]; cr.restore()
    r = np.random.default_rng(3)
    for i in range(60): v = r.uniform(0, 1) ** 1.4; yy = yw + 12 + v * 350; w = (24 + 190 * v) * r.uniform(.3, 1); xx = x + r.normal(0, 30 + 90 * v) + 6 * math.sin(t * 1.6 + i); cr.set_source_rgba(.88, .92, .96, .34 * (1 - .55 * v) * (.6 + .4 * math.sin(t * 2.1 + i * 1.9))); cr.rectangle(xx - w / 2, yy, w, 2.6 + 3 * v); cr.fill()
    b = 3 * math.sin(t); cr.set_source_rgb(*hexc('#141C28')); cr.rectangle(1050, yw - 32 + b, 620, 44); cr.fill(); [cr.rectangle(1090 + i * 100, yw - 66 + b, 30, 36) for i in range(6)]; cr.fill(); cr.set_source_rgb(*hexc('#FFD98A')); cr.arc(1072, yw - 60 + b, 6, 0, 7); cr.fill(); D.surface(cr, t, yw, light='night'); words(cr, kv, t, d); 'notag' in kv or tag(cr, 'DRAWING', '', on(t, .2))


def card(cr, t, d, kv):
    """A chapter page: the title large, below it one line of time and place."""
    desc, title, sub = CARDS[int(kv['n'])]; kind, k2 = spec(desc); k2['_kind'] = kind; k2['notag'] = '1'; SHOTS[kind](cr, t, d, k2); y = 846 if sub else 880; x = 110; font(cr, HEAD, 128); w = tw(cr, title); sz = 128 if w < 1500 else 128 * 1500 / w; w = min(w, 1500); g = cairo.LinearGradient(0, y - 260, 0, H); g.add_color_stop_rgba(0, .03, .04, .06, 0); g.add_color_stop_rgba(.55, .03, .04, .06, .50); g.add_color_stop_rgba(1, .03, .04, .06, .62); cr.set_source(g); cr.rectangle(0, y - 260, W, H - y + 260); cr.fill()
    a = on(t, .12, .55); put(cr, title, x - 16 * (1 - a), y, sz, HEAD, CREAM, a, sh=.9); u = ease(seg(t, .30, 1.1)); cr.set_source_rgba(*YEL, .95); cr.rectangle(x + 4, y + 34, min(w, 1500) * u, 6); cr.fill(); sub and put(cr, sub, x + 4, y + 104, 58, ITAL, CREAM, on(t, .5), sh=.9); tag(cr, 'REAL DEPTHS' if kind == 'fly' else 'DRAWING', 'NOAA · drawn 38 times deeper than they are' if kind == 'fly' else '', on(t, .2))


def dock(cr, t, d, kv):
    """The Alvin Clark at her dock in Menominee, bare masts, no sails; rain = when it rains."""
    li = kv.get('light', 'dusk'); yw, S = 700, 8.6; blit(cr, ground_(yw, 1500, li, None, False, 8, False)); b = 2.5 * math.sin(t * .9); D.schooner(cr, 1000, yw + 5.6 * S + b, S, look='wood', t=t, rot=.004 * math.sin(t * .7), masts=(0, 0) if 'tent' in kv else (1, 1), rig=0 if 'tent' in kv else 1, yards='tent' not in kv); D.over(cr, 0, W, yw, li, .80, t); c = hexc('#1D1712'); cr.set_source_rgb(*c)
    for i in range(12): cr.rectangle(-40 + i * 178, yw + 30, 26, 420)
    cr.fill(); cr.rectangle(0, yw + 26, W, 40); cr.fill(); cr.set_source_rgb(*hexc('#4B3B2C')); cr.rectangle(0, yw + 26, W, 9); cr.fill()
    for x_ in (560, 1470): cr.set_source_rgb(*c); cr.rectangle(x_ - 9, yw - 8, 18, 40); cr.fill()
    D.chain(cr, 560, yw + 2, 1000 - 50 * S, yw - 5 * S, 4, sag=16); D.chain(cr, 1470, yw + 2, 1000 + 50 * S, yw - 8 * S, 4, sag=14)
    if 'crowd' in kv:
        v, _, w = kv['crowd'].partition('@'); a, c1 = [float(q) for q in v.split('>')]; n = a + (c1 - a) * seg(t, *rng(w)); r = np.random.default_rng(4); [crew(cr, [(120 + ((i * 397) % 1680) + 4 * math.sin(t * .8 + i), yw + 24)], min(1, max(0, n - i)), 1.7, mix(hexc('#1C2430'), hexc(('#7A2F22', '#2C4E63', '#6B5A2E')[i % 3]), .5)) for i in range(int(a))]
    if 'tent' in kv:
        cr.new_path(); cr.move_to(1000 - 62 * S, yw + 26); cr.curve_to(1000 - 60 * S, yw - 330, 1000 + 62 * S, yw - 350, 1000 + 66 * S, yw + 26); cr.close_path(); cr.set_source_rgba(.90, .95, .97, .50); cr.fill_preserve(); cr.set_source_rgba(1, 1, 1, .75); cr.set_line_width(4); cr.stroke()
        for q in range(-50, 60, 13): cr.set_source_rgba(1, 1, 1, .34); cr.set_line_width(3); cr.move_to(1000 + q * S, yw + 24); cr.curve_to(1000 + q * S * .96, yw - 160, 1000 + q * S * .9, yw - 230, 1000 + q * S * .82, yw - 262 + abs(q) * .9); cr.stroke()
    if 'rain' in kv:
        r = np.random.default_rng(3); k = on(t, float(kv['rain']), .8); cr.set_line_width(2.2)
        for i in range(260): v = r.uniform(1100, 1700); xx = (r.uniform(0, W) - .16 * v * t) % W; yy = (r.uniform(0, H) + v * t) % H; cr.set_source_rgba(.92, .94, .96, .30 * k); cr.new_path(); cr.move_to(xx, yy); cr.line_to(xx + 7, yy - 44); cr.stroke()
    words(cr, kv, t, d); 'notag' in kv or tag(cr, 'DRAWING', kv.get('line', 'The Alvin Clark in Menominee. Simplified'), on(t, .2))


def end(cr, t, d, kv):
    """The last twenty seconds: the bay is full again, two frames for the next films, the code."""
    im, at = L.view(camera({'a': '45.02,-86.95,9500,312,.13,56', 'b': '45.00,-86.90,10200,314,.13,56'}, t, d), 'dusk', 0.0, steps=700); blit(cr, weave(vivid(im))); cr.set_source_rgba(.02, .03, .06, .30); cr.paint(); a = on(t, .1); put(cr, 'Watch next', 110, 158, 112, HEAD, CREAM, a, sh=.9)
    for x, n in ((110, kv.get('n1', '')), (850, kv.get('n2', ''))): cr.set_source_rgba(*YEL, .95 * a); cr.rectangle(x - 6, 226, 702, 400); cr.fill(); cr.set_source_rgba(*NIGHT, a); cr.rectangle(x, 232, 690, 388); cr.fill(); [put(cr, l_, x, 694 + i_ * 60, 52, SEMI, CREAM, a, sh=.9) for i_, l_ in enumerate(n.split('|'))]
    qr(cr, 1600, 232, 230, a); put(cr, 'The Atlas:', 1600, 520, 44, HEAD, CREAM, a, sh=.9); para(cr, 'link under|this video', 1600, 570, 38, 260, BODY, CREAM, a, 1.2, sh=.9)


SHOTS.update(atlas=atlas, moon=moon, dock=dock, card=card, end=end)


# ---------------------------------------------------------------- putting it together
# Drawings come slowly closer, so that no picture in the film ever stands still (28 December 2026). The number is the most a drawing grows.
PUSH = {k: .045 for k in ('say', 'squall', 'stand', 'lift', 'rock', 'crane', 'dock', 'jen', 'dig', 'fates', 'fleet', 'turn', 'rise', 'tv', 'cal', 'wheel', 'lines', 'size', 'ruler', 'sail', 'two', 'finder', 'echo', 'atlas', 'pay', 'bars', 'cut', 'moon', 'medals')}


def render_spec(desc, gid=None):
    kind, kv = spec(desc); kv['_kind'] = kind; fn = SHOTS[kind]

    def go(cr, t, d):
        cr.new_path()
        if kind not in PUSH: return fn(cr, t, d, kv)
        z = 1 + min(.0042 * d, fl(kv, 'pu', PUSH[kind])) * t / max(d, .1); cr.save(); cr.translate(W / 2, H * .52); cr.scale(z, z); cr.translate(-W / 2, -H * .52); fn(cr, t, d, kv); cr.restore()
    return go


def frame(desc, t, d):
    """One frame as an RGB picture (for tests)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); render_spec(desc)(cr, t, d); a, _ = pixels(cr); return cv2.cvtColor(a, cv2.COLOR_BGRA2RGB)


_DESC = {}


def _t(v, i=0):
    """The first number of '1.2-4@..' and the like."""
    m = re.findall(r'-?[\d.]+', v); return float(m[i]) if len(m) > i else None


def fx(g):
    """Quiet sounds for a shot: [(seconds, kind)], from the same word-synced spec as the picture."""
    kind, kv = spec(_DESC[g['gid']]); d = g['dur_final']; ev = []; at = lambda *K: [float(kv[k]) for k in K if kv.get(k)]
    if kind == 'card': n = int(kv['n']); kind2, k2 = spec(CARDS[n][0]); ev += [(.1, 'steps:%.2f' % (d - .2))] if 'path' in k2 else [(.1, 'fire:%.2f' % d)] if k2.get('light') == 'smoke' else [(.1, 'water:%.2f' % d)] if n == 16 else []
    if kind in ('fly', 'flat'):
        if '>' in kv.get('lv', ''): v, _, w = kv['lv'].partition('@'); a, b = rng(w) if w else (0, d); ev.append((max(0, a), 'water:%.2f' % (min(b, d) - max(0, a) + 1.2)))
        if 'path' in kv: a, b = rng(kv['path'].split('@')[1]) if '@' in kv['path'] else (0, d); b > .5 and ev.append((max(0, a), 'steps:%.2f' % min(d, b - max(0, a))))
        if kv.get('light') == 'smoke': ev.append((0, 'fire:%.2f' % d))
        ev += [(float(q.split(',')[1].split('-')[0]), 'pencil') for q in kv.get('ring', '').split('|') if q]
    if kind == 'pic':
        if any(q in kv['file'] for q in ('/033', '/034', '/035', '/036', '/053')): ev.append((0, 'fire:%.2f' % d))
        ev += [(q, 'gun') for q in at('gun')] + [(q, 'horn:2.4:q') for q in at('horn')] + [(q, 'creak') for q in at('creak')]
    if kind in ('chart', 'atlas'): ev.append((.05, 'paper'))
    if kind == 'chart': ev += [(q, 'pencil') for q in at('num')]
    if kind == 'atlas': ev += [(.4, 'paper'), (fl(kv, 'mp', 2.5) + 2.3, 'pencil'), (fl(kv, 'qr', 6), 'paper')]
    if kind == 'cal': ev += [(float(q.split(',')[2]), 'tick') for q in kv.get('days', '').split('|') if q] + [(float(q.split(',')[2]) + .3, 'knock') for q in kv.get('days', '').split('|') if q]
    if kind == 'say': ev += [(float(q.partition('@')[2]), 'pencil') for q in kv['q'].split('|')[:1] if '@' in q]
    if kind == 'echo': ev += [(q, 'ping') for q in np.arange(.4, d - 1, 2.6)]
    if kind == 'finder': ev += [(q, 'pencil') for q in np.arange(fl(kv, 's2', 9), min(d, fl(kv, 's2', 9) + 2), .5)]
    if kind == 'crane': ev += [(fl(kv, 's2', 3), 'creak'), (fl(kv, 's2', 3) + 1.4, 'creak'), (fl(kv, 's3', 6), 'boom')]
    if kind == 'squall': ev += [(fl(kv, 's2', 3), 'boom')] if 0 < fl(kv, 's2', 3) < d else []
    if kind == 'wheel': ev += [(fl(kv, 's1', 1), 'creak'), (fl(kv, 's2', 3), 'creak')]
    if kind == 'tv': ev += [(.1, 'click')]
    if kind == 'rock': ev += [(q, 'knock') for q in at('s1', 's2', 's3')]
    if kind == 'lift' and kv.get('look') == 'cranks': ev += [(q, 'tick') for q in np.arange(max(.2, fl(kv, 's1', 0)), d - .2, .31)]
    if kind == 'lift' and kv.get('look') != 'cranks': ev += [(fl(kv, 's1', 1) + i * .28, 'knock') for i in range(6)]
    if kind == 'rise': ev += [(q, 'creak') for q in at('s1', 's2')]
    if kind == 'turn': ev += [(fl(kv, 's1', 1), 'creak')] if fl(kv, 's1', 1) > 0 else [(fl(kv, 's3', 1), 'water:3.5')]
    if kind == 'dig': ev += [(.1, 'water:%.2f' % (d - .1))]
    if kind in ('stand', 'ruler', 'cut', 'lines', 'jen', 'size', 'bars'): ev += [(q, 'pencil') for q in at('f19', 's70', 's1', 's2', 's3') if q < 90]
    return [(max(0, t), k) for t, k in ev if -.5 <= t < d - .05]


def _build():
    a = os.path.join(V20, 'voice', 'word-timings.json'); p = os.path.join(os.environ.get('BUILD_DIR', os.path.join(V20, 'build')), 'timeline.json')
    if not (os.path.exists(a) and os.path.exists(p)): return
    al, tl = json.load(open(a)), json.load(open(p))
    for s in tl['shots']:
        if s.get('kind') == 'G': d = sync(s['desc'], s, tl, al); _DESC[s['gid']] = d; G[s['gid']] = render_spec(d, s['gid'])


_build()
