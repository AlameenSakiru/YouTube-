"""Video 21 graphics: "a museum at night".

Great Lakes Shipwrecks So Perfect Nobody Is Allowed to Touch Them. The bottom of the Great Lakes is a museum with six rooms; we walk
through it after closing time with one flashlight. Kinds of shots (spec: "kind; key=value; ..."; ~word_word = the moment these words are spoken):
  pic     a picture of the owner (ILLUSTRATION) or a real photo, with a slow camera; beam = the flashlight moves over it and finds things
  plan    the floor plan: the lakes drawn as rooms with walls and doors; way = a walk or a voyage, room = lit rooms, six = the hidden room
  sign    the rule of a guard on an enamel sign, with ticks and crosses
  say     words somebody really said or wrote
  (more kinds further down: card, flip, tally, sonar, grain, family, size, depth, lists, rope, stern, doc, mosaic, sum, atlas, end)
Every frame says what it is: ILLUSTRATION, DRAWING, PLAN, REAL PHOTO, or the document it quotes.
"""
import os, json, math, functools, re
import numpy as np
import cairo
import cv2
from video21_base import ease, out, seg, on, mix, spec, fl, font, tw, text, wrap, rrect, poly, pixels, blit, hexc, load, _find, _when, sync
from video21_hall import *
from video21_hall import _grid

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V21 = os.path.join(ROOT, 'video-21')
W, H, FPS = 1920, 1080, 30
G = {}


def rng(s):
    """'1.2-4' -> [1.2, 4]; a first number below zero is allowed: '-1-.1'."""
    m = re.match(r'^\s*(-?[\d.]+)-(-?[\d.]+)\s*$', s); return [float(m[1]), float(m[2])] if m else [float(s), float(s) + .01]


def para(cr, s, x, y, size, w, fam=BODY, c=IVORY, a=1.0, lh=1.28, al='l', sh=.55):
    font(cr, fam, size); Q = [q for part in s.split('|') for q in wrap(cr, part, w)]
    for i, l in enumerate(Q): put(cr, l, x, y + i * size * lh, size, fam, c, a, al, sh=sh)
    return y + len(Q) * size * lh


# ---------------------------------------------------------------- pictures and the flashlight
@functools.lru_cache(14)
def picture(name):
    p = name if os.path.isabs(name) else os.path.join(ROOT, name)
    if os.path.exists(p): return load(name)
    im = np.empty((1080, 1920, 3), np.uint8); im[:] = (54, 78, 96); L = [l for l in open(os.path.join(V21, 'flow', 'flow-list.md'), encoding='utf8') if l.startswith('| ' + os.path.basename(name)[:3])]; cv2.putText(im, os.path.basename(name)[:3], (640, 560), 0, 11, (190, 170, 110), 26, cv2.LINE_AA); cv2.putText(im, L[0].split('|')[3].strip() if L else '', (640, 660), 0, 2, (230, 220, 190), 4, cv2.LINE_AA)
    for i in range(0, 1920, 192): im[:, i:i + 2] = (90, 110, 120)
    return im


def camera(im, kv, t, d, z='1.03>1.12', size=(W, H)):
    """z = zoom at the start > at the end; fx, fy (> fx2, fy2) = where the camera looks. Gives the frame and the way from picture to screen."""
    q = [float(v) for v in kv.get('z', z).split('>')]; w, h = size; f = (ease(t / d) * .5 + (t / d) * .5) if d > 0 else 0; f = min(1.0, max(0.0, f)); zz = q[0] * (q[-1] / q[0]) ** f; ih, iw = im.shape[:2]; s = max(w / iw, h / ih) * zz; fx, fy = fl(kv, 'fx', .5), fl(kv, 'fy', .5); fx += (fl(kv, 'fx2', fx) - fx) * f; fy += (fl(kv, 'fy2', fy) - fy) * f
    cw, ch = w / s, h / s; cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2); M = np.float64([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]]); src = im
    if s < .55: src = _half(id(im), im); M = M.copy(); M[:, :2] *= 2
    fr = cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return fr, lambda x, y: ((x * iw - (cx - cw / 2)) * s, (y * ih - (cy - ch / 2)) * s), s * ih


_HALF = {}


def _half(k, im):
    if k not in _HALF:
        if len(_HALF) > 5: _HALF.pop(next(iter(_HALF)))
        _HALF[k] = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    return _HALF[k]


WRECK = {1, 3, 4, 5, 7, 13, 19, 20, 21, 25, 26, 28, 31, 33, 37, 52, 53, 58, 60}               # the paintings of wrecks: cold and strong light


def lit(fr, P, S, kv, t, d):
    """The flashlight on a picture: beam = x,y,r@t|...  (x, y in the picture, 0 to 1; r = share of its height); dim = how dark the rest is."""
    if 'beam' not in kv: return fr
    x, y, r = travel(kv, t); dx, dy = tremble(t); sx, sy = P(x, y); a = on(t, fl(kv, 'lamp', -1), .25); all_ = on(t, float(kv['full']), .9) if 'full' in kv else 0; n = re.fullmatch(r'(\d{3})b?', kv.get('file', '')); cold = bool(n) and int(n[1]) in WRECK; dim = .12 + .88 * fl(kv, 'dim', .30); dim += (1 - dim) * all_
    return light(fr, beam_mask(sx + dx, sy + dy, r * S, fl(kv, 'soft', .40)) * a, dim, 0 if cold else .8, 1.30 if cold else 1.15)


def words(cr, kv, t, d):
    """big = one or more large lines (|) at bs, on the left or right; sub below; cap = a date plate at the top left; plate = a brass plate at the bottom."""
    if 'big' in kv:
        L = kv['big'].split('|'); a = on(t, fl(kv, 'bs', .5), .45) * (1 - on(t, float(kv['be']), .4) if 'be' in kv else 1); sz = fl(kv, 'bz', 118); al = kv.get('bal', 'l'); x = fl(kv, 'bx', 110 if al == 'l' else 1810 if al == 'r' else 960); y = fl(kv, 'by', 880 - (len(L) - 1) * sz * 1.12); pp = '_paper' in kv; c = {'b': hexc('#8A5A12') if pp else BRASSL, 'r': RED if pp else hexc('#F08A7C')}.get(kv.get('bc', ''), INK if pp else IVORY); w = max(width(cr, l, sz, HEAD) for l in L); x0 = x - {'l': 0, 'r': w, 'c': w / 2}[al]; a > 0 and (shade(cr, x0 - 60, y - sz, w + 120, sz * 1.15 * len(L), .62 * a) if not pp else (cr.set_source_rgba(*PAPER, .86 * a), rrect(cr, x0 - 30, y - sz * .92, w + 60, sz * 1.24 * len(L), 14), cr.fill()))
        for i, l in enumerate(L): b = on(t, fl(kv, 'bs', .5) + i * .28, .45) * (a > 0) * (1 if 'be' not in kv else 1 - on(t, float(kv['be']), .4)); put(cr, l, x + (10 * (1 - b) if al == 'l' else 0), y + i * sz * 1.12, sz, HEAD, c, b, al, sh=0 if pp else .9)
        kv.get('sub') and put(cr, kv['sub'], x, y + (len(L) - 1) * sz * 1.12 + fl(kv, 'sz', 50) * 1.45, fl(kv, 'sz', 50), ITAL, INK if pp else IVORY, on(t, fl(kv, 'ss', fl(kv, 'bs', .5) + .5)), al, sh=0 if pp else .9)
    if 'run' in kv:                                            # a number that runs: run=0>500,feet@a-b(@x,y)
        v, _, w = kv['run'].partition('@'); w, _, xy = w.partition('@'); v, _, unit = v.partition(','); a_, b_ = [float(q) for q in v.split('>')]; t0, t1 = rng(w); f = ease(seg(t, t0, t1)); n = int(round((a_ + (b_ - a_) * f) / 10) * 10) if abs(b_ - a_) > 100 else int(round(a_ + (b_ - a_) * f)); x, y = [float(q) for q in (xy or '110,900').split(',')]; a = on(t, t0, .3) * (1 - on(t, fl(kv, 're', 99), .4)); z = fl(kv, 'rz', 150); w1 = put(cr, f'{n:,}', x, y, z, HEAD, BRASSL, a, sh=.9); put(cr, unit, x + w1 + 26, y, z * .46, ITAL, IVORY, a, sh=.9)
    if 'cap' in kv: s, _, w = kv['cap'].partition('@'); a_, b_ = rng(w) if '-' in w[1:] else (float(w or .4), 99); plate(cr, s.replace('^', '|'), 60, 56, t, a_, fl(kv, 'cz', 58), a=1 - on(t, b_, .4))
    if 'plate' in kv:
        for q in kv['plate'].split('||'):
            s, _, w = q.partition('@'); w, _, pos = w.partition('@'); a_, b_ = rng(w) if '-' in w[1:] else (float(w or .5), 99); s = s.replace('^', '|'); n = s.count('|'); z = fl(kv, 'pz', 60); h = 44 + z * .86 + n * z * .62 * 1.32; x, al, y = {'': (110, 'l', 950 - h), 'bl': (110, 'l', 950 - h), 'br': (1810, 'r', 950 - h), 'bc': (960, 'c', 950 - h), 'tr': (1860, 'r', 56), 'tl': (60, 'l', 56), 'tc': (960, 'c', 56), 'mr': (1810, 'r', 540 - h / 2), 'ml': (110, 'l', 540 - h / 2), 'mc': (960, 'c', 540 - h / 2)}[pos]; plate(cr, s, x, y, t, a_, z, al, 1 - on(t, b_, .4))


def lightning(fr, t, T):
    """Dark night, and at each of these moments one flash that lights everything."""
    k = .52 + sum((.95 * math.exp(-(t - q) * 5) + .5 * math.exp(-abs(t - q - .22) * 16)) for q in T if t >= q); return cv2.convertScaleAbs(fr, alpha=min(1.5, k), beta=26 * max(0, k - .8))


def pic(cr, t, d, kv):
    """file = a picture (a number = video-21/images/NNN.jpg); z, fx, fy = the camera; beam, dim, full = the flashlight; words, plates; real = who took it."""
    f = kv['file']; f = 'video-21/images/%s.jpg' % f if re.fullmatch(r'\d{3}b?', f) else f; fr, P, S = camera(picture(f), kv, t, d)
    if 'to' in kv: g, _, w = kv['to'].partition('@'); u = ease(seg(t, float(w), float(w) + .7)); u > 0 and (fr := cv2.addWeighted(fr, 1 - u, camera(picture('video-21/images/%s.jpg' % g), kv, t, d)[0], u, 0))      # to = a second picture that takes its place
    fr = lit(fr, P, S, kv, t, d); 'dark' in kv and (fr := cv2.convertScaleAbs(fr, alpha=1 - float(kv['dark'].split('@')[0]) * on(t, float((kv['dark'] + '@0').split('@')[1]), .7))); 'flash' in kv and (fr := lightning(fr, t, [float(q) for q in kv['flash'].split(',')])); 'white' in kv and (fr := cv2.addWeighted(fr, 1 - .86 * (w := ease(seg(t, *rng(kv['white'])))), np.full_like(fr, (214, 222, 230)), .86 * w, 0)); 'off' in kv and (fr := cv2.convertScaleAbs(fr, alpha=1 - .97 * on(t, float(kv['off']), .9))); blit(cr, fr)
    if 'marks' in kv:                                          # a ring round a thing in the picture: x,y,r@t|...
        for q in kv['marks'].split('|'): p, _, w = q.partition('@'); x, y, r = [float(v) for v in p.split(',')]; sx, sy = P(x, y); u = ease(seg(t, float(w), float(w) + .55)); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); [(cr.set_source_rgba(*c, a), cr.new_path(), cr.arc(sx + o, sy + o, r * S, -math.pi / 2, -math.pi / 2 + 2 * math.pi * u), cr.stroke()) for c, a, o in (((0, 0, 0), .5, 4), (BRASSL, 1, 0)) if u > 0]
    if 'count' in kv:                                          # numbers that appear on things: x,y@t|x,y@t...
        for i, q in enumerate(kv['count'].split('|')): p, _, w = q.partition('@'); x, y = [float(v) for v in p.split(',')]; sx, sy = P(x, y); a = on(t, float(w), .22); put(cr, str(i + 1), sx, sy, fl(kv, 'nz', 74), CAPX, BRASSL, a, 'c', sh=1)
    if 'write' in kv:                                          # words on a blank sign in the picture: line^line@x,y,size,turn@t
        s, p, w = (kv['write'].split('@') + ['0'])[:3]; x, y, z, rot = [float(v) for v in p.split(',')]; sx, sy = P(x, y); cr.save(); cr.translate(sx, sy); cr.rotate(rot); [engraved(cr, l, 0, i * z * S * 1.2, z * S, CAPX, on(t, float(w), .6), 'c') for i, l in enumerate(s.split('^'))]; cr.restore()
    words(cr, kv, t, d); real = kv.get('real'); tag(cr, 'REAL PHOTO' if real else kv.get('kind', 'ILLUSTRATION'), real or kv.get('line', 'Made for this film'), on(t, .2))


