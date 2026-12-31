"""Video 21, the building blocks of the museum at night: colours and type, the dark wall, the flashlight, brass plates, signs, doors, small ships."""
import os, math, functools
import numpy as np
import cairo
import cv2
from video21_base import ease, out, seg, on, mix, fl, font, tw, text, wrap, rrect, poly, pixels, blit, hexc, load, ROOT, W, H

cv2.setNumThreads(1)
NIGHT = hexc('#0A1019'); IVORY = hexc('#F6EEDD'); INK = hexc('#1C1814'); BRASS = hexc('#D0AA5C'); BRASSL = hexc('#F6E3AE'); BRASSD = hexc('#6B4C1D'); RED = hexc('#B23A32'); GREEN = hexc('#3E7C57'); PAPER = hexc('#EDE3CB'); OAK = hexc('#4A3423'); GLASS = hexc('#79BCD0')
CAP, CAPX, HEAD, TXT, ITAL, BODY, BOLD = 'Cinzel21 Bold', 'Cinzel21 Black', 'Bask21 Bold', 'Bask21', 'Bask21 Italic', 'Spectral21 Medium', 'Spectral21 Bold'


# ---------------------------------------------------------------- words
def put(cr, s, x, y, size, fam=HEAD, c=IVORY, a=1.0, al='l', ls=0, sh=.6):
    """One line of text with a soft shadow; gives its width."""
    if a <= 0 or not s: return 0
    s = s.replace("'", '’'); font(cr, fam, size); w = tw(cr, s, ls); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]
    if sh > 0:
        for dx, dy, k in ((0, size * .035 + 1, .55), (0, size * .07 + 2, .30), (size * .03, size * .05, .25)): cr.set_source_rgba(.02, .03, .05, sh * k * a); text(cr, s, x0 + dx, y + dy, ls)
    cr.set_source_rgba(*c, a); text(cr, s, x0, y, ls); return w


def width(cr, s, size, fam=HEAD, ls=0): font(cr, fam, size); return tw(cr, s.replace("'", '’'), ls)


def shade(cr, x, y, w, h, a=.5):
    """A soft dark cloud behind words, so that they can be read on any picture."""
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1); g.add_color_stop_rgba(0, .02, .03, .05, a); g.add_color_stop_rgba(.55, .02, .03, .05, a * .62); g.add_color_stop_rgba(1, .02, .03, .05, 0)
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.scale(max(1, w * .75), max(1, h * 1.05)); cr.set_source(g); cr.arc(0, 0, 1, 0, 7); cr.fill(); cr.restore()


def tag(cr, kind, line='', a=1.0):
    """Every frame says what it is. The label stands still, also when the drawing comes closer."""
    if a <= 0 or not kind: return
    cr.save(); cr.identity_matrix(); x, y = 50, H - 72; font(cr, BOLD, 23); kw = tw(cr, kind, 1.6); font(cr, BODY, 25); lw = tw(cr, line) if line else 0
    rrect(cr, x, y, kw + 32 + (lw + 26 if line else 0), 42, 6); cr.set_source_rgba(.03, .05, .08, .66 * a); cr.fill(); put(cr, kind, x + 16, y + 29, 23, BOLD, BRASSL, a, ls=1.6, sh=0); line and put(cr, line, x + kw + 34, y + 29, 25, BODY, IVORY, a, sh=0); cr.restore()


# ---------------------------------------------------------------- light
@functools.lru_cache(1)
def _grid():
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); return x * 4 + 2, y * 4 + 2


def beam_mask(cx, cy, r, soft=.42, squash=.96):
    """The round light of a flashlight, 0 to 1, a quarter of the size (it is soft anyway)."""
    x, y = _grid(); q = np.hypot((x - cx) / r, (y - cy) / (r * squash)); m = np.clip((1 + soft - q) / (2 * soft), 0, 1); m = m * m * (3 - 2 * m); return m * (1 - .20 * np.exp(-((q - .55) / .18) ** 2) * .5)


