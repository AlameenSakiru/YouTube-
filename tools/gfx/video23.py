"""Video 23 graphics: "two sisters, one clock".

Why Did Two 600-Foot Great Lakes Sister Ships Break in Half? The Daniel J. Morrell is always blue and on the left, the Edward Y. Townsend is always gold and on the right.
The owner's pictures are film stills in these two colours. Between the two halves of the screen stands one clock for both. Typeface: Jost (1960s, geometric).
Kinds (spec "kind; key=value; ..."; ~word_word = the moment these words are spoken):
  pic    a full picture with a slow camera: file (NNN), z, fx, fy, cap (words on it), ring, dark
  duo    two pictures side by side, l and r, with the clock (tm), a radio line between them (line, dead) and off = the left half goes dark
  quote  spoken or written words, large, on a darkened picture
  page   a page of the official report: file, cam, hl (marker), cap
  map    lakes or ocean: view, ways (two ships), spots
  ship   the side of the ship with her parts; deck = seen from above, both ships, the cracks; bend = a ship on waves; angle = a ship across waves
  guess, list, therm, steel, fleet, atlas, card, end
"""
import os, json, math, functools, re
import numpy as np
import cairo
import cv2
from video21_base import ease, out, seg, on, mix, spec, fl, font, tw, text, wrap, rrect, poly, pixels, blit, hexc, load, sync

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V23 = os.path.join(ROOT, 'video-23')
W, H, FPS = 1920, 1080, 30
G = {}
cv2.setNumThreads(1)
NIGHT = hexc('#0B1520'); DEEP = hexc('#13253A'); BLUE = hexc('#7CC0EA'); GOLD = hexc('#F2B544'); WHITE = hexc('#F5F3EC'); GREY = hexc('#9AA7B2'); RED = hexc('#F0563F'); STEEL = hexc('#8C9AA5'); INK = hexc('#14202C'); LAND = hexc('#2B3A45'); SEA = hexc('#14293F')
COL = {'m': BLUE, 't': GOLD, 'n': WHITE, 'r': RED, 'g': GREY}
BOLD, MED = 'Jost19 Bold', 'Jost19 Medium'


def put(cr, s, x, y, size, fam=BOLD, c=WHITE, a=1.0, al='l', ls=0, sh=0.0):
    if a <= 0 or not s: return 0
    s = s.replace("'", '’'); font(cr, fam, size); w = tw(cr, s, ls); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]
    for dx, dy, k in ((0, size * .035 + 1, .6), (size * .03, size * .055, .4), (-size * .02, size * .03, .3)) if sh else (): cr.set_source_rgba(.02, .04, .07, sh * k * a); text(cr, s, x0 + dx, y + dy, ls)
    cr.set_source_rgba(*c, a); text(cr, s, x0, y, ls); return w


def wid(cr, s, size, fam=BOLD, ls=0): font(cr, fam, size); return tw(cr, s.replace("'", '’'), ls)


def rng(s):
    m = re.match(r'^\s*(-?[\d.]+)-(-?[\d.]+)\s*$', s); return [float(m[1]), float(m[2])] if m else [float(s), 99.0]


def path_of(f): return 'video-23/images/%s.jpg' % f if re.fullmatch(r'\d{3}[a-z]?', f) else f if '/' in f else 'video-23/real/%s.jpg' % f


TONE = {}


def tone(f):
    """blue = the Morrell, gold = the Townsend, n = neither; from the list of prompts"""
    if not TONE:
        for l in open(os.path.join(V23, 'flow', 'tones.txt')): k, v = l.split(); TONE[k] = v
    return TONE.get(f[:3], 'n')


def lift(im):
    """Dark pictures a little brighter, for phones: the darker, the more; the black stays black."""
    m = float(im.mean()); g = min(1.0, max(.74, .74 + (m - 24) / 110)); x = np.arange(256) / 255; return cv2.LUT(im, np.clip(255 * (x ** g * .96 + x * .04), 0, 255).astype(np.uint8))


FOC = {'001': (.24, .5), '002': (.76, .5), '003': (.50, .5), '004': (.66, .5), '005': (.72, .5), '006': (.24, .5), '007': (.27, .5), '008': (.60, .5), '009': (.45, .5), '010': (.20, .5), '013': (.42, .5), '023': (.78, .5), '028': (.53, .5), '033': (.24, .3), '038': (.52, .5), '043': (.36, .5), '053': (.42, .5), '057': (.62, .5), '066': (.5, .5), '068': (.72, .5), '071': (.36, .5)}    # the important place of a picture in a half screen


@functools.lru_cache(12)
def picture(f):
    p = path_of(f)
    if os.path.exists(os.path.join(ROOT, p)): return lift(load(p)) if re.fullmatch(r'\d{3}[a-z]?', f) else load(p)
    c = {'m': (38, 62, 92), 't': (104, 74, 30), 'n': (70, 76, 82)}[tone(f)]; im = np.full((768, 1376, 3), c, np.uint8); y, x = np.mgrid[0:768, 0:1376]; im = (im * (.6 + .8 * (y / 768))[..., None]).clip(0, 255).astype(np.uint8); cv2.putText(im, f, (560, 410), 0, 3.4, (235, 235, 235), 7, cv2.LINE_AA); return im


def cam(im, t, d, z, fx, fy, w=W, h=H):
    """A slow camera over a picture; z = (from, to); the picture fills w x h. Returns the frame and a function picture -> screen."""
    ih, iw = im.shape[:2]; u = min(1, max(0, ease(t / d) * .5 + (t / d) * .5 if d > 0 else 0)); k = z[0] * (z[-1] / z[0]) ** u; s = max(w / iw, h / ih) * k; X = fx[0] + (fx[-1] - fx[0]) * u; Y = fy[0] + (fy[-1] - fy[0]) * u; cw, ch = w / s, h / s; cx = min(max(X * iw, cw / 2), iw - cw / 2); cy = min(max(Y * ih, ch / 2), ih - ch / 2); M = np.float64([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]])
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (lambda a, b: ((a * iw - (cx - cw / 2)) * s, (b * ih - (cy - ch / 2)) * s)), s * ih


def gt(s): return [float(v) for v in str(s).split('>')]


@functools.lru_cache(2)
def ground_(kind='n'):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); g = np.exp(-(((x - 900) / 1250) ** 2 + ((y - 430) / 800) ** 2)); b = np.float32([c * 255 for c in NIGHT]); q = np.float32([c * 255 for c in DEEP]); n = np.random.default_rng(3).normal(0, 1.1, (H, W, 1)).astype(np.float32); return np.clip(b + (q * 1.25 - b) * g[..., None] + n, 0, 255).astype(np.uint8)


def ground(cr): blit(cr, ground_())


def grid(cr, a=.05, s=60):
    cr.set_line_width(1); cr.set_source_rgba(*BLUE, a); [(cr.move_to(x + .5, 0), cr.line_to(x + .5, H)) for x in range(0, W, s)]; [(cr.move_to(0, y + .5), cr.line_to(W, y + .5)) for y in range(0, H, s)]; cr.stroke()


def zoomed(cr, t, d, k=.03, x=W / 2, y=H / 2): z = 1 + k * t / max(d, 1); cr.translate(x, y); cr.scale(z, z); cr.translate(-x, -y)


# ---------------------------------------------------------------- words
def label(cr, kind, line='', a=1.0):
    """Every frame says what it is."""
    if a <= 0 or not kind: return
    cr.save(); cr.identity_matrix(); x, y = 46, H - 66; kw = wid(cr, kind, 21, BOLD, 1.6); lw = wid(cr, line, 23, MED) if line else 0; rrect(cr, x, y, kw + 30 + (lw + 20 if line else 0), 38, 19); cr.set_source_rgba(*NIGHT, .72 * a); cr.fill(); put(cr, kind, x + 15, y + 27, 21, BOLD, GREY, a, ls=1.6); line and put(cr, line, x + kw + 32, y + 27, 23, MED, WHITE, a); cr.restore()


POS = {'bl': (110, 800), 'tl': (110, 190), 'br': (1060, 800), 'tr': (1060, 190), 'l': (110, 520), 'r': (1060, 520), 'bc': (None, 850), 'tc': (None, 190), 'c': (None, 540)}


def caption(cr, s, pos, size, t, t0, c, t1=99):
    """Big line^small line^...: a coloured bar grows, the words slide out of it."""
    a = on(t, t0, .25) * (1 - on(t, t1, .3)); e = out(seg(t, t0, t0 + .45))
    if a <= 0: return
    L = s.split('^'); small = size * .48; big = [l for l in L]; w = max(wid(cr, l, size if i == 0 else small, BOLD if i == 0 else MED) for i, l in enumerate(L)); h = size * .80 + (len(L) - 1) * small * 1.28; X, Y = POS[pos] if pos in POS else (float(pos.split(',')[0]), float(pos.split(',')[1])); X = (W - w) / 2 if X is None else X
    cr.save(); cr.save(); cr.translate(X + w / 2, Y - size * .3 + h * .30); cr.scale(w * .62 + 90, h * .75 + 70); g_ = cairo.RadialGradient(0, 0, 0, 0, 0, 1); [g_.add_color_stop_rgba(q, *NIGHT, .50 * a * (1 - q) ** 1.3) for q in (0, .25, .5, .75, 1)]; cr.set_source(g_); cr.arc(0, 0, 1, 0, 7); cr.fill(); cr.restore(); cr.rectangle(X - 30, Y - size * .76, 9, (h + 6) * e); cr.set_source_rgba(*c, a); cr.fill(); cr.translate(-34 * (1 - e), 0); yy = Y
    for i, l in enumerate(L): put(cr, l, X, yy, size if i == 0 else small, BOLD if i == 0 else MED, WHITE, a, sh=.95); yy += small * 1.28 + (size * .06 if i == 0 else 0)
    cr.restore()