def back(cr, kv, t, d, t0):
    """What a quotation stands on: a picture that steps back when the words come, or the wall."""
    if 'file' not in kv: return wall(cr, t, fl(kv, 'cx', 820), 420, 820, .36)
    f = kv['file']; f = 'video-21/images/%s.jpg' % f if re.fullmatch(r'\d{3}', f) else f; fr, P, S = camera(picture(f), kv, t, d); k = on(t, t0 - .7, .8) if t0 > 1.2 else 1.0; b = fl(kv, 'blur', 5) * k; fr = cv2.GaussianBlur(fr, (0, 0), b) if b > .4 else fr; blit(cr, cv2.convertScaleAbs(fr, alpha=1 - (1 - fl(kv, 'dim', .36)) * k))


def say(cr, t, d, kv):
    """q = line@when|line@when ...: the words; who = who, where, when; * at the start of a line: our words, small."""
    Q = [v.partition('@') for v in kv['q'].split('|')]; T0 = [float(w) for _l, _a, w in Q if w]; t0 = T0[0] if T0 else .1; back(cr, kv, t, d, t0); sz = fl(kv, 'sz', 94); lh = sz * 1.34; y0 = fl(kv, 'y', 520 - lh * (len(Q) - 1) / 2 + sz * .2); x = fl(kv, 'x', 210); a0 = on(t, max(.1, t0 - .5)); put(cr, '“', x - 118 * max(1, sz / 100) ** 1.35, y0 + sz * .62, sz * 2.3, HEAD, BRASS, a0 * .9, sh=.5); w0 = t0
    for i, (l, _, w) in enumerate(Q):
        w0 = float(w) if w else w0 + .25; a = on(t, w0, .45); own = l.startswith('*'); l = l.lstrip('*'); l = l[1:] if i == 0 and l.startswith('“') else l; put(cr, l, x + 12 * (1 - a), y0 + i * lh, sz * (.60 if own else 1), BODY if own else ITAL, BRASSL if own else IVORY, a, sh=.9)
    yb = y0 + lh * (len(Q) - 1) + sz * 1.0; u = ease(seg(t, max(fl(kv, 'ws', .8), t0 - .3), max(fl(kv, 'ws', .8), t0 - .3) + .8)); cr.set_source_rgba(*BRASS, .9 * u); cr.rectangle(x, yb, 150 * u, 4); cr.fill(); kv.get('who') and put(cr, kv['who'], x, yb + 62, 42, BODY, BRASSL, u, sh=.9); tag(cr, kv.get('kind', 'QUOTED'), kv.get('line', 'Word for word'), on(t, .3))


# ---------------------------------------------------------------- the floor plan
merc = lambda la: math.degrees(math.log(math.tan(math.pi / 4 + math.radians(la) / 2)))
ROOMS = {1: (47.55, -87.55, 'Lake Superior'), 2: (42.95, -87.00, 'Lake Michigan'), 3: (44.10, -82.30, 'Lake Huron'), 4: (42.22, -81.15, 'Lake Erie'), 5: (43.70, -77.15, 'Lake Ontario'), 6: (43.47, -78.35, '')}
PLACE = {'milwaukee': (43.03, -87.88), 'chicago': (41.88, -87.60), 'manitou': (45.02, -86.11), 'manitowoc': (44.09, -87.62), 'straits': (45.82, -84.72), 'presque': (45.33, -83.22), 'buffalo': (42.88, -78.89), 'marquette': (46.55, -87.36), 'dunkirk': (42.53, -79.50), 'niagara': (43.27, -79.06), 'rochester': (43.26, -77.60), 'carleton': (44.19, -76.29), 'sheboygan': (43.78, -87.66), 'toronto': (43.63, -79.38), 'hs': (43.307, -79.310), 'fitz': (46.998, -85.11), 'porthuron': (43.00, -82.42), 'detroit': (42.33, -83.04), 'erie': (42.13, -80.09), 'oswego': (43.46, -76.51), 'alpena': (45.06, -83.43)}
WALKS = {'in12': [(47.0, -86.6), (46.62, -84.9), (46.25, -84.15), (45.93, -84.2), (45.83, -84.75), (45.75, -85.4), (44.4, -86.8)], 'in23': [(44.4, -86.8), (45.75, -85.4), (45.82, -84.72), (45.62, -83.9), (44.9, -82.6)], 'in34': [(44.9, -82.6), (43.4, -82.2), (43.0, -82.42), (42.6, -82.52), (42.33, -82.95), (42.05, -83.12), (42.0, -82.6), (42.2, -81.3)], 'in45': [(42.2, -81.3), (42.75, -79.4), (42.89, -78.91), (43.08, -79.05), (43.30, -79.05), (43.62, -78.3)], 'in56': [(43.66, -77.9), (43.47, -78.35)]}


@functools.lru_cache(1)
def shores():
    """The lakes in degrees: [(outline, is it an island)], the real shore and one with straight walls, like a building."""
    z = np.load(os.path.join(ROOT, 'video-18', 'geo.npz')); I = np.r_[0, np.cumsum(z['lake_n'])]; R, S = [], []
    for k, isle in enumerate(z['lake_isle']):
        q = z['lake_xy'][I[k]:I[k + 1]].astype(float)
        if q[:, 0].max() < -93.5 or q[:, 0].min() > -73.5 or q[:, 1].max() < 41 or len(q) < 4: continue
        m = np.c_[q[:, 0], np.degrees(np.log(np.tan(np.pi / 4 + np.radians(q[:, 1]) / 2)))]; R.append((m, bool(isle))); big = len(q) > 200
        if big or (isle and len(q) > 60): S.append((cv2.approxPolyDP(m.astype(np.float32).reshape(-1, 1, 2), .085 if big else .10, True).reshape(-1, 2).astype(float), bool(isle)))
    return R, S


def smooth(P, n=8):
    Q = [P[0]] + list(P) + [P[-1]]; o = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = (np.array(Q[i + k], float) for k in (-1, 0, 1, 2))
        for j in range(n): t = j / n; o.append(tuple(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    return o + [tuple(P[-1])]


def pts(s): return WALKS[s] if s in WALKS else [PLACE[p.strip()] if p.strip() in PLACE else tuple(float(u) for u in p.split('/')) for p in s.split(',')]


def upto(Q, f):
    """The first part of a line of screen points, by length."""
    L = [math.dist(a, b) for a, b in zip(Q, Q[1:])]; left = sum(L) * f; o = [Q[0]]
    for (a, b), l in zip(zip(Q, Q[1:]), L):
        if left <= 0: break
        u = min(1, left / l) if l else 1; o.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)); left -= l
    return o


def door(cr, x, y, rot, s, a=1.0):
    """A door in a plan: an opening with a leaf and the arc it swings through."""
    cr.new_path(); cr.save(); cr.translate(x, y); cr.rotate(rot); cr.set_source_rgba(*hexc('#DDE7E3'), a); cr.rectangle(-s * .5, -s * .20, s, s * .40); cr.fill(); cr.set_source_rgba(*INK, a); [(cr.rectangle(q * s - s * .07, -s * .26, s * .14, s * .52), cr.fill()) for q in (-.55, .55)]; cr.set_line_width(max(2, s * .055)); cr.move_to(-s * .48, 0); cr.line_to(-s * .48, -s * .96); cr.stroke(); cr.set_line_width(max(1, s * .022)); cr.new_path(); cr.arc(-s * .48, 0, s * .96, -math.pi / 2, 0); cr.stroke(); cr.restore()


def disc(cr, x, y, r, s, a=1.0, hot=0.0):
    """A room number on a brass disc."""
    if a <= 0: return
    cr.new_path();     cr.set_source_rgba(0, 0, 0, .35 * a); cr.arc(x + r * .08, y + r * .14, r, 0, 7); cr.fill(); g = cairo.RadialGradient(x - r * .3, y - r * .4, r * .1, x, y, r); g.add_color_stop_rgba(0, *mix(BRASSL, (1, 1, .9), hot), a); g.add_color_stop_rgba(1, *mix(hexc('#A98240'), BRASSL, hot * .6), a); cr.set_source(g); cr.arc(x, y, r, 0, 7); cr.fill(); cr.set_source_rgba(*BRASSD, a); cr.set_line_width(r * .07); cr.arc(x, y, r * .84, 0, 7); cr.stroke(); engraved(cr, s, x, y + r * .40, r * 1.12, CAPX, a)


