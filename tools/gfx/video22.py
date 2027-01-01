"""Video 22 graphics: "the evidence table".

A Ship Carrying New Cars Sank in Lake Michigan. Then Came the Trial. Everything real (photos of 1924 and 1925, letters, charts, blueprints, the stick, the strip of
steel) is a scan of the court file in the National Archives and lies on a dark oak table. What witnesses told is a chalk sketch, like a courtroom artist's (the owner's
pictures). The wreck today is a painting. Words stand on manila tags like the real one that hangs on Exhibit 11. Blue = the insurers, rust = the owners.
Kinds (spec "kind; key=value; ..."; ~word_word = the moment these words are spoken):
  pic    a full picture with a slow camera: file (NNN = the owner's picture, negNN or a name = video-22/real), z, fx, fy; ring, tag, q
  sheet  a paper, chart or blueprint on the table: file, cam = x,y,width@t|..., hl = marker, ring, way = a line, labs, tag, q
  prints several prints or papers that land on the table
  say, vote, wheel, ruler, lean, bars, cars, sides, atlas, card, end
"""
import os, json, math, functools, re
import numpy as np
import cairo
import cv2
from video21_base import ease, out, seg, on, mix, spec, fl, font, tw, text, wrap, rrect, poly, pixels, blit, hexc, load, sync

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V22 = os.path.join(ROOT, 'video-22')
W, H, FPS = 1920, 1080, 30
G = {}
cv2.setNumThreads(1)
INK = hexc('#211B16'); CREAM = hexc('#F7F0DF'); MANILA = hexc('#E9CF9C'); PAPER = hexc('#D9D1C2'); BLUE = hexc('#2C5F8E'); RUST = hexc('#B0472B'); RED = hexc('#B3261E'); GREEN = hexc('#2F7D4F'); GREY = hexc('#6E665C'); STEEL = hexc('#56707A'); YEL = hexc('#FFE14A')
BOLD, MED, ELITE, GOUDY, GITAL = 'Alegreya20 Bold', 'Alegreya20 Medium', 'Elite19', 'Sorts Mill Goudy', 'Caslon20 Italic'


def put(cr, s, x, y, size, fam=BOLD, c=CREAM, a=1.0, al='l', ls=0, sh=0.0):
    if a <= 0 or not s: return 0
    s = s.replace("'", '’'); font(cr, fam, size); w = tw(cr, s, ls); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]
    for dx, dy, k in ((0, size * .04 + 1, .6), (size * .03, size * .06, .35)) if sh else (): cr.set_source_rgba(.04, .03, .02, sh * k * a); text(cr, s, x0 + dx, y + dy, ls)
    cr.set_source_rgba(*c, a); text(cr, s, x0, y, ls); return w


def wid(cr, s, size, fam=BOLD, ls=0): font(cr, fam, size); return tw(cr, s.replace("'", '’'), ls)


def rng(s):
    m = re.match(r'^\s*(-?[\d.]+)-(-?[\d.]+)\s*$', s); return [float(m[1]), float(m[2])] if m else [float(s), float(s) + .01]


def path_of(f): return 'video-22/images/%s.jpg' % f if re.fullmatch(r'\d{3}[a-z]?', f) else f if '/' in f else 'video-22/real/%s.jpg' % f


@functools.lru_cache(10)
def picture(f):
    p = path_of(f)
    if os.path.exists(os.path.join(ROOT, p)): return load(p)
    im = np.full((768, 1376, 3), (205, 198, 184), np.uint8); cv2.putText(im, 'picture ' + f + ' comes', (360, 400), 0, 1.6, (90, 80, 70), 3); return im


@functools.lru_cache(40)
def pyr(f, k):
    if k == 0: return picture(f)
    return cv2.resize(pyr(f, k - 1), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)


@functools.lru_cache(1)
def table_():
    """The bare oak of the owner's picture 007, made into a whole table top with lamp light."""
    im = picture('007'); h, w = im.shape[:2]; q = im[int(h * .075):int(h * .49), int(w * .54):int(w * .985)]; q = np.vstack([q, q[::-1]]); q = cv2.resize(q, (2200, 1240), interpolation=cv2.INTER_CUBIC).astype(np.float32); q = q / max(1, q.mean()) * 62
    low = cv2.GaussianBlur(q, (0, 0), 140); q = q - low + np.float32((78, 52, 32)); y, x = np.mgrid[0:1240, 0:2200].astype(np.float32); g = np.exp(-(((x - 700) / 1150) ** 2 + ((y - 360) / 820) ** 2)); q = q * (.55 + .95 * g[..., None]); return np.clip(q, 0, 255).astype(np.uint8)