def ring(cr, x, y, rx, ry, f, c=RED, w=8):
    if f <= 0: return
    cr.new_path()
    cr.save(); cr.translate(x, y); cr.scale(1, ry / rx); cr.new_path(); cr.arc(0, 0, rx, -2.2, -2.2 + 2 * math.pi * f); cr.restore(); cr.set_line_width(w + 5); cr.set_source_rgba(0, 0, 0, .35); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.stroke_preserve(); cr.set_line_width(w); cr.set_source_rgba(*c, .95); cr.stroke()


def over(cr, kv, t, P, S, c=WHITE):
    for q in kv.get('hl', '').split('|') if kv.get('hl') else ():
        p, _, w = q.partition('@'); x, y, w_, h_ = [float(v) for v in p.split(',')]; f = ease(seg(t, float(w), float(w) + .65))
        if f > 0: (x0, y0), (x1, y1) = P(x, y), P(x + w_, y + h_); cr.save(); cr.set_operator(cairo.OPERATOR_MULTIPLY); cr.set_source_rgba(1, .80, .25, .85); cr.rectangle(x0, y0, (x1 - x0) * f, y1 - y0); cr.fill(); cr.restore()
    for q in kv.get('ring', '').split('|') if kv.get('ring') else ():
        p, _, w = q.partition('@'); w0, w1 = rng(w); v = [float(u) for u in p.split(',')]; x, y = P(v[0], v[1]); t < w1 and ring(cr, x, y, v[2] * S, (v[3] if len(v) > 3 else v[2]) * S, ease(seg(t, w0, w0 + .6)))
    for q in kv.get('cap', '').split('||') if kv.get('cap') else ():
        s, _, w = q.partition('@'); w, _, pos = w.partition('@'); t0, t1 = rng(w or '.4'); pos, _, z = (pos or 'bl').partition('*'); z, _, k = z.partition('/'); caption(cr, s, pos or 'bl', float(z or 84), t, t0, COL.get(k, c), t1)


def lab_of(f, kv):
    if 'lab' in kv: k, _, l = kv['lab'].partition('^'); return k, l
    return ('ILLUSTRATION', '') if re.match(r'\d{3}', f) else ('OFFICIAL REPORT', 'U.S. Coast Guard and NTSB, 1968')


def grade(im, kv, t, w=None):
    if 'dark' in kv: k, _, w0 = kv['dark'].partition('@'); im = cv2.convertScaleAbs(im, alpha=1 - float(k) * on(t, float(w0 or 0), .8))
    if 'gain' in kv: im = cv2.convertScaleAbs(im, alpha=float(kv['gain']))
    return im


@functools.lru_cache(2)
def vignette(w, h): y, x = np.mgrid[0:h, 0:w].astype(np.float32); v = 1 - .42 * np.clip(((x / w - .5) ** 2 * 2.6 + (y / h - .5) ** 2 * 2.6) - .18, 0, 1); return np.dstack([v] * 3)


def pic(cr, t, d, kv):
    f = kv['file']; im, P, S = cam(picture(f), t, d, gt(kv.get('z', '1.04>1.13')), gt(kv.get('fx', .5)), gt(kv.get('fy', .5))); im = grade(im, kv, t); im = cv2.multiply(im, vignette(W, H), dtype=cv2.CV_8U) if 'flat' not in kv else im
    blit(cr, im); over(cr, kv, t, P, S, COL[kv.get('c', tone(f))]); label(cr, *lab_of(f, kv), on(t, .15))


# ---------------------------------------------------------------- the clock and the two halves
def hm(s): h, m = s.split(':'); return int(h) * 60 + float(m)


def clock(cr, x, y, r, m, a=1.0, txt=True):
    """One ship's clock for both halves; m = minutes since noon or midnight."""
    if a <= 0: return
    cr.save(); cr.new_path(); cr.translate(x, y); cr.push_group(); cr.new_path()
    for q, k in ((16, .18), (9, .25)): cr.arc(0, q * .5, r + q, 0, 7); cr.set_source_rgba(0, 0, 0, k); cr.fill()
    g = cairo.LinearGradient(-r, -r, r, r); g.add_color_stop_rgb(0, .93, .80, .52); g.add_color_stop_rgb(.5, .62, .47, .22); g.add_color_stop_rgb(1, .88, .74, .45); cr.arc(0, 0, r, 0, 7); cr.set_source(g); cr.fill(); cr.arc(0, 0, r * .87, 0, 7); cr.set_source_rgb(*WHITE); cr.fill()
    for i in range(60):
        u = i * math.pi / 30; b = i % 5 == 0; cr.set_line_width(r * (.035 if b else .012)); cr.set_source_rgb(*INK); cr.move_to(math.sin(u) * r * .82, -math.cos(u) * r * .82); cr.line_to(math.sin(u) * r * (.70 if b else .77), -math.cos(u) * r * (.70 if b else .77)); cr.stroke()
    for u, L, w, c in ((m / 720 * 2 * math.pi, .46, .075, INK), (m / 60 * 2 * math.pi, .70, .05, INK)): cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(r * w); cr.set_source_rgb(*c); cr.move_to(-math.sin(u) * r * .12, math.cos(u) * r * .12); cr.line_to(math.sin(u) * r * L, -math.cos(u) * r * L); cr.stroke()
    cr.arc(0, 0, r * .07, 0, 7); cr.set_source_rgb(*RED); cr.fill(); cr.pop_group_to_source(); cr.paint_with_alpha(a)
    if txt: h = int(m // 60) % 24; n = '%d:%02d %s' % (h % 12 or 12, int(m % 60), 'a.m.' if h < 12 else 'p.m.'); w = wid(cr, n, 46) + 44; rrect(cr, -w / 2, r + 20, w, 62, 31); cr.set_source_rgba(*NIGHT, .86 * a); cr.fill(); put(cr, n, 0, r + 67, 46, BOLD, WHITE, a, 'c')
    cr.restore()


def tm_at(s, t):
    """23:50@0|24:15@3.2: the hands run to each time and arrive then."""
    K = [(hm(a), float(b or 0)) for a, _, b in (q.partition('@') for q in s.split('|'))]; v = K[0][0]
    for a, b in K[1:]: v += (a - v) * ease(seg(t, b - 1.1, b))
    return v


def duo(cr, t, d, kv):
    """l, r = picture files; lz, lx, ly, rz, rx, ry their cameras; tm = the clock; line = a-b radio between them, dead = from then nobody answers; off = the left goes dark; lc, rc = words under each ship."""
    hw = W // 2; e = out(seg(t, 0, .6)) if 'slide' in kv else 1; off = on(t, fl(kv, 'off', 999), 1.2); k0 = fl(kv, 'dim', 1)
    for side, x in (('l', 0), ('r', hw)):
        f = kv[side]; im, _, _ = cam(picture(f), t, d, gt(kv.get(side + 'z', '1.06>1.16')), gt(kv.get(side + 'x', FOC.get(f, (.5, .5))[0])), gt(kv.get(side + 'y', .5)), hw, H); im = cv2.multiply(im, vignette(hw, H), dtype=cv2.CV_8U); g = k0 * ((1 - .93 * off) if side == 'l' else 1); im = cv2.convertScaleAbs(im, alpha=g) if g < 1 else im; blit(cr, im, x - hw * (1 - e) if side == 'l' else x + hw * (1 - e), 0)
    cr.rectangle(hw - 4, 0, 8, H); cr.set_source_rgb(*NIGHT); cr.fill()
    for side, x, n, c in (('l', hw / 2, 'Morrell', BLUE), ('r', hw * 1.5, 'Townsend', GOLD)):
        a = on(t, .2); q = kv.get(side + 'n', n); w = wid(cr, q, 62) + 60; y = 940; rrect(cr, x - w / 2, y - 56, w, 78, 39); cr.set_source_rgba(*(mix(c, GREY, off * .8) if side == 'l' else c), a); cr.fill(); put(cr, q, x, y + 2, 62, BOLD, INK, a, 'c')
        for s in kv.get(side + 'c', '').split('|') if kv.get(side + 'c') else (): s, _, w0 = s.partition('@'); t0, t1 = rng(w0 or '.5'); b = on(t, t0, .3) * (1 - on(t, t1, .3)); L = s.split('^'); [put(cr, l, x, 800 - (len(L) - 1 - i) * 84, 74, BOLD, WHITE, b, 'c', sh=.95) for i, l in enumerate(L)]
    if 'line' in kv:
        a0, a1 = rng(kv['line']); dead = fl(kv, 'dead', 999); y = fl(kv, 'ly0', 560); q = on(t, a0, .3) * (1 - on(t, a1, .4)); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND); src = kv.get('from', 'l'); xs = np.linspace(330, 1590, 180); f = seg(t, a0, a0 + .7); dd = on(t, dead, .3)
        if q > 0:
            x0, x1 = (330, 330 + 1260 * f) if src == 'l' else (1590 - 1260 * f, 1590); cr.new_path(); st = False
            for x in xs:
                if x < x0 or x > x1: continue
                amp = 34 * math.sin(math.pi * (x - 330) / 1260) * (1 - dd * .96); yy = y + amp * math.sin(x * .045 - t * 13) * (.6 + .4 * math.sin(x * .013 + t * 5)); cr.line_to(x, yy) if st else cr.move_to(x, yy); st = True
            cr.set_source_rgba(*NIGHT, .6 * q); cr.set_line_width(15); cr.stroke_preserve(); cr.set_line_width(7); cr.set_source_rgba(*mix(WHITE, RED, dd), q); cr.stroke()
    if 'tm' in kv: clock(cr, W / 2, fl(kv, 'cy', 215), fl(kv, 'cr', 128), tm_at(kv['tm'], t), on(t, .1, .3))
    over(cr, kv, t, lambda x, y: (x * W, y * H), H); label(cr, *(lambda q: (q[0], q[2]))(kv.get('lab', 'ILLUSTRATION^').partition('^')), on(t, .15))