def plan(cr, t, d, kv):
    """v = lat,lon,width in degrees > ...; real = 1: the real shore instead of straight walls; room = n@t|... lit rooms; nums = room numbers from when; six = when the hidden room is pencilled in;
    way = place,place@a-b(@ship3|walk|light)|...; labs = Name,place,when,dx,dy,size|...; ring = place,when,radius; fog = place,place@when; grid = lat,lon,lat,lon@a-b; ships = place(n masts)@t|...; note = lines@when."""
    A = [[float(v) for v in q.split(',')] for q in kv.get('v', '45.42,-84.1,22.6').split('>')]; f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))); a, b = A[0], A[-1]; sp = a[2] * (b[2] / a[2]) ** f * (1 - .016 * t / max(d, 1)); g = f if a[2] == b[2] else min(1, max(0, (a[2] - a[2] * (b[2] / a[2]) ** f) / (a[2] - b[2]))); la, lo = a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g; k = W / sp; my = merc(la)
    P = lambda q: (W / 2 + (q[1] - lo) * k, H / 2 - (merc(q[0]) - my) * k); arch = 'real' not in kv; cr.set_source_rgb(*PAPER); cr.paint(); cr.set_line_width(1.2); st = 1.0 if sp > 9 else .5 if sp > 4 else .1; cr.set_source_rgba(.45, .36, .22, .20)
    for x in np.arange(math.floor((lo - sp / 2) / st) * st, lo + sp / 2 + st, st): cr.move_to((x - lo) * k + W / 2, 0); cr.rel_line_to(0, H)
    for y in np.arange(math.floor((my - sp * .3) / st) * st, my + sp * .3 + st, st): cr.move_to(0, H / 2 - (y - my) * k); cr.rel_line_to(W, 0)
    cr.stroke(); L = shores()[1 if arch else 0]; cr.new_path(); cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    for m, isle in L: Q = np.c_[(m[:, 0] - lo) * k + W / 2, H / 2 - (m[:, 1] - my) * k]; (Q[:, 0].max() > -50 and Q[:, 0].min() < W + 50 and Q[:, 1].max() > -50 and Q[:, 1].min() < H + 50) and poly(cr, [tuple(q) for q in Q])
    path = cr.copy_path(); cr.save(); cr.translate(6, 10); cr.new_path(); cr.append_path(path); cr.set_source_rgba(.2, .14, .06, .22); cr.fill(); cr.restore(); cr.append_path(path); cr.set_source_rgb(*hexc('#DDE7E3')); cr.fill_preserve(); cr.save(); cr.clip(); cr.set_line_width(1.3); cr.set_source_rgba(.20, .38, .44, .22); st2 = .5 if sp > 9 else .25 if sp > 4 else .05                      # tiles
    for q in np.arange(-W, 2 * W, st2 * k): cr.move_to(q + ((-lo) * k) % (st2 * k), 0); cr.rel_line_to(H, H); cr.move_to(q + ((-lo) * k) % (st2 * k), 0); cr.rel_line_to(-H, H)
    cr.stroke(); live = {}
    for q in kv.get('room', '').split('|'):
        if not q: continue
        n, _, w = q.partition('@'); n = int(n); e = on(t, float(w or 0), .7); live[n] = max(live.get(n, 0), e); x, y = P(ROOMS[n][:2]); r = {1: 3.5, 2: 2.6, 3: 2.6, 4: 2.1, 5: 2.2, 6: .8}[n] * k; gr = cairo.RadialGradient(x, y, 0, x, y, r); gr.add_color_stop_rgba(0, 1, .84, .46, .95 * e); gr.add_color_stop_rgba(.55, 1, .86, .52, .62 * e); gr.add_color_stop_rgba(1, 1, .88, .58, 0); cr.set_source(gr); cr.arc(x, y, r, 0, 7); cr.fill()
    cr.restore()
    if arch:
        for p in ([(43.00, -82.42), (42.62, -82.52), (42.33, -82.93), (42.05, -83.13)], [(42.89, -78.91), (43.08, -79.05), (43.27, -79.07)]):
            for c, w in ((INK, .40), (hexc('#DDE7E3'), .20)): cr.set_source_rgb(*c); cr.set_line_width(w * k); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_BUTT); poly(cr, [P(q) for q in p], False); cr.stroke()
    cr.new_path(); cr.append_path(path); cr.set_source_rgb(*INK); cr.set_line_join(cairo.LINE_JOIN_MITER if arch else cairo.LINE_JOIN_ROUND); cr.set_line_width((max(6, .105 * k)) if arch else 5); cr.stroke(); cr.set_fill_rule(cairo.FILL_RULE_WINDING)
    if arch: [door(cr, *P(q), rot, s * k) for q, rot, s in (((46.42, -84.42), .5, .62), ((45.82, -84.74), math.pi / 2, .62), ((43.02, -82.42), 0, .46), ((42.08, -83.12), .3, .42), ((42.89, -78.92), .9, .42), ((43.25, -79.07), 0, .42))]
    at = on(t, fl(kv, 'nums', 0), .5) if 'nums' in kv else 0
    if 'six' in kv:
        e = ease(seg(t, float(kv['six']), float(kv['six']) + 1.4)); x, y = P(ROOMS[6][:2]); w, h = .95 * k, .52 * k
        if e > 0: cr.save(); cr.set_source_rgba(.16, .14, .12, .9); cr.set_line_width(max(3, .03 * k)); cr.set_dash([.09 * k, .06 * k]); cr.new_path(); cr.move_to(x - w / 2, y - h / 2); [cr.line_to(*q) for q in upto([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2), (x - w / 2, y - h / 2)], e)]; cr.stroke(); cr.restore()
    for n in range(1, 6): x, y = P(ROOMS[n][:2]); at > 0 and disc(cr, x, y, .52 * k * (1 + .10 * live.get(n, 0)), str(n), on(t, fl(kv, 'nums', 0) + (n - 1) * fl(kv, 'ns', .16), .35), live.get(n, 0))
    'six' in kv and disc(cr, *P(ROOMS[6][:2]), .23 * k, '6' if 'q6' not in kv else '?', on(t, float(kv['six']) + 1.1, .4), 1)
    for q in kv.get('fog', '').split('|'):
        if not q: continue
        p, _, w = q.partition('@'); w, _, wd = w.partition('@'); wd, _, col = wd.partition('@'); fc = (.16, .52, .34) if col == 'g' else (.70, .20, .15); e = on(t, float(w), 1.0); Q = [P(u) for u in pts(p)]; wd = float(wd or .30) * k; cr.save(); cr.new_path(); cr.append_path(path); cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cr.clip(); cr.set_fill_rule(cairo.FILL_RULE_WINDING); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        for i in range(7): cr.set_source_rgba(*fc, .105 * e); cr.set_line_width(wd * (1.25 - i * .13)); poly(cr, Q, False); cr.stroke()
        cr.restore()
    for q in kv.get('grid', '').split('|'):
        if not q: continue
        p, _, w = q.partition('@'); a0, o0, a1, o1 = [float(v) for v in p.split(',')]; e = seg(t, *rng(w)); n = 13; x0, y0 = P((a1, o0)); x1, y1 = P((a0, o1)); Q = []
        for i in range(n): y = y0 + (y1 - y0) * i / (n - 1); Q += [(x0, y), (x1, y)] if i % 2 == 0 else [(x1, y), (x0, y)]
        R = upto(Q, e); cr.set_source_rgba(*hexc('#2C6E86'), .9); cr.set_line_width(3.5); cr.set_line_join(cairo.LINE_JOIN_ROUND); len(R) > 1 and (poly(cr, R, False), cr.stroke()); 0 < e < 1 and top(cr, *R[-1], 40, 0 if int(len(R) / 2) % 2 else math.pi, '#7A5A38', 1, 1)
    for q in kv.get('way', '').split('|'):
        if not q: continue
        p, _, w = q.partition('@'); w, _, st = w.partition('@'); Q = [P(u) for u in smooth(pts(p), 10)]; e = ease(seg(t, *rng(w))); R = upto(Q, e)
        if e <= 0: continue
        if st in ('walk', 'light'):
            cr.set_source_rgba(.50, .30, .04, .95); cr.set_line_width(max(5, .062 * k)); cr.set_dash([.01, .17 * k]); cr.set_line_cap(cairo.LINE_CAP_ROUND); poly(cr, R, False); cr.stroke(); cr.set_dash([]); x, y = R[-1]; r = 1.15 * k; cr.new_path(); gr = cairo.RadialGradient(x, y, 0, x, y, r); gr.add_color_stop_rgba(0, 1, .86, .44, .85); gr.add_color_stop_rgba(.35, 1, .84, .42, .38); gr.add_color_stop_rgba(1, 1, .84, .42, 0); cr.set_source(gr); cr.arc(x, y, r, 0, 7); cr.fill(); cr.set_source_rgb(*hexc('#7A4E0C')); cr.arc(x, y, .16 * k, 0, 7); cr.fill(); cr.set_source_rgb(1, .93, .66); cr.arc(x, y, .11 * k, 0, 7); cr.fill()
        else:
            cr.set_source_rgba(*RED, .92); cr.set_line_width(max(5, .040 * k)); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); 'dash' in st and cr.set_dash([.02, .15 * k]); poly(cr, R, False); cr.stroke(); cr.set_dash([]); m = re.search(r'\d', st); 'ship' in st and ship(cr, R[-1][0], R[-1][1] - 8, fl(kv, 'ss', 60), INK, 1, int(m[0]) if m else 2, True)
    for q in kv.get('ships', '').split('|'):
        if q: p, _, w = q.partition('@'); w, _, m = w.partition('@'); x, y = P(pts(p)[0]); e = out(seg(t, float(w), float(w) + .5)); r = 2.0 * fl(kv, 'ss', 60); gr = cairo.RadialGradient(x, y, 0, x, y, r); gr.add_color_stop_rgba(0, 1, .84, .42, .9 * e); gr.add_color_stop_rgba(1, 1, .84, .42, 0); cr.set_source(gr); cr.new_path(); cr.arc(x, y, r, 0, 7); cr.fill(); ship(cr, x, y + 26, fl(kv, 'ss', 60) * (.7 + .3 * e), INK, e, int(m or 2))
    for q in kv.get('ring', '').split('|'):
        if q: p, w, r = q.split(','); x, y = P(pts(p.replace('/', '/'))[0] if '/' in p else PLACE[p]); u = ease(seg(t, float(w), float(w) + .7)); r = float(r) * (1 + .03 * math.sin(t * 3)); cr.set_source_rgba(*RED, 1); cr.set_line_width(8); cr.new_path(); cr.arc(x, y, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * u); u > 0 and cr.stroke(); cr.new_path()
    for q in kv.get('labs', '').split('|'):
        if not q: continue
        v = q.split(','); s, p, w = v[0], v[1], float(v[2]); dx, dy = (float(v[3]), float(v[4])) if len(v) > 4 else (0, 0); z = float(v[5]) if len(v) > 5 else 46; x, y = P(PLACE[p] if p in PLACE else tuple(float(u) for u in p.split('/'))); e = on(t, w, .4); it = s.startswith('^'); s = s.lstrip('^'); al = 'l' if dx > 0 else 'r' if dx < 0 else 'c'
        if e > 0 and not it: cr.new_path(); cr.set_source_rgba(*INK, e); cr.arc(x, y, 8, 0, 7); cr.fill(); cr.set_source_rgba(*PAPER, e); cr.arc(x, y, 3.5, 0, 7); cr.fill()
        if e > 0: w_ = width(cr, s, z, ITAL if it else HEAD); x1 = x + dx - {'l': 0, 'c': w_ / 2, 'r': w_}[al]; it or (cr.set_source_rgba(*PAPER, .78 * e), rrect(cr, x1 - 12, y + dy - z * .82, w_ + 24, z * 1.12, 8), cr.fill()); put(cr, s, x + dx, y + dy, z, ITAL if it else HEAD, hexc('#3C5A66') if it else INK, e, al, sh=0)
    m = beam_mask(W / 2, H / 2 - 20, 1010, .55); dx, dy = tremble(t * .5, 1.5); a_, s_ = pixels(cr); kk = cv2.resize(np.clip((.40 + .62 * beam_mask(W * .5 + dx, H * .47 + dy, 1000, .55))[..., None] * np.float32((.93, .985, 1.03)) * 200, 0, 255).astype(np.uint8), (W, H)); a_[..., :3] = cv2.multiply(a_[..., :3], kk, scale=1 / 200); s_.mark_dirty(); 'title' in kv and plate(cr, kv['title'].replace('^', '|'), 60, 56, t, .2, 54)
    if 'note' in kv: s, _, w = kv['note'].partition('@'); w, _, xy = w.partition('@'); x, y = [float(v) for v in (xy or '1330,860').split(',')]; plate(cr, s.replace('^', '|'), x, y, t, float(w), fl(kv, 'nz', 54), kv.get('nal', 'l'))
    words(cr, dict(kv, _paper='1', ss=kv.get('subs', '9')), t, d); 'notag' in kv or tag(cr, 'PLAN' if arch else 'MAP', kv.get('line', 'The lakes as a building. Shores simplified' if arch else 'Shores: Natural Earth'), on(t, .2))




# ---------------------------------------------------------------- doors between the rooms
CARDS = {2: ('A museum', 'with six rooms', 'after closing time', 3), 3: ('Room one', 'The new arrival', 'Lake Superior', 2), 4: ('Room two', 'The missing star', 'Lake Michigan', 2), 5: ('Room three', 'The wrong lake', 'Lake Huron', 3), 6: ('Room four', 'The ship that was arrested', 'Lake Erie', 2), 7: ('Room five', 'Ned', 'Lake Ontario', 2), 8: ('', 'The secret', 'this room is not on the plan', 2), 9: ('The way out', 'The empty stand', '', 0)}


@functools.lru_cache(1)
def leaf():
    """One wing of an old oak door."""
    w, h = 330, 850; r = np.random.default_rng(5); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=1.2, sigmaY=26); n /= n.std(); im = np.float32((112, 74, 44))[None, None] * (1 + .10 * n + .05 * np.sin(xx / 7 + 2 * n))[..., None]

    def panel(x0, y0, x1, y1): im[y0:y1, x0:x1] *= .80; im[y0 + 12:y1 - 12, x0 + 12:x1 - 12] *= 1.30; im[y0:y0 + 5, x0:x1] *= .45; im[y0:y1, x0:x0 + 5] *= .55; im[y1 - 5:y1, x0:x1] *= 1.5; im[y0:y1, x1 - 5:x1] *= 1.35
    panel(44, 48, w - 44, 300); panel(44, 340, w - 44, 560); panel(44, 600, w - 44, h - 48); im[:, :6] *= .4; im[:, -6:] *= .5; return np.clip(im, 0, 255).astype(np.uint8)


def doors(fr, x, y, s, ang, glow):
    """Two wings that swing away from us: x, y = the middle of the sill; ang = 0 shut, 1 open. Behind them blue light."""
    im = leaf(); lh, lw = im.shape[:2]; w, h = lw * s, lh * s; q = ang * 1.12; c, z = math.cos(q), 1 / (1 + math.sin(q) * w / 1500); x0, x1, y0, y1 = int(x - w), int(x + w), int(y - h), int(y); g = np.linspace(1, .34, y1 - y0, dtype=np.float32)[:, None, None]; col = np.float32((26, 66, 96)) + np.float32((90, 170, 205)) * glow * g; xx = np.linspace(-1, 1, x1 - x0, dtype=np.float32)[None, :, None]; fr[y0:y1, x0:x1] = np.clip(col * (1 - .42 * xx * xx), 0, 255).astype(np.uint8)
    return lambda f: [_wing(f, im, sd, x, y, w, h, c, z, ang) for sd in (-1, 1)]