def table(t, dx=0.0):
    M = np.float32([[1, 0, -140 + 7 * math.sin(t * .11) + dx], [0, 1, -80 + 5 * math.cos(t * .13)]]); return cv2.warpAffine(table_(), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def lay(bg, f, M, shadow=True):
    """Puts a picture on a frame with a 2x3 matrix from picture to screen, with its shadow."""
    im = picture(f); s = math.hypot(M[0, 0], M[1, 0]); k = 0
    while s < .5 and k < 4: k += 1; s *= 2
    src = pyr(f, k); ih, iw = im.shape[:2]; Mk = M.copy(); Mk[:, 0] *= iw / src.shape[1]; Mk[:, 1] *= ih / src.shape[0]
    if shadow:
        P = np.float32([[0, 0, 1], [iw, 0, 1], [iw, ih, 1], [0, ih, 1]]) @ M.T; m = np.zeros((H // 4, W // 4), np.uint8); cv2.fillConvexPoly(m, np.int32((P + (14, 20)) / 4), 255); m = cv2.GaussianBlur(m, (0, 0), 6); bg = cv2.multiply(bg, cv2.cvtColor(cv2.resize(255 - (m * .62).astype(np.uint8), (W, H)), cv2.COLOR_GRAY2RGB), scale=1 / 255)
    return cv2.warpAffine(src, Mk, (W, H), dst=bg, flags=cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_TRANSPARENT)


# ---------------------------------------------------------------- words on tags, strips and labels
def label(cr, kind, line='', a=1.0):
    """Every frame says what it is."""
    if a <= 0 or not kind: return
    cr.save(); cr.identity_matrix(); x, y = 46, H - 70; font(cr, BOLD, 23); kw = tw(cr, kind, 1.4); font(cr, MED, 25); lw = tw(cr, line.replace("'", '’')) if line else 0
    rrect(cr, x, y, kw + 30 + (lw + 24 if line else 0), 42, 4); cr.set_source_rgba(.09, .07, .05, .74 * a); cr.fill(); put(cr, kind, x + 15, y + 29, 23, BOLD, MANILA, a, ls=1.4); line and put(cr, line, x + kw + 32, y + 29, 25, MED, CREAM, a); cr.restore()


def mtag(cr, s, x, y, size, t, t0, rot=-.018, c=INK, string=True, t1=99):
    """A manila tag like the one on Exhibit 11: 'big line^small line^...'; x, y = its left middle. It swings in."""
    a = on(t, t0, .22) * (1 - on(t, t1, .35)); e = out(seg(t, t0, t0 + .5))
    if a <= 0: return
    L = s.split('^'); big = size; small = size * .50; ws = [wid(cr, l, big if i == 0 else small, BOLD if i == 0 else MED) for i, l in enumerate(L)]; w = max(ws) + 150; h = big * 1.02 + (len(L) - 1) * small * 1.24 + 44
    cr.save(); cr.translate(x, y); cr.rotate(rot + (1 - e) * .10); cr.translate(-30 * (1 - e), 0); k = min(46, h * .3)
    def shape(dx=0, dy=0): poly(cr, [(k + dx, -h / 2 + dy), (w + dx, -h / 2 + dy), (w + dx, h / 2 + dy), (k + dx, h / 2 + dy), (dx, h / 2 - k + dy), (dx, -h / 2 + k + dy)])
    for q in (16, 10, 5): shape(q * .5, q); cr.set_source_rgba(0, 0, 0, .14 * a); cr.fill()
    shape(); g = cairo.LinearGradient(0, -h / 2, w, h / 2); g.add_color_stop_rgba(0, .955, .865, .69, a); g.add_color_stop_rgba(1, .885, .775, .57, a); cr.set_source(g); cr.fill()
    cr.arc(48, 0, 19, 0, 7); cr.set_source_rgba(.72, .25, .18, a); cr.fill(); cr.arc(48, 0, 8, 0, 7); cr.set_source_rgba(.13, .09, .06, a); cr.fill()
    if string: cr.set_line_width(3.5); cr.set_source_rgba(.93, .90, .82, a); cr.move_to(48, 0); cr.curve_to(10, -12, -40, 26, -92, -14); cr.stroke(); cr.move_to(48, 0); cr.curve_to(6, 18, -30, -8, -84, 30); cr.stroke()
    yy = -h / 2 + 22 + big * .78
    for i, l in enumerate(L): put(cr, l, 92, yy, big if i == 0 else small, BOLD if i == 0 else MED, c if i == 0 else INK, a); yy += small * 1.26 + (big * .10 if i == 0 else 0)
    cr.restore()


POS = {'bl': (130, 880), 'br': (1130, 880), 'tl': (130, 170), 'tr': (1130, 170), 'l': (130, 540), 'r': (1130, 540), 'bc': (560, 890), 'tc': (560, 160)}


def typed(cr, s, x, y, size, t, t0, c=INK, a=1.0, al='l', cps=34):
    """Typewriter: the letters come one after another."""
    s = s.replace("'", '’'); n = int(max(0, (t - t0) * cps)); font(cr, ELITE, size); w = tw(cr, s); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]
    if n > 0: cr.set_source_rgba(*c, a); text(cr, s[:n], x0, y)
    return w


def strip(cr, kv, t):
    """q = line@t|line@t: words from the court file, typed on a strip of paper at the bottom (qy) ; who = whose words; side = i or o (colour)."""
    Q = [q.rpartition('@') for q in kv['q'].split('|')]; t0 = float(Q[0][2]); a = on(t, t0 - .35, .35) * (1 - on(t, fl(kv, 'qe', 99), .35))
    if a <= 0: return
    sz = fl(kv, 'qz', 58); wd = [wid(cr, l, sz, ELITE) for l, _, _ in Q]; w = max(wd + [wid(cr, kv.get('who', ''), 34, MED)]) + 110; h = len(Q) * sz * 1.32 + 52 + (46 if kv.get('who') else 0); x = fl(kv, 'qx', (W - w) / 2); y = fl(kv, 'qy', H - 96 - h) + 34 * (1 - a)
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.rotate(fl(kv, 'qr', -.006)); cr.translate(-w / 2, -h / 2)
    for q in (18, 11, 5): cr.rectangle(q * .4, q, w, h); cr.set_source_rgba(0, 0, 0, .15 * a); cr.fill()
    cr.rectangle(0, 0, w, h); cr.set_source_rgba(*CREAM, a); cr.fill(); cr.rectangle(0, 0, 12, h); cr.set_source_rgba(*{'i': BLUE, 'o': RUST}.get(kv.get('side'), GREY), a); cr.fill()
    for i, (l, _, w0) in enumerate(Q): typed(cr, l, 56, 30 + sz * .86 + i * sz * 1.32, sz, t, float(w0), INK, a, cps=fl(kv, 'cps', 34))
    kv.get('who') and put(cr, kv['who'], 56, h - 24, 34, MED, GREY, a); cr.restore()


def chalk_ring(cr, x, y, rx, ry, f, c=RED, w=9, a=.92):
    if f <= 0: return
    cr.save(); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(w); cr.set_source_rgba(*c, a); n = 60; m = max(2, int((n + 4) * f)); cr.new_path()
    for i in range(m): u = -2.3 + i / n * 2 * math.pi; k = 1 + .035 * math.sin(u * 3.1) + .0012 * i; X, Y = x + math.cos(u) * rx * k, y + math.sin(u) * ry * k; cr.line_to(X, Y) if i else cr.move_to(X, Y)
    cr.stroke(); cr.restore()


def over(cr, kv, t, d, P, S):
    """Things on a picture or a paper: marker, rings, a way, labels, tags, the typed strip."""
    for q in kv.get('hl', '').split('|') if kv.get('hl') else ():
        p, _, w = q.partition('@'); x, y, w_, h_ = [float(v) for v in p.split(',')]; f = ease(seg(t, float(w), float(w) + .7))
        if f > 0: (x0, y0), (x1, y1) = P(x, y), P(x + w_, y + h_); cr.save(); cr.set_operator(cairo.OPERATOR_MULTIPLY); cr.set_source_rgba(1, .86, .25, .86); cr.rectangle(x0, y0, (x1 - x0) * f, y1 - y0); cr.fill(); cr.restore()
    for q in kv.get('ring', '').split('|') if kv.get('ring') else (): p, _, w = q.partition('@'); w0, w1 = rng(w) if re.match(r'^[\d.]+-', w) else (float(w), 99); v = [float(u) for u in p.split(',')]; x, y = P(v[0], v[1]); t < w1 and chalk_ring(cr, x, y, v[2] * S, (v[3] if len(v) > 3 else v[2]) * S, ease(seg(t, w0, w0 + .6)))
    if 'way' in kv:
        for one in kv['way'].split('||'):
            p, _, w = one.partition('@'); w, _, c = w.partition('@'); t0, t1 = rng(w); Q = np.array([P(*[float(u) for u in q.split('/')]) for q in p.split(',')]); f = ease(seg(t, t0, t1)); L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; g = f * L[-1]
            if f <= 0: continue
            K = [tuple(Q[0])] + [tuple(Q[i]) for i in range(1, len(Q)) if L[i] < g]; i = min(len(Q) - 2, max(0, int(np.searchsorted(L, g)) - 1)); u = (g - L[i]) / max(1e-6, L[i + 1] - L[i]); e = Q[i] + (Q[i + 1] - Q[i]) * u; K.append(tuple(e)); col = BLUE if c == 'b' else RED
            cr.save(); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(11); cr.set_source_rgba(*col, .9); cr.new_path(); [cr.line_to(*k_) if n else cr.move_to(*k_) for n, k_ in enumerate(K)]; cr.stroke(); cr.arc(e[0], e[1], 19, 0, 7); cr.fill(); cr.arc(e[0], e[1], 9, 0, 7); cr.set_source_rgba(*CREAM, 1); cr.fill(); cr.restore()
    for q in kv.get('labs', '').split('|') if kv.get('labs') else ():
        v = q.split(','); x, y = P(float(v[1]), float(v[2])); a = on(t, float(v[3]), .35); dx, dy = (float(v[4]), float(v[5])) if len(v) > 5 else (26, -18); sz = float(v[6]) if len(v) > 6 else 46; w = wid(cr, v[0], sz); X = x + dx - (w if dx < 0 else 0)
        if a > 0: rrect(cr, X - 14, y + dy - sz * .86, w + 28, sz * 1.22, 4); cr.set_source_rgba(*CREAM, .93 * a); cr.fill(); put(cr, v[0], X, y + dy, sz, BOLD, INK, a)
    for q in kv.get('tag', '').split('||') if kv.get('tag') else ():
        s, _, w = q.partition('@'); w, _, pos = w.partition('@'); t0, t1 = rng(w) if re.match(r'^[\d.]+-', w) else (float(w or .5), 99); pos, _, z = pos.partition('*'); x, y = POS[pos or 'bl'] if (pos or 'bl') in POS else [float(u) for u in pos.split(',')]; mtag(cr, s, x, y, float(z or 78), t, t0, t1=t1)
    'q' in kv and strip(cr, kv, t)


REAL = {'neg': ('REAL PHOTO, 1924', 'by Elliott Jacobson, National Archives'), 'barge': ('REAL PHOTO, 1925', 'International Newsreel, National Archives'), 'fellowcraft': ('REAL PHOTO, 1924', 'Plaintiffs\' Exhibit A, National Archives'), 'prints': ('REAL PHOTOS, 1924', 'by Elliott Jacobson, National Archives'), 'chart': ('CHART, 1920s', 'U.S. Army Engineers, from the court file'), 'stick': ('EXHIBIT 10', 'National Archives'), 'steel': ('EXHIBIT 11', 'National Archives')}


def lab_of(f, kv):
    if 'lab' in kv: k, _, l = kv['lab'].partition('^'); return k, l
    for p, v in REAL.items():
        if f.startswith(p): return v
    if f in ('valve', 'layout', 'basin', 'ship'): return 'BLUEPRINT', 'from the court file, National Archives'
    if re.match(r'\d{3}', f): return ('ILLUSTRATION', 'the wreck today, painted') if int(f[:3]) >= 56 else ('ILLUSTRATION', 'chalk sketch made for this film')
    return 'COURT FILE', 'National Archives'


def pic(cr, t, d, kv):
    f = kv['file']; im = picture(f); ih, iw = im.shape[:2]; q = [float(v) for v in kv.get('z', '1.04>1.13').split('>')]; u = ease(t / d) * .5 + (t / d) * .5 if d > 0 else 0; u = min(1, max(0, u)); z = q[0] * (q[-1] / q[0]) ** u; s = max(W / iw, H / ih) * z
    fx = fl(kv, 'fx', .5); fx += (fl(kv, 'fx2', fx) - fx) * u; fy = fl(kv, 'fy', .5); fy += (fl(kv, 'fy2', fy) - fy) * u; cw, ch = W / s, H / s; cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2); M = np.float64([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]])
    fr = lay(np.zeros((H, W, 3), np.uint8), f, M, False)
    if 'dark' in kv: k, _, w = kv['dark'].partition('@'); fr = cv2.convertScaleAbs(fr, alpha=1 - float(k) * on(t, float(w or 0), .7))
    if 'gain' in kv: fr = cv2.convertScaleAbs(fr, alpha=float(kv['gain']))
    blit(cr, fr); over(cr, kv, t, d, lambda x, y: ((x * iw - (cx - cw / 2)) * s, (y * ih - (cy - ch / 2)) * s), s * ih); label(cr, *lab_of(f, kv), on(t, .15))


