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
from video19 import ease, out, seg, on, mix, spec, fl, font, tw, text, wrap, rrect, poly, pixels, blit, hexc, load, kenburns, _find, _when

cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V20 = os.path.join(ROOT, 'video-20')
W, H, FPS = 1920, 1080, 30
G = {}
CREAM = hexc('#FBF3E2'); INK = hexc('#1D1A17'); YEL = hexc('#FFC928'); YELD = hexc('#C98A12'); LAKE = hexc('#2D7F8E'); LAKED = hexc('#0F3B48'); RED = hexc('#C2452D'); MUD = hexc('#9A8468'); NIGHT = hexc('#0E1524'); PAPER = hexc('#F1E6CF')
HEAD, SEMI, ITAL, DISP, BODY, BOLD = 'Caslon20 Bold', 'Caslon20', 'Caslon20 Italic', 'Caslon20 Display', 'Alegreya20 Medium', 'Alegreya20 Bold'

# ---------------------------------------------------------------- places and ways (positions of wrecks are approximate areas)
PLACE = {'door': (45.295, -86.965), 'pilot': (45.284, -86.919), 'empty': (45.212, -87.400), 'jennibel': (45.130, -87.420), 'hackley': (45.078, -87.460), 'newman': (45.046, -87.490), 'brown': (44.968, -87.550), 'city': (44.545, -87.990),
         'washington': (45.380, -86.900), 'rock': (45.412, -86.822), 'chambers': (45.187, -87.357), 'green': (45.056, -87.493), 'escanaba': (45.745, -87.055), 'menominee': (45.100, -87.605), 'peshtigo': (45.054, -87.749), 'oconto': (44.892, -87.850), 'eggharbor': (45.047, -87.290), 'suamico': (44.710, -88.000), 'sturgeon': (44.880, -87.400)}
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
    x, y = 50, H - 74; font(cr, BOLD, 23); kw = tw(cr, kind, 1.6); font(cr, BODY, 25); lw = tw(cr, line) if line else 0; rrect(cr, x, y, kw + 32 + (lw + 26 if line else 0), 44, 8); cr.set_source_rgba(.05, .06, .08, .62 * a); cr.fill()
    put(cr, kind, x + 16, y + 30, 23, BOLD, YEL, a, ls=1.6, sh=0); line and put(cr, line, x + kw + 34, y + 30, 25, BODY, CREAM, a, sh=0)


@functools.lru_cache(1)
def canvas():
    """The weave of a canvas and darker corners, over every flight and painting, so that they look like one film."""
    r = np.random.default_rng(1871); n = r.normal(0, 1, (H, W)).astype(np.float32); a = cv2.GaussianBlur(n, (0, 0), sigmaX=2.6, sigmaY=.6); b = cv2.GaussianBlur(n, (0, 0), sigmaX=.6, sigmaY=2.6); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 + .008 * a / a.std() + .008 * b / b.std() - .22 * np.clip(np.hypot((x - W / 2) / (W * .62), (y - H / 2) / (H * .68)) - .60, 0, 1); return np.repeat((np.clip(v, 0, 1.1) * 200).astype(np.uint8)[..., None], 3, 2)


def weave(im): return cv2.multiply(im, canvas(), scale=1 / 200)


# ---------------------------------------------------------------- flights
def key(s): return [float(v) for v in s.split(',')]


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
    s0, s1 = [float(q) for q in w.split('-')] if w else (0, d); f = seg(t, s0, s1); f = f * f * (3 - 2 * f) * .75 + .25 * f; return p[0] + (p[1] - p[0]) * f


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
        v = [w.strip() for w in q.split(',')]; n, pl, when = v[0], v[1], v[2]; dx, dy = (float(v[3]) if len(v) > 3 else 0), (float(v[4]) if len(v) > 4 else -90); sz = float(v[5]) if len(v) > 5 else 46; a = window(when, t, d)
        if a <= 0: continue
        la, lo = PLACE[pl] if pl in PLACE else tuple(float(w) for w in pl.split('/')); p = at(la, lo, 60)
        if not p or not (-200 < p[0] < W + 200 and -200 < p[1] < H + 200): continue
        x, y = p[:2]; tx, ty = x + dx, y + dy; k = ease(a); L_ = n.split('^'); font(cr, ITAL, sz); w = max(tw(cr, l) for l in L_); al = 'c' if abs(dx) < 60 else ('l' if dx > 0 else 'r'); x0 = tx - {'l': 0, 'c': w / 2, 'r': w}[al]; h = sz * 1.1 * len(L_); up = dy < 0
        shade(cr, x0 - 20, ty - sz if up else ty - sz * .2, w + 40, h + 10, .34 * a); cr.set_source_rgba(*CREAM, .85 * a); cr.set_line_width(2.6); cr.move_to(x, y); ye = ty + 14 + (len(L_) - 1) * sz * 1.1 if up else ty - sz * .95; cr.line_to(x + (tx - x) * k * .92, y + (ye - y) * k); cr.stroke(); cr.arc(x, y, 6.5, 0, 7); cr.fill()
        for i, l in enumerate(L_): put(cr, l, tx, ty + i * sz * 1.1, sz, ITAL, CREAM, a, al)