def _wing(fr, im, sd, x, y, w, h, c, z, ang):
    xh = x + sd * w; xf = xh - sd * w * c; dy = h * (1 - z) / 2; lh, lw = im.shape[:2]; src = np.float32([(0, 0), (lw, 0), (lw, lh), (0, lh)]); src = src if sd < 0 else np.float32([(lw, 0), (0, 0), (0, lh), (lw, lh)]); dst = np.float32([(xh, y - h), (xf, y - h + dy), (xf, y - dy), (xh, y)]); M = cv2.getPerspectiveTransform(src, dst); a, b = int(max(0, min(xh, xf) - 2)), int(min(W, max(xh, xf) + 3)); T = np.float32([[1, 0, -a], [0, 1, 0], [0, 0, 1]])
    if b - a < 3: return
    o = cv2.warpPerspective(im, T @ M, (b - a, H), flags=cv2.INTER_LINEAR); m = cv2.warpPerspective(np.full((lh, lw), 255, np.uint8), T @ M, (b - a, H))[..., None] / 255.0; fr[:, a:b] = (fr[:, a:b] * (1 - m) + np.clip(o * (1 - .42 * ang), 0, 255) * m).astype(np.uint8)


def card(cr, t, d, kv):
    """Between the rooms: a door in the dark wall, the light finds it, it opens and blue light comes out."""
    n = int(kv['n']); big, name, sub, masts = CARDS[n]; wall_im = wall_('wall'); fr = wall_im.copy(); x, y, s = 1400, 1010, 1.0; e = ease(seg(t, 1.15, d + .5)) if n != 8 else 0; bx, by, _ = travel({'beam': '.24,.42,.3@0|.70,.52,.3@1.35'}, t); dx, dy = tremble(t); a, fa = None, None
    if n != 8:
        cv2.rectangle(fr, (x - 372, y - 896), (x + 372, y), (52, 36, 24), -1); cv2.rectangle(fr, (x - 352, y - 876), (x + 352, y), (92, 64, 40), 14); f = doors(fr, x, y, s, e, .35 + .65 * e)
        if masts and e > .1: k = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c2 = cairo.Context(k); ship(c2, x + 10, y - 210, 175, (.05, .13, .19), min(1, (e - .1) * 2), masts); m, _ = pixels(c2); al = m[..., 3:4] / 255.0 * .8; o = (slice(y - 850, y), slice(x - 330, x + 330)); fr[o] = (fr[o] * (1 - al[o]) + m[..., 2::-1][o] * .8).astype(np.uint8)
        f(fr)
    else: u = ease(seg(t, .9, 2.4)); cv2.rectangle(fr, (x - 215, y - 700), (x + 215, y - 168), tuple(int(v) for v in (34 + 120 * u, 58 + 100 * u, 82 + 40 * u)), 3); u > 0 and cv2.line(fr, (x - 215, y - 164), (x + 215, y - 164), (255, 214, 140), 4) if u > .5 else None
    m = beam_mask(bx * W + dx, by * H + dy, 520, .55); fr2 = light(fr, m, .20 + (.05 if n == 8 else 0)); blit(cr, fr2)
    if n != 8 and e > 0:                                       # light on the floor and in the air
        cr.set_operator(cairo.OPERATOR_SCREEN); g = cairo.RadialGradient(x, y - 380, 20, x, y - 380, 620); g.add_color_stop_rgba(0, .40, .74, .90, .55 * e); g.add_color_stop_rgba(1, .30, .60, .8, 0); cr.set_source(g); cr.rectangle(x - 640, y - 1010, 1280, 1080); cr.fill(); cr.set_operator(cairo.OPERATOR_OVER)
    a1, a2, a3 = on(t, .10, .5), on(t, .38, .5), on(t, .7, .5); yb = 420 if big else 480
    big and put(cr, big, 120, yb, min(150, 150 * 850 / max(1, width(cr, big, 150))), HEAD, IVORY, a1, sh=.9); sz = min(92, 92 * 830 / max(1, width(cr, name, 92, ITAL))) if big else 150; put(cr, name, 126, yb + (124 if big else 0), sz, ITAL if big else HEAD, BRASSL if big else IVORY, a2, sh=.9); u = ease(seg(t, .5, 1.4)); cr.set_source_rgba(*BRASS, u); cr.rectangle(128, yb + (172 if big else 50), 460 * u, 5); cr.fill(); sub and put(cr, sub, 128, yb + (246 if big else 124), 56, BODY, IVORY, a3, sh=.9)


# ---------------------------------------------------------------- brass and paper
def flip(cr, t, d, kv):
    """One large brass name plate; the words on it change: p = NAME^line@when|..."""
    P = [q.partition('@') for q in kv['p'].split('|')]; back(cr, dict(kv, dim=kv.get('dim', '.45'), blur='6'), t, d, .1) if 'file' in kv else wall(cr, t, 960, 470, 900, .34); i = max([j for j, (_, _, w) in enumerate(P) if t >= float(w)] or [0]); tt = t - float(P[i][2]); k = 1.0 if i == 0 else abs(math.cos(math.pi * min(1, tt / .5))) if tt < .5 else 1.0; s = P[i - 1][0] if (i > 0 and tt < .25) else P[i][0]; L = s.split('^'); w, h = 1180, 330 if len(L) > 1 else 260; y = fl(kv, 'y', 470); a = on(t, .1); cr.save(); cr.translate(960, y); cr.scale(1, max(.04, k)); brass(cr, -w / 2, -h / 2, w, h, a, .2 + .5 * (t / 6 % 1), 16)
    if L[0]: z = min(150, 150 * (w - 150) / max(1, width(cr, L[0], 150, CAP, 3))); engraved(cr, L[0], 0, (-10 if len(L) > 1 else 0) + z * .33 - (22 if len(L) > 1 else 0), z, CAP, a, 'c', 3)
    len(L) > 1 and engraved(cr, L[1], 0, 112, 62, BOLD, a, 'c', .5); cr.restore(); words(cr, kv, t, d); tag(cr, kv.get('kind', 'DRAWING'), kv.get('line', ''), on(t, .3))


def enamel(cr, x, y, w, h, a=1.0):
    cr.set_source_rgba(0, 0, 0, .45 * a); rrect(cr, x + 8, y + 14, w, h, 22); cr.fill(); g = cairo.LinearGradient(x, y, x + w, y + h); g.add_color_stop_rgba(0, *hexc('#FBF6EA'), a); g.add_color_stop_rgba(1, *hexc('#E4DAC2'), a); rrect(cr, x, y, w, h, 22); cr.set_source(g); cr.fill(); cr.set_source_rgba(*hexc('#24425A'), a); cr.set_line_width(7); rrect(cr, x + 16, y + 16, w - 32, h - 32, 14); cr.stroke()


def sign(cr, t, d, kv):
    """The rule of a room: head = who makes it; i = +may@t|-may not@t|...; foot = a last line@t."""
    I = [q.partition('@') for q in kv['i'].split('|')]; n = len(I); 'file' in kv and back(cr, dict(kv, dim=kv.get('dim', '.42'), blur='7'), t, d, .1); 'file' in kv or wall(cr, t, 960, 480, 900, .34); sz = fl(kv, 'sz', 66); lh = sz * 1.52; w = fl(kv, 'w', 1240); h = 232 + n * lh + (86 if 'foot' in kv else 0); x, y = fl(kv, 'x', 960) - w / 2, 500 - h / 2; a = on(t, .1, .45); y -= 24 * (1 - out(seg(t, .1, .7))); enamel(cr, x, y, w, h, a); H_ = kv['head'].split('^'); put(cr, H_[0], x + w / 2, y + 96, min(62, 62 * (w - 150) / max(1, width(cr, H_[0], 62, CAP, 2))), CAP, hexc('#24425A'), a, 'c', 2, sh=0); len(H_) > 1 and put(cr, H_[1], x + w / 2, y + 148, 40, BODY, hexc('#4C5B63'), a, 'c', sh=0); cr.set_source_rgba(*hexc('#24425A'), .5 * a); cr.rectangle(x + 90, y + 172, w - 180, 3); cr.fill()
    for i, (s, _, t0) in enumerate(I): b = on(t, float(t0), .35); yy = y + 254 + i * lh; fz = min(sz, sz * (w - 270) / max(1, width(cr, s[1:], sz, HEAD if s[0] == '-' else TXT))); tick(cr, x + 120, yy - sz * .28, sz * .86, s[0] == '+', b, seg(t, float(t0), float(t0) + .45)); put(cr, s[1:], x + 196, yy, fz, HEAD if s[0] == '-' else TXT, INK if s[0] == '+' else hexc('#8E2A24'), b, sh=0)
    if 'foot' in kv: s, _, t0 = kv['foot'].partition('@'); put(cr, s, x + w / 2, y + h - 50, 46, ITAL, hexc('#24425A'), on(t, float(t0)), 'c', sh=0)
    [screw(cr, px, py, 9, a) for px in (x + 38, x + w - 38) for py in (y + 38, y + h - 38)]; tag(cr, 'THE RULE', kv.get('line', ''), on(t, .3))


def sheet(cr, x, y, w, h, a=1.0, rot=0.0):
    """An old sheet of paper, ready to be written on (gives back the turned page: restore afterwards)."""
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.rotate(rot); cr.set_source_rgba(0, 0, 0, .40 * a); cr.rectangle(-w / 2 + 10, -h / 2 + 16, w, h); cr.fill(); g = cairo.RadialGradient(0, 0, 60, 0, 0, max(w, h) * .75); g.add_color_stop_rgba(0, *hexc('#F6ECD2'), a); g.add_color_stop_rgba(1, *hexc('#DDC99C'), a); cr.set_source(g); cr.rectangle(-w / 2, -h / 2, w, h); cr.fill(); cr.translate(-w / 2, -h / 2)


def lists(cr, t, d, kv):
    """Two lists of the people on HMS Ontario: s1.. = when each line of the first list comes, l1, l2, l3 = the lines of the letter."""
    wall(cr, t, 960, 470, 1000, .36); A = [('74', 'military'), ('9', 'women and children'), ('4', 'Native people'), ('1', 'civilian')]; a = out(seg(t, .1, .8)); sheet(cr, 130, 120 + 900 * (1 - a), 760, 780, 1, -.018); put(cr, 'The British list', 60, 96, 62, HEAD, INK, 1, sh=0); cr.set_source_rgb(*INK); cr.rectangle(60, 122, 640, 3); cr.fill(); s1 = fl(kv, 's1', .8)
    for i, (n, s) in enumerate(A): b = on(t, s1 + i * .22); put(cr, n, 170, 214 + i * 84, 66, ITAL, hexc('#3B2A18'), b, 'r', sh=0); put(cr, s, 210, 214 + i * 84, 52, ITAL, hexc('#3B2A18'), b, sh=0)
    b = on(t, fl(kv, 's2', 1.8)); cr.set_source_rgba(*INK, b); cr.rectangle(60, 498, 640, 3); cr.fill(); put(cr, '88', 170, 590, 92, HEAD, INK, b, 'r', sh=0); put(cr, 'people', 210, 586, 56, ITAL, INK, b, sh=0); b = on(t, fl(kv, 's3', 9)); put(cr, 'prisoners: none listed', 60, 700, 54, ITAL, RED, b, sh=0); cr.restore(); l1 = fl(kv, 'l1', 4); c = out(seg(t, l1 - .3, l1 + .5))
    if c > 0:
        sheet(cr, 1010, 150 + 940 * (1 - c), 780, 700, 1, .022); put(cr, 'A private letter', 60, 96, 62, HEAD, INK, 1, sh=0); put(cr, 'from Fort Niagara', 60, 150, 44, ITAL, INK, 1, sh=0); cr.set_source_rgb(*INK); cr.rectangle(60, 178, 660, 3); cr.fill(); b = on(t, fl(kv, 'l2', 5)); put(cr, 'about', 60, 300, 54, ITAL, hexc('#3B2A18'), b, sh=0); put(cr, '120', 230, 312, 128, HEAD, INK, b, sh=0); put(cr, 'people', 500, 300, 54, ITAL, hexc('#3B2A18'), b, sh=0); b = on(t, fl(kv, 'l3', 7)); put(cr, 'some', 60, 468, 54, ITAL, hexc('#3B2A18'), b, sh=0); put(cr, '30', 230, 480, 128, HEAD, RED, b, sh=0); put(cr, 'of them', 420, 468, 54, ITAL, hexc('#3B2A18'), b, sh=0); put(cr, 'American prisoners', 60, 590, 60, HEAD, RED, b, sh=0); cr.restore()
    tag(cr, 'DRAWING', 'After the finders of the wreck, 2008', on(t, .3))