def quote(cr, t, d, kv):
    """q = line@t|...: words somebody said or wrote, on a darkened picture (file) or on the page colour; who; c."""
    if 'file' in kv: im, _, _ = cam(picture(kv['file']), t, d, gt(kv.get('z', '1.08>1.16')), gt(kv.get('fx', .5)), gt(kv.get('fy', .5))); blit(cr, cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), fl(kv, 'blur', 5)), alpha=fl(kv, 'dim', .42)))
    else: ground(cr)
    c = COL[kv.get('c', 'n')]; Q = [q.rpartition('@') for q in kv['q'].split('|')]; sz = fl(kv, 'sz', 118); n = len(Q); y0 = H / 2 - (n - 1) * sz * .59 + sz * .22 - (34 if kv.get('who') else 0); cr.save(); zoomed(cr, t, d, .025); x0 = (W - max(wid(cr, l, sz) for l, _, _ in Q)) / 2
    for i, (l, _, w0) in enumerate(Q): e = out(seg(t, float(w0), float(w0) + .5)); put(cr, l, x0 - 26 * (1 - e), y0 + i * sz * 1.18, sz, BOLD, WHITE, on(t, float(w0), .3), sh=.95)
    a = on(t, .25); cr.rectangle(x0 - 46, y0 - sz * .8, 11, (n * sz * 1.18) * ease(seg(t, .1, .8))); cr.set_source_rgba(*c, a); cr.fill(); kv.get('who') and put(cr, kv['who'], x0, y0 + n * sz * 1.18 - sz * .28, 50, MED, c, a, sh=.9); cr.restore()
    k, _, l = kv.get('lab', 'FROM THE OFFICIAL REPORT^').partition('^'); label(cr, k, l, on(t, .15))


def page(cr, t, d, kv):
    """A page of the report: cam = x,y,width@t|... (parts of the page), hl = x,y,w,h@t marker."""
    im = picture(kv['file']); ih, iw = im.shape[:2]; K = [(tuple(float(v) for v in q.partition('@')[0].split(',')), float(q.partition('@')[2] or 0)) for q in kv.get('cam', '.5,.4,1.5').split('|')]; v = K[0][0]
    for (a, ta), (b, tb) in zip(K, K[1:]): g = ease(seg(t, tb - 1.1, tb)); v = tuple(p + (q - p) * g for p, q in zip(v, b))
    w = v[2] * (1 - min(.05, .006 * d) * t / max(d, .1)); s = W / (w * iw); r = math.radians(fl(kv, 'rot', -.6)); c_, s_ = math.cos(r) * s, math.sin(r) * s; M = np.float64([[c_, -s_, 0], [s_, c_, 0]]); o = M[:, :2] @ np.float64((v[0] * iw, v[1] * ih)); M[:, 2] = (W / 2 - o[0], H / 2 - o[1] + 700 * (1 - out(seg(t, 0, .6))) * ('drop' in kv))
    bg = ground_().copy(); Q = np.float32([[0, 0, 1], [iw, 0, 1], [iw, ih, 1], [0, ih, 1]]) @ M.T; m = np.zeros((H // 4, W // 4), np.uint8); cv2.fillConvexPoly(m, np.int32((Q + (10, 24)) / 4), 255); m = cv2.GaussianBlur(m, (0, 0), 7); bg = cv2.multiply(bg, cv2.cvtColor(cv2.resize(255 - (m * .7).astype(np.uint8), (W, H)), cv2.COLOR_GRAY2RGB), scale=1 / 255); src = paper(kv['file']); blit(cr, cv2.warpAffine(src, M, (W, H), dst=bg, flags=cv2.INTER_AREA if s < .6 else cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_TRANSPARENT))
    over(cr, kv, t, lambda x, y: tuple(M @ np.float64((x * iw, y * ih, 1))), s * ih, GOLD); label(cr, *lab_of(kv['file'], kv), on(t, .15))


@functools.lru_cache(4)
def paper(f): im = picture(f).astype(np.float32) / 255; im = np.clip((im - .12) / .80, 0, 1); return (im * np.float32((246, 241, 228)) * (1) + (1 - im) * np.float32((26, 30, 38))).clip(0, 255).astype(np.uint8)


# ---------------------------------------------------------------- maps
@functools.lru_cache(1)
def geo():
    z = np.load(os.path.join(ROOT, 'video-18', 'geo.npz')); o = {}
    for k in ('lake', 'sea'): i = np.r_[0, np.cumsum(z[k + '_n'])]; o[k] = [z[k + '_xy'][i[j]:i[j + 1]] for j in range(len(i) - 1)]
    o['isle'] = list(z['lake_isle']); return o


VIEWS = {'lakes': (-84.3, 45.0, 19.5), 'route': (-84.7, 44.75, 17.8), 'erie': (-81.1, 42.75, 7.2), 'huron': (-82.5, 44.0, 6.6), 'thumb': (-82.55, 43.75, 3.4), 'thumb2': (-82.45, 44.05, 3.0), 'soo': (-83.8, 45.7, 5.6), 'atlantic': (-38.0, 46.0, 84.0), 'out': (-62.0, 46.5, 46.0), 'grave': (-47.0, 44.5, 26.0), 'superior': (-86.5, 45.9, 11.5), 'straits': (-85.5, 45.55, 4.6), 'break': (-82.86, 44.24, .95)}
my = lambda lat: math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def world(cr, lon, lat, span):
    k = W / math.radians(span); x0, y0 = math.radians(lon), my(lat); P = lambda a, b: (W / 2 + (math.radians(a) - x0) * k, H / 2 - (my(b) - y0) * k); G_ = geo(); lk = span < 30 and lon < -72
    F = lambda r: np.c_[W / 2 + (np.radians(r[:, 0]) - x0) * k, H / 2 - (np.log(np.tan(np.pi / 4 + np.radians(r[:, 1]) / 2)) - y0) * k]
    cr.set_source_rgb(*(LAND if lk else SEA)); cr.paint(); rings = list(zip(G_['lake'], G_['isle'])) if lk else [(r, False) for r in G_['sea']]
    for want in ((False, True) if lk else (False,)):
        cr.new_path()
        for r, isle in rings:
            if isle != want: continue
            q = F(r)
            if q[:, 0].max() < -50 or q[:, 0].min() > W + 50 or q[:, 1].max() < -50 or q[:, 1].min() > H + 50: continue
            cr.move_to(*q[0]); [cr.line_to(*p) for p in q[1:]]; cr.close_path()
        cr.set_source_rgb(*((LAND if want else SEA) if lk else LAND)); cr.fill_preserve(); cr.set_line_width(2.2); cr.set_source_rgba(*STEEL, .75); cr.stroke()
    return P


PLACES = {'buf': (-78.90, 42.86), 'det': (-83.12, 42.22), 'win': (-83.05, 42.31), 'port': (-82.42, 43.00), 'harb': (-82.62, 43.85), 'barq': (-82.79, 44.02), 'wreck': (-82.833, 44.265), 'tbay': (-83.25, 45.00), 'lime': (-84.00, 46.08), 'soo': (-84.35, 46.50), 'tac': (-90.92, 47.52), 'que': (-71.20, 46.82), 'stj': (-52.70, 47.56), 'loss': (-46.5, 42.7), 'san': (-3.8, 43.47), 'colb': (-79.25, 42.88), 'tol': (-83.5, 41.7), 'titanic': (-49.95, 41.73), 'sup': (-88.0, 47.9), 'brad': (-85.6, 45.65)}
WAYS = {'stern': [(-82.833, 44.265), (-82.865, 44.30), (-82.90, 44.332)], 'lake1': [(-78.95, 42.85), (-80.2, 42.45), (-81.5, 41.95), (-82.6, 41.85), (-83.12, 42.10), (-83.10, 42.27)], 'river': [(-83.10, 42.27), (-82.95, 42.35), (-82.72, 42.45), (-82.52, 42.62), (-82.48, 42.85), (-82.42, 43.02)], 'up': [(-82.42, 43.02), (-82.36, 43.35), (-82.42, 43.72), (-82.55, 43.95), (-82.833, 44.265)], 'on': [(-82.833, 44.265), (-83.05, 44.75), (-83.25, 45.35), (-83.75, 45.80), (-83.95, 46.02)], 'rest': [(-83.95, 46.02), (-84.15, 46.25), (-84.35, 46.50), (-84.75, 46.55), (-85.2, 46.85), (-86.6, 47.3), (-88.2, 47.75), (-90.9, 47.5)],
        'canal': [(-84.35, 46.50), (-83.95, 46.02), (-83.25, 45.35), (-82.5, 44.2), (-82.42, 43.02), (-82.52, 42.62), (-83.1, 42.2), (-82.0, 41.9), (-79.3, 42.8), (-79.2, 43.25), (-76.5, 43.8), (-75.3, 44.7), (-73.6, 45.5), (-71.2, 46.82)], 'sea': [(-71.2, 46.82), (-69.3, 48.1), (-65.5, 49.3), (-62.0, 48.6), (-59.8, 47.4), (-56.0, 46.0), (-52.0, 44.6), (-46.5, 42.7)], 'spain': [(-46.5, 42.7), (-35.0, 44.0), (-20.0, 44.6), (-8.5, 44.3), (-3.8, 43.47)]}


def curve(P):
    P = np.float64(P)
    if len(P) < 3: return P
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, 14, endpoint=False): a, b, c, e = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]; o.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3))
    return np.vstack(o + [P[-1]])