def sheet(cr, t, d, kv):
    f = kv['file']; im = picture(f); ih, iw = im.shape[:2]; K = [(tuple(float(v) for v in q.partition('@')[0].split(',')), float(q.partition('@')[2] or 0)) for q in kv.get('cam', '.5,.5,1.5').split('|')]; v = K[0][0]
    for (a, ta), (b, tb) in zip(K, K[1:]): g = ease(seg(t, tb - 1.15, tb)); v = tuple(p + (q - p) * g for p, q in zip(v, b))
    w = v[2] * (1 - min(.05, .0055 * d) * t / max(d, .1)); s = W / (w * iw); r = math.radians(fl(kv, 'rot', -.7)); c_, s_ = math.cos(r) * s, math.sin(r) * s; M = np.float64([[c_, -s_, 0], [s_, c_, 0]]); o = M[:, :2] @ np.float64((v[0] * iw, v[1] * ih)); M[:, 2] = (W / 2 - o[0], H * fl(kv, 'my', .5) - o[1])
    bg = table(t); e = out(seg(t, 0, .7)) if 'drop' in kv else 1; M[1, 2] += 900 * (1 - e); fr = lay(bg, f, M)
    if 'dark' in kv: k, _, w0 = kv['dark'].partition('@'); fr = cv2.convertScaleAbs(fr, alpha=1 - float(k) * on(t, float(w0 or 0), .7))
    blit(cr, fr); over(cr, kv, t, d, lambda x, y: tuple(M @ np.float64((x * iw, y * ih, 1))), s * ih); label(cr, *lab_of(f, kv), on(t, .15))