@functools.lru_cache(1)
def court():
    """The page on slightly warm paper, so that it does not glare between dark pictures."""
    im = picture('video-21/docs/court-2013-page-1.jpg'); h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = 1 - .10 * np.clip(np.hypot((x / w - .5) / .75, (y / h - .44) / .75), 0, 1.2) ** 2; return np.clip(im * v[..., None] * np.float32((.965, .935, .865)), 0, 255).astype(np.uint8)


def doc(cr, t, d, kv):
    """The first page of the decision of 2013. hl = x,y,w,h@t|... marked lines (in the page, 0 to 1)."""
    im = court(); wall(cr, t, 960, 500, 1000, .30); a = out(seg(t, .05, .8)); q = [float(v) for v in kv.get('z', '.62>.70').split('>')]; f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))); s = q[0] + (q[-1] - q[0]) * f; y0, y1 = fl(kv, 'y', .42), fl(kv, 'y2', fl(kv, 'y', .42)); y = y0 + (y1 - y0) * f; h, w = im.shape[:2]; cr.save(); cr.translate(960, 540 + 900 * (1 - a)); cr.rotate(fl(kv, 'rot', -.012)); cr.scale(s, s); cr.translate(-w / 2, -h * y); cr.set_source_rgba(0, 0, 0, .45); cr.rectangle(18, 26, w, h); cr.fill(); blit(cr, im)
    for z in kv.get('hl', '').split('|'):
        if z: p, _, w0 = z.partition('@'); px, py, pw, ph = [float(v) for v in p.split(',')]; u = ease(seg(t, float(w0), float(w0) + .9)); cr.set_operator(cairo.OPERATOR_MULTIPLY); cr.set_source_rgba(1, .86, .36, .85); cr.rectangle(px * w, py * h, pw * w * u, ph * h); cr.fill(); cr.set_operator(cairo.OPERATOR_OVER)
    cr.restore(); words(cr, kv, t, d); tag(cr, 'DOCUMENT', kv.get('line', 'U.S. Court of Appeals, Second Circuit, 5 September 2013'), on(t, .2))




# ---------------------------------------------------------------- things that count and measure
def sea(cr, y, t, a=.75, c='#1E4F6B', amp=5):
    """Water in front of the wall, with a quiet edge."""
    cr.new_path(); cr.move_to(-10, H + 10); cr.line_to(-10, y)
    for x in range(-10, W + 40, 24): cr.line_to(x, y + amp * math.sin(x / 90 + t * 1.3) + amp * .5 * math.sin(x / 37 - t * 1.9))
    cr.line_to(W + 20, H + 10); cr.close_path(); g = cairo.LinearGradient(0, y, 0, H); g.add_color_stop_rgba(0, *hexc(c), a * .80); g.add_color_stop_rgba(1, .02, .08, .13, min(1, a * 1.25)); cr.set_source(g); cr.fill(); cr.set_line_width(3); cr.set_source_rgba(.75, .92, 1, .55); cr.new_path()
    for x in range(-10, W + 40, 24): cr.line_to(x, y + amp * math.sin(x / 90 + t * 1.3) + amp * .5 * math.sin(x / 37 - t * 1.9))
    cr.stroke()


def tally(cr, t, d, kv):
    """Eight small ships go down one after the other (from s1, one every gap); the ninth stays: s9 = when it comes, n9 = its name."""
    wall(cr, t, 960, 420, 980, .36, 'plain'); s1, gap = fl(kv, 's1', 1), fl(kv, 'gap', .32); T = [fl(kv, 'first', s1)] + [s1 + i * gap for i in range(1 if 'first' not in kv else 0, 8 if 'first' not in kv else 7)]; yw = 640; k = 0
    for i in range(8):
        x = 214 + i * 213; u = ease(seg(t, T[i], T[i] + 1.5)); a = on(t, .15 + i * .05); k += t >= T[i]; cr.save(); cr.rectangle(0, 0, W, H); cr.clip(); ship(cr, x, yw - 6 + 330 * u + 5 * math.sin(t * 1.4 + i), 62, mix(BRASSL, hexc('#6E8FA0'), u), a * (1 - .45 * u), 2, u < .02, lean=-.55 * u * (1 if i % 2 else -1)); cr.restore()
    sea(cr, yw + 6, t, .82); a = on(t, .2); put(cr, kv.get('top', 'Martin Daniels'), 960, 190, 92, HEAD, IVORY, a, 'c', sh=.9); put(cr, str(k) if k else '', 960, 420, 190, CAPX, BRASSL, 1, 'c', sh=.9); put(cr, kv.get('sub', 'shipwrecks, and then this one'), 960, 500, 54, ITAL, IVORY, on(t, s1 + 8 * gap), 'c', sh=.9)
    tag(cr, 'DRAWING', 'As the society counts them', on(t, .3))


@functools.lru_cache(2)
def sonar_(kind):
    """The picture of a side-scan sonar: the lake floor left and right of the boat's track, in brown and gold; kind 1 = a blur with ribs, 2 = a ship and her shadow."""
    r = np.random.default_rng(1962); w, h = 1920, 1500; n = lambda sx, sy: (lambda q: q / q.std())(cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy)); g = .40 + .055 * n(1.0, .8) + .05 * n(60, 9) + .035 * n(200, 60); x = np.abs(np.arange(w) - w / 2)[None, :]; g *= .75 + .5 * np.exp(-((x - 330) / 420.0) ** 2); g = np.where(x < 46 + 6 * np.sin(np.arange(h) / 60)[:, None], .06 + .02 * n(2, 1), g); cx, cy = 1360, 780
    if kind == 1:
        m = np.zeros((h, w), np.float32); [cv2.line(m, (cx - 150 + i * 33, cy - 38 + (i % 3) * 9), (cx - 158 + i * 34, cy + 44 - (i % 2) * 12), 1.0, 9) for i in range(10)]; cv2.ellipse(m, (cx, cy), (176, 52), 4, 0, 360, .55, 10); m = cv2.GaussianBlur(m, (0, 0), 9); sh = cv2.GaussianBlur(np.roll(m, 90, 1), (0, 0), 16); g = g + .75 * m - .5 * sh; g += .10 * np.sin(np.arange(h) / 7.5)[:, None] * (.6 + .4 * np.sin(np.arange(h) / 41)[:, None])
        for y in range(0, h, 1): g[y] = np.roll(g[y], int(9 * math.sin(y / 23) + 5 * math.sin(y / 9)))
    else:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); ship(c, cx + 40, cy + 10, 175, (1, 1, 1), 1, 2, lean=0.03); a, _ = pixels(c); b = cv2.GaussianBlur(a[..., 3].astype(np.float32) / 255, (0, 0), 1.6); hull = np.zeros((h, w), np.float32); cv2.ellipse(hull, (cx - 40, cy + 36), (172, 30), 2, 0, 360, 1, -1); hull = cv2.GaussianBlur(hull, (0, 0), 3); M = np.float32([[1, 0, 10], [0, 1, 0]]); shd = cv2.warpAffine(b, M, (w, h)); g = g * (1 - .92 * shd) ; g = g * (1 - hull) + hull * (.80 + .10 * n(1.5, 1.5))
    g = np.clip(g, 0, 1)[..., None]; ramp = lambda xs, cs: np.dstack([np.interp(g[..., 0], xs, [c[k] for c in cs]) for k in range(3)]); return ramp([0, .18, .42, .70, 1], [(10, 7, 4), (62, 36, 14), (150, 92, 34), (226, 164, 74), (255, 240, 190)]).astype(np.uint8)


def sonar(cr, t, d, kv):
    """look = 1 the blur with ribs, 2 the little ship; go = how fast the picture runs; s1 = the ring round the thing."""
    im = sonar_(int(kv.get('look', 1))); v = fl(kv, 'go', 46); y0 = int(max(0, 330 - v * t)); u = seg(t, 0, fl(kv, 'open', 1.6)); fr = im[y0:y0 + H].copy(); e = int(H * (.35 + .65 * u)); fr[e:] = (fr[e:] * .12).astype(np.uint8); e < H and cv2.line(fr, (0, e), (W, e), (255, 236, 170), 3); blit(cr, cv2.convertScaleAbs(fr, alpha=.92)); cr.set_source_rgba(.02, .03, .05, .55); [cr.rectangle(*q) for q in ((0, 0, W, 34), (0, H - 34, W, 34), (0, 0, 34, H), (W - 34, 0, 34, H))]; cr.fill()
    if 's1' in kv: s1 = float(kv['s1']); w = ease(seg(t, s1, s1 + .7)); cr.set_source_rgb(*IVORY); cr.set_line_width(6); cr.new_path(); w > 0 and (cr.arc(1375, 780 - y0 - (0 if kv.get('look', '1') == '1' else 70), 300, -1.57, -1.57 + 6.283 * w), cr.stroke()); cr.new_path()
    words(cr, kv, t, d); tag(cr, 'DRAWING', kv.get('line', 'How a side-scan sonar would show it'), on(t, .2))


def grain(cr, t, d, kv):
    """The hold of the Windiate fills with wheat: s1 = 16,000 bushels, the most she was built for; s2 = 21,000. She sinks deeper."""
    wall(cr, t, 960, 420, 980, .36, 'plain'); s1, s2 = fl(kv, 's1', 1), fl(kv, 's2', 3); f = .72 * ease(seg(t, .4, s1 + .2)) + .28 * ease(seg(t, s2 - .9, s2 + .3)); over = on(t, s2 - .2); y0 = 560 + 150 * f; L_, h = 760, 236; hull = [(-L_, -34), (-L_ * .97, 40), (-L_ * .90, h * .80), (-L_ * .80, h), (L_ * .74, h), (L_ * .88, h * .72), (L_ * .99, -10), (L_ * 1.04, -62)]; P = [(960 + x, y0 + y - 90) for x, y in hull]
    cr.new_path(); poly(cr, P); cr.set_source_rgb(*hexc('#3B2A1D')); cr.fill(); cr.save(); poly(cr, [(960 + x * .965, y0 + y * .93 - 88) for x, y in hull]); cr.clip(); yt = y0 - 90 + h - (h + 16) * min(1.0, f * 1.04); g = cairo.LinearGradient(0, yt, 0, yt + 260); g.add_color_stop_rgb(0, *hexc('#F0C968')); g.add_color_stop_rgb(1, *hexc('#A87A2C')); cr.set_source(g); cr.rectangle(0, yt, W, 600); cr.fill(); r = np.random.default_rng(8); cr.set_source_rgba(.40, .26, .06, .5)
    for i in range(900): x, y = r.uniform(200, 1740), yt + 6 + r.uniform(0, 300); cr.new_path(); cr.save(); cr.translate(x, y); cr.rotate(r.uniform(0, 3)); cr.scale(5.5, 2.4); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.fill()
    ym = y0 - 90 + h - (h + 16) * .75; cr.set_source_rgba(*RED, on(t, s1)); cr.set_line_width(7); cr.set_dash([26, 16]); cr.move_to(200, ym); cr.line_to(1740, ym); cr.stroke(); cr.set_dash([]); cr.restore(); cr.new_path(); poly(cr, P); cr.set_line_width(14); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_source_rgb(*hexc('#7A5636')); cr.stroke(); cr.set_line_width(20); cr.set_source_rgb(*hexc('#5B3F27')); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for m in (.42, -.06, -.52): cr.move_to(960 + m * L_, y0 - 118); cr.line_to(960 + m * L_, y0 - 560); cr.stroke()
    sea(cr, 640, t, .62); a = on(t, s1); put(cr, '16,000 bushels', 150, 860, 76, HEAD, IVORY, a, sh=.9); put(cr, 'what she was built for', 152, 918, 48, ITAL, IVORY, a, sh=.9); a = on(t, s2); put(cr, '21,000 bushels', 1770, 860, 92, HEAD, hexc('#FF9A86'), a, 'r', sh=.9); put(cr, 'what she had on board', 1768, 918, 48, ITAL, IVORY, a, 'r', sh=.9); tag(cr, 'DRAWING', 'Simplified. Numbers: NOAA', on(t, .3))