def hull(cr, x, y, ang, s, c, a=1.0, half=0):
    """A little freighter seen from above; half = only her back part."""
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(s, s); cr.new_path()
    if half: cr.move_to(-46, -8); cr.line_to(2, -9); cr.line_to(8, -3); cr.line_to(2, 2); cr.line_to(7, 9); cr.line_to(-46, 8); cr.close_path()
    else: cr.move_to(-46, -8); cr.line_to(34, -9); cr.curve_to(44, -7, 50, -3, 52, 0); cr.curve_to(50, 3, 44, 7, 34, 9); cr.line_to(-46, 8); cr.close_path()
    cr.set_source_rgba(*c, a); cr.fill_preserve(); cr.set_line_width(2.4); cr.set_source_rgba(*NIGHT, a); cr.stroke(); cr.rectangle(-42, -6, 13, 12); cr.fill(); half or (cr.rectangle(30, -6, 9, 12), cr.fill()); cr.restore()


def map_(cr, t, d, kv):
    """v = view@0|view@t; ways = name:c:t0-t1[:a-b] |..., spots = place,label,t[,dx,dy][,c]|...; grave = the break marked."""
    K = [(VIEWS[q.partition('@')[0]], float(q.partition('@')[2] or 0)) for q in kv['v'].split('|')]; v = K[0][0]
    for a, b in K[1:]: g = ease(seg(t, b - 1.7, b)); v = (v[0] + (a[0] - v[0]) * g, v[1] + (a[1] - v[1]) * g, v[2] * (a[2] / v[2]) ** g)
    P = world(cr, v[0], v[1], v[2] * (1 - .035 * t / max(d, 1))); cr.set_line_width(1); cr.set_source_rgba(*WHITE, .05); [(cr.move_to(x, 0), cr.line_to(x, H)) for x in range(160, W, 200)]; [(cr.move_to(0, y), cr.line_to(W, y)) for y in range(140, H, 200)]; cr.stroke(); ends = []
    for q in kv.get('ways', '').split('|') if kv.get('ways') else ():
        p = q.split(':'); n, c = p[0], COL[p[1]]; t0, t1 = rng(p[2]); a_, b_ = rng(p[3]) if len(p) > 3 else (0, 1); C = np.vstack([curve(WAYS[x]) for x in n.split('+')]); S = np.float64([P(*x) for x in C]); sh = float(p[4]) if len(p) > 4 else 0; S = S + sh; L = np.r_[0, np.cumsum(np.hypot(*np.diff(S, axis=0).T))]; f = (a_ + (b_ - a_) * ease(seg(t, t0, t1))) * L[-1]
        if t < t0 - .3 and a_ == 0: continue
        m = L <= f; X = np.interp(f, L, S[:, 0]), np.interp(f, L, S[:, 1]); cr.new_path(); [cr.line_to(*x) for x in S[m]]; cr.line_to(*X); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_width(8); cr.set_dash([2, 17]); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgba(*c, .9); cr.stroke(); cr.set_dash([]); Y = np.interp(min(f + 14, L[-1]), L, S[:, 0]) - np.interp(f - 14, L, S[:, 0]), np.interp(min(f + 14, L[-1]), L, S[:, 1]) - np.interp(f - 14, L, S[:, 1]); ends.append((X, math.atan2(Y[1], Y[0]), c, p[0]))
    for q in kv.get('spots', '').split('|') if kv.get('spots') else ():
        v_ = q.split(','); x, y = P(*PLACES[v_[0]]); t0, t1 = rng(v_[2]); a = on(t, t0, .3) * (1 - on(t, t1, .3)); dx, dy = (float(v_[3]), float(v_[4])) if len(v_) > 4 else (30, 16); c = COL[v_[5]] if len(v_) > 5 else WHITE; sz = float(v_[6]) if len(v_) > 6 else 52
        if a <= 0: continue
        e = out(seg(t, t0, t0 + .5)); cr.new_path(); cr.arc(x, y, 26 * e + 8 * math.sin(t * 3) * (v_[0] in ('wreck', 'loss')), 0, 7); cr.set_source_rgba(*c, .25 * a); cr.fill(); cr.arc(x, y, 10, 0, 7); cr.set_source_rgba(*c, a); cr.fill(); L = v_[1].split('^'); [put(cr, l, x + dx, y + dy + i * sz * .86, sz if i == 0 else sz * .72, BOLD if i == 0 else MED, c if i == 0 else WHITE, a, 'r' if dx < 0 else 'l', sh=.9) for i, l in enumerate(L)]
    for (x, y), g, c, n in ends: hull(cr, x, y, g, fl(kv, 'hs', 1.15), c, half=n in ('spain', 'stern'))
    if 'wind' in kv:
        for q in kv['wind'].split('|'):
            g, _, w0 = q.partition('@'); t0, t1 = rng(w0); a = on(t, t0, .4) * (1 - on(t, t1, .4)); u = math.radians(float(g)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            for i in range(60): r1, r2, r3 = (i * .6180) % 1, (i * .7549 + .31) % 1, (i * .5698 + .17) % 1; z = (t * .35 + r3) % 1; L_ = 130; X = (r1 * 1.5 - .25) * W + math.sin(u + math.pi) * (z - .5) * 700; Y = (r2 * 1.5 - .25) * H - math.cos(u + math.pi) * (z - .5) * 700; cr.move_to(X, Y); cr.line_to(X + math.sin(u + math.pi) * L_, Y - math.cos(u + math.pi) * L_); cr.set_line_width(6); cr.set_source_rgba(*WHITE, .42 * a * math.sin(math.pi * z)); cr.stroke()
    if 'tm' in kv: clock(cr, fl(kv, 'cx', 1700), fl(kv, 'cy', 190), 112, tm_at(kv['tm'], t), on(t, .1, .3))
    over(cr, kv, t, lambda x, y: (x * W, y * H), H); label(cr, 'MAP', kv.get('lab', 'routes approximate'), on(t, .15))


# ---------------------------------------------------------------- drawings of the ship
HATCH = lambda n: 96 + (n - 1) * 24            # feet from the bow to the front edge of hatch n (on 24-foot centres, 18 of them)


def side(cr, x, y, L, c, lit=(1, 1), gap=0.0, up=0.0, parts=(), a=1.0):
    """The ship from the side, bow on the left, y = deck; L = length on the screen; gap = the two halves move apart (feet); up = the middle is pushed up (feet)."""
    k = L / 602; br = HATCH(11) - 2; D = 40
    for h in (0, 1):
        cr.save(); cr.translate(x + (-gap / 2 if h == 0 else gap / 2) * k, y); cr.scale(k, k); piv = br; ang = math.atan2(up, 300) * (-1 if h == 0 else 1); cr.translate(piv, -up); cr.rotate(ang); cr.translate(-piv, 0)
        A, B = (0, br) if h == 0 else (br, 602); P = [(A, 0), (B, 0), (B + (5 if h == 0 and gap else 0), D * .35), (B - (3 if gap else 0), D * .6), (B + (2 if gap and h == 0 else 0), D), (A + (4 if h == 0 else 0), D)] if h == 0 else [(A, 0), (B - 6, -3), (B, 6), (B - 16, D), (A + (2 if gap else 0), D), (A + (4 if gap else 0), D * .6), (A - (3 if gap else 0), D * .35)]
        if h == 0: P[0] = (0, -9); P.insert(1, (70, -7)); P.insert(2, (74, 0))
        poly(cr, P); cr.set_source_rgba(*mix(c, NIGHT, .25), a); cr.fill(); cr.set_source_rgba(*NIGHT, .28 * a); cr.rectangle(A + 2, D * .72, B - A - 8, D * .28); cr.fill(); w = (1, .93, .62) if lit[h] else mix(NIGHT, GREY, .25)
        for n in range(1, 19):
            q = HATCH(n)
            if A <= q + 1 < B: cr.rectangle(q, -5, 12, 5); cr.set_source_rgba(*mix(c, WHITE, .45), a); cr.fill()
        if h == 0: cr.rectangle(22, -26, 40, 18); cr.set_source_rgba(*WHITE, a); cr.fill(); cr.rectangle(28, -41, 26, 15); cr.fill(); [(cr.rectangle(30 + i * 6, -38, 4.2, 6), cr.set_source_rgba(*w, a), cr.fill()) for i in range(4)]; [(cr.rectangle(26 + i * 8, -20, 4, 5), cr.set_source_rgba(*w, a), cr.fill()) for i in range(4)]; cr.set_line_width(1.6); cr.set_source_rgba(*STEEL, a); cr.move_to(64, -7); cr.line_to(64, -66); cr.stroke()
        else: cr.rectangle(528, -24, 62, 22); cr.set_source_rgba(*WHITE, a); cr.fill(); [(cr.rectangle(533 + i * 8, -17, 4.4, 6), cr.set_source_rgba(*w, a), cr.fill()) for i in range(7)]; cr.rectangle(546, -66, 13, 42); cr.set_source_rgba(*mix(NIGHT, c, .30), a); cr.fill(); cr.set_line_width(1.6); cr.set_source_rgba(*STEEL, a); cr.move_to(520, -3); cr.line_to(520, -62); cr.stroke(); cr.rectangle(570, -33, 22, 7); cr.set_source_rgba(*mix(WHITE, RED, .3), a); cr.fill()
        cr.restore()
    return k


def ship(cr, t, d, kv):
    """The ship from the side. show = name@t|...: bow, stern, hatches, food, boats, power, radio, cables, water, break; zoom via cam."""
    ground(cr); grid(cr); cr.save(); K = [(tuple(float(v) for v in q.partition('@')[0].split(',')), float(q.partition('@')[2] or 0)) for q in kv.get('cam', '.5,.5,1').split('|')]; v = K[0][0]
    for (a, ta), (b, tb) in zip(K, K[1:]): g = ease(seg(t, tb - 1.1, tb)); v = tuple(p + (q - p) * g for p, q in zip(v, b))
    z = v[2] * (1 + .02 * t / max(d, 1)); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-v[0] * W, -v[1] * H); x, y, L = 130, 610, 1660; c = COL[kv.get('c', 'm')]; S = dict((q.partition('@')[0], float(q.partition('@')[2])) for q in kv.get('show', '').split('|') if q); brk = S.get('break', 999); k = L / 602
    cr.set_source_rgba(*mix(SEA, BLUE, .16), .9); cr.new_path(); cr.move_to(-300, 1400); [cr.line_to(q, y + 66 + 7 * math.sin(q * .012 + t * 1.5)) for q in range(-300, W + 320, 16)]; cr.line_to(W + 300, 1400); cr.close_path(); g = ease(seg(t, brk, brk + 1.3)); side(cr, x, y, L, c, (1 - on(t, brk, .2) > .5, 1), 26 * g, 10 * g); cr.fill() if False else cr.new_path()
    cr.set_source_rgba(*mix(SEA, BLUE, .22), .55); cr.move_to(-300, 1400); [cr.line_to(q, y + 78 + 8 * math.sin(q * .010 - t * 1.2)) for q in range(-300, W + 320, 16)]; cr.line_to(W + 300, 1400); cr.close_path(); cr.fill(); X = lambda f: x + f * k
    def note(n, s, px, py, tx, ty, al='c', col=WHITE, sz=54):
        if n not in S: return
        a = on(t, S[n], .3); e = ease(seg(t, S[n], S[n] + .5)); cr.set_line_width(4); cr.set_source_rgba(*col, .9 * a); cr.move_to(tx, ty + (14 if ty < py else -sz)); cr.line_to(tx + (px - tx) * e, (ty + (14 if ty < py else -sz)) + (py - ty - (14 if ty < py else -sz)) * e); cr.stroke(); cr.arc(px, py, 9 * a, 0, 7); cr.fill(); [put(cr, l, tx, ty - (len(s.split('^')) - 1 - i) * sz * 1.02, sz, BOLD, col, a, al, sh=.9) for i, l in enumerate(s.split('^'))]
    def band(n, a_, b_, s, col):
        if n not in S: return
        a = on(t, S[n], .3); e = ease(seg(t, S[n], S[n] + .7)); cr.rectangle(X(a_), y - 205, (X(b_) - X(a_)) * e, 260); cr.set_source_rgba(*col, .20 * a); cr.fill(); put(cr, s, (X(a_) + X(b_)) / 2, y - 232, 62, BOLD, col, a, 'c', sh=.9)
    band('bow', 0, 74, 'deck crew', WHITE); band('stern', 524, 602, 'engine', WHITE); band('hatches', 92, 520, '18 hatches, one every 24 feet', c)
    note('boats', 'both lifeboats', X(582), y - 84, X(582), 330, 'r', GOLD if kv.get('c', 'm') == 'm' else BLUE); note('power', 'generators', X(560), y + 62, X(520), 830, 'c'); note('radio', 'the radio', X(41), y - 100, X(41) + 20, 330, 'l', RED)
    if 'cables' in S:
        f = ease(seg(t, S['cables'], S['cables'] + 1.6)); cut = ease(seg(t, brk, brk + .25)); cr.set_line_width(7); cr.set_source_rgb(*mix(RED, GREY, cut)); cr.move_to(X(550), y + 17); cr.line_to(X(550 - (550 - 44) * f), y + 17)
        if cut <= 0: cr.stroke()
        else: cr.new_path(); cr.move_to(X(550) + 13 * k * g, y + 17); cr.line_to(X(338) + 13 * k * g, y + 17); cr.set_source_rgb(*RED); cr.stroke(); cr.move_to(X(330) - 13 * k * g, y + 17); cr.line_to(X(44) - 13 * k * g, y + 17); cr.set_source_rgb(*GREY); cr.stroke()
        for i in range(5): u = ((t * .30 + i / 5) % 1); (cut <= 0 or u < .42) and f > .98 and (cr.arc(X(550 - 506 * u) + (13 * k * g if cut else 0), y + 17, 10, 0, 7), cr.set_source_rgb(*GOLD), cr.fill())
        put(cr, 'cables under the deck', X(310), y + 190, 60, BOLD, RED, on(t, S['cables'] + .6) * (1 - cut), 'c', sh=.9)
    if 'dark' in S: a = on(t, S['dark'], .4); put(cr, 'no light, no telephone, no radio', X(150), y + 200, 56, BOLD, GREY, a, 'c', sh=.9); put(cr, 'engine and lights still on', X(470), y + 200, 56, BOLD, GOLD, a, 'c', sh=.9)
    cr.restore(); over(cr, kv, t, lambda a, b: (a * W, b * H), H); label(cr, 'DRAWING', kv.get('lab', 'simplified, from the 1968 report'), on(t, .15))