CROP = {1: (.62, .55, .95), 2: (.5, .42, 1.0), 3: (.55, .45, .80), 4: (.48, .46, .75), 5: (.5, .5, 1.0), 6: (.6, .58, 1.0), 7: (.5, .5, 1.0), 8: (.5, .52, .8), 9: (.55, .55, 1.0), 10: (.42, .52, .8), 11: (.42, .42, .8), 12: (.55, .48, .8), 13: (.5, .52, .95), 14: (.5, .42, 1.0)}


@functools.lru_cache(40)
def print_(f, w):
    """A print with a white border, cut to the ship, w pixels wide."""
    im = picture(f); ih, iw = im.shape[:2]; m = re.fullmatch(r'neg(\d\d)', f)
    if m: fx, fy, q = CROP[int(m[1])]; cw = q * iw; ch = min(ih, cw * .70); x0 = int(min(max(fx * iw - cw / 2, 0), iw - cw)); y0 = int(min(max(fy * ih - ch / 2, 0), ih - ch)); im = im[y0:y0 + int(ch), x0:x0 + int(cw)]
    b = int(w * .035) if m or f in ('barge', 'fellowcraft') or re.match(r'\d{3}', f) else 0; h = int(im.shape[0] * (w - 2 * b) / im.shape[1]); o = np.full((h + 2 * b, w, 3), (238, 233, 222), np.uint8); o[b:b + h, b:w - b] = cv2.resize(im, (w - 2 * b, h), interpolation=cv2.INTER_AREA); return o


def prints(cr, t, d, kv):
    """p = file,x,y,width,turn@t|...: prints that land on the table (x, y = their middle)."""
    blit(cr, table(t)); z = 1 + .035 * t / max(d, 1); cr.save(); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2)
    for q in kv['p'].split('|'):
        p, _, w0 = q.partition('@'); f, x, y, w, r = p.split(','); t0 = float(w0 or 0); e = out(seg(t, t0, t0 + .45)) if t0 > 0 else 1
        if e <= 0: continue
        im = print_(f, int(float(w))); h_, w_ = im.shape[:2]; cr.save(); cr.translate(float(x), float(y) - 260 * (1 - e)); cr.rotate(math.radians(float(r)) + .12 * (1 - e)); k = 1 + .25 * (1 - e); cr.scale(k, k)
        for g in (20, 12, 6): cr.rectangle(-w_ / 2 + g * .5, -h_ / 2 + g, w_, h_); cr.set_source_rgba(0, 0, 0, .15 * min(1, e * 2)); cr.fill()
        cr.push_group(); blit(cr, im, -w_ / 2, -h_ / 2); cr.pop_group_to_source(); cr.paint_with_alpha(min(1, e * 2.2)); cr.restore()
    cr.restore(); over(cr, kv, t, d, lambda x, y: (x * W, y * H), H); f0 = kv['p'].split(',')[0]; label(cr, *lab_of(f0, kv), on(t, .15))


def sheetpaper(cr, x, y, w, h, rot=0.0, a=1.0, c=CREAM):
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.rotate(rot); cr.translate(-w / 2, -h / 2)
    for q in (26, 16, 8): cr.rectangle(q * .5, q, w, h); cr.set_source_rgba(0, 0, 0, .13 * a); cr.fill()
    cr.rectangle(0, 0, w, h); cr.set_source_rgba(*c, a); cr.fill()


def say(cr, t, d, kv):
    """q = line@t|...: large typed words on a sheet of paper, on the table or over a darkened picture (file); who; side."""
    if 'file' in kv:
        f = kv['file']; im = picture(f); ih, iw = im.shape[:2]; s = max(W / iw, H / ih) * (1.06 + .05 * t / max(d, 1)); M = np.float64([[s, 0, W / 2 - fl(kv, 'fx', .5) * iw * s], [0, s, H / 2 - fl(kv, 'fy', .5) * ih * s]]); M[0, 2] = min(0, max(W - iw * s, M[0, 2])); M[1, 2] = min(0, max(H - ih * s, M[1, 2])); blit(cr, cv2.convertScaleAbs(cv2.GaussianBlur(lay(np.zeros((H, W, 3), np.uint8), f, M, False), (0, 0), 7), alpha=.55))
    else: blit(cr, table(t))
    Q = [q.rpartition('@') for q in kv['q'].split('|')]; sz = fl(kv, 'sz', 84); w = max([wid(cr, l, sz, ELITE) for l, _, _ in Q] + [wid(cr, kv.get('who', ''), 42, MED)]) + 190; h = len(Q) * sz * 1.36 + 110 + (74 if kv.get('who') else 0); c = {'i': BLUE, 'o': RUST}.get(kv.get('side'), GREY); z = 1 + .03 * t / max(d, 1); cr.save(); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2); sheetpaper(cr, (W - w) / 2, (H - h) / 2 - 20, w, h, -.008)
    cr.rectangle(0, 0, 16, h); cr.set_source_rgb(*c); cr.fill()
    for i, (l, _, w0) in enumerate(Q): typed(cr, l, 95, 58 + sz * .86 + i * sz * 1.36, sz, t, float(w0), INK, cps=fl(kv, 'cps', 30))
    kv.get('who') and put(cr, kv['who'], 95, h - 44, 42, MED, c, on(t, .3)); cr.restore(); cr.restore(); over(cr, {k: v for k, v in kv.items() if k != 'q'}, t, d, lambda x, y: (x * W, y * H), H); k, _, l = kv.get('lab', 'COURT FILE^sworn words, National Archives').partition('^'); label(cr, k, l, on(t, .15))


def vote(cr, t, d, kv):
    """Three ballots. s = when each comes (a,b,c); ask = a line above @t; foot = a line below @t; pen = the pencil goes over them from t."""
    blit(cr, table(t)); T = [float(v) for v in kv['s'].split(',')]; N = [('A leak', 'the ship gave way'), ('A mistake', 'a valve forgotten'), ('On purpose', 'somebody sank her')]; C = [STEEL, hexc('#C08A2D'), RED]
    if 'ask' in kv: s, _, w = kv['ask'].partition('@'); put(cr, s, W / 2, 190, fl(kv, 'az', 92), BOLD, CREAM, on(t, float(w or .2)), 'c', sh=.9)
    for i, (n, u) in enumerate(N):
        e = out(seg(t, T[i], T[i] + .5))
        if e <= 0: continue
        cr.save(); cr.translate(0, 700 * (1 - e)); x = 120 + i * 580; sheetpaper(cr, x, 280, 520, 500, (-.022, .012, -.01)[i]); cr.rectangle(0, 0, 520, 18); cr.set_source_rgb(*C[i]); cr.fill(); cr.set_line_width(7); cr.set_source_rgb(*INK); cr.rectangle(200, 78, 120, 120); cr.stroke(); put(cr, n, 260, 322, 86, BOLD, INK, 1, 'c'); put(cr, u, 260, 392, 44, MED, GREY, 1, 'c')
        if 'pen' in kv: f = (t - float(kv['pen'])) * .9 - i; 0 < f < 1 and (cr.set_line_width(13), cr.set_line_cap(cairo.LINE_CAP_ROUND), cr.set_source_rgba(*C[i], min(1, 4 * f, 5 * (1 - f))), cr.move_to(222, 138), cr.line_to(222 + 34 * min(1, f * 4), 138 + 34 * min(1, f * 4)), cr.stroke(), f > .25 and (cr.move_to(256, 172), cr.line_to(256 + 54 * min(1, (f - .25) * 4), 172 - 88 * min(1, (f - .25) * 4)), cr.stroke()))
        cr.restore(); cr.restore()
    if 'foot' in kv: s, _, w = kv['foot'].partition('@'); put(cr, s, W / 2, 920, 68, BOLD, MANILA, on(t, float(w or 1)), 'c', sh=.9)