def light(im, m, dim=.30, warm=1.0, gain=1.0):
    """Darkens a picture to dim and lights it where the mask is 1 (a little warmer there, a little bluer in the dark); warm = 0: cold light under water; gain = how strong."""
    lo = np.float32((.82, .94, 1.12)) * dim; hi = (np.float32((1.07, 1.01, .90)) * warm + np.float32((.99, 1.02, 1.01)) * (1 - warm)) * gain; k = lo + m[..., None] * (hi - lo); k = cv2.resize(np.clip(k * 150, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR); return cv2.multiply(im, k, scale=1 / 150)


def tremble(t, s=1.0): return 7 * s * (math.sin(t * 1.7) + .6 * math.sin(t * 2.9 + 1)), 5 * s * (math.sin(t * 1.3 + 2) + .6 * math.sin(t * 3.3))      # a hand never holds a light quite still


def travel(kv, t, k='beam'):
    """beam = x,y,r@t|x,y,r@t...: where the light is at a moment. It leaves in time to be there when the word is spoken."""
    P = []
    for q in kv[k].split('|'): p, _, w = q.partition('@'); P.append(([float(v) for v in p.split(',')], float(w) if w else 0.0))
    v = list(P[0][0])
    for (a, _), (b, tb) in zip(P, P[1:]):
        dist = math.hypot(a[0] - b[0], a[1] - b[1]); lead = .55 + .9 * min(1, dist); f = ease(seg(t, tb - lead, tb + .12)); v = [p + (q - p) * f for p, q in zip(v if f < 1 else a, b)] if f > 0 else v
    return v


@functools.lru_cache(3)
def wall_(kind='wall'):
    """The wall of the museum: dark blue plaster, oak panels below, darker at the edges."""
    r = np.random.default_rng(1780); n = lambda s, a: cv2.resize(cv2.GaussianBlur(r.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), s) * a * s, (W, H), interpolation=cv2.INTER_CUBIC)
    g = 1 + n(1.2, .030) + n(7, .034) + n(30, .040); im = np.float32((34, 58, 82))[None, None] * g[..., None]; y0 = 846
    if kind == 'wall':
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); grain = np.sin(yy * .9 + 5 * np.sin(xx / 260) + 9 * g) * .045 + 1; oak = np.float32((74, 52, 35))[None, None] * (g * grain)[..., None]; im[y0:] = oak[y0:]
        for x in range(-60, W, 320): im[y0 + 46:H - 30, max(0, x + 26):x + 30] *= .55; im[y0 + 46:H - 30, max(0, x + 290):max(0, x + 294)] *= .55; im[y0 + 46:y0 + 50, max(0, x + 26):x + 294] *= .55; im[y0 + 50:y0 + 53, max(0, x + 30):x + 290] *= 1.25
        im[y0:y0 + 4] *= 1.7; im[y0 + 4:y0 + 20] *= 1.12; im[y0 + 20:y0 + 26] *= .5
    return np.clip(im, 0, 255).astype(np.uint8)


def wall(cr, t, cx=960, cy=430, r=720, dim=.34, kind='wall'):
    """The wall with a slow round light on it."""
    dx, dy = tremble(t * .6, 1.6); blit(cr, light(wall_(kind), beam_mask(cx + dx, cy + dy, r, .62), dim))


# ---------------------------------------------------------------- brass and enamel
def screw(cr, x, y, r=7, a=1.0, q=.5):
    if a <= 0: return
    cr.new_path(); cr.set_source_rgba(*BRASSD, a); cr.arc(x, y, r, 0, 7); cr.fill(); cr.set_source_rgba(*BRASSL, a); cr.arc(x - r * .12, y - r * .14, r * .78, 0, 7); cr.fill(); cr.set_source_rgba(*BRASSD, a); cr.set_line_width(r * .32); cr.move_to(x - r * .6 * math.cos(q), y - r * .6 * math.sin(q)); cr.line_to(x + r * .6 * math.cos(q), y + r * .6 * math.sin(q)); cr.stroke()


def brass(cr, x, y, w, h, a=1.0, shine=.5, r=10):
    """An engraved plate without its words. shine 0 to 1 = where the light lies on it."""
    if a <= 0: return
    cr.set_source_rgba(0, 0, 0, .42 * a); rrect(cr, x + 5, y + 9, w, h, r); cr.fill(); g = cairo.LinearGradient(x, y, x + w, y + h * .6); s = min(.98, max(.02, shine))
    for p, c in ((0, '#A07C38'), (max(0, s - .32), '#B58F47'), (s, '#F3DFA6'), (min(1, s + .30), '#BE9850'), (1, '#8E6B2E')): g.add_color_stop_rgba(p, *hexc(c), a)
    rrect(cr, x, y, w, h, r); cr.set_source(g); cr.fill(); cr.set_source_rgba(*BRASSD, .9 * a); cr.set_line_width(2.4); rrect(cr, x + 9, y + 9, w - 18, h - 18, max(3, r - 5)); cr.stroke(); cr.set_source_rgba(1, .96, .80, .5 * a); cr.set_line_width(1.6); rrect(cr, x + 1, y + 1, w - 2, h - 2, r); cr.stroke()
    for i, (px, py) in enumerate(((22, 22), (w - 22, 22), (22, h - 22), (w - 22, h - 22))): screw(cr, x + px, y + py, 5.5, a, .4 + i * 1.3)


def engraved(cr, s, x, y, size, fam=CAP, a=1.0, al='c', ls=0):
    put(cr, s, x + size * .018 + 1, y + size * .022 + 1, size, fam, (1, .95, .78), a * .75, al, ls, 0); return put(cr, s, x, y, size, fam, hexc('#3A2609'), a, al, ls, 0)