def twins(cr, t, d, kv):
    """Both sisters from the side, one under the other, and the same ballast tank in both. t, m = when each crack shows, tank = the words."""
    ground(cr); grid(cr); cr.save(); zoomed(cr, t, d, .04); x, L = 130, 1660; k = L / 602; a_, b_ = 276, 337
    for key, y, nm, c in (('t', 350, 'Townsend', GOLD), ('m', 780, 'Morrell', BLUE)):
        t0 = fl(kv, key, 99); side(cr, x, y, L, c); f = ease(seg(t, t0, t0 + .6)); cr.rectangle(x + a_ * k, y + 52, (b_ - a_) * k, 56); cr.set_source_rgba(*NIGHT, .85 * f); cr.fill_preserve(); cr.set_line_width(6); cr.set_source_rgba(*WHITE, f); cr.stroke(); put(cr, 'tank 4', x + (a_ + b_) / 2 * k, y + 168, 50, BOLD, WHITE, f, 'c'); crackline(cr, [(x + b_ * k, y + 52), (x + b_ * k - 8, y + 66), (x + b_ * k + 7, y + 82), (x + b_ * k - 6, y + 96), (x + b_ * k, y + 110)], ease(seg(t, t0 + .5, t0 + 1.1)), RED, 11); ring(cr, x + b_ * k, y + 80, 58, 58, ease(seg(t, t0 + .9, t0 + 1.4)))
        w = wid(cr, nm, 50) + 44; rrect(cr, x + 300, y - 150, w, 62, 31); cr.set_source_rgb(*c); cr.fill(); put(cr, nm, x + 322, y - 103, 50, BOLD, INK); put(cr, {'t': 'found in December 1966', 'm': 'found in February 1966'}[key], x + 322 + w, y - 103, 50, MED, WHITE, f)
    cr.restore(); label(cr, 'DRAWING', 'the same tank in both ships, place approximate', on(t, .15))