def wheel(cr, t, d, kv):
    """The valve from the side, to scale: h = inches the wheel stands above the yoke @t|...; zones: shut@t, open1@t, open2@t; sub captions in labs."""
    blit(cr, table(t)); cr.save(); z = 1 + .03 * t / max(d, 1); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2); sheetpaper(cr, 120, 50, 1680, 950, -.004, c=hexc('#E4DCCB')); S = 62; x, y = 600, 770; K = [(float(a), float(b or 0)) for a, _, b in (q.partition('@') for q in kv['h'].split('|'))]; v = K[0][0]
    for a, b in K[1:]: v += (a - v) * ease(seg(t, b - .2, b + .9))
    # zones on the scale
    for key, a, b, n, c in (('shut', 2, 3, 'shut: 2 or 3 inches', BLUE), ('open1', 7, 8, 'open: 7 or 8 (insurers)', GREEN), ('open2', 8, 10, 'open: 8 to 10 (owners)', RUST)):
        if key in kv: f = ease(seg(t, float(kv[key]), float(kv[key]) + .6)); cr.set_source_rgba(*c, .30 * f); cr.rectangle(1010, y - b * S, 150, (b - a) * S); cr.fill(); cr.set_source_rgba(*c, f); cr.rectangle(1160, y - b * S, 10, (b - a) * S); cr.fill(); put(cr, n, 1194, y - (a + b) / 2 * S + 17, 50, BOLD, c, f)
    cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(1010, y); cr.line_to(1010, y - 10.6 * S); cr.stroke()
    for i in range(0, 43): q = i / 4; L_ = 52 if i % 4 == 0 else 20 if i % 2 else 32; cr.set_line_width(4 if i % 4 == 0 else 2); cr.move_to(1010, y - q * S); cr.line_to(1010 + L_, y - q * S); cr.stroke(); i % 4 == 0 and i and put(cr, str(i // 4), 990, y - q * S + 13, 38, BOLD, INK, 1, 'r')
    # the iron: body, yoke, stem, wheel
    dk = hexc('#3B4247'); ir = hexc('#7C888D'); cr.set_line_width(6)
    def part(P_, c=ir): poly(cr, P_); cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgb(*dk); cr.stroke()
    part([(x - 210, y + 170), (x + 210, y + 170), (x + 210, y + 130), (x - 210, y + 130)]); part([(x - 150, y + 130), (x - 110, y + 16), (x - 80, y + 16), (x - 104, y + 130)]); part([(x + 150, y + 130), (x + 110, y + 16), (x + 80, y + 16), (x + 104, y + 130)]); wy = y - v * S
    part([(x - 24, y + 130), (x + 24, y + 130), (x + 24, wy), (x - 24, wy)], hexc('#A8B2B4')); cr.set_line_width(3); cr.set_source_rgb(*dk)
    for q in np.arange(wy + 14, y - 2, 13): cr.move_to(x - 24, q + 5); cr.line_to(x + 24, q - 5); cr.stroke()
    part([(x - 120, y + 24), (x + 120, y + 24), (x + 120, y), (x - 120, y)]); rrect(cr, x - 300, wy - 34, 600, 34, 17); cr.set_source_rgb(*RED); cr.fill_preserve(); cr.set_source_rgb(*dk); cr.set_line_width(6); cr.stroke(); rrect(cr, x - 44, wy - 58, 88, 66, 10); cr.set_source_rgb(*ir); cr.fill_preserve(); cr.set_source_rgb(*dk); cr.stroke()
    if 'm' in kv: t0 = float(kv['m']); f = ease(seg(t, t0, t0 + .6)); cr.set_source_rgba(*RED, f); cr.set_line_width(7); cr.set_dash([16, 12]); cr.move_to(x + 300, wy); cr.line_to(x + 300 + (1010 - x - 300) * f, wy); cr.stroke(); cr.set_dash([]); put(cr, kv.get('mt', '6 inches'), 1194, wy + 24, 92, BOLD, RED, on(t, t0 + .4))
    put(cr, 'the wheel', x - 300, wy - 76, 46, GITAL, INK, on(t, .3)); cr.restore(); cr.restore(); over(cr, kv, t, d, lambda a, b: (a * W, b * H), H); label(cr, 'DRAWING', 'the valve, to scale, from the sworn numbers', on(t, .15))


def ruler(cr, t, d, kv):
    """The real stick and the real strip of steel beside a ruler, 150 screen points to the inch. s1 stick measured, s2 steel comes, s3 the eighth, s4 hands."""
    blit(cr, table(t)); S = 168.0; s1, s2, s3, s4 = [fl(kv, k, 99) for k in ('s1', 's2', 's3', 's4')]; z = .93 + .05 * ease(seg(t, 0, 7)) + .04 * t / max(d, 1); cr.save(); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2); x0, up = 300, -140 * ease(seg(t, s2 - .6, s2 + .2)); k = S / 400
    def scan(name, M_, clip, a=1.0):
        im = pyr(name, 1); q = im.astype(np.float32); hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); m = np.clip((hsv[..., 1].astype(np.float32) - 34) / 30, 0, 1) if name == 'stick' else np.clip((168 - cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32)) / 26, 0, 1); return im, m
    # stick: in the scan it runs from x 185 to 3910, the notch is at 1547 (400 points to the inch)
    im, al = _cut('stick'); h_, w_ = im.shape[:2]; ys = 400 + up; cr.save(); cr.translate(x0 + 5.9 * S, ys); cr.scale(k * 2, k * 2); cr.rotate(math.radians(-2.16)); _sprite(cr, 'stick', -3908 / 2, -560 / 2); cr.restore()
    rx = x0; ry = 560 + up * .75; cr.rectangle(rx - 30, ry, 7.2 * S + 60, 118); cr.set_source_rgb(*hexc('#E8C66A')); cr.fill_preserve(); cr.set_line_width(4); cr.set_source_rgb(*hexc('#7A5A1E')); cr.stroke()
    for i in range(0, 7 * 8 + 1): L_ = 62 if i % 8 == 0 else 44 if i % 4 == 0 else 30 if i % 2 == 0 else 18; cr.set_source_rgb(*INK); cr.set_line_width(4 if i % 8 == 0 else 2.4); cr.move_to(rx + i * S / 8, ry); cr.line_to(rx + i * S / 8, ry + L_); cr.stroke(); i % 8 == 0 and put(cr, str(i // 8), rx + i * S / 8, ry + 104, 42, BOLD, INK, 1, 'c')
    f = ease(seg(t, s1, s1 + .8))
    if f > 0: cr.set_source_rgb(*RED); cr.set_line_width(8); y_ = ys - 92; cr.move_to(rx, y_ + 26); cr.line_to(rx, y_); cr.line_to(rx + 5.9 * S * f, y_); cr.stroke(); f >= 1 and (cr.move_to(rx + 5.9 * S, y_), cr.line_to(rx + 5.9 * S, y_ + 26), cr.stroke()); put(cr, 'the stick: a little less than 6 inches', rx + 2.95 * S, y_ - 26, 60, BOLD, CREAM, on(t, s1 + .5), 'c', sh=.9)
    g = out(seg(t, s2, s2 + .6))
    if g > 0:
        yb = 770 + 500 * (1 - g); cr.save(); cr.translate(rx, yb); cr.scale(k * 2, k * 2); _sprite(cr, 'steel', 0, -160); cr.restore(); u = ease(seg(t, s3, s3 + .6)); u > 0 and (cr.set_source_rgba(*YEL, .95 * u), cr.rectangle(rx + 5.875 * S, yb - 128, S / 8, 256), cr.fill()); put(cr, 'the steel: 5 7/8' + (' + 1/8 = 6 inches' if u > .5 else ' inches'), rx + 2.95 * S, yb + 196, 60, BOLD, CREAM, on(t, s2 + .6), 'c', sh=.9)
    a = on(t, s4, .5); a > 0 and mtag(cr, '6 inches^his own hands', 1390, 760, 92, t, s4, .03, RED, False); cr.restore(); label(cr, 'REAL PIECES', 'Exhibits 10 and 11, scans at actual size, National Archives', on(t, .15))


@functools.lru_cache(4)
def _cut(name):
    """A thing cut out of its scan, half size, RGB and alpha: the stick, or the strip of steel turned flat."""
    im = pyr(name, 1); g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
    if name == 'stick': P = np.float32([[185, 250], [3905, 400], [3898, 645], [180, 500]]) / 2
    else: P = np.float32([[68, 613], [462, 593], [579, 2940], [182, 2958]]) / 2
    m = np.zeros(g.shape, np.uint8)
    if name == 'stick': s = cv2.cvtColor(im, cv2.COLOR_RGB2HSV)[..., 1]; m = ((s > 62) * 255).astype(np.uint8); m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); c = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); m[:] = 0; cv2.drawContours(m, [c], -1, 255, -1)
    else:
        w, h = 1175, 198; T = cv2.getPerspectiveTransform(P, np.float32([[0, h], [0, 0], [w, 0], [w, h]])); im = cv2.warpPerspective(im, T, (w, h), flags=cv2.INTER_CUBIC); m = np.full((h, w), 255, np.uint8)
    return im, cv2.GaussianBlur(m, (0, 0), 1.0)