def words(cr, kv, t, d):
    """big = one|two lines; bs = when; sub = a smaller line; bx, by = where; cap = a short caption with a date."""
    if kv.get('big'):
        a = window(kv.get('bs', '.3'), t, d); sz = fl(kv, 'bz', 110); x, y = fl(kv, 'bx', 110), fl(kv, 'by', 760); al = kv.get('bal', 'l'); T = kv['big'].split('|'); font(cr, HEAD, sz); w = max(tw(cr, l) for l in T); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]
        if a > 0:
            shade(cr, x0 - 40, y - sz, w + 80, sz * 1.12 * len(T) + (70 if kv.get('sub') else 0), .55 * a); [put(cr, l, x, y + i * sz * 1.08, sz, HEAD, YEL if kv.get('bc') == 'y' else CREAM, a, al) for i, l in enumerate(T)]
            kv.get('sub') and para(cr, kv['sub'], x, y + (len(T) - 1) * sz * 1.08 + 74, fl(kv, 'sz', 48), fl(kv, 'sw', 1500), ITAL, CREAM, a * on(t, float(kv.get('ss', kv.get('bs', '.3').partition('-')[0])) + .25), al=al)


def gauge(cr, kv, t, d, lev=None):
    """The water that would stand over your head: head = feet, or the falling level of a draining flight."""
    if lev is None and 'head' not in kv: return
    a = on(t, fl(kv, 'hs', .4), .6); x, y0, y1 = W - 150, 180, 860; ft = -lev * 3.2808 if lev is not None else None
    if lev is None: v = kv['head'].split('>'); u = ease(seg(t, fl(kv, 'hs', .4), fl(kv, 'hs', .4) + 1.6)); ft = float(v[0]) + (float(v[-1]) - float(v[0])) * u if len(v) > 1 else float(v[0]) * u
    k = min(1, ft / 165); y = y0 + (y1 - y0) * k; g = cairo.LinearGradient(x - 230, 0, W, 0); g.add_color_stop_rgba(0, .04, .05, .07, 0); g.add_color_stop_rgba(1, .04, .05, .07, .46 * a); cr.set_source(g); cr.rectangle(x - 230, 0, W - x + 230, H); cr.fill(); cr.set_source_rgba(*CREAM, .75 * a); cr.set_line_width(3); cr.move_to(x, y0); cr.line_to(x, y1); cr.stroke()
    for f in range(0, 161, 20): q = y0 + (y1 - y0) * f / 165; cr.move_to(x - (14 if f % 40 else 22), q); cr.line_to(x, q); cr.stroke(); f % 40 == 0 and f and put(cr, str(f), x - 34, q + 9, 27, BODY, CREAM, .8 * a * min(1, abs(q - y) / 60), 'r', sh=.3)
    put(cr, 'lake level', x + 6, y0 - 22, 30, ITAL, CREAM, a, 'c'); cr.set_source_rgba(*LAKE, .85 * a); cr.set_line_width(13); cr.move_to(x + 9, y0 if lev is None else y); cr.line_to(x + 9, y if lev is None else y1); cr.stroke(); cr.set_source_rgba(*YEL, a); cr.move_to(x + 4, y); cr.line_to(x + 34, y - 15); cr.line_to(x + 34, y + 15); cr.close_path(); cr.fill()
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
    lev = level_at(kv, t, d); im, at = L.view(camera(kv, t, d), kv.get('light', 'morning'), lev, steps=int(fl(kv, 'steps', 900))); blit(cr, weave(im))
    if 'num' in kv:                                         # num = 1.0-6.0,8.0: the depth numbers appear between these seconds and go away after the third
        v = kv['num'].split(','); a, b = [float(q) for q in v[0].split('-')]; go_ = 1 - on(t, float(v[1]), .8) if len(v) > 1 else 1; S = soundings()
        for i, (la, lo, f) in enumerate(S):
            k = on(t, a + (b - a) * ((i * 37) % len(S)) / len(S), .4) * go_
            if k > 0:
                p = at(la, lo, 0)
                if p and p[3] and p[2] < 92000: sz = min(42, 36 * 60000 / p[2]); put(cr, str(f), p[0], p[1] + sz * .3, sz, SEMI, CREAM, .95 * k * min(1, max(0, (92000 - p[2]) / 22000)), 'c', sh=.7)
    if 'river' in kv: v = kv['river'].split('@'); m = [float(q) for q in v[0].split('-')]; s = [float(q) for q in v[1].split('-')]; f = seg(t, s[0], s[1]); line_on(cr, at, RIV, m[0], m[0] + (m[1] - m[0]) * f, hexc('#7FE0E8'), fl(kv, 'rw', 7), .92)
    if 'path' in kv:                                        # path = from-to@start-end (miles along the way): footprints and the walker
        v = kv['path'].split('@'); m = [float(q) if re.match(r'^[\d.]+$', q) else mile_of(q) for q in v[0].split('>')]; s = [float(q) for q in v[1].split('-')] if len(v) > 1 else (0, d); f = ease(seg(t, *s)); mm = m[0] + (m[-1] - m[0]) * f; steps_on(cr, at, 0, mm, fl(kv, 'pa', 1)); walker(cr, at, mm, on(t, .1), kv.get('light') in ('night', 'dusk'), t)
    labels(cr, kv, at, t, d); lev > -59.9 and 'lv' in kv and kv.get('g', '1') == '1' and gauge(cr, kv, t, d, lev); words(cr, kv, t, d)
    tag(cr, 'REAL DEPTHS', kv.get('line', 'NOAA · drawn 38 times deeper than they are'), on(t, .2))