def crackline(cr, P, f, c, w=9):
    if f <= 0: return
    P = np.float64(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g = f * L[-1]; cr.new_path(); cr.move_to(*P[0]); [cr.line_to(*p) for p, l in zip(P[1:], L[1:]) if l < g]; cr.line_to(np.interp(g, L, P[:, 0]), np.interp(g, L, P[:, 1])); cr.set_line_join(cairo.LINE_JOIN_MITER); cr.set_line_width(w + 7); cr.set_source_rgba(*NIGHT, .9); cr.stroke_preserve(); cr.set_line_width(w); cr.set_source_rgb(*c); cr.stroke()


def deck(cr, t, d, kv):
    """Both decks from above, hatches 8 to 13, bow on the left, so the right-hand (starboard) side is at the top. m = her break, t = the sister's crack, x = one hatch apart, tank = the same tank."""
    ground(cr); grid(cr); cr.save(); zoomed(cr, t, d, .03); tt = {k: fl(kv, k, 999) for k in ('m', 't', 'x', 'nums', 'tank')}; S = 9.6; x0 = 960 - (HATCH(10) + 12 - HATCH(8) + 12) * S + 40; X = lambda f: 250 + (f - HATCH(8) + 12) * S; n0 = on(t, tt['nums'] if tt['nums'] < 900 else 0, .4)
    for key, y, nm, c in (('t', 300, 'Townsend', GOLD), ('m', 760, 'Morrell', BLUE)):
        hh = 190; cr.rectangle(-60, y - hh, W + 120, 2 * hh); cr.set_source_rgb(*mix(NIGHT, c, .26)); cr.fill(); cr.set_line_width(5); cr.set_source_rgb(*c); [(cr.move_to(-60, q), cr.line_to(W + 60, q), cr.stroke()) for q in (y - hh, y + hh)]; cr.set_source_rgba(*c, .30)
        for q in np.arange(-40, W + 60, 23): [(cr.arc(q, y + r, 3.2, 0, 7), cr.fill()) for r in (-hh + 18, hh - 18)]
        for n in range(7, 16):
            q = X(HATCH(n)); cr.rectangle(q, y - 118, 12 * S, 236); cr.set_source_rgb(*mix(NIGHT, c, .52)); cr.fill_preserve(); cr.set_line_width(4); cr.set_source_rgba(*mix(c, WHITE, .3), .9); cr.stroke(); put(cr, str(n), q + 6 * S, y + 24, 74, BOLD, WHITE, (.45 + .55 * (n in (10, 11))) * n0, 'c')
        w = wid(cr, nm, 54) + 44; rrect(cr, 60, y + hh - 84, w, 66, 33); cr.set_source_rgb(*c); cr.fill(); put(cr, nm, 82, y + hh - 34, 54, BOLD, INK)
        if key == 't': a = X(HATCH(10)); f = ease(seg(t, tt['t'], tt['t'] + .9)); crackline(cr, [(a + 4, y - 112), (a - 5, y - 126), (a + 3, y - 139), (a - 6, y - 152), (a + 1, y - 166)], f, RED, 10); f > 0 and ring(cr, a, y - 138, 74, 60, ease(seg(t, tt['t'] + .7, tt['t'] + 1.2)))
        else:
            a = X(HATCH(11)); b = X(HATCH(11) + 17); f = ease(seg(t, tt['m'], tt['m'] + 1.2)); crackline(cr, [(a - 4, y - hh), (a - 10, y - 160), (a - 2, y - 130), (a - 9, y - 90), (a - 2, y - 30), (a + 30, y + 40), (b - 14, y + 90), (b + 6, y + 130), (b - 4, y + 160), (b + 4, y + hh)], f, RED, 13); f > 0 and ring(cr, a, y - 138, 74, 60, ease(seg(t, tt['m'] + .9, tt['m'] + 1.4)))
    a = on(t, tt['x'], .4)
    if a > 0: p, q = X(HATCH(10)), X(HATCH(11)); cr.set_source_rgba(*WHITE, a); cr.set_line_width(5); cr.set_dash([12, 10]); [(cr.move_to(u, 190), cr.line_to(u, 690), cr.stroke()) for u in (p, q)]; cr.set_dash([]); cr.move_to(p, 528); cr.line_to(q, 528); cr.stroke(); w = wid(cr, 'one hatch, 24 feet', 74) + 50; rrect(cr, q + 30, 488, w, 86, 10); cr.set_source_rgba(*NIGHT, .88 * a); cr.fill(); put(cr, 'one hatch, 24 feet', q + 55, 554, 74, BOLD, WHITE, a)
    put(cr, 'right-hand side', W - 70, 98, 42, MED, GREY, on(t, .5), 'r'); cr.restore(); over(cr, kv, t, lambda a, b: (a * W, b * H), H); label(cr, 'DRAWING', 'the two decks seen from above, from the 1968 report', on(t, .15))


def bend(cr, t, d, kv):
    """A ship that the waves bend: hog@t, sag@t, loop = it goes on and on. Bending drawn much too large."""
    ground(cr); cr.save(); zoomed(cr, t, d, .03); hog, sag = fl(kv, 'hog', .3), fl(kv, 'sag', 999); loop = fl(kv, 'loop', 999); b = 46 * ease(seg(t, hog, hog + 1.1)); b += (-46 - b) * ease(seg(t, sag, sag + 1.2)); t > loop and (b := -46 * math.cos((t - loop) * 1.9)); c = COL[kv.get('c', 't')]; x0, x1, yb = 190, 1730, 470; n = 60; ys = lambda x: -b * (1 - ((x - 960) / 770) ** 2) + b * .5
    cr.new_path(); cr.move_to(-20, H + 20); [cr.line_to(x, yb + 165 - b * 1.9 * math.cos((x - 960) / 770 * math.pi) * .95) for x in range(-20, W + 30, 12)]; cr.line_to(W + 20, H + 20); cr.close_path(); cr.set_source_rgb(*mix(SEA, BLUE, .24)); cr.fill()
    top = [(x, yb + ys(x)) for x in np.linspace(x0, x1, n)]; bot = [(x, yb + 104 + ys(x)) for x in np.linspace(x1 - 50, x0 + 8, n)]; poly(cr, top + bot); cr.set_source_rgb(*mix(c, NIGHT, .2)); cr.fill()
    st = abs(b) / 46; col = RED
    for s_, yy in ((1, 6), (-1, 96)): q = b * s_ > 0; cr.set_line_width(13); cr.set_source_rgba(*(RED if q else BLUE), .95 * st); cr.new_path(); [cr.line_to(x, yb + yy + ys(x)) for x in np.linspace(620, 1300, 30)]; cr.stroke()
    for i in range(18): x = 430 + i * 62; cr.save(); cr.translate(x, yb + ys(x)); cr.rotate(math.atan(2 * b * (x - 960) / 770 ** 2)); cr.rectangle(-16, -13, 32, 13); cr.set_source_rgb(*mix(c, WHITE, .45)); cr.fill(); cr.restore()
    for x, w_, hs in ((250, 110, 70), (1560, 150, 60)): cr.save(); cr.translate(x, yb + ys(x)); cr.rotate(math.atan(2 * b * (x - 960) / 770 ** 2)); cr.rectangle(0, -hs, w_, hs); cr.set_source_rgb(*WHITE); cr.fill(); x > 900 and (cr.rectangle(40, -170, 34, 110), cr.set_source_rgb(*mix(NIGHT, c, .3)), cr.fill()); cr.restore()
    a = 1 if t <= loop else .0; put(cr, 'hogging', 960, 215, 130, BOLD, WHITE, on(t, hog + .2) * (1 - on(t, sag - .1, .3)), 'c'); put(cr, 'sagging', 960, 215, 130, BOLD, WHITE, on(t, sag + .2) * (1 - on(t, loop, .3)), 'c')
    st > .5 and t <= loop and (put(cr, 'pulled apart', 960, yb + ((-62) if b > 0 else 176) + ys(960), 56, BOLD, RED, min(1, (st - .5) * 3), 'c', sh=.9), put(cr, 'pressed together', 960, yb + (176 if b > 0 else -62) + ys(960), 50, MED, BLUE, min(1, (st - .5) * 3), 'c', sh=.9)); cr.restore(); over(cr, kv, t, lambda a, b: (a * W, b * H), H); label(cr, 'DRAWING', 'bending drawn much too large', on(t, .15))


def angle(cr, t, d, kv):
    """From above: the distance between the waves against the length of the ship, then she turns 30 degrees. w = spacing, l = her length, turn = when."""
    cr.set_source_rgb(*SEA); cr.paint(); cr.save(); zoomed(cr, t, d, .03); k = 1.9; sp = 275 * k; tw_, tl_, tu = fl(kv, 'w', .3), fl(kv, 'l', 999), fl(kv, 'turn', 999); off = (t * 26) % sp
    for i in range(-2, 7):
        x = i * sp - off + 120; g = cairo.LinearGradient(x - 130, 0, x + 60, 0); g.add_color_stop_rgba(0, *BLUE, 0); g.add_color_stop_rgba(.72, *BLUE, .34); g.add_color_stop_rgba(.80, *WHITE, .65); g.add_color_stop_rgba(1, *BLUE, 0); cr.rectangle(x - 130, -60, 190, H + 120); cr.set_source(g); cr.fill()
    a = on(t, tw_, .4); x = 2 * sp - off + 142; cr.set_source_rgba(*WHITE, a); cr.set_line_width(6); cr.move_to(x - sp, 150); cr.line_to(x, 150); cr.stroke(); [(cr.move_to(q, 126), cr.line_to(q, 174), cr.stroke()) for q in (x - sp, x)]; put(cr, '250 to 300 feet', x - sp / 2, 112, 68, BOLD, WHITE, a, 'c', sh=.9)
    to = fl(kv, 'to', 30); g = ease(seg(t, tu, tu + (1.6 if to < 60 else 3.0))); L = 602 * k; cr.translate(960, 590); cr.rotate(math.radians(180 - to * g)); c = COL[kv.get('c', 't')]; cr.set_source_rgba(0, 0, 0, .3); cr.rectangle(-L / 2, -48, L, 112); cr.fill(); cr.new_path(); cr.move_to(-L / 2, -50); cr.line_to(L / 2 - 90, -55); cr.curve_to(L / 2 - 20, -50, L / 2, -16, L / 2, 0); cr.curve_to(L / 2, 16, L / 2 - 20, 50, L / 2 - 90, 55); cr.line_to(-L / 2, 50); cr.close_path(); cr.set_source_rgb(*mix(c, NIGHT, .25)); cr.fill()
    for i in range(18): cr.rectangle(L / 2 - (HATCH(i + 1) + 12) * k, -34, 12 * k, 68); cr.set_source_rgb(*mix(c, WHITE, .4)); cr.fill()
    cr.set_source_rgb(*WHITE); cr.rectangle(L / 2 - 62 * k, -36, 40 * k, 72); cr.fill(); cr.rectangle(-L / 2 + 12 * k, -40, 62 * k, 80); cr.fill()
    b = on(t, tl_, .4); cr.set_line_width(6); cr.set_source_rgba(*c, b); cr.move_to(-L / 2, -92); cr.line_to(L / 2, -92); cr.stroke(); [(cr.move_to(q, -114), cr.line_to(q, -70), cr.stroke()) for q in (-L / 2, L / 2)]; cr.restore(); put(cr, '600 feet', 960, 800, 92, BOLD, c, b * (1 - on(t, tu, .3)), 'c', sh=.9); to < 60 and put(cr, 'about 30 degrees', 1420, 930, 84, BOLD, WHITE, on(t, tu + .8), 'c', sh=.95)
    for i, q in enumerate(kv.get('words', '').split('|') if kv.get('words') else ()): s, _, w0 = q.partition('@'); put(cr, s, 130, 330 + i * 118, 104, BOLD, RED, on(t, float(w0), .25), sh=.95)
    label(cr, 'DRAWING', 'seen from above, to scale', on(t, .15))


# ---------------------------------------------------------------- guesses, lists, numbers
def guess(cr, t, d, kv):
    """i = Word^small line@t|..., over a darkened duo; ck = when each one is ticked; ask, foot."""
    if 'file' in kv: im, _, _ = cam(picture(kv['file']), t, d, (1.06, 1.14), (.5,), (.5,)); blit(cr, cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), 7), alpha=.34))
    else: ground(cr); grid(cr)
    I = [q.rpartition('@') for q in kv['i'].split('|')]; C = [float(v) for v in kv.get('ck', '').split(',')] if kv.get('ck') else []; n = len(I); w = (W - 200 - (n - 1) * 40) / n; cr.save(); zoomed(cr, t, d, .02); 'ask' in kv and (lambda q: put(cr, q[0], W / 2, 220, 92, BOLD, WHITE, on(t, float(q[2] or .2)), 'c', sh=.9))(kv['ask'].partition('@'))
    for i, (s, _, w0) in enumerate(I):
        q_ = on(t, .5 + i * .18, .3) * (1 - on(t, float(w0), .2)) if float(w0) > 1 else 0; x = 100 + i * (w + 40); y = 320
        if q_ > 0: rrect(cr, x, y, w, 430, 18); cr.set_source_rgba(*NIGHT, .7 * q_); cr.fill_preserve(); cr.set_line_width(3); cr.set_source_rgba(*GREY, .7 * q_); cr.stroke(); put(cr, '?', x + w / 2, y + 290 + 6 * math.sin(t * 2.4 + i), 210, BOLD, GREY, q_, 'c')
        e = out(seg(t, float(w0), float(w0) + .45)); hit = i < len(C) and t > C[i]; c = (BLUE, GOLD, hexc('#C9D4DC'), RED)[i]
        if e <= 0: continue
        cr.save(); cr.translate(0, 60 * (1 - e)); rrect(cr, x, y, w, 430, 18); cr.set_source_rgba(*NIGHT, .82 * e); cr.fill_preserve(); cr.set_line_width(7 if hit else 3); cr.set_source_rgba(*c, e); cr.stroke(); L = s.split('^'); sz = min(128, (w - 50) / max(1, wid(cr, L[0], 100)) * 100); put(cr, L[0], x + w / 2, y + 190, sz, BOLD, c, e, 'c'); [put(cr, l, x + w / 2, y + 268 + j * 54, min(46, (w - 40) / max(1, wid(cr, l, 46, MED)) * 46), MED, WHITE, e, 'c') for j, l in enumerate(L[1:])]
        if i < len(C): f = ease(seg(t, C[i], C[i] + .35)); cr.set_line_width(20); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_source_rgba(*WHITE, min(1, f * 3)); cr.move_to(x + w / 2 - 50, y + 366); f > 0 and (cr.line_to(x + w / 2 - 50 + 36 * min(1, f * 2.5), y + 366 + 36 * min(1, f * 2.5)), f > .4 and cr.line_to(x + w / 2 - 14 + 72 * (f - .4) / .6, y + 402 - 86 * (f - .4) / .6), cr.stroke()); cr.new_path()
        cr.restore()
    'foot' in kv and (lambda q: put(cr, q[0], W / 2, 890, 66, BOLD, GOLD, on(t, float(q[2] or 1)), 'c', sh=.9))(kv['foot'].partition('@')); cr.restore(); k, _, l = kv.get('lab', 'YOUR GUESS^').partition('^'); label(cr, k, l, on(t, .15))