def plate(cr, lines, x, y, t=9, t0=0.0, size=50, al='l', a=1.0, fam=CAP):
    """A brass plate with one or more lines ('Title|second line'), anchored left, centre or right at x; y = its top. Gives its size."""
    a *= on(t, t0, .4)
    if a <= 0: return 0, 0
    L = lines.split('|'); S = [size] + [size * .62] * (len(L) - 1); F = [fam] + [BOLD] * (len(L) - 1); w = max(width(cr, l, s, f, 1.5 if i == 0 else .5) for i, (l, s, f) in enumerate(zip(L, S, F))) + 96; h = 44 + size * .86 + sum(s * 1.32 for s in S[1:]); x0 = x - {'l': 0, 'c': w / 2, 'r': w}[al]; y0 = y + 14 * (1 - out(seg(t, t0, t0 + .5)))
    brass(cr, x0, y0, w, h, a, .15 + .7 * ((t - t0) / 7 % 1)); yy = y0 + 20 + size * .84
    for i, (l, s, f) in enumerate(zip(L, S, F)): yy += s * 1.30 if i else 0; engraved(cr, l, x0 + w / 2, yy, s, f, a, 'c', 1.5 if i == 0 else .5)
    return w, h


def tick(cr, x, y, s, good=True, a=1.0, f=1.0):
    """A green tick or a red cross, drawn stroke by stroke."""
    cr.set_line_width(s * .20); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_source_rgba(*(GREEN if good else RED), a)
    P = [[(-.5, .02), (-.14, .40), (.56, -.46)]] if good else [[(-.44, -.44), (.44, .44)], [(.44, -.44), (-.44, .44)]]; n = sum(math.dist(p, q) for Q in P for p, q in zip(Q, Q[1:])); left = n * f
    for Q in P:
        cr.new_path(); cr.move_to(x + Q[0][0] * s, y + Q[0][1] * s)
        for p, q in zip(Q, Q[1:]):
            d = math.dist(p, q); u = min(1, max(0, left / d)); left -= d
            if u > 0: cr.line_to(x + (p[0] + (q[0] - p[0]) * u) * s, y + (p[1] + (q[1] - p[1]) * u) * s)
        cr.stroke()


# ---------------------------------------------------------------- small ships from the side and from above
def ship(cr, x, y, s, c=IVORY, a=1.0, masts=2, sails=False, down=0.0, lean=0.0, mh=1.0):
    """A small sailing ship from the side; (x, y) = the middle of her waterline, s = half her length in pixels."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(lean); cr.set_source_rgba(*c, a); cr.new_path(); cr.move_to(-s, -s * .10); cr.curve_to(-s * .5, s * .02, s * .5, s * .02, s * 1.02, -s * .16); cr.line_to(s * .84, s * .16); cr.curve_to(s * .3, s * .25, -s * .5, s * .25, -s * .92, s * .15); cr.close_path(); cr.fill(); cr.set_line_width(max(1.2, s * .035)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    X = {1: (0,), 2: (.30, -.34), 3: (.44, -.06, -.54)}[masts]
    for i, m in enumerate(X):
        h = (1.42, 1.50, 1.30)[i] * mh; cr.move_to(m * s, 0); cr.line_to(m * s, -h * s); cr.stroke()
        if sails: cr.new_path(); cr.move_to(m * s - s * .03, -h * s * .80); cr.line_to(m * s - s * .03, -s * .14); cr.line_to(m * s - s * (.52 if masts < 3 else .40), -s * .16); cr.line_to(m * s - s * (.34 if masts < 3 else .28), -h * s * .70); cr.close_path(); cr.fill()
    cr.set_line_width(max(1, s * .028)); cr.move_to(s * .98, -s * .15); cr.line_to(s * 1.42, -s * .30); cr.stroke()
    if sails: cr.new_path(); cr.move_to(X[0] * s + s * .05, -s * 1.2); cr.line_to(s * 1.36, -s * .28); cr.line_to(X[0] * s + s * .10, -s * .18); cr.close_path(); cr.fill()
    cr.set_line_width(max(.8, s * .012)); cr.move_to(X[0] * s, -s * 1.38 * mh); cr.line_to(s * 1.40, -s * .29); cr.stroke(); cr.restore()


def top(cr, x, y, L_, rot, c='#8A6A45', a=1.0, masts=2, wide=.24):
    """A ship from above."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); h = L_ / 2; w = L_ * wide / 2; cr.new_path(); cr.move_to(-h, -w * .72); cr.curve_to(-h * .5, -w * 1.1, h * .35, -w * 1.05, h, 0); cr.curve_to(h * .35, w * 1.05, -h * .5, w * 1.1, -h, w * .72); cr.close_path(); cr.set_source_rgba(*hexc(c), a); cr.fill_preserve(); cr.set_source_rgba(*mix(hexc(c), (0, 0, 0), .45), a); cr.set_line_width(max(1, L_ * .016)); cr.stroke()
    for m in ((.34, -.30) if masts == 2 else (.44, 0, -.46) if masts == 3 else (.1,)): cr.set_source_rgba(*INK, a); cr.arc(m * h, 0, max(1.6, L_ * .022), 0, 7); cr.fill()
    cr.restore()