def frame_(cr, x, y, w, h, a=1.0, hot=0.0):
    """An oval picture frame with an empty silhouette in it."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(w / 2, h / 2); g = cairo.LinearGradient(-1, -1, 1, 1); g.add_color_stop_rgba(0, *hexc('#8E6B2E'), a); g.add_color_stop_rgba(.45, *hexc('#F0D898'), a); g.add_color_stop_rgba(1, *hexc('#8A6428'), a); cr.new_path(); cr.arc(0, 0, 1, 0, 7); cr.set_source(g); cr.fill(); cr.arc(0, 0, .84, 0, 7); cr.set_source_rgba(*mix(hexc('#23323E'), hexc('#6B5433'), hot), a); cr.fill(); cr.new_path(); cr.arc(0, 0, .84, 0, 7); cr.clip(); cr.set_source_rgba(*mix(hexc('#101A22'), hexc('#2B1E10'), hot), a); cr.arc(0, -.16, .27, 0, 7); cr.fill(); cr.new_path(); cr.save(); cr.translate(0, .72); cr.scale(.56, .56); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.fill(); cr.restore()


def family(cr, t, d, kv):
    """From a woman of today back to a man of 1815: six frames, s1 = the first, s2 = when the walk back begins, s3 = the last one."""
    wall(cr, t, 960, 430, 1000, .36); X = [1690 - i * 292 for i in range(6)]; s1, s2, s3 = fl(kv, 's1', .4), fl(kv, 's2', 1.4), fl(kv, 's3', 3.4); T = [s1] + [s2 + (s3 - s2) * i / 4 for i in range(5)]; cr.set_source_rgba(*BRASS, .8); cr.set_line_width(5)
    for i in range(5): u = ease(seg(t, T[i + 1] - .3, T[i + 1])); cr.move_to(X[i] - 110, 440); cr.line_to(X[i] - 110 - 72 * u, 440); u > 0 and cr.stroke(); cr.new_path()
    for i, x in enumerate(X): a = on(t, T[i], .35); frame_(cr, x, 440, 210 if i < 5 else 250, 268 if i < 5 else 320, a, 1 if i == 5 else 0)
    put(cr, 'today', X[0], 650, 50, ITAL, IVORY, on(t, s1), 'c', sh=.9); put(cr, 'great-great-great-', 60, 690, 56, HEAD, BRASSL, on(t, s3), sh=.9); put(cr, 'grandfather', 60, 756, 56, HEAD, BRASSL, on(t, s3), sh=.9); put(cr, 'co-owner of the General Wayne, 1815', 60, 818, 44, ITAL, IVORY, on(t, s3 + .3), sh=.9); words(cr, kv, t, d); tag(cr, 'DRAWING', '', on(t, .3))


def size(cr, t, d, kv):
    """The General Wayne, 56 feet, over the ship on the bottom, almost 20 feet longer."""
    wall(cr, t, 960, 470, 1000, .36, 'plain'); s1, s2, s3 = fl(kv, 's1', .5), fl(kv, 's2', 2), fl(kv, 's3', 3); q = 17.4; x0 = 150
    for n, (L_, y, s, c, nm, lab) in enumerate(((56, 270, s1, BRASSL, 'the General Wayne', '56 feet'), (75, 700, s2, IVORY, 'the ship on the bottom', ''))):
        a = on(t, s); w = L_ * q; ship(cr, x0 + w / 2, y, w / 2 * .985, c, a, 2, mh=.17); u = ease(seg(t, s + .2, s + 1.1)); yr = y + 165; cr.set_source_rgba(*c, a); cr.set_line_width(5); cr.new_path(); cr.move_to(x0, yr); cr.line_to(x0 + w * u, yr); cr.stroke(); [(cr.move_to(x, yr - 18), cr.line_to(x, yr + 18), cr.stroke()) for x in (x0, x0 + w * u)]; put(cr, nm, x0 + 4, yr + 62, 50, ITAL, c, a, sh=.9); lab and put(cr, lab, x0 + w + 44, yr + 24, 84, HEAD, c, on(t, fl(kv, 'n1', s)), sh=.9)
    a = on(t, s3); xa, xb = x0 + 56 * q, x0 + 75 * q; hot = hexc('#FF9A86'); cr.new_path(); cr.set_source_rgba(*hot, a); cr.set_line_width(5); cr.set_dash([12, 10]); cr.move_to(xa, 480); cr.line_to(xa, 855); cr.stroke(); cr.set_dash([]); cr.rectangle(xa, 849, (xb - xa) * ease(seg(t, s3, s3 + .7)), 13); cr.fill(); put(cr, 'almost', xb + 44, 770, 50, ITAL, hot, a, sh=.9); put(cr, '20 feet', xb + 44, 856, 96, HEAD, hot, a, sh=.9); put(cr, 'longer', xb + 44, 916, 50, ITAL, hot, a, sh=.9); tag(cr, 'DRAWING', 'Lengths to scale', on(t, .3))


def depth(cr, t, d, kv):
    """The ship on the bottom, seen from the side and to scale: 170 feet of water (s1) and 100 feet over the tops of her masts (s2). The robot goes down to her."""
    s1, s2 = fl(kv, 's1', 1.6), fl(kv, 's2', 4); q, Y0 = 4.8, 150; yb = Y0 + 170 * q; f = ease(seg(t, .1, s1 + .1)); k = ease(seg(t, s1 - .5, s1 + .6)); z = 1.0 + .06 * t / max(d, .1); g = cairo.LinearGradient(0, 0, 0, H)
    for v, c in ((0, '#14222C'), (Y0 / H - .001, '#6D8D98'), (Y0 / H, '#37809C'), (.34, '#1B5068'), (.62, '#0D2E42'), (1, '#040D16')): g.add_color_stop_rgb(v, *hexc(c))
    cr.save(); cr.translate(1100, 640); cr.scale(z, z); cr.translate(-1100, -640); cr.set_source(g); cr.rectangle(-80, -80, W + 160, H + 160); cr.fill(); r = np.random.default_rng(170)
    for _ in range(90): x, y = r.uniform(0, W), Y0 + 30 + r.uniform(0, 780); cr.set_source_rgba(.8, .93, 1, r.uniform(.04, .16)); cr.new_path(); cr.arc(x + 14 * math.sin(t * .4 + y), y + 6 * t, r.uniform(1, 2.6), 0, 7); cr.fill()
    cr.new_path(); cr.move_to(-90, H + 90); cr.line_to(-90, yb + 14); [cr.line_to(x, yb + 5 * math.sin(x / 130) + 4 * math.sin(x / 47 + 1) + (6 if abs(x - 1100) > 260 else 2)) for x in range(-90, W + 120, 20)]; cr.line_to(W + 90, H + 90); cr.close_path(); cr.set_source_rgb(*hexc('#1C2629')); cr.fill()
    cr.set_line_width(4); cr.set_source_rgba(.82, .95, 1, .8); cr.new_path(); [cr.line_to(x, Y0 + 3 * math.sin(x / 70 + t * 1.4)) for x in range(-90, W + 110, 20)]; cr.stroke()
    xb, yB = 620, Y0 + 3 * math.sin(620 / 70 + t * 1.4); xr, yr = xb + 210 * f, Y0 + 26 + (yb - 205 - Y0 - 26) * f                                                    # boat, cable, robot
    if k > 0: L = cairo.LinearGradient(xr, yr, xr + 560, yr + 90); L.add_color_stop_rgba(0, .80, .95, 1, .62 * k); L.add_color_stop_rgba(1, .55, .80, .95, 0); cr.new_path(); cr.move_to(xr + 14, yr); cr.line_to(xr + 600, yr - 130); cr.line_to(xr + 600, yr + 250); cr.close_path(); cr.set_source(L); cr.fill()
    ship(cr, 1130, yb - 40, 178, mix(hexc('#10222E'), hexc('#DDE4D8'), .18 + .82 * k), 1, 2, mh=1.08); cr.set_source_rgba(*mix(hexc('#10222E'), hexc('#DDE4D8'), .18 + .82 * k), 1); cr.set_line_width(5); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.new_path(); cr.move_to(1130 + 172, yb - 66); cr.line_to(1130 + 250, yb - 92); cr.stroke()
    cr.new_path(); cr.set_source_rgba(.92, .80, .35, .9); cr.set_line_width(2.5); cr.move_to(xb, yB); cr.curve_to(xb + 10, yB + (yr - yB) * .5, xr - 70 * f, yr - 60 * f, xr, yr - 8); cr.stroke(); rrect(cr, xr - 17, yr - 11, 34, 22, 5); cr.set_source_rgb(*hexc('#E3B62F')); cr.fill(); [(cr.new_path(), cr.set_source_rgba(1, 1, .92, 1), cr.arc(xr + 17, yr + o, 4, 0, 7), cr.fill()) for o in (-5, 5)]
    cr.set_source_rgb(*hexc('#E9E4D6')); poly(cr, [(xb - 84, yB - 20), (xb + 92, yB - 26), (xb + 70, yB + 9), (xb - 74, yB + 9)]); cr.fill(); cr.rectangle(xb - 30, yB - 58, 62, 36); cr.fill(); cr.set_source_rgb(*hexc('#2C4657')); cr.rectangle(xb - 22, yB - 50, 44, 14); cr.fill(); cr.set_source_rgb(*hexc('#E9E4D6')); cr.rectangle(xb - 2, yB - 92, 4, 36); cr.fill()
    a = on(t, s2 - .15); xm, yt = 1130 - .34 * 178, yb - 40 - 1.5 * 1.08 * 178
    if a > 0:
        u = ease(seg(t, s2 - .15, s2 + .6)); cr.set_source_rgba(*BRASSL, a); cr.set_line_width(5); cr.new_path(); cr.move_to(xm, Y0 + 12); cr.line_to(xm, Y0 + 12 + (yt - 14 - Y0 - 12) * u); cr.stroke(); poly(cr, [(xm - 11, Y0 + 30), (xm, Y0 + 8), (xm + 11, Y0 + 30)]); cr.fill()
        if u > .97: poly(cr, [(xm - 11, yt - 30), (xm, yt - 8), (xm + 11, yt - 30)]); cr.fill()
        put(cr, '100 feet', xm + 44, 400, 124, HEAD, BRASSL, a, sh=.9); put(cr, 'over the tops of her masts', xm + 48, 464, 52, ITAL, IVORY, on(t, s2 + .4), sh=.9)
    cr.restore(); words(cr, kv, t, d); tag(cr, 'DRAWING', 'Depth and ship to scale', on(t, .3))


@functools.lru_cache(2)
def deep(kind=0):
    """The dark lake floor from above."""
    r = np.random.default_rng(1813 + kind); n = lambda s: (lambda q: q / q.std())(cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), s), (W, H), interpolation=cv2.INTER_CUBIC)); return np.clip(np.float32((36, 62, 74))[None, None] * (1 + .05 * n(1) + .09 * n(9) + .13 * n(48))[..., None], 0, 255).astype(np.uint8)


def ropes(cr, x, y, R, f, t, n=26, a=1.0, c=RED, posts=True):
    """A round museum barrier seen from above: brass posts and a red rope, drawn round to the share f."""
    if f <= 0 or a <= 0: return
    k = int(n * f + .999); Q = [(x + R * math.cos(-math.pi / 2 + 2 * math.pi * min(f, i / n)), y + R * math.sin(-math.pi / 2 + 2 * math.pi * min(f, i / n))) for i in range(k + 1)]
    for col, w, o in (((0, 0, 0), 15, 6), (c, 12, 0), (mix(c, (1, 1, 1), .35), 3, -2)):
        cr.new_path(); cr.move_to(Q[0][0] + o, Q[0][1] + o)
        for p, q in zip(Q, Q[1:]): mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; s = 1 - .020; cr.curve_to(x + (mx - x) * s + o, y + (my - y) * s + o, x + (mx - x) * s + o, y + (my - y) * s + o, q[0] + o, q[1] + o)
        cr.set_source_rgba(*col, a * (.4 if o == 6 else 1)); cr.set_line_width(w); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    for p in Q[:k if f < 1 else -1] if posts else []: screw(cr, p[0], p[1], 13, a, 0)


def rope(cr, t, d, kv):
    """The circle round the two ships: s1 = 750 metres, s2 = half a mile, s3 = the inner circle (500), s4 = the other circle in Ontario."""
    dx, dy = tremble(t * .6, 1.4); s4 = fl(kv, 's4', 99); m = ease(seg(t, s4 - .6, s4 + .9)); k = 1 - .42 * m; x, y = 640 - 110 * m, 530 - 40 * m; R = 440 * k; blit(cr, light(deep(), beam_mask(x + dx, y + dy, 760, .6), .40)); s1, s2, s3 = fl(kv, 's1', .6), fl(kv, 's2', 2.5), fl(kv, 's3', 5); a = on(t, .1); top(cr, x - 46 * k, y - 34 * k, 96 * k, .5, '#A98254', a, 2); top(cr, x + 62 * k, y + 52 * k, 84 * k, .1, '#A98254', a, 2); ropes(cr, x, y, R, ease(seg(t, s1, s1 + 1.9)), t); cr.new_path(); o = 1 - m

    def label(big, small, ang, r, tx, ty, c, w):                 # a line from the middle to the circle, and its words outside
        u = ease(seg(t, w, w + .8)); x1, y1 = x + r * math.cos(ang) * u, y + r * math.sin(ang) * u; cr.set_source_rgba(*c, .95 * u); cr.set_line_width(5); cr.set_dash([14, 12]); cr.new_path(); cr.move_to(x, y); cr.line_to(x1, y1); cr.stroke(); cr.set_dash([]); u >= 1 and (cr.move_to(x + (r + 24) * math.cos(ang), y + (r + 24) * math.sin(ang)), cr.set_line_width(3), cr.set_source_rgba(*c, .8 * o), cr.line_to(tx - 22, ty - 24), cr.stroke()); cr.new_path(); put(cr, big, tx, ty, 92, HEAD, c, on(t, w + .5) * o, sh=.9); small and put(cr, small, tx + 4, ty + 64, 52, ITAL, IVORY, on(t, s2) * o, sh=.9)
    t > s1 + 1 and label('750 meters', 'almost half a mile', -.42, R, 1180, 330, BRASSL, s1 + 1)
    if t > s3: u = ease(seg(t, s3, s3 + 1.2)); cr.set_source_rgba(*hexc('#8FD0E4'), .9 * u); cr.set_line_width(6); cr.set_dash([3, 14]); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.new_path(); cr.arc(x, y, R * 500 / 750, -.4, -.4 + 2 * math.pi * u); cr.stroke(); cr.set_dash([]); label('500 meters', '', .30, R * 500 / 750, 1180, 700, hexc('#BFE8F4'), s3 + .4)
    if m > 0:
        x2, r2 = 1410, 440 * k * 500 / 750; top(cr, x2 - 36, y - 6, 110, .06, '#A9604F', m, 1, .13); top(cr, x2 + 52, y + 38, 80, 2.6, '#A9604F', m, 1, .17); ropes(cr, x2, y, r2, ease(seg(t, s4 + .3, s4 + 1.7)), t, 18); cr.new_path(); a = on(t, s4 + .5)
        for xx, rr, l1, l2, l3, b in ((x, R, '750 meters', 'Hamilton and Scourge', 'Lake Ontario', m), (x2, r2, '500 meters', 'Edmund Fitzgerald', 'Lake Superior', a)): put(cr, l1, xx, y - rr - 36, 56, HEAD, BRASSL, b, 'c', sh=.9); put(cr, l2, xx, y + R + 84, 54, HEAD, IVORY, b, 'c', sh=.9); put(cr, l3, xx, y + R + 136, 42, ITAL, IVORY, b, 'c', sh=.9)
    words(cr, kv, t, d); tag(cr, 'DRAWING', 'Ontario Regulation 11/06. Ships not to scale', on(t, .3))


# ---------------------------------------------------------------- the plan of the ship
def stern(cr, t, d, kv):
    """An old draught of the stern with its row of seven windows; s1 = counting begins; file, s2 = the picture of the wreck beside it."""
    s2 = fl(kv, 's2', 99); m = ease(seg(t, s2 - .5, s2 + .6)) if 'file' in kv else 0; wall(cr, t, 960, 480, 1000, .34, 'plain'); a = out(seg(t, .05, .8)); x = 960 - 470 * m; q = 1 - .10 * m; w, h = 1240 * q, 860 * q; w = w * (1 - .26 * m); sheet(cr, x - w / 2, 80 + 900 * (1 - a), w, h, 1, -.010); cr.translate(w / 2, h * .47); z = q * (1 - .22 * m); cr.scale(z, z); c = hexc('#3A2A1A'); cr.set_source_rgb(*c); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); u = ease(seg(t, .3, 2.0))
    if u > .01:
        cr.push_group(); cr.set_line_width(5); cr.move_to(-430, -150); cr.curve_to(-250, -196, 250, -196, 430, -150); cr.stroke(); cr.move_to(-430, -150); cr.curve_to(-452, -60, -440, 20, -400, 84); cr.stroke(); cr.move_to(430, -150); cr.curve_to(452, -60, 440, 20, 400, 84); cr.stroke(); cr.move_to(-400, 84); cr.curve_to(-250, 58, 250, 58, 400, 84); cr.stroke(); cr.move_to(-400, 84); cr.curve_to(-330, 220, -120, 330, -22, 400); cr.stroke(); cr.move_to(400, 84); cr.curve_to(330, 220, 120, 330, 22, 400); cr.stroke(); cr.rectangle(-22, 70, 44, 372); cr.stroke(); cr.set_line_width(2.5)
        for i in range(1, 9): y = 84 + i * 34; e = 400 * (1 - (i / 9.3) ** 1.6); cr.move_to(-e, y - 6); cr.curve_to(-e * .5, y + 6, -60, y + 12, -24, y + 12); cr.stroke(); cr.move_to(e, y - 6); cr.curve_to(e * .5, y + 6, 60, y + 12, 24, y + 12); cr.stroke()
        for sx in (-1, 1): cr.move_to(sx * 300, -178); cr.curve_to(sx * 360, -260, sx * 220, -250, sx * 150, -204); cr.stroke(); cr.new_path(); cr.arc(sx * 330, -206, 16, 0, 7); cr.stroke()
        cr.move_to(-150, -200); cr.curve_to(-60, -270, 60, -270, 150, -200); cr.stroke(); cr.set_line_width(4)
        for i in range(7): xx = (i - 3) * 108; yy = -58 + abs(i - 3) ** 1.7 * 2.2; cr.rectangle(xx - 38, yy - 52, 76, 100); cr.stroke(); cr.set_line_width(2); [(cr.move_to(xx - 38, yy - 52 + v * 33.3), cr.rel_line_to(76, 0)) for v in (1, 2)]; cr.move_to(xx, yy - 52); cr.rel_line_to(0, 100); cr.stroke(); cr.set_line_width(4)
        cr.pop_group_to_source(); cr.save(); cr.rectangle(-520, -330, 1040 * u, 860); cr.clip(); cr.paint(); cr.restore()
    s1 = fl(kv, 's1', 99)
    for i in range(7): b = on(t, s1 + i * fl(kv, 'gap', .16), .2); xx = (i - 3) * 108; yy = -58 + abs(i - 3) ** 1.7 * 2.2; b > 0 and (cr.set_source_rgba(1, .80, .30, .55 * b), cr.rectangle(xx - 36, yy - 50, 72, 96), cr.fill(), put(cr, str(i + 1), xx, yy + 18, 56, CAPX, hexc('#7A2A1C'), b, 'c', sh=0))
    cr.restore()
    if m > 0: ww, hh = 830, 760; fr = camera(picture('video-21/images/%s.jpg' % kv['file']), dict(kv, z=kv.get('z', '1.15>1.24')), t, d, size=(ww, hh))[0]; xx = 1000 + 940 * (1 - m); cr.set_source_rgba(0, 0, 0, .5); cr.rectangle(xx + 10, 134, ww, hh); cr.fill(); blit(cr, fr, int(xx), 120); cr.set_source_rgb(*BRASS); cr.set_line_width(12); cr.rectangle(xx, 120, ww, hh); cr.stroke()
    words(cr, kv, t, d); tag(cr, 'DRAWING' if m < .5 else 'DRAWING, ILLUSTRATION', 'Not the original plan', on(t, .3))


def mosaic(cr, t, d, kv):
    """NOAA's photo of the Windiate from above: x = 0 > 1 (stern to bow), zoom; m1.. = when each mast is counted; wheel = when the wheel is ringed."""
    im = picture('video-21/photos/windiate-photomosaic-noaa.jpg'); q = [float(v) for v in kv.get('x', '.12>.86').split('>')]; f = ease(seg(t, fl(kv, 'c0', 0), fl(kv, 'c1', d))); f = f if 'c1' in kv else f * .85 + .15 * seg(t, 0, d); small_ = fl(dict(z=kv.get('zoom', '1').split('>')[-1]), 'z', 1) < .7; im = _half(id(im), im) if small_ else im; ih, iw = im.shape[:2]; drift = 1 + (.03 * seg(t, fl(kv, 'c1', d), d) if 'c1' in kv else 0); x = q[0] + (q[-1] - q[0]) * f; z = [float(v) for v in kv.get('zoom', '1').split('>')]; s = H / ih * z[0] * (z[-1] / z[0]) ** f * drift; cw = W / s; cx = min(max(x * iw, cw / 2), iw - cw / 2) if cw < iw else iw / 2; cy = ih / 2; M = np.float64([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]]); fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0)); fr = cv2.transform(fr, np.float32([[.80, 0, 0, -4], [0, 1.02, 0, 2], [0, 0, 1.08, 8]])); blit(cr, fr); P = lambda u, v: (u * iw * s + W / 2 - cx * s, v * ih * s + H / 2 - cy * s)
    for i, (u, v) in enumerate(((.193, .50), (.470, .52), (.741, .54))):
        if f'm{i + 1}' in kv: a = on(t, float(kv[f'm{i + 1}']), .3); X, Y = P(u, v); a > 0 and (disc(cr, X, Y, 46, str(i + 1), a, 1))
    if 'wheel' in kv: w0 = float(kv['wheel']); e = ease(seg(t, w0, w0 + .7)); X, Y = P(.066, .575); cr.set_source_rgb(*BRASSL); cr.set_line_width(7); cr.new_path(); e > 0 and (cr.arc(X, Y, 96, -1.57, -1.57 + 6.283 * e), cr.stroke()); cr.new_path(); put(cr, 'her wheel', X + 120, Y + 16, 54, HEAD, BRASSL, on(t, w0 + .3), sh=1)
    words(cr, kv, t, d); tag(cr, 'REAL PHOTO', 'The Windiate from above. NOAA, photo mosaic by Tane Casserley', on(t, .2))