_SP = {}


def _sprite(cr, name, x, y):
    if name not in _SP: im, m = _cut(name); a = m.astype(np.float32) / 255; b = np.dstack([im[..., 2] * a, im[..., 1] * a, im[..., 0] * a, m]).astype(np.uint8).copy(); _SP[name] = (cairo.ImageSurface.create_for_data(b, cairo.FORMAT_ARGB32, b.shape[1], b.shape[0]), b)
    s = _SP[name][0]
    for q in (10, 6): cr.save(); cr.set_source_rgba(0, 0, 0, .28); cr.mask_surface(s, x + q * .5, y + q); cr.restore()
    cr.set_source_surface(s, x, y); cr.paint()


def lean(cr, t, d, kv):
    """The ship from behind, leaning: ang = degrees@t|...; boats = 1 shows the lifeboats with their heights."""
    blit(cr, table(t)); sheetpaper(cr, 110, 50, 1700, 950, .003, c=PAPER); cr.restore(); K = [(float(a), float(b or 0)) for a, _, b in (q.partition('@') for q in kv['ang'].split('|'))]; v = K[0][0]
    for a, b in K[1:]: v += (a - v) * ease(seg(t, b - .1, b + 1.1))
    v += .5 * math.sin(t * 1.2); cx, wy = 760, 640; cr.save(); cr.rectangle(112, 52, 1696, 946); cr.clip(); cr.save(); cr.translate(cx, wy + 20); cr.rotate(-math.radians(v)); cr.set_line_width(8)
    cr.new_path(); cr.move_to(-210, -250); cr.line_to(-205, 60); cr.curve_to(-200, 170, -130, 190, 0, 195); cr.curve_to(130, 190, 200, 170, 205, 60); cr.line_to(210, -250); cr.close_path(); cr.set_source_rgb(*hexc('#4A4038')); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke(); cr.rectangle(-205, -330, 410, 80); cr.set_source_rgb(*CREAM); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke()
    for i in range(5): cr.rectangle(-180 + i * 78, -310, 40, 42); cr.set_source_rgb(*STEEL); cr.fill()
    cr.rectangle(-44, -560, 88, 230); cr.set_source_rgb(*INK); cr.fill(); bt = []
    for s_ in (-1, 1): cr.new_path(); cr.arc(s_ * 262, -210, 50, 0, math.pi); cr.close_path(); cr.set_source_rgb(*hexc('#C9A46A')); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke(); bt.append(cr.user_to_device(s_ * 262, -160))
    cr.restore(); cr.set_source_rgba(*hexc('#5E8296'), .72); cr.new_path(); cr.move_to(112, 1000); [cr.line_to(x, wy + 9 * math.sin(x * .012 + t * 1.3)) for x in range(112, 1812, 12)]; cr.line_to(1808, 1000); cr.close_path(); cr.fill(); cr.restore()
    c = RED if v > 25 else BLUE; n = '%d°' % abs(round(v)) if abs(v - 11.5) > 2 else '11½°'; kv.get('num') != '0' and put(cr, n, 1710, 300, 220, BOLD, c, 1, 'r')
    for q in kv.get('cap', '').split('|') if kv.get('cap') else (): s, _, w = q.partition('@'); a_, b_ = rng(w); put(cr, s, 1710, 388, 56, MED, INK, on(t, a_, .3) * (1 - on(t, b_, .3)), 'r')
    if 'boats' in kv:
        a = on(t, float(kv['boats']), .5)
        for (X, Y), n in zip(bt, ('8 feet', '16 feet')): cr.set_source_rgba(*RED, a); cr.set_line_width(6); cr.move_to(X, Y + 6); cr.line_to(X, wy); cr.stroke(); put(cr, n, X + (-20 if n == '8 feet' else 20), (Y + wy) / 2 + 14, 58, BOLD, RED, a, 'r' if n == '8 feet' else 'l')
    over(cr, kv, t, d, lambda a, b: (a * W, b * H), H); label(cr, 'DRAWING', 'the ship seen from behind', on(t, .15))