def flat(cr, t, d, kv):
    """v = lat,lon,km > lat,lon,km: the ground from above."""
    A = [key(q) for q in kv['v'].split('>')]; f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))); v = [x + (y - x) * f for x, y in zip(A[0], A[-1])] if len(A) > 1 else A[0]; lev = level_at(kv, t, d); im, at = L.flat(v[0], v[1], v[2], kv.get('light', 'morning'), lev); blit(cr, weave(im))
    if 'river' in kv: q = kv['river'].split('@'); m = [float(x) for x in q[0].split('-')]; s = [float(x) for x in q[1].split('-')]; line_on(cr, at, RIV, m[0], m[0] + (m[1] - m[0]) * seg(t, *s), hexc('#7FE0E8'), fl(kv, 'rw', 8), .92)
    if 'path' in kv: q = kv['path'].split('@'); m = [float(x) if re.match(r'^[\d.]+$', x) else mile_of(x) for x in q[0].split('>')]; s = [float(x) for x in q[1].split('-')] if len(q) > 1 else (0, d); mm = m[0] + (m[-1] - m[0]) * ease(seg(t, *s)); steps_on(cr, at, 0, mm, 1, fl(kv, 'pg', .9)); walker(cr, at, mm, on(t, .1), kv.get('light') in ('night', 'dusk'), t)
    labels(cr, kv, at, t, d); words(cr, kv, t, d); tag(cr, 'REAL DEPTHS', kv.get('line', 'NOAA'), on(t, .2))


SHOTS = dict(fly=fly, flat=flat)


# ---------------------------------------------------------------- putting it together
def render_spec(desc, gid=None):
    kind, kv = spec(desc); kv['_kind'] = kind; fn = SHOTS[kind]

    def go(cr, t, d): cr.new_path(); fn(cr, t, d, kv)
    return go


def frame(desc, t, d):
    """One frame as an RGB picture (for tests)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); render_spec(desc)(cr, t, d); a, _ = pixels(cr); return cv2.cvtColor(a, cv2.COLOR_BGRA2RGB)