def figure(cr, x, y, s, c, a=1.0): cr.new_path(); cr.set_source_rgba(*c, a); cr.arc(x, y - s * .78, s * .17, 0, 7); cr.fill(); rrect(cr, x - s * .20, y - s * .56, s * .40, s * .56, s * .12); cr.fill()


def total(cr, t, d, kv):
    """Eight from the Scourge, four and four from the Hamilton: 16 small wooden figures; s1, s2, s3 = when each group comes, s4 = the sum, s5 = the lost."""
    wall(cr, t, 960, 470, 1000, .36); S = [fl(kv, 's1', .5), fl(kv, 's2', 2), fl(kv, 's3', 3.5)]; x = 236; cr.set_source_rgb(*OAK); cr.rectangle(120, 560, 1680, 30); cr.fill(); cr.set_source_rgba(1, .9, .7, .25); cr.rectangle(120, 560, 1680, 4); cr.fill()
    for g, (n, lab) in enumerate(((8, 'from the Scourge'), (4, 'from the Hamilton'), (4, 'from the Hamilton'))):
        x1 = x
        for i in range(n): figure(cr, x, 560, 150, mix(hexc('#B07C46'), BRASSL, .25), on(t, S[g] + i * .07, .25)); x += 88
        a = on(t, S[g] + .3); put(cr, str(n), (x1 + x - 88) / 2, 400, 120, CAPX, BRASSL, a, 'c', sh=.9); put(cr, lab, (x1 + x - 88) / 2, 660, 44 if n > 4 else 38, ITAL, IVORY, a, 'c', sh=.9); x += 62
    a = on(t, fl(kv, 's4', 5)); put(cr, '16 saved', 960, 810, 110, HEAD, BRASSL, a, 'c', sh=.9); put(cr, 'more than 50 lost', 960, 890, 62, ITAL, IVORY, on(t, fl(kv, 's5', 7)), 'c', sh=.9); tag(cr, 'DRAWING', 'Ned Myers, 1843. Lost: Parks Canada', on(t, .3))