def bars(cr, t, d, kv):
    """i = label,number,text,colour@t|...: money as bars on a ledger sheet."""
    blit(cr, table(t)); cr.save(); z = 1 + .03 * t / max(d, 1); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2); sheetpaper(cr, 110, 60, 1700, 930, -.004); cr.restore(); I = kv['i'].split('|'); mx = max(float(q.split(',')[1]) for q in I); n = len(I); dy = 800 / n
    for k in range(0, 21): cr.set_source_rgba(*BLUE, .10); cr.set_line_width(2); cr.move_to(150, 110 + k * 42); cr.line_to(1770, 110 + k * 42); cr.stroke()
    for k, q in enumerate(I):
        p, _, w0 = q.partition('@'); l, v, s, c = p.split(','); s = s.replace('^', ','); f = ease(seg(t, float(w0), float(w0) + .9)); y = 120 + k * dy; col = {'b': BLUE, 'r': RUST, 'g': GREY, 'd': RED}[c]; put(cr, l, 170, y + 50, 52, MED, INK, on(t, float(w0) - .2)); w = 900 * float(v) / mx * f; cr.rectangle(170, y + 72, max(0, w), min(108, dy * .42)); cr.set_source_rgb(*col); cr.fill(); put(cr, s, 170 + w + 30, y + 72 + min(108, dy * .42) * .78, 98, BOLD, col, on(t, float(w0) + .3))
    cr.restore(); over(cr, kv, t, d, lambda a, b: (a * W, b * H), H); label(cr, 'FROM THE COURT FILE', kv.get('src', 'sworn numbers, National Archives'), on(t, .15))


def car(cr, x, y, s, c, a=1.0, body='sedan'):
    """A 1925 automobile from the side, s = its length."""
    u = s / 200; cr.save(); cr.translate(x, y); cr.scale(u, u); cr.set_source_rgba(*c, a)
    if body == 'sedan': poly(cr, [(58, -96), (150, -96), (158, -52), (52, -52)]); cr.fill()
    else: poly(cr, [(60, -92), (160, -84), (160, -76), (66, -80), (62, -52), (56, -52)]); cr.fill()
    poly(cr, [(6, -52), (60, -60), (176, -58), (182, -22), (4, -22)]); cr.fill(); cr.set_source_rgba(*INK, a); [(cr.arc(q, -18, 25, 0, 7), cr.fill()) for q in (38, 152)]; cr.set_source_rgba(*CREAM, a); [(cr.arc(q, -18, 14, 0, 7), cr.fill()) for q in (38, 152)]
    if body == 'sedan': cr.set_source_rgba(*CREAM, .85 * a); [(cr.rectangle(q, -88, 34, 30), cr.fill()) for q in (68, 108)]
    cr.restore()


def cars(cr, t, d, kv):
    """Ten Nashes, five Kissels, six Rollins: n, k, r = when."""
    blit(cr, table(t)); cr.save(); z = 1 + .03 * t / max(d, 1); cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2); sheetpaper(cr, 110, 60, 1700, 930, .004, c=PAPER); cr.restore()
    for (key, m, nm, c, b), y in zip((('n', 10, 'Nash', BLUE, 'sedan'), ('k', 5, 'Kissel', GREEN, 'open'), ('r', 6, 'Rollin', RUST, 'sedan')), (330, 610, 890)):
        t0 = fl(kv, key, 99); put(cr, str(m), 330, y, 150, BOLD, c, on(t, t0), 'r'); put(cr, nm, 360, y, 92, BOLD, INK, on(t, t0))
        for i in range(m): e = out(seg(t, t0 + .1 + i * .09, t0 + .5 + i * .09)); e > 0 and car(cr, 660 + (i % 10) * 109 + 260 * (1 - e), y, 104, c, min(1, e * 2), b)
    cr.restore(); label(cr, 'COUNTED IN THE WRECK', 'Wisconsin Historical Society, 2013', on(t, .15))


def sides(cr, t, d, kv):
    """The two tables: l = item@t|..., r = item@t|...: what each side has. head: The insurers, The owners."""
    blit(cr, table(t)); cr.set_source_rgba(0, 0, 0, .35); cr.rectangle(W / 2 - 3, 60, 6, 900); cr.fill()
    for x, k, n, c in ((90, 'l', 'The insurers', BLUE), (1010, 'r', 'The owners', RUST)):
        rrect(cr, x, 56, 820, 104, 5); cr.set_source_rgba(*c, on(t, .1)); cr.fill(); put(cr, n, x + 410, 134, 80, BOLD, CREAM, on(t, .15), 'c'); I = [q.rpartition('@') for q in kv.get(k, '').split('|') if q]
        for i, (s, _, w0) in enumerate(I): mtag(cr, s, x + 10, 250 + i * min(128, 690 / max(1, len(I) - 1 or 1)), fl(kv, 'sz', 52), t, float(w0), (-.008, .007)[i % 2], INK, False)
    over(cr, {k: v for k, v in kv.items() if k not in ('l', 'r')}, t, d, lambda a, b: (a * W, b * H), H); label(cr, 'THE TWO SIDES', 'from the court file', on(t, .15))