def therm(cr, t, d, kv):
    """Thermometer: fifty degrees, the air, the lake. s = snap point, air, lake = when."""
    ground(cr); cr.save(); zoomed(cr, t, d, .03); y = lambda f: 840 - (f - 20) * 13.8; x = 620; v = 72 + (33 - 72) * ease(seg(t, fl(kv, 'air', 99) - .9, fl(kv, 'air', 99) + .2)); s = on(t, fl(kv, 's', .3), .5)
    cr.rectangle(x + 90, y(50), 1130, y(20) - y(50)); cr.set_source_rgba(*BLUE, .17 * s); cr.fill(); cr.rectangle(x + 90, y(76), 1130, y(50) - y(76)); cr.set_source_rgba(*GOLD, .13 * s); cr.fill(); cr.set_line_width(8); cr.set_source_rgba(*WHITE, s); cr.move_to(x - 70, y(50)); cr.line_to(x + 1220, y(50)); cr.stroke(); put(cr, 'bends', x + 140, y(66), 104, BOLD, GOLD, s); put(cr, 'snaps', x + 140, y(25), 104, BOLD, BLUE, s); put(cr, '50°F', x + 1200, y(50) - 26, 120, BOLD, WHITE, s, 'r')
    rrect(cr, x - 44, y(78), 88, y(18) - y(78), 44); cr.set_source_rgb(*WHITE); cr.fill(); cr.arc(x, 900, 70, 0, 7); cr.fill(); cr.arc(x, 900, 54, 0, 7); cr.set_source_rgb(*RED); cr.fill(); cr.rectangle(x - 22, y(v), 44, 900 - y(v)); cr.fill(); cr.set_source_rgb(*WHITE)
    for f in range(20, 80, 5): cr.set_line_width(5 if f % 10 == 0 else 3); cr.move_to(x - 62, y(f)); cr.line_to(x - (110 if f % 10 == 0 else 88), y(f)); cr.stroke(); f % 10 == 0 and put(cr, str(f), x - 126, y(f) + 20, 56, MED, GREY, 1, 'r')
    for key, a_, b_, n, q in (('air', 32.4, 33.6, 'the air that night: 33', 900), ('lake', 44, 47, 'the lake: 44 to 47', 900)):
        a = on(t, fl(kv, key, 99), .35); cr.rectangle(x + 90, y(b_), 300, y(a_) - y(b_)); cr.set_source_rgba(*WHITE, .9 * a); cr.fill(); put(cr, n, x + 420, y((a_ + b_) / 2) + 22, 72, BOLD, WHITE, a)
    cr.restore(); label(cr, 'FROM THE REPORT', 'laboratory test of the Morrell\'s steel, March 1967', on(t, .15))


def steel(cr, t, d, kv):
    """Sixty years of wear: the plate in 1906 and in 1967, to scale. b = the second one, p = less than two percent."""
    ground(cr); grid(cr); cr.save(); zoomed(cr, t, d, .03); tb, tp = fl(kv, 'b', 1.5), fl(kv, 'p', 3)
    for x, n, v, t0, c in ((180, '1906', .980, .1, STEEL), (1040, '1967', .965, tb, BLUE)): e = out(seg(t, t0, t0 + .6)); hh = 420 * v / .98; cr.rectangle(x, 300 + 420 - hh * e, 700, hh * e); g = cairo.LinearGradient(x, 300, x + 700, 720); g.add_color_stop_rgb(0, *mix(c, WHITE, .35)); g.add_color_stop_rgb(1, *mix(c, NIGHT, .25)); cr.set_source(g); cr.fill(); put(cr, n, x + 350, 830, 110, BOLD, WHITE, on(t, t0), 'c'); put(cr, '%.2f inch' % v if v > .97 else '0.965 inch', x + 350, 530, 92, BOLD, INK, on(t, t0 + .3), 'c')
    a = on(t, tp, .3); cr.set_source_rgba(*RED, a); cr.rectangle(1040, 300, 700, 420 * .015 / .98); cr.fill(); put(cr, 'lost: less than 2%', 1390, 262, 84, BOLD, RED, a, 'c', sh=.9); cr.restore(); label(cr, 'TO SCALE', 'thickness of the plate, from the 1968 report', on(t, .15))