# ---------------------------------------------------------------- our map, the end
def qr(cr, x0, y0, s, a=1.0):
    import segno
    m = [[bool(c) for c in row] for row in segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m').matrix]; n = len(m); c = s / (n + 6); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, s, s); cr.fill(); cr.set_source_rgba(*INK, a)
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            if v: cr.rectangle(x0 + (j + 3) * c, y0 + (i + 3) * c, c + .4, c + .4)
    cr.fill()


def atlas(cr, t, d, kv):
    """Our wall map in a frame: solid dots, then her empty ring; then her page and the code. dots, me, qr = when."""
    wall(cr, t, 900, 470, 1100, .40); im = picture('video-21/atlas/lake-ontario.jpg'); s1, s2, s3 = fl(kv, 'dots', 1), fl(kv, 'me', 3), fl(kv, 'qr', 6); f = ease(seg(t, s2 - .5, s2 + 2.4)); q = out(seg(t, s3, s3 + .8)); x, y, w, h = 90, 70, 1240, 800; z = 1.0 + .95 * f; fr, P, S = camera(im, dict(fx=str(.52 + (.445 - .52) * f), fy=str(.5 + (.50 - .5) * f), z='%.4f>%.4f' % (z, z)), 1, 1, size=(w, h)); cr.set_source_rgba(0, 0, 0, .45); cr.rectangle(x - 10, y, w + 40, h + 40); cr.fill(); blit(cr, fr, x, y); cr.set_source_rgb(*BRASS); cr.set_line_width(18); cr.rectangle(x, y, w, h); cr.stroke(); cr.save(); cr.rectangle(x + 9, y + 9, w - 18, h - 18); cr.clip()
    for u, v, t0, c in ((.768, .188, s1, RED), (.830, .184, s1 + .12, RED), (.853, .414, s1 + .24, RED), (.814, .480, s1 + .36, RED), (.4115, .492, s2, RED)): e = ease(seg(t, t0, t0 + .5)) * (1 - on(t, s2 - .3, .4) if t0 < s2 else 1); X, Y = P(u, v); cr.new_path(); e > 0 and (cr.set_source_rgba(*c, e), cr.set_line_width(8), cr.arc(x + X, y + Y, (46 if t0 < s2 else 62) * (1 + .04 * math.sin(t * 4)), -1.57, -1.57 + 6.283 * e), cr.stroke())
    cr.restore(); pg = small('video-21/atlas/page-55.jpg', 560, 0, .045, 1, .52); cr.save(); cr.translate(1290 + 700 * (1 - out(seg(t, s2 + .6, s2 + 1.4))), 170); cr.rotate(.03); cr.set_source_rgba(0, 0, 0, .45); cr.rectangle(12, 16, pg.shape[1], pg.shape[0]); cr.fill(); blit(cr, pg); cr.restore()
    if q > 0: Y = 560 + 620 * (1 - q); cr.set_source_rgba(0, 0, 0, .5); cr.rectangle(726, Y + 14, 1120, 440); cr.fill(); cr.set_source_rgb(*hexc('#F6ECD6')); cr.rectangle(712, Y, 1120, 440); cr.fill(); cr.set_source_rgb(*BRASS); cr.rectangle(712, Y, 1120, 10); cr.fill(); qr(cr, 732, Y + 26, 396); put(cr, 'Great Lakes', 1168, Y + 122, 70, HEAD, INK, 1, sh=0); put(cr, 'Shipwreck Atlas', 1168, Y + 204, 70, HEAD, INK, 1, sh=0); put(cr, 'The wall map and the book', 1170, Y + 288, 44, ITAL, INK, 1, sh=0); put(cr, 'The link is under this video', 1170, Y + 356, 44, BODY, hexc('#7A4E0C'), 1, sh=0)
    tag(cr, 'OUR ATLAS', 'Dot: a published position. Ring: general area only', on(t, .2) * (1 - q))


@functools.lru_cache(6)
def small(name, w, x0=0.0, y0=0.0, x1=1.0, y1=1.0):
    im = picture(name); h_, w_ = im.shape[:2]; im = im[int(y0 * h_):int(y1 * h_), int(x0 * w_):int(x1 * w_)]; return cv2.resize(im, (w, int(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA)


def end(cr, t, d, kv):
    """The last twenty seconds: the empty stand in the dark hall, two frames for the next films, the code."""
    fr, P, S = camera(picture('video-21/images/%s.jpg' % kv.get('file', '010')), dict(z='1.04>1.12'), t, d); fr = cv2.GaussianBlur(fr, (0, 0), 6); dx, dy = tremble(t); blit(cr, light(fr, beam_mask(960 + dx + 120 * math.sin(t * .25), 460 + dy, 900, .7), .30)); a = on(t, .1); put(cr, 'Watch next', 110, 158, 112, HEAD, IVORY, a, sh=.9)
    for x, n in ((110, kv.get('n1', '')), (850, kv.get('n2', ''))): cr.set_source_rgba(*BRASS, .95 * a); cr.rectangle(x - 8, 224, 706, 404); cr.fill(); cr.set_source_rgba(*NIGHT, a); cr.rectangle(x, 232, 690, 388); cr.fill(); [put(cr, l_, x, 698 + i_ * 60, 48, HEAD if i_ == 0 else ITAL, IVORY, a, sh=.9) for i_, l_ in enumerate(n.split('|'))]
    qr(cr, 1600, 232, 230, a); put(cr, 'The Atlas', 1600, 526, 46, HEAD, IVORY, a, sh=.9); para(cr, 'link under|this video', 1600, 578, 38, 260, BODY, IVORY, a, 1.2, sh=.9)


SHOTS = dict(pic=pic, say=say, plan=plan, card=card, flip=flip, sign=sign, lists=lists, doc=doc, tally=tally, sonar=sonar, grain=grain, depth=depth, family=family, size=size, rope=rope, stern=stern, mosaic=mosaic, total=total, atlas=atlas, end=end)


# ---------------------------------------------------------------- putting it together
# Drawings come slowly closer, so that no picture in the film ever stands still. The number is the most a drawing grows.
PUSH = {k: .045 for k in ('say', 'flip', 'sign', 'lists', 'doc', 'tally', 'sonar', 'grain', 'family', 'size', 'rope', 'stern', 'total', 'atlas')}


def render_spec(desc, gid=None):
    kind, kv = spec(desc); kv['_kind'] = kind; fn = SHOTS[kind]

    def go(cr, t, d):
        cr.new_path()
        if kind not in PUSH: return fn(cr, t, d, kv)
        z = 1 + min(.0042 * d, fl(kv, 'pu', PUSH[kind])) * t / max(d, .1); cr.save(); cr.translate(W / 2, H * .50); cr.scale(z, z); cr.translate(-W / 2, -H * .50); fn(cr, t, d, kv); cr.restore()
    return go


def frame(desc, t, d):
    """One frame as an RGB picture (for tests)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); render_spec(desc)(cr, t, d); a, _ = pixels(cr); return cv2.cvtColor(a, cv2.COLOR_BGRA2RGB)


_DESC = {}


def fx(g):
    """Quiet sounds for a shot: [(seconds, kind)], from the same word-synced spec as the picture."""
    kind, kv = spec(_DESC[g['gid']]); d = g['dur_final']; ev = []; at = lambda *K: [float(kv[k]) for k in K if kv.get(k)]; whens = lambda k: [float(q.split('@')[1].split('-')[0]) for q in kv.get(k, '').split('|') if '@' in q]
    if kind == 'card': ev += [(.05, 'steps:1.2')] + ([(1.2, 'creak'), (2.0, 'creak')] if kv['n'] != '8' else [(1.4, 'click')])
    if kind == 'plan': ev += [(rng(q.split('@')[1])[0], 'steps:%.2f' % min(6.0, rng(q.split('@')[1])[1] - rng(q.split('@')[1])[0])) for q in kv.get('way', '').split('|') if '@walk' in q] + [(rng(q.split('@')[1])[0], 'pencil') for q in kv.get('way', '').split('|') if q and '@walk' not in q] + [(q, 'pencil') for q in at('six')] + [(.05, 'paper')] + [(q, 'pencil') for q in whens('grid') + whens('fog')]
    if kind == 'pic':
        ev += [(max(0, rng((q + '@.5').split('@')[1])[0]), 'knock') for q in kv.get('plate', '').split('||') if q] + [(q, 'tick') for q in whens('count')] + [(q, 'pencil') for q in whens('marks')] + [(max(.05, fl(kv, 'lamp', 99)), 'click')] * ('lamp' in kv) + [(q, 'gun') for q in at('gun')] + [(q, 'boom') for q in at('boom')] + [(q, 'creak') for q in at('creak')] + [(q, 'water:2.4') for q in at('splash')]
    if kind == 'flip': ev += [(max(.05, float(q.split('@')[1])), 'knock') for q in kv['p'].split('|')]
    if kind == 'sign': ev += [(.15, 'knock')] + [(q, 'pencil') for q in whens('i')]
    if kind in ('doc', 'lists', 'stern', 'atlas'): ev += [(.05, 'paper')]
    if kind == 'doc': ev += [(q, 'pencil') for q in whens('hl')]
    if kind == 'lists': ev += [(fl(kv, 'l1', 4) - .3, 'paper'), (fl(kv, 's2', 2), 'pencil'), (fl(kv, 'l2', 5), 'pencil'), (fl(kv, 'l3', 7), 'pencil'), (fl(kv, 's3', 9), 'pencil')]
    if kind == 'atlas': ev += [(fl(kv, 'me', 3), 'pencil'), (fl(kv, 'me', 3) + .7, 'paper'), (fl(kv, 'qr', 6), 'paper')]
    if kind == 'tally': ev += [(fl(kv, 's1', 1) + i * fl(kv, 'gap', .32), 'tick') for i in range(8)]
    if kind == 'sonar': ev += [(q, 'ping') for q in np.arange(.3, d - .8, 2.4)]
    if kind == 'grain': ev += [(q, 'pencil') for q in at('s1', 's2')]
    if kind == 'depth': ev += [(.3, 'ping'), (fl(kv, 's1', 1.6), 'click'), (fl(kv, 's2', 4), 'pencil')]
    if kind == 'family': ev += [(fl(kv, 's2', 1.4) + (fl(kv, 's3', 3.4) - fl(kv, 's2', 1.4)) * i / 4, 'tick') for i in range(5)]
    if kind in ('size', 'rope', 'total'): ev += [(q, 'pencil') for q in at('s1', 's2', 's3', 's4') if q < 90]
    if kind == 'stern': ev += [(fl(kv, 's1', 99) + i * fl(kv, 'gap', .16), 'tick') for i in range(7)]
    if kind == 'mosaic': ev += [(q, 'tick') for q in at('m1', 'm2', 'm3')] + [(q, 'pencil') for q in at('wheel')]
    if kind == 'say': ev += [(q, 'pencil') for q in whens('q')[:1]]
    return [(max(0, t), k) for t, k in ev if -.5 <= t < d - .05]


def _build():
    a = os.path.join(V21, 'voice', 'word-timings.json'); p = os.path.join(os.environ.get('BUILD_DIR', os.path.join(V21, 'build')), 'timeline.json')
    if not (os.path.exists(a) and os.path.exists(p)): return
    al, tl = json.load(open(a)), json.load(open(p))
    for s in tl['shots']:
        if s.get('kind') == 'G': d = sync(s['desc'], s, tl, al); _DESC[s['gid']] = d; G[s['gid']] = render_spec(d, s['gid'])


_build()