def qr(cr, x0, y0, s, a=1.0):
    import segno
    m = [[bool(c) for c in row] for row in segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m').matrix]; n = len(m); c = s / (n + 6); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, s, s); cr.fill(); cr.set_source_rgba(*INK, a); [cr.rectangle(x0 + (j + 3) * c, y0 + (i + 3) * c, c + .4, c + .4) for i, row in enumerate(m) for j, v in enumerate(row) if v]; cr.fill()


def atlas(cr, t, d, kv):
    """Our wall map on the table, the camera goes to Door County; then the code. me = the ring, qr = the card."""
    m, q = fl(kv, 'me', 3), fl(kv, 'qr', 8); k = dict(file='video-22/atlas/map.jpg', cam=kv['cam'], ring=kv['ring'] + '@%.2f' % m, rot='-1', lab='OUR ATLAS^the wall map'); sheet(cr, t, d, k); e = out(seg(t, q, q + .7))
    if e > 0: cr.save(); cr.translate(0, 620 * (1 - e)); sheetpaper(cr, 700, 560, 1130, 430, .006, c=CREAM); qr(cr, 26, 22, 386); put(cr, 'Great Lakes', 446, 118, 82, BOLD, INK); put(cr, 'Shipwreck Atlas', 446, 204, 82, BOLD, INK); put(cr, 'the wall map and the book', 446, 282, 50, MED, INK); put(cr, 'linked under this video', 446, 350, 50, MED, RED); cr.restore(); cr.restore()


NAMES = {}


def card(cr, t, d, kv):
    """Between the parts: a tag falls on the table, with a paper of the next part under it."""
    n = int(kv['n']); f = {2: 'ship', 3: 'chart-canal', 4: 'n125', 5: 'barge', 6: 'valve', 7: 'letter', 8: 'verdict', 9: 'steel'}[n]; q = {2: (.62, .5, .42), 3: (.72, .55, .55), 4: (.5, .32, .9), 5: (.5, .55, .8), 6: (.33, .35, .5), 7: (.5, .45, 1.0), 8: (.5, .45, 1.1), 9: (.45, .45, 1.1)}[n]; sheet(cr, t, d, dict(file=f, cam='%f,%f,%f' % q, rot='-2', dark='.52', lab='^'))
    if not NAMES: NAMES.update({i + 1: s['title'] for i, s in enumerate(json.load(open(os.path.join(V22, 'voiceover-sections.json'), encoding='utf8'))['sections'])})
    w = wid(cr, NAMES[n], 150) + 150; mtag(cr, NAMES[n], (W - w) / 2, 520, 150, t, .25, -.02)


def end(cr, t, d, kv):
    """The last twenty seconds: two places for the next films, the three ballots behind."""
    fr = table(t); blit(cr, fr); a = on(t, .1); put(cr, 'Watch next', 110, 164, 112, BOLD, CREAM, a, sh=.9)
    for x, n in ((110, kv.get('n1', '')), (850, kv.get('n2', ''))): cr.set_source_rgba(*CREAM, a); cr.rectangle(x - 10, 222, 710, 408); cr.fill(); cr.set_source_rgba(.10, .07, .05, a); cr.rectangle(x, 232, 690, 388); cr.fill(); [put(cr, l, x, 698 + i * 58, 48, BOLD if i == 0 else MED, CREAM, a, sh=.8) for i, l in enumerate(n.split('^'))]
    qr(cr, 1600, 232, 230, a); put(cr, 'The Atlas', 1600, 526, 50, BOLD, CREAM, a, sh=.8); put(cr, 'link under', 1600, 580, 38, MED, CREAM, a); put(cr, 'this video', 1600, 624, 38, MED, CREAM, a)


SHOTS = dict(pic=pic, sheet=sheet, prints=prints, say=say, vote=vote, wheel=wheel, ruler=ruler, lean=lean, bars=bars, cars=cars, sides=sides, atlas=atlas, card=card, end=end)


def render_spec(desc, gid=None):
    kind, kv = spec(desc); fn = SHOTS[kind]

    def go(cr, t, d):
        cr.new_path()
        if kind in ('vote', 'sides'):                                  # a slow step towards the table, so that the list never stands still
            z = 1 + (.0075 if kind == 'vote' else .0052) * min(t, 9) + .0028 * max(0, t - 9); y0 = 560 if kind == 'vote' else 40; cr.save(); cr.translate(W / 2, y0); cr.scale(z, z); cr.translate(-W / 2, -y0); fn(cr, t, d, kv); cr.restore()
        else: fn(cr, t, d, kv)
    return go


def frame(desc, t, d):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s); render_spec(desc)(cr, t, d); a, _ = pixels(cr); return cv2.cvtColor(a, cv2.COLOR_BGRA2RGB)


_DESC = {}


def fx(g):
    """Quiet sounds for a shot: [(seconds, kind)]."""
    kind, kv = spec(_DESC[g['gid']]); d = g['dur_final']; ev = []; W_ = lambda k: [rng(re.sub(r'@.*', '', q.split('@')[1]))[0] for q in kv.get(k, '').replace('||', '|').split('|') if '@' in q]
    if kind in ('sheet', 'atlas'): ev += [(.05, 'paper')]
    if kind == 'card': ev += [(.05, 'paper'), (.3, 'knock')]
    if kind == 'prints': ev += [(q + .12, 'paper') for q in W_('p')]
    if kind in ('vote',): ev += [(float(v) + .1, 'paper') for v in kv['s'].split(',')]
    if kind == 'sides': ev += [(float(q.rpartition('@')[2]), 'tick') for k in ('l', 'r') for q in kv.get(k, '').split('|') if q]
    if kind in ('ruler', 'wheel'): ev += [(fl(kv, k, 99), 'pencil') for k in ('s1', 's3', 'm', 'shut', 'open1', 'open2')] + [(fl(kv, 's2', 99), 'knock')]
    if kind == 'bars': ev += [(q, 'tick') for q in W_('i')]
    if kind == 'cars': ev += [(fl(kv, k, 99), 'tick') for k in 'nkr']
    ev += [(q, 'pencil') for k in ('hl', 'ring') for q in W_(k)] + [(q, 'tick') for q in W_('tag')]
    if 'way' in kv: ev += [(q, 'pencil') for q in W_('way')]
    for q in kv.get('snd', '').split('|') if kv.get('snd') else ():
        s, _, w = q.partition('@'); w = float(w or .2); ev += [(w, 'horn:%.1f:q' % (1.1 if d < 8 else 1.4))] if s == 'horn' else [(w + p, 'click') for p in (0, .12, .24, .48, .60, .84, .96, 1.20, 1.32, 1.44)] if s == 'morse' else [(w, s)]
    return [(max(0, t), k) for t, k in ev if -.5 <= t < d - .05]


def _build():
    a = os.path.join(V22, 'voice', 'word-timings.json'); p = os.path.join(os.environ.get('BUILD_DIR', os.path.join(V22, 'build')), 'timeline.json')
    if not (os.path.exists(a) and os.path.exists(p)): return
    al, tl = json.load(open(a)), json.load(open(p))
    for s in tl['shots']:
        if s.get('kind') == 'G': d = sync(s['desc'], s, tl, al); _DESC[s['gid']] = d; G[s['gid']] = render_spec(d, s['gid'])


_build()