def fleet(cr, t, d, kv):
    """Sixteen old freighters, two need repairs."""
    ground(cr); grid(cr); cr.save(); zoomed(cr, t, d, .03); bad = fl(kv, 'bad', 99)
    for i in range(16): x, y = 110 + (i % 4) * 440, 330 + (i // 4) * 175; t0 = fl(kv, 's', .2) + i * .07; e = out(seg(t, t0, t0 + .4)); hit = i in (5, 14) and t > bad; e > 0 and side(cr, x, y + 30 * (1 - e), 380, RED if hit else STEEL, a=e * (1 if hit or t < bad else .45))
    cr.restore(); over(cr, kv, t, lambda a, b: (a * W, b * H), H); label(cr, 'FROM THE REPORT', 'the Coast Guard\'s examination, 1967', on(t, .15))


def bars(cr, t, d, kv):
    """i = label,number,text,colour@t|...; horizontal bars"""
    ground(cr); grid(cr); cr.save(); zoomed(cr, t, d, .03); I = kv['i'].split('|'); mx = max(float(q.split(',')[1]) for q in I); n = len(I); dy = 760 / n
    for k, q in enumerate(I): p, _, w0 = q.rpartition('@'); l, v, s, c = p.split(','); f = ease(seg(t, float(w0), float(w0) + .9)); y = 170 + k * dy; put(cr, l, 150, y + 40, 58, MED, WHITE, on(t, float(w0) - .2)); w = 1080 * float(v) / mx * f; hh = min(120, dy * .44); cr.rectangle(150, y + 66, w, hh); cr.set_source_rgb(*COL[c]); cr.fill(); put(cr, s, 150 + w + 30, y + 66 + hh * .8, 104, BOLD, COL[c], on(t, float(w0) + .3))
    cr.restore(); k, _, l = kv.get('lab', 'FROM THE REPORT^').partition('^'); label(cr, k, l, on(t, .15))


def qr(cr, x0, y0, s, a=1.0):
    import segno
    m = [[bool(c) for c in row] for row in segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m').matrix]; n = len(m); c = s / (n + 6); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, s, s); cr.fill(); cr.set_source_rgba(*INK, a); [cr.rectangle(x0 + (j + 3) * c, y0 + (i + 3) * c, c + .4, c + .4) for i, row in enumerate(m) for j, v in enumerate(row) if v]; cr.fill()


def atlas(cr, t, d, kv):
    """Our real wall map, a finger's way across it, then the code. way = x/y,...@a-b; qr = when."""
    im = load('video-22/atlas/map.jpg'); ih, iw = im.shape[:2]; K = [(tuple(float(v) for v in q.partition('@')[0].split(',')), float(q.partition('@')[2] or 0)) for q in kv['cam'].split('|')]; v = K[0][0]
    for (a, ta), (b, tb) in zip(K, K[1:]): g = ease(seg(t, tb - 1.5, tb)); v = tuple(p + (q - p) * g for p, q in zip(v, b))
    s = W / (v[2] * iw) * (1 + .02 * t / max(d, 1)); M = np.float64([[s, 0, W / 2 - v[0] * iw * s], [0, s, H / 2 - v[1] * ih * s]]); blit(cr, cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(20, 34, 48)))
    p, _, w = kv['way'].partition('@'); t0, t1 = rng(w); S = curve([tuple(float(u) for u in q.split('/')) for q in p.split(',')]); S = np.c_[S[:, 0] * iw * s + M[0, 2], S[:, 1] * ih * s + M[1, 2]]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(S, axis=0).T))]; f = ease(seg(t, t0, t1)) * L[-1]
    if f > 0: m = L <= f; cr.new_path(); [cr.line_to(*q) for q in S[m]]; X = np.interp(f, L, S[:, 0]), np.interp(f, L, S[:, 1]); cr.line_to(*X); cr.set_line_width(13); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_source_rgba(*RED, .92); cr.stroke(); cr.arc(*X, 22, 0, 7); cr.fill(); cr.arc(*X, 9, 0, 7); cr.set_source_rgb(*WHITE); cr.fill(); ring(cr, *S[-1], 62, 62, ease(seg(t, t1, t1 + .6)))
    e = out(seg(t, fl(kv, 'qr', 6), fl(kv, 'qr', 6) + .6))
    if e > 0: cr.save(); cr.translate(0, 620 * (1 - e)); rrect(cr, 690, 560, 1150, 440, 18); cr.set_source_rgba(*NIGHT, .94); cr.fill(); qr(cr, 718, 586, 388); put(cr, 'Great Lakes', 1146, 682, 84); put(cr, 'Shipwreck Atlas', 1146, 772, 84); put(cr, 'the wall map and the book', 1146, 850, 50, MED, GREY); put(cr, 'linked under this video', 1146, 920, 50, BOLD, GOLD); cr.restore()
    label(cr, 'OUR ATLAS', 'the wall map', on(t, .15))


NAMES = {}


def card(cr, t, d, kv):
    """Between the parts: the two halves close in, the clock in the middle, the name of the part."""
    n = int(kv['n']); L, R, tm = {2: ('010', '009', '7:05'), 3: ('020', '021', '12:00'), 4: ('001', '028', '20:28'), 5: ('033', '023', '24:55'), 6: ('040', '043', '12:15'), 7: ('053', '047', '9:00'), 8: ('055', '058', '9:00'), 9: ('057', '059', '9:00'), 10: ('056', '066', '9:00'), 11: ('034', '068', '17:00'), 12: ('071', '072', '12:00')}[n]
    if not NAMES: NAMES.update({i + 1: s['title'] for i, s in enumerate(json.load(open(os.path.join(V23, 'voiceover-sections.json'), encoding='utf8'))['sections'])})
    hw = W // 2; e = out(seg(t, 0, .55))
    for f, x, s_ in ((L, 0, -1), (R, hw, 1)): im, _, _ = cam(picture(f), t, max(d, 1), (1.1, 1.18), (FOC.get(f, (.5, .5))[0],), (.5,), hw, H); blit(cr, cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), 4), alpha=.40), x + s_ * 120 * (1 - e), 0)
    cr.rectangle(hw - 3, 0, 6, H); cr.set_source_rgba(*WHITE, .25); cr.fill(); sz = min(190, 1560 / max(1, wid(cr, NAMES[n], 100)) * 100); a = on(t, .15, .35); w = put(cr, NAMES[n], W / 2, 600, sz, BOLD, WHITE, a, 'c', sh=.95); q = ease(seg(t, .25, .9)); cr.rectangle(W / 2 - w / 2 * q, 660, w / 2 * q, 10); cr.set_source_rgba(*BLUE, a); cr.fill(); cr.rectangle(W / 2, 660, w / 2 * q, 10); cr.set_source_rgba(*GOLD, a); cr.fill()


def end(cr, t, d, kv):
    """The last twenty seconds: two places for the next films."""
    im, _, _ = cam(picture('073'), t, d, (1.05, 1.16), (.5,), (.5,)); blit(cr, cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), 3), alpha=.45)); a = on(t, .1); put(cr, 'Watch next', 110, 168, 116, BOLD, WHITE, a, sh=.9)
    for x, n, c in ((110, kv.get('n1', ''), BLUE), (850, kv.get('n2', ''), GOLD)): cr.set_source_rgba(*c, a); cr.rectangle(x - 8, 224, 706, 404); cr.fill(); cr.set_source_rgba(*NIGHT, a); cr.rectangle(x, 232, 690, 388); cr.fill(); [put(cr, l, x, 698 + i * 58, 48, BOLD if i == 0 else MED, WHITE, a, sh=.8) for i, l in enumerate(n.split('^'))]
    qr(cr, 1600, 232, 230, a); put(cr, 'The Atlas', 1600, 526, 50, BOLD, WHITE, a, sh=.8); put(cr, 'link under', 1600, 580, 38, MED, WHITE, a); put(cr, 'this video', 1600, 624, 38, MED, WHITE, a); label(cr, 'ILLUSTRATION', '', on(t, .15))


SHOTS = dict(pic=pic, duo=duo, quote=quote, page=page, map=map_, ship=ship, deck=deck, twins=twins, bend=bend, angle=angle, guess=guess, therm=therm, steel=steel, fleet=fleet, bars=bars, atlas=atlas, card=card, end=end)


def render_spec(desc, gid=None):
    kind, kv = spec(desc); fn = SHOTS[kind]
    def go(cr, t, d): cr.new_path(); cr.save(); fn(cr, t, d, kv); cr.restore()
    return go


def frame(desc, t, d):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); render_spec(desc)(cr, t, d); a, _ = pixels(cr); return cv2.cvtColor(a, cv2.COLOR_BGRA2RGB)


_DESC = {}


def fx(g):
    """Quiet sounds for a shot: [(seconds, kind)]."""
    kind, kv = spec(_DESC[g['gid']]); d = g['dur_final']; ev = []; W_ = lambda k: [rng(re.sub(r'@.*', '', q.split('@')[1]))[0] for q in kv.get(k, '').replace('||', '|').split('|') if '@' in q]
    if kind in ('page', 'atlas'): ev += [(.05, 'paper')]
    if kind == 'card': ev += [(.05, 'knock')]
    if 'tm' in kv: ev += [(b - .9 + i * .12, 'tick') for b in [float(q.partition('@')[2] or 0) for q in kv['tm'].split('|')[1:]] for i in range(7)] or [(.5 + i, 'tick') for i in range(int(min(d, 4)))]
    if 'line' in kv: ev += [(rng(kv['line'])[0], 'click'), (fl(kv, 'dead', 999), 'click')]
    if kind == 'guess': ev += [(float(q.rpartition('@')[2]), 'tick') for q in kv['i'].split('|')] + [(float(v), 'pencil') for v in kv.get('ck', '').split(',') if v]
    if kind in ('deck', 'twins', 'steel', 'therm'): ev += [(fl(kv, k, 999), 'knock') for k in ('m', 't', 'b')] + [(fl(kv, k, 999), 'tick') for k in ('x', 'p', 'air', 'lake', 's')]
    if kind == 'ship': ev += [(float(q.partition('@')[2]), 'creak' if q.startswith('break') else 'tick') for q in kv.get('show', '').split('|') if q]
    if kind == 'bend': ev += [(fl(kv, k, 999), 'creak') for k in ('hog', 'sag', 'loop')]
    ev += [(q, 'pencil') for k in ('hl', 'ring') for q in W_(k)] + [(q, 'tick') for q in W_('cap')]
    for q in kv.get('snd', '').split('|') if kv.get('snd') else (): s, _, w = q.partition('@'); w = float(w or .2); ev += [(w, 'horn:1.2:q' if s == 'horn' else s)]
    return [(max(0, t), k) for t, k in ev if -.5 <= t < d - .05]


def _build():
    a = os.path.join(V23, 'voice', 'word-timings.json'); p = os.path.join(os.environ.get('BUILD_DIR', os.path.join(V23, 'build')), 'timeline.json')
    if not (os.path.exists(a) and os.path.exists(p)): return
    al, tl = json.load(open(a)), json.load(open(p))
    for s in tl['shots']:
        if s.get('kind') == 'G': d = sync(s['desc'], s, tl, al); _DESC[s['gid']] = d; G[s['gid']] = render_spec(d, s['gid'])


_build()
