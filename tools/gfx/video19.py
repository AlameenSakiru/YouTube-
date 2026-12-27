"""Video 19 graphics: "the foldout".

They Found the Edmund Fitzgerald. 200 Feet of Her Were Missing. The film borrows the look of a foldout in a science magazine
of the 1970s: cream paper with two folds, flat printed colours, big soft letters, and a yellow tape measure of 729 feet that
fills up while the film finds out where every part of the ship is.
  card      chapter opener: the page is folded open; the tape measure shows what was known at that moment of the story
  pic       a painting (ILLUSTRATION, the owner's Flow pictures) or a photograph, full frame
  plate     a picture on the page with words beside it
  film      the Navy's own colour film of 1966 (public domain): always labelled as an EARLIER robot
  file      a page of the Coast Guard's slide talk (National Archives): camera a > b, marker lines
  sketch    one of the small pen drawings from that talk, drawn again stroke by stroke (FILE)
  fig       the drawings of the 1977 report (OFFICIAL DRAWING), with a running tape measure
  measure, rink, wreck, sonar, ways, clock, robot, draft, typed, map, steel, drift, sink, passage, circle, quote, date, atlas, end: ours
The bow is the piece with the hatches; the piece with the round end is the stern, upside down (figure 6 of the report).
Spec: "kind; key=value; ...". ~word_word = the moment these words are spoken.
"""
import os, json, math, functools, re
import numpy as np
import cairo
import cv2

cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V19 = os.path.join(ROOT, 'video-19')
FILE = os.path.join(ROOT, 'research', 'video-19')
W, H, FPS = 1920, 1080, 30
G = {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


PAPER = hexc('#F4EBD7'); PAPER2 = hexc('#E6D8BC'); INK = hexc('#1E2B33'); INK2 = hexc('#5B6668'); WHITE = hexc('#FCF8EE')
RUST = hexc('#BC4A2B'); HULL = hexc('#9A4530'); HULLD = hexc('#6B2B1F'); ORANGE = hexc('#DE7F33'); MUST = hexc('#EDB233'); MUSTD = hexc('#B97F12')
TEAL = hexc('#1F6A70'); DEEP = hexc('#133F4B'); AQUA = hexc('#8CC4BE'); MUD = hexc('#8D8877'); MUDL = hexc('#B9B29D'); MUDD = hexc('#625F53')
HEAD, SEMI, ITAL, BODY, BOLD, TYPE = 'Fraunces19 Heavy', 'Fraunces19 SemiBold', 'Fraunces19 Italic', 'Jost19 Medium', 'Jost19 Bold', 'Elite19'


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def out(x):
    x = min(1, max(0, x)); return 1 - (1 - x) ** 3


def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)


def on(t, a, w=.5): return ease(seg(t, a, a + w))


def mix(a, b, f): return tuple(x + (y - x) * f for x, y in zip(a, b))


def spec(desc):
    parts = [p.strip() for p in desc.split(';')]; kv = {}
    for p in parts[1:]:
        if '=' in p: k, v = p.split('=', 1); kv[k.strip()] = v.strip()
    return parts[0], kv


def fl(kv, k, d): return float(kv.get(k, d))


# ---------------------------------------------------------------- text
def font(cr, fam, size):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)
    o = cairo.FontOptions(); o.set_hint_style(cairo.HINT_STYLE_NONE); o.set_hint_metrics(cairo.HINT_METRICS_OFF); o.set_antialias(cairo.ANTIALIAS_GRAY); cr.set_font_options(o)


def tw(cr, s, ls=0): return sum(cr.text_extents(c).x_advance for c in s) + ls * max(0, len(s) - 1) if ls else cr.text_extents(s).x_advance


def text(cr, s, x, y, ls=0):
    if not ls: cr.move_to(x, y); cr.show_text(s); return
    for c in s: cr.move_to(x, y); cr.show_text(c); x += cr.text_extents(c).x_advance + ls


def put(cr, s, x, y, size, fam=HEAD, c=INK, a=1.0, al='l', ls=0):
    if a <= 0 or not s: return 0
    s = s.replace("'", '’'); font(cr, fam, size); w = tw(cr, s, ls); cr.set_source_rgba(*c, a); text(cr, s, x - {'l': 0, 'c': w / 2, 'r': w}[al], y, ls); return w


def wrap(cr, s, width):
    o, l = [], ''
    for w in s.split():
        if l and tw(cr, l + ' ' + w) > width: o.append(l); l = w
        else: l = (l + ' ' + w).strip()
    return o + [l] if l else o


def para(cr, s, x, y, size, width, fam=BODY, c=INK, a=1.0, lh=1.32, al='l'):
    font(cr, fam, size); L = [q for part in s.split('|') for q in wrap(cr, part, width)]
    for i, l in enumerate(L): put(cr, l, x, y + i * size * lh, size, fam, c, a, al)
    return y + len(L) * size * lh


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def poly(cr, P, close=True):
    cr.new_sub_path(); cr.move_to(*P[0]); [cr.line_to(*q) for q in P[1:]]; close and cr.close_path()


# ---------------------------------------------------------------- the paper: every page is printed on the same folded sheet
@functools.lru_cache(None)
def sheet():
    """What the paper takes away from the colours: grain, fibres, two folds, darker corners. Multiplied over every page."""
    r = np.random.default_rng(1976); g = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); n = lambda k=1: r.normal(0, 1, (H // k, W // k)).astype(np.float32)
    f = g(n(), .8); m = cv2.resize(g(n(8), 6), (W, H), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(n(), (0, 0), sigmaX=14, sigmaY=.9)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = .972 + .010 * f / f.std() + .008 * m / m.std() + .005 * b / b.std()
    v -= .055 * np.clip(np.hypot((x - W / 2) / (W * .60), (y - H / 2) / (H * .66)) - .62, 0, 1)
    for k, c in enumerate((640, 1280)):
        d = (x - c) * (1 if k else -1); v -= .060 * np.exp(-np.clip(d, 0, None) / 46) * (d >= 0) + .018 * np.exp(-np.clip(-d, 0, None) / 20) * (d < 0); v += .035 * np.exp(-((x - c) / 1.3) ** 2)
    return cv2.merge([np.clip(v * 255, 0, 255).astype(np.uint8)] * 3 + [np.full((H, W), 255, np.uint8)])


def pixels(cr):
    s = cr.get_target(); s.flush(); return np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data()), s


def printed(cr):
    """Last step of a page: the paper shows through the ink."""
    a, s = pixels(cr); cv2.multiply(a, sheet(), a, scale=1 / 255); s.mark_dirty()


def blit(cr, rgb, x=0, y=0):
    b = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGRA); cr.set_source_surface(cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0], b.shape[1] * 4), x, y); cr.paint()


def page(cr, c=PAPER): cr.set_source_rgb(*c); cr.paint()


def stripes(cr, x, y, w, h=11, cols=(MUST, ORANGE, RUST, TEAL), a=1.0):
    for i, c in enumerate(cols): cr.set_source_rgba(*c, a); cr.rectangle(x, y + i * h, w, h); cr.fill()


KIND = {'ILLUSTRATION': ORANGE, 'REAL FILM': TEAL, 'FILE': RUST, 'OFFICIAL DRAWING': RUST, 'DRAWING': INK, 'MAP': TEAL, 'PHOTO': TEAL, 'OUR ATLAS': MUSTD, 'REPORT': RUST}


def tag(cr, kind, line='', a=1.0):
    """Every frame says what it is."""
    if a <= 0 or not kind: return
    x, y = 50, H - 72; font(cr, BOLD, 20); kw = tw(cr, kind, 1.8); font(cr, BODY, 22); lw = tw(cr, line) if line else 0
    cr.set_source_rgba(*WHITE, .94 * a); cr.rectangle(x, y, kw + 30 + (lw + 30 if line else 0), 42); cr.fill()
    cr.set_source_rgba(*KIND.get(kind, INK2), a); cr.rectangle(x, y, kw + 30, 42); cr.fill()
    put(cr, kind, x + 15, y + 28, 20, BOLD, WHITE, a, ls=1.8); line and put(cr, line, x + kw + 45, y + 29, 22, BODY, INK, a)


def unfold(cr, img, f, back=DEEP):
    """The page (an RGB frame) is folded open: the right leaf first, then the left one."""
    if f >= 1: blit(cr, img); return
    w = 640; fr = np.empty((H, W, 3), np.uint8); fr[:] = np.array([int(255 * c) for c in back], np.uint8); fr[:, w:2 * w] = img[:, w:2 * w]; blank = np.full((H, w, 3), [int(255 * c) for c in PAPER2], np.uint8)
    for side, u in ((1, seg(f, 0, .62)), (-1, seg(f, .38, 1))):
        th = math.pi * (1 - ease(u)); c, s = math.cos(th), math.sin(th); k = 1 / (1 - s * w / 3400); hx = 2 * w if side > 0 else w; xe = hx + side * w * c * k; top, bot = H / 2 - H / 2 * k, H / 2 + H / 2 * k
        if abs(xe - hx) < 2: continue
        src = (img[:, 2 * w:] if side > 0 else img[:, :w]) if c > 0 else blank
        a = [(0, 0), (w, 0), (w, H), (0, H)] if (side > 0) else [(w, 0), (0, 0), (0, H), (w, H)]
        M = cv2.getPerspectiveTransform(np.float32(a), np.float32([(hx, 0), (xe, top), (xe, bot), (hx, H)]))
        cv2.warpPerspective(cv2.convertScaleAbs(src, alpha=1 - .34 * s - (.06 if c < 0 else 0)), M, (W, H), fr, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_TRANSPARENT)
    blit(cr, fr)


def as_page(draw):
    """Draw a page off screen; gives an RGB frame."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s); draw(c); printed(c); s.flush()
    return cv2.cvtColor(np.ndarray((H, W, 4), np.uint8, s.get_data()).copy(), cv2.COLOR_BGRA2RGB)


# ---------------------------------------------------------------- the ship. Units are feet: x from the front (0) to the back (729), y from the keel up
HATCH = [98 + 24 * i for i in range(21)]                    # centre of hatch i + 1: 24 feet apart, as in the report
CUTB, CUTS = 276, 476                                       # the bow piece ends here, the stern piece starts here (253 feet from the back)


@functools.lru_cache(None)
def torn(which):
    r = np.random.default_rng(7 if which == 'bow' else 9); y = np.arange(-6, 50, 2.6)
    x = CUTB + 5 * (y / 39 - .4) if which == 'bow' else CUTS + 20 * np.clip(y / 39, 0, 1.1) ** 1.5
    return np.c_[x + r.uniform(-4.5, 4.5, len(y)) * (1 + .4 * (np.arange(len(y)) % 2)), y]


def cut(cr, part):
    """Clip to one part of the ship."""
    B, S = torn('bow'), torn('stern')
    if part == 'bow': P = [(-60, -40), (CUTB - 6, -40)] + [tuple(q) for q in B] + [(CUTB + 6, 150), (-60, 150)]
    elif part == 'stern': P = [(800, -40), (CUTS, -40)] + [tuple(q) for q in S] + [(CUTS + 24, 150), (800, 150)]
    elif part == 'mid': P = [tuple(q) for q in B] + [tuple(q) for q in S[::-1]]
    else: return
    poly(cr, P); cr.clip()


def hull_path(cr):
    cr.move_to(3, 53); cr.line_to(6, 6); cr.curve_to(7, 1, 10, 0, 16, 0); cr.line_to(686, 0); cr.curve_to(702, 1, 706, 9, 712, 16); cr.curve_to(718, 21, 727, 22, 729, 25); cr.line_to(730, 43); cr.line_to(716, 40.5)
    cr.line_to(604, 39); cr.line_to(74, 39); cr.line_to(72, 51.5); cr.curve_to(50, 51.5, 25, 52, 3, 53); cr.close_path()


def ship(cr, s, part='all', a=1.0, name=True, lw=1.7, nums=False, mono=None, load=True):
    """Side view, the bow on the left, in a context already scaled to feet (y up). s = pixels per foot, for the lines."""
    cr.save(); cut(cr, part); L = lambda px: cr.set_line_width(px / s); ink = lambda k=1.0: cr.set_source_rgba(*(mono or INK), a * k); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    def box(P, fill):
        poly(cr, P); mono or cr.set_source_rgba(*fill, a); mono and cr.set_source_rgba(*mono, a); cr.fill_preserve(); ink(); L(lw * .8); cr.stroke()
    if part in ('all', 'stern'):                             # rudder and propeller
        box([(712, 2), (722, 2), (722, 21), (713, 19)], mix(HULLD, INK, .3)); cr.save(); cr.translate(708.5, 10); mono or cr.set_source_rgba(*hexc('#C99A3A'), a); [(cr.save(), cr.scale(.42, 1), cr.rotate(q), cr.translate(0, 5), cr.scale(2.3, 5), cr.arc(0, 0, 1, 0, 7), cr.restore(), cr.fill()) for q in (.3, 1.87, 3.44, 5.0)]; cr.restore()
    ink(.9); L(lw)
    for P in ([(39, 74), (39, 101)], [(34, 95), (44, 95)], [(688, 60), (688, 93)], [(39, 98), (75, 40)], [(688, 90), (600, 41)]): poly(cr, P, False); cr.stroke()
    wh = WHITE; box([(20, 52), (20, 62), (68, 62), (68, 52)], wh); box([(25, 62), (25, 69.5), (53, 69.5), (53, 62)], wh); box([(28, 69.5), (27, 76), (50, 76), (49, 69.5)], wh); box([(25.5, 76), (25.5, 77.6), (52, 77.6), (52, 76)], mix(wh, INK, .25))
    box([(606, 39), (606, 51), (716, 51), (716, 40)], wh); box([(614, 51), (614, 60), (704, 60), (704, 51)], wh); box([(648, 60), (650, 84), (665, 84), (667, 60)], HULLD); box([(649.4, 76), (649.8, 81), (665.4, 81), (665.8, 76)], MUST)
    if not mono:
        cr.set_source_rgba(*hexc('#2B3B44'), a); [cr.rectangle(29.4 + i * 4.0, 71.2, 2.9, 3.0) for i in range(5)]; [cr.rectangle(24 + i * 5.2, 56, 2.2, 2.2) for i in range(8)]; [cr.rectangle(611 + i * 7.4, 44, 2.4, 2.4) for i in range(14)]; [cr.rectangle(620 + i * 7.4, 54.6, 2.4, 2.4) for i in range(11)]; cr.fill()
        cr.set_source_rgba(*mix(wh, INK, .16), a); cr.rectangle(626, 60.4, 17, 4); cr.rectangle(672, 60.4, 17, 4); cr.fill()
    hull_path(cr); q = cairo.LinearGradient(0, 53, 0, 0); q.add_color_stop_rgba(0, *mix(HULL, ORANGE, .16), a); q.add_color_stop_rgba(.55, *HULL, a); q.add_color_stop_rgba(1, *HULLD, a); mono and cr.set_source_rgba(*mono, a) or (not mono and cr.set_source(q)); cr.fill()
    if not mono:
        cr.save(); hull_path(cr); cr.clip(); load and (cr.set_source_rgba(*HULLD, a * .55), cr.rectangle(-5, -5, 750, 32.2), cr.fill()); cr.set_source_rgba(*INK, a * .16); L(1.1)
        for y in (6, 13, 20, 27.2, 33): cr.move_to(0, y); cr.line_to(730, y); cr.stroke()
        for x in range(24, 729, 48): cr.move_to(x, 0); cr.line_to(x, 39); cr.stroke()
        cr.restore()
    hull_path(cr); ink(); L(lw); cr.stroke()
    for i, c in enumerate(HATCH): box([(c - 5.5, 39.2), (c - 5.5, 42.4), (c + 5.5, 42.4), (c + 5.5, 39.2)], mix(HULLD, MUDL, .55))
    if name and not mono: cr.save(); cr.translate(13, 43.2); cr.scale(1, -1); put(cr, 'EDMUND FITZGERALD', 0, 0, 5.0, BOLD, WHITE, a); cr.restore()
    if nums:
        for i, c in enumerate(HATCH): cr.save(); cr.translate(c, 46); cr.scale(1, -1); put(cr, str(i + 1), 0, 0, 9, BOLD, INK, a, 'c'); cr.restore()
    cr.restore()


def side(cr, x, y, s, part='all', a=1.0, rot=0.0, px=0.0, py=0.0, flip=False, **k):
    """Put the side view on the page: foot (px, py) of the ship at the pixel (x, y), turned by rot; flip = upside down."""
    cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, -s if not flip else s); cr.translate(-px, -py); ship(cr, s, part, a, **k); cr.restore()


def ghost(cr, x, y, s, part, a=1.0, t=0.0, c=INK, fill=None):
    """The outline of a part that isn't there: dashes that walk slowly, with light hatching."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s, -s); cr.save(); cut(cr, part); hull_path(cr); cr.clip(); fill and (cr.set_source_rgba(*fill), cr.paint())
    cr.set_source_rgba(*c, .20 * a); cr.set_line_width(1.6 / s); [(cr.move_to(q, -4), cr.line_to(q + 48, 44), cr.stroke()) for q in np.arange(CUTB - 60, CUTS + 40, 9 if s > 1.6 else 14)]; cr.restore()
    B, S = torn('bow'), torn('stern'); P = [tuple(q) for q in B if -1 < q[1] < 40] + [tuple(q) for q in S[::-1] if -1 < q[1] < 40]; poly(cr, P); cr.set_source_rgba(*c, a); cr.set_line_width(3.2 / s); cr.set_dash([11 / s, 8 / s], -t * 14 / s); cr.stroke(); cr.restore()


def tape(cr, x, y, s, f0=0.0, f1=729.0, a=1.0, h=50, labels=True, c=MUST):
    """The yellow tape measure, from foot f0 to foot f1."""
    if a <= 0 or f1 <= f0: return
    X = lambda ft: x + ft * s; cr.set_source_rgba(*mix(c, INK, .35), a * .35); cr.rectangle(X(f0) + 3, y + 6, (f1 - f0) * s, h); cr.fill(); cr.set_source_rgba(*c, a); cr.rectangle(X(f0), y, (f1 - f0) * s, h); cr.fill()
    cr.set_source_rgba(*INK, a)
    for k in range(int(math.ceil(f0 / 10)), int(f1 // 10) + 1):
        if s * 10 < 9 and k % 5: continue
        l = h * (.52 if k % 10 == 0 else .38 if k % 5 == 0 else .22); cr.rectangle(X(k * 10) - 1.1, y, 2.2, l)
    cr.fill()
    if labels:
        for k in range(0, 8):
            if f0 <= k * 100 <= f1 - 14 / s: put(cr, str(k * 100), X(k * 100) + 8, y + h - 9, h * .46, BOLD, INK, a)


def bracket(cr, x0, x1, y, s, label, size=64, a=1.0, c=INK, up=True, fam=HEAD, sub=None):
    if a <= 0: return
    k = -1 if up else 1; cr.set_source_rgba(*c, a); cr.set_line_width(5); poly(cr, [(x0 + 3, y), (x0 + 3, y + 20 * k), (x1 - 3, y + 20 * k), (x1 - 3, y)], False); cr.stroke()
    yy = y + (-38 if up else 34 + size * .74); put(cr, label, (x0 + x1) / 2, yy - (size * .52 if sub and up else 0), size, fam, c, a, 'c'); sub and put(cr, sub, (x0 + x1) / 2, yy + (0 if up else size * .56), size * .44, BODY, c, a, 'c')


# ---------------------------------------------------------------- pictures and film
_IMG, _HALF, _CAP, _INKED = {}, {}, {}, {}


def load(path):
    if path not in _IMG:
        im = cv2.imread(os.path.join(ROOT, path), cv2.IMREAD_COLOR)
        if im is None: raise SystemExit('no picture: ' + path)
        if len(_IMG) > 6: k0 = next(iter(_IMG)); _HALF.pop(k0, None); _IMG.pop(k0)
        _IMG[path] = cv2.cvtColor(im, cv2.COLOR_BGR2RGB)
    return _IMG[path]


def kenburns(im, t, d, z0, z1, fx0, fy0, fx1=None, fy1=None, size=(W, H), key=None):
    w, h = size; f = ease(t / d) * .5 + (t / d) * .5 if d > 0 else 0; z = z0 * (z1 / z0) ** f; ih, iw = im.shape[:2]; s = max(w / iw, h / ih) * z; fx1 = fx0 if fx1 is None else fx1; fy1 = fy0 if fy1 is None else fy1
    cw, ch = w / s, h / s; cx = min(max((fx0 + (fx1 - fx0) * f) * iw, cw / 2), iw - cw / 2); cy = min(max((fy0 + (fy1 - fy0) * f) * ih, ch / 2), ih - ch / 2)
    if s < .5 and key: im = _HALF.get(key) if key in _HALF else _HALF.setdefault(key, cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); s *= 2; cx /= 2; cy /= 2; cw /= 2; ch /= 2; cw, ch = w / s, h / s
    M = np.array([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]], np.float64)
    return cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def missing(cr, name, x=0, y=0, w=W, h=H):
    cr.set_source_rgb(*mix(TEAL, INK, .3)); cr.rectangle(x, y, w, h); cr.fill(); put(cr, 'FLOW PICTURE ' + name, x + w / 2, y + h / 2, min(80, w / 12), BOLD, WHITE, .9, 'c')


def cam(kv, z='1.02>1.10'):
    z0, z1 = [float(v) for v in kv.get('z', z).split('>')]; return dict(z0=z0, z1=z1, fx0=fl(kv, 'fx', .5), fy0=fl(kv, 'fy', .5), fx1=fl(kv, 'fx1', fl(kv, 'fx', .5)), fy1=fl(kv, 'fy1', fl(kv, 'fy', .5)))


def ring(cr, kv, t):
    """A hand-drawn ring: x, y, rx, ry in frame fractions @ time."""
    q, _, a = kv['ring'].partition('@'); x, y, rx, ry = [float(v) for v in q.split(',')]; a = float(a or .8); f = ease(seg(t, a, a + .7)); n = max(2, int(60 * f))
    if f > 0: poly(cr, [(x * W + rx * W * math.cos(u) * (1 + .02 * math.sin(3 * u)), y * H + ry * H * math.sin(u)) for u in np.linspace(-2.2, 4.3, 60)[:n]], False); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_source_rgba(*MUST, 1); cr.set_line_width(9); cr.stroke()


def words(cr, kv, t):
    """Big words on a picture, on a strip of paper: cap=line|line, at=time, al=l/r, y."""
    if not kv.get('cap'): return
    a = on(t, fl(kv, 'cat', .3), .45); L = kv['cap'].split('|'); sz = fl(kv, 'cs', 84); font(cr, HEAD, sz); w = max(tw(cr, l) for l in L); lh = sz * 1.10; h = lh * len(L) + sz * .42; al = kv.get('al', 'l'); x = 70 if al == 'l' else W - 70 - w - sz * .7; y = fl(kv, 'cy', 74)
    if a > 0: cr.save(); cr.translate((1 - a) * (-60 if al == 'l' else 60), 0); cr.set_source_rgba(*PAPER, .96 * a); cr.rectangle(x, y, w + sz * .7, h); cr.fill(); stripes(cr, x, y + h, w + sz * .7, 5, a=a); [put(cr, l, x + sz * .35, y + sz * .98 + i * lh, sz, HEAD, INK, a) for i, l in enumerate(L)]; cr.restore()


def pic(cr, t, d, kv):
    p = kv['file']
    if not os.path.exists(os.path.join(ROOT, p)): missing(cr, os.path.basename(p)[:3])
    else: blit(cr, kenburns(load(p), t, d, key=p, **cam(kv)))
    if kv.get('ring'): ring(cr, kv, t)
    words(cr, kv, t); tag(cr, kv.get('kind', 'ILLUSTRATION'), kv.get('line', ''), on(t, .2))


def frame_(cr, kv, name, t, d, x, y, w, h, im=None):
    """A picture glued on the page, with a thin border."""
    cr.set_source_rgba(*INK, .22); cr.rectangle(x + 9, y + 11, w, h); cr.fill(); p = kv.get('file', '')
    if im is None and not os.path.exists(os.path.join(ROOT, p)): missing(cr, os.path.basename(p)[:3], x, y, w, h)
    else: blit(cr, kenburns(load(p) if im is None else im, t, d, size=(int(w), int(h)), key=p if im is None else None, **cam(kv)), x, y)
    cr.set_source_rgba(*WHITE, 1); cr.set_line_width(14); cr.rectangle(x, y, w, h); cr.stroke()


def plate(cr, t, d, kv):
    """A picture on the page, words beside it. big, sub (| = new line), side = l/r (where the picture is); b1, b2 = times."""
    page(cr, hexc(kv['bg']) if kv.get('bg') else PAPER); l = kv.get('side', 'l') == 'l'; w, h = 1130, 760; x = 80 if l else W - 80 - w; y = 120; frame_(cr, kv, '', t, d, x, y, w, h); tx = x + w + 60 if l else 80; tw_ = W - w - 220
    stripes(cr, tx, 128, tw_, 9, a=on(t, .1)); a = on(t, fl(kv, 'b1', .3)); y1 = para(cr, kv.get('big', ''), tx, 270, fl(kv, 'bs', 92), tw_, HEAD, INK, a, 1.06); para(cr, kv.get('sub', ''), tx, y1 + 6, fl(kv, 'ss', 40), tw_, BODY, INK, on(t, fl(kv, 'b2', .8)))
    printed(cr); tag(cr, kv.get('kind', 'ILLUSTRATION'), kv.get('line', ''), on(t, .2))


def film(cr, t, d, kv):
    """The Navy's colour film of 1966. in = second in the film; mode = full | tv (on an old television set, on the page)."""
    p = os.path.join(V19, 'footage', 'video', 'curv-1966.mp4'); n = int((fl(kv, 'in', 0) + t * fl(kv, 'sp', 1.0)) * 30000 / 1001); c = _CAP.get(p)
    if c is None: c = _CAP[p] = [cv2.VideoCapture(p), -1, None]
    if n != c[1]:
        if not c[1] < n <= c[1] + 5: c[0].set(cv2.CAP_PROP_POS_FRAMES, n); c[1] = n - 1
        while c[1] < n: ok, f = c[0].read(); c[1] += 1; c[2] = f if ok else c[2]
    fr = cv2.cvtColor(c[2][10:470, 14:706], cv2.COLOR_BGR2RGB); fr = cv2.resize(fr, (1280, 960), interpolation=cv2.INTER_CUBIC); b = cv2.GaussianBlur(fr, (0, 0), 2.2); fr = cv2.addWeighted(fr, 1.45, b, -.45, 0)
    q = np.arange(256, dtype=np.float32) / 255; g = fl(kv, 'g', 1.0); fr = cv2.LUT(fr, np.clip(255 * ((q ** g - .5) * 1.06 + .5), 0, 255).astype(np.uint8))
    if kv.get('mode') == 'tv':
        page(cr, TEAL); x, y, w, h = 420, 80, 1080, 800; cr.set_source_rgba(*INK, .35); rrect(cr, x - 50, y - 24, w + 116, h + 70, 60); cr.fill(); cr.set_source_rgb(*hexc('#3A3F42')); rrect(cr, x - 60, y - 40, w + 120, h + 80, 60); cr.fill(); cr.save(); rrect(cr, x, y, w, h, 90); cr.clip(); blit(cr, kenburns(fr, t, d, size=(w, h), **cam(kv, '1.0>1.05')), x, y); cr.restore(); printed(cr)
    else: blit(cr, kenburns(fr, t, d, **cam(kv, '1.0>1.06')))
    words(cr, kv, t); tag(cr, 'REAL FILM', kv.get('line', '1966. An earlier robot of the same kind. U.S. Navy'), on(t, .2))


# ---------------------------------------------------------------- the file: pages and pen drawings
@functools.lru_cache(maxsize=6)
def scan(p):
    """A page of the slide talk without the black border."""
    g = cv2.imread(os.path.join(FILE, 'pages', f'slide-talk-{p}.jpg')); g = cv2.cvtColor(g, cv2.COLOR_BGR2RGB); m = cv2.cvtColor(g, cv2.COLOR_RGB2GRAY) > 120; ys, xs = np.where(m.mean(1) > .5)[0], np.where(m.mean(0) > .5)[0]
    return g[ys[0] + 6:ys[-1] - 6, xs[0] + 6:xs[-1] - 6].copy()


def camera(cr, im, t, d, kv, bg, m0=.2, m1=None):
    """The page lies on the table; a, b = centre x, centre y, width (all in page widths and heights). Gives the map page > frame."""
    ih, iw = im.shape[:2]; A = [float(v) for v in kv.get('a', '.5,.5,1.2').split(',')]; B = [float(v) for v in kv.get('b', kv.get('a', '.5,.5,1.2')).split(',')]; f = ease(seg(t, fl(kv, 'm0', m0), fl(kv, 'm1', m1 or d)))
    cx, cy = [A[i] + (B[i] - A[i]) * f for i in (0, 1)]; wd = math.exp(math.log(A[2]) + (math.log(B[2]) - math.log(A[2])) * f); s = W / (wd * iw); M = np.array([[s, 0, W / 2 - cx * iw * s], [0, s, H / 2 - cy * ih * s]])
    page(cr, bg); a, sf = pixels(cr); x0, y0 = M[0, 2], M[1, 2]; cr.set_source_rgba(*INK, .30); cr.rectangle(x0 + 12, y0 + 14, iw * s, ih * s); cr.fill(); sf.flush()
    fr = cv2.cvtColor(a, cv2.COLOR_BGRA2BGR); cv2.warpAffine(im[:, :, ::-1], M, (W, H), fr, flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_TRANSPARENT); a[:, :, :3] = fr; sf.mark_dirty()
    return lambda x, y: (x * iw * s + M[0, 2], y * ih * s + M[1, 2])


@functools.lru_cache(None)
def page_words(key): return json.load(open(os.path.join(FILE, 'words.json')))[key]


def where(key, phrase):
    """The boxes (one a line) of a phrase on a page."""
    n = lambda w: re.sub(r'[^a-z0-9]', '', w.lower()); W_ = [w for w in page_words(key) if n(w[0]) and (w[1] > .33 or not key.startswith('talk'))]; p = [n(w) for w in phrase.split() if n(w)]
    import difflib
    t0 = ' '.join(p); best = (0, 0, 0)
    for m in range(max(1, len(p) - 2), len(p) + 5):
        for i in range(len(W_) - m + 1):
            if best[0] >= 1: break
            if abs(len(''.join(n(w[0]) for w in W_[i:i + m])) - len(''.join(p))) > 9: continue
            r = difflib.SequenceMatcher(None, t0, ' '.join(n(w[0]) for w in W_[i:i + m])).ratio(); best = max(best, (r, i, m))
    if best[0] < .84: raise SystemExit(f'not on page {key}: {phrase}')
    o = {}; [o.setdefault(w[5], []).append(w) for w in W_[best[1]:best[1] + best[2]]]; return [(min(w[1] for w in L) - .006, min(w[2] for w in L) - .003, max(w[3] for w in L) + .006, max(w[4] for w in L) + .003) for L in o.values()]


def mark(cr, P, boxes, t, key=None):
    """Yellow marker: x0,y0,x1,y1@time (page fractions) or the words themselves@time | ..."""
    L = []
    for b in [q for q in boxes.split('|') if q]:
        q, _, a = b.partition('@')
        if re.match(r'^[\d.,\s-]+$', q) and q.count(',') == 3: L.append(b); continue
        t0 = float(a or .8)
        for x in where(key, q): L.append(','.join(f'{v:.4f}' for v in x) + f'@{t0:.2f}'); t0 += max(.35, (x[2] - x[0]) * 1.1)
    for b in L:
        q, _, a = b.partition('@'); x0, y0, x1, y1 = [float(v) for v in q.split(',')]; f = ease(seg(t, float(a or .8), float(a or .8) + max(.35, (x1 - x0) * 1.1))); A, B = P(x0, y0), P(x1, y1)
        if f > 0: cr.save(); cr.set_operator(cairo.OPERATOR_MULTIPLY); cr.set_source_rgba(*mix(MUST, WHITE, .25), .95); cr.rectangle(A[0], A[1], (B[0] - A[0]) * f, B[1] - A[1]); cr.fill(); cr.restore()


def strip(cr, s, a, who='', size=58, y=None, width=1500):
    """A line to read, on a strip of paper at the bottom."""
    if a <= 0 or not s: return
    font(cr, SEMI, size); L = [q for part in s.split('|') for q in wrap(cr, part, width)]; h = len(L) * size * 1.22 + size * .85 + (40 if who else 0); w = max(tw(cr, l) for l in L) + 110; y = H - 110 - h if y is None else y; x = (W - w) / 2
    cr.set_source_rgba(*INK, .28 * a); cr.rectangle(x + 8, y + 10, w, h); cr.fill(); cr.set_source_rgba(*WHITE, a); cr.rectangle(x, y, w, h); cr.fill(); stripes(cr, x, y, w, 4, a=a)
    for i, l in enumerate(L): put(cr, l, W / 2, y + size * 1.22 + i * size * 1.22, size, SEMI, INK, a, 'c')
    who and put(cr, who, W / 2, y + h - 20, 28, BODY, INK2, a, 'c')


def file_(cr, t, d, kv):
    P = camera(cr, scan(int(kv['p'])), t, d, kv, TEAL); mark(cr, P, kv.get('hl', ''), t, 'talk' + kv['p']); printed(cr)
    strip(cr, kv.get('say', ''), on(t, fl(kv, 'sat', .6)), kv.get('who', '')); tag(cr, 'FILE', kv.get('line', 'The slide talk, U.S. Coast Guard. National Archives'), on(t, .2))


@functools.lru_cache(maxsize=12)
def pen(p, box):
    """One pen drawing from the file as ink: (opacity, time 0..1 at which each part is drawn). Strokes are followed along the line."""
    if p.startswith('fig'): g = cv2.imread(os.path.join(FILE, 'drawings', p + '.jpg'), 0)
    else: g = cv2.cvtColor(scan(int(p)), cv2.COLOR_RGB2GRAY)
    h, w = g.shape; x0, y0, x1, y1 = box; g = g[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; bg = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)); bg = cv2.GaussianBlur(bg, (0, 0), 9)
    ink = np.clip((bg.astype(np.float32) - g - 26) / 70, 0, 1); m = (ink > .22).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((2, 2), np.uint8)), connectivity=8)
    T = np.full(g.shape, 2.0, np.float32); parts = [k for k in range(1, n) if st[k, 4] > 9]; ink[np.isin(lab, [k for k in range(1, n) if st[k, 4] <= 9])] = 0; parts.sort(key=lambda k: st[k, 0] + .35 * st[k, 1]); tot = sum(st[k, 4] for k in parts); acc = 0
    for k in parts:
        ys, xs = np.where(lab == k); i0 = np.lexsort((ys, xs))[0]; D = {(ys[i0], xs[i0]): 0}; q = [(ys[i0], xs[i0])]; S = set(zip(ys.tolist(), xs.tolist()))
        for a in q:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    b = (a[0] + dy, a[1] + dx)
                    if b in S and b not in D: D[b] = D[a] + 1; q.append(b)
        mx = max(D.values()) or 1; L = st[k, 4] / tot
        for (y, x), v in D.items(): T[y, x] = acc + L * v / mx
        acc += L
    T = cv2.erode(T, np.ones((3, 3), np.uint8)); return ink, T


def inked(cr, p, box, x, y, w, f=1.0, c=INK, a=1.0):
    """Lay a pen drawing on the page, w pixels wide, drawn as far as f (0..1)."""
    k = (p, box, int(w))
    if k not in _INKED:
        ink, T = pen(p, box); s = w / ink.shape[1]; sz = (int(w), int(ink.shape[0] * s)); I = cv2.resize(ink, sz, interpolation=cv2.INTER_CUBIC); I = np.clip((cv2.GaussianBlur(I, (0, 0), max(.6, s * .22)) - .16) / .42, 0, 1); T2 = cv2.resize(T, sz, interpolation=cv2.INTER_NEAREST); T2 = cv2.erode(T2, np.ones((max(3, int(s * 2)) | 1,) * 2, np.uint8))
        if len(_INKED) > 8: _INKED.pop(next(iter(_INKED)))
        _INKED[k] = (I.astype(np.float32), T2)
    I, T = _INKED[k]; A = I if f >= 1 else I * np.clip((f * 1.03 - T) / .03, 0, 1)
    m = (A * 255 * a).astype(np.uint8); st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, m.shape[1]); buf = np.zeros((m.shape[0], st), np.uint8); buf[:, :m.shape[1]] = m
    cr.set_source_rgba(*c, 1); cr.mask_surface(cairo.ImageSurface.create_for_data(memoryview(buf), cairo.FORMAT_A8, m.shape[1], m.shape[0], st), x, y); return m.shape[0]


def bx(kv, k='box'): return tuple(float(v) for v in kv[k].split(','))


# the three pieces in the drawing on page 340, box .10,.475,.375,.625 (fractions of the box)
PIECES = {'stern': [(.335, .312), (.184, .335), (.148, .355), (.137, .405), (.149, .424), (.187, .433), (.270, .431), (.330, .414)], 'mid': [(.412, .262), (.384, .318), (.386, .352), (.402, .372), (.449, .400), (.518, .410), (.544, .374), (.542, .342), (.510, .326), (.432, .258)],
          'midbox': [(.372, .345), (.405, .238), (.440, .238), (.562, .335), (.545, .430), (.440, .418), (.372, .372)], 'bow': [(.404, .512), (.495, .488), (.536, .600), (.548, .690), (.542, .742), (.528, .778), (.500, .776), (.462, .750), (.438, .660)]}


def sketch(cr, t, d, kv):
    """One small pen drawing, large, drawn again on the page. p, box (page fractions); w; big, sub = words; al = where the drawing is."""
    page(cr, hexc(kv['bg']) if kv.get('bg') else PAPER); w = fl(kv, 'w', 1000); al = kv.get('al', 'c'); x = {'l': 110, 'c': (W - w) / 2, 'r': W - 110 - w}[al]; b = bx(kv); f = seg(t, fl(kv, 'd0', .15), fl(kv, 'd1', 1.7)); z = 1 + .035 * (t / max(d, .1))
    I = pen(kv['p'], b)[0]; h = w * I.shape[0] / I.shape[1]; y = fl(kv, 'y', (H - 90 - h) / 2 + 10); cr.save(); cr.translate(x + w / 2, y + h / 2); cr.scale(z, z); cr.translate(-x - w / 2, -y - h / 2)
    if kv.get('card', '1') == '1': cr.set_source_rgba(*INK, .16); cr.rectangle(x - 26, y - 20, w + 70, h + 64); cr.fill(); cr.set_source_rgba(*WHITE, 1); cr.rectangle(x - 40, y - 34, w + 80, h + 68); cr.fill()
    for q in [q for q in kv.get('tint', '').split('|') if q]: k, _, t0 = q.partition('@'); a_ = on(t, float(t0 or 0)); a_ > 0 and (poly(cr, [(x + u * w, y + v * h) for u, v in PIECES[k]]), cr.set_source_rgba(*(mix(MUST, WHITE, .1) if k == 'mid' else mix(HULL, WHITE, .45)), a_), cr.fill())
    inked(cr, kv['p'], b, x, y, w, f); g_ = on(t, fl(kv, 'gone', 1e9), .7)
    if g_ > 0: poly(cr, [(x + u * w, y + v * h) for u, v in PIECES['midbox']]); cr.set_source_rgba(*WHITE, g_); cr.fill(); poly(cr, [(x + u * w, y + v * h) for u, v in PIECES['mid']]); cr.set_source_rgba(*RUST, g_ * .9); cr.set_line_width(5); cr.set_dash([14, 11], -t * 14); cr.stroke(); cr.set_dash([]); put(cr, '?', x + .468 * w, y + .36 * h, 84, HEAD, RUST, g_, 'c')
    for q in [q for q in kv.get('labs', '').split('|') if q]: k, _, t0 = q.partition('@'); s_, u, v, al_ = [z_.strip() for z_ in k.split(',')]; put(cr, s_, x + float(u) * w, y + float(v) * h, fl(kv, 'ls', 50), HEAD, INK, on(t, float(t0 or 0)), al_)
    cr.restore(); tx = {'l': x + w + 90, 'r': 110, 'c': 110}[al]; wd = W - w - 330
    if al != 'c': yy = fl(kv, 'ty', 330); stripes(cr, tx, yy - 150, wd, 9, a=on(t, .1)); y1 = para(cr, kv.get('big', ''), tx, yy, fl(kv, 'bs', 92), wd, HEAD, INK, on(t, fl(kv, 'b1', .3)), 1.06); para(cr, kv.get('sub', ''), tx, y1 + 10, fl(kv, 'ss', 40), wd, BODY, INK, on(t, fl(kv, 'b2', .8)))
    printed(cr); al == 'c' and strip(cr, kv.get('say', ''), on(t, fl(kv, 'sat', .6)), kv.get('who', '')); tag(cr, 'FILE', kv.get('line', 'The slide talk, U.S. Coast Guard. National Archives'), on(t, .2))


# ---------------------------------------------------------------- the official drawings of 1977, printed in colour (the colour is ours)
SEA_ = hexc('#C5DFD6'); BRONZE = hexc('#D0A347')
TINT = {
    '07': [('bg', SEA_), (MUDL, [(0, 1340), (0, 724), (80, 702), (128, 664), (160, 656), (160, 600), (1466, 600), (1500, 628), (1540, 650), (1620, 690), (1796, 712), (1796, 1340)]),
           (mix(MUDL, MUD, .35), [(196, 562), (206, 505), (262, 470), (300, 448), (345, 468), (640, 470), (810, 466), (1034, 466), (1010, 556)]),
           (HULL, [(160, 584), (192, 561), (1000, 560), (1330, 537), (1457, 506), (1466, 628), (1400, 656), (1350, 662), (1292, 684), (1222, 672), (1180, 690), (1100, 688), (990, 698), (890, 677), (830, 696), (770, 679), (700, 698), (600, 682), (500, 690), (400, 681), (345, 694), (250, 681), (190, 690), (160, 690)]),
           (mix(HULL, ORANGE, .22), [(1008, 556), (1040, 481), (1232, 480), (1270, 453), (1380, 441), (1455, 416), (1457, 506), (1330, 537), (1060, 557)]),
           (WHITE, [(1030, 432), (1042, 404), (1130, 366), (1124, 311), (1180, 293), (1210, 293), (1300, 268), (1322, 300), (1303, 386), (1326, 408), (1322, 432), (1262, 455), (1232, 479), (1040, 477)])],
    '11': [('bg', SEA_), (MUDL, [(0, 1340), (0, 540), (130, 520), (230, 512), (330, 464), (400, 518), (480, 580), (570, 676), (650, 736), (700, 800), (790, 862), (850, 892), (900, 972), (920, 1012), (1050, 1064), (1180, 1052), (1420, 990), (1796, 960), (1796, 1330)]),
           (HULL, [(332, 466), (322, 392), (332, 300), (352, 256), (500, 250), (650, 246), (720, 285), (800, 345), (860, 420), (940, 565), (980, 606), (1045, 690), (1095, 770), (1130, 850), (1141, 910), (1134, 965), (1100, 1042), (1050, 1062), (980, 1042), (920, 1012), (900, 972), (850, 892), (790, 862), (750, 822), (700, 800), (650, 736), (610, 700), (570, 676), (520, 612), (480, 580), (440, 550), (400, 518)]),
           (mix(WHITE, HULL, .12), [(900, 973), (960, 990), (1020, 992), (1080, 978), (1125, 935), (1141, 905), (1136, 962), (1112, 1004), (1050, 1028), (960, 1018), (912, 1000)]),
           ('ell', BRONZE, (976, 652, 15, 16)), ('ell', BRONZE, (1022, 668, 25, 26)), ('ell', BRONZE, (949, 681, 34, 37)), ('ell', BRONZE, (964, 743, 28, 28)), ('ell', BRONZE, (986, 706, 16, 18)), (HULLD, [(993, 660), (1000, 645), (1046, 698), (1041, 836), (984, 802)])],
    '10': [('bg', mix(SEA_, MUDL, .35)), (mix(MUDL, SEA_, .15), [(0, 1330), (0, 640), (120, 600), (165, 590), (350, 715), (600, 850), (720, 902), (1015, 800), (1200, 790), (1450, 850), (1796, 880), (1796, 1330)]),
           (HULL, [(165, 590), (164, 520), (200, 475), (262, 468), (292, 386), (540, 480), (780, 590), (1005, 700), (1050, 718), (1016, 830), (795, 830), (722, 902), (600, 850), (480, 790), (350, 715), (230, 640)]),
           (mix(HULLD, INK, .45), [(796, 790), (812, 752), (850, 742), (905, 752), (1000, 738), (1022, 742), (1014, 832), (988, 800), (900, 812), (862, 826), (812, 852), (772, 896), (756, 898), (792, 820)]),
           (BRONZE, [(252, 412), (268, 400), (288, 402), (290, 424), (278, 438), (286, 458), (274, 472), (258, 466), (262, 444), (252, 430)]), (HULLD, [(232, 456), (248, 376), (266, 382), (258, 412), (256, 466)]),
           (MUST, [(362, 864), (508, 818), (524, 834), (392, 886)], 'f1'), (MUST, [(404, 888), (578, 850), (594, 868), (430, 912)], 'f2'), (MUST, [(440, 930), (606, 884), (628, 898), (470, 952)], 'f3')],
    '08': [('bg', SEA_), (MUDL, [(0, 1340), (0, 690), (250, 652), (330, 618), (400, 650), (420, 800), (480, 900), (560, 950), (640, 975), (780, 1010), (900, 900), (990, 860), (1020, 700), (1100, 742), (1200, 800), (1796, 870), (1796, 1340)]),
           (mix(MUDL, MUD, .35), [(440, 335), (520, 328), (655, 345), (648, 445), (540, 457), (470, 462), (430, 556), (408, 520), (412, 430)]),
           (HULL, [(404, 430), (395, 520), (388, 620), (392, 700), (402, 760), (440, 850), (500, 922), (620, 975), (780, 1032), (800, 1004), (900, 900), (985, 872), (1000, 760), (1026, 604), (1000, 556), (985, 512), (950, 550), (900, 562), (800, 562), (700, 550), (600, 525), (520, 490), (474, 462), (440, 520), (432, 480), (425, 430)]),
           (WHITE, [(474, 462), (520, 490), (600, 525), (700, 550), (800, 562), (900, 562), (950, 550), (985, 512), (975, 480), (900, 475), (872, 455), (870, 430), (890, 410), (880, 345), (780, 335), (660, 318), (650, 350), (652, 395), (645, 440), (640, 465), (540, 455)])],
    '09': [('bg', SEA_), (MUDL, [(0, 1340), (0, 1150), (310, 1100), (380, 1010), (480, 960), (540, 950), (520, 1000), (530, 1080), (640, 1095), (760, 1090), (900, 1120), (1000, 1140), (1060, 1166), (1152, 1100), (1145, 1000), (1120, 900), (1100, 830), (1200, 850), (1300, 990), (1796, 1050), (1796, 1340)]),
           (MUDL, [(420, 700), (480, 660), (560, 690), (545, 860), (520, 1000), (380, 1010), (330, 900)]), (mix(MUDL, MUD, .35), [(484, 690), (700, 655), (960, 604), (1000, 640), (1095, 800), (1118, 905), (1100, 960), (540, 988), (520, 1000), (540, 860), (500, 760)]),
           (mix(HULLD, INK, .35), [(536, 985), (700, 965), (900, 945), (1108, 935), (1062, 985), (990, 1010), (1000, 1130), (900, 1120), (850, 1095), (700, 1085), (540, 1082), (530, 1030)]),
           (HULL, [(880, 420), (905, 460), (960, 530), (1000, 640), (1050, 740), (1095, 800), (1122, 905), (1146, 1000), (1160, 1100), (1060, 1162), (1000, 1140), (990, 1010), (1062, 985), (1110, 950), (1118, 905), (1090, 800), (995, 645), (965, 600), (958, 530), (920, 480)]),
           (WHITE, [(482, 700), (470, 600), (500, 500), (520, 430), (600, 410), (585, 330), (620, 290), (700, 265), (750, 280), (765, 370), (780, 400), (880, 400), (925, 425), (920, 480), (960, 522), (970, 600), (940, 616), (700, 660), (560, 690)])],
    '06': [('bg', mix(MUDL, SEA_, .55)), ('circle', mix(MUD, MUDL, .45), (820, 466, 246)),
           (HULL, [(405, 446), (412, 424), (440, 400), (480, 381), (600, 348), (706, 317), (722, 352), (731, 406), (650, 431), (540, 460), (460, 473), (420, 465)]),
           (mix(HULL, ORANGE, .15), [(748, 600), (960, 745), (985, 780), (1004, 836), (960, 839), (918, 828), (880, 805), (700, 680)]), (mix(WHITE, HULL, .1), [(940, 748), (962, 762), (986, 800), (978, 822), (945, 826), (912, 808)])],
}


ERASE = {'07': [(60, 500, 118, 640)], '11': [(100, 660, 162, 730)], '10': [(60, 760, 140, 930)], '06': [(100, 640, 240, 800)], '08': [(40, 590, 130, 700)], '09': [(84, 680, 170, 780)]}                     # the page numbers printed beside them
INKBOX = {'07': (92, 120, 1560, 860), '11': (110, 170, 1540, 1260), '10': (112, 330, 1560, 1270), '06': (200, 180, 1330, 1130)}      # inside the scan's own borders


@functools.lru_cache(maxsize=4)
def figure(n, lit=()):
    """One official drawing: its ink on printed colour. 1.5 times the size of the scan."""
    k = 1.5; g = cv2.imread([os.path.join(FILE, 'drawings', f) for f in os.listdir(os.path.join(FILE, 'drawings')) if f.startswith('fig-' + n)][0], 0); bg = cv2.GaussianBlur(cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8)), (0, 0), 15)
    q = cv2.resize(np.clip(g.astype(np.float32) / bg, 0, 1), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); ink = np.clip((.90 - cv2.GaussianBlur(q, (0, 0), .8)) / .42, 0, 1); h, w = ink.shape; x0, y0, x1, y1 = [int(v * k) for v in INKBOX.get(n, (80, 110, 1560, 1300))]; m = np.zeros_like(ink); m[y0:y1, x0:x1] = 1
    for a, b, c, d in ERASE.get(n, []): m[int(b * k):int(d * k), int(a * k):int(c * k)] = 0
    ink = ink * m
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); cr = cairo.Context(s); cr.set_source_rgb(*WHITE); cr.paint(); cr.scale(k, k)
    for e in TINT.get(n, []):
        if e[0] == 'bg': cr.set_source_rgb(*e[1]); cr.paint(); continue
        if e[0] == 'circle': cr.set_source_rgb(*e[1]); cr.arc(*e[2], 0, 7); cr.fill(); continue
        if e[0] == 'ell': cr.save(); cr.translate(*e[2][:2]); cr.scale(*e[2][2:]); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.set_source_rgb(*e[1]); cr.fill(); continue
        if len(e) > 2 and e[2] not in lit: continue
        if e[0] in (MUDL, mix(MUDL, MUD, .35), mix(MUDL, SEA_, .15)) and len(e) < 3:
            Q = [(x - 80 if x <= 0 else x + 80 if x >= 1796 else x, y + 80 if y >= 1330 else y) for x, y in e[1]]; M_ = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(Q, Q[1:] + Q[:1])]; cr.new_path(); cr.move_to(*M_[-1])
            for (qx, qy), (mx_, my_), (lx, ly) in zip(Q, M_, M_[-1:] + M_[:-1]): cr.curve_to(lx + (qx - lx) * .667, ly + (qy - ly) * .667, mx_ + (qx - mx_) * .667, my_ + (qy - my_) * .667, mx_, my_)
            cr.close_path()
        else: poly(cr, e[1])
        cr.set_source_rgb(*e[0]); cr.fill()
    s.flush(); a = np.ndarray((h, w, 4), np.uint8, s.get_data())[:, :, 2::-1].astype(np.float32); return np.clip(a * (1 - ink[..., None]) + np.array(INK, np.float32) * 255 * ink[..., None], 0, 255).astype(np.uint8)


def fig(cr, t, d, kv):
    """n = 06, 07, 10, 11 ...; camera a > b; tape = x0,y0,x1,y1 (figure pixels), feet0, feet1 @ t0-t1: the tape measure is laid along the ship; lit = f1,f2,f3."""
    n = kv['n']; im = figure(n, tuple(x for x in kv.get('lit', '').split(',') if x and t >= fl(kv, 'lt', 0))); P0 = camera(cr, im, t, d, kv, TEAL); P = lambda x, y: P0(x / 1796, y / (im.shape[0] / 1.5))
    if kv.get('tape'):
        q, _, a = kv['tape'].partition('@'); x0, y0, x1, y1, f0, f1 = [float(v) for v in q.split(',')]; t0, t1 = [float(v) for v in a.split('-')]; f = seg(t, t0, t1); A, B = P(x0, y0), P(x1, y1); L = math.hypot(B[0] - A[0], B[1] - A[1]); s = L / abs(f1 - f0); g = abs(f1 - f0) * (f if kv.get('lin') else ease(f))
        if g > 0:
            cr.save(); cr.translate(*A); cr.rotate(math.atan2(B[1] - A[1], B[0] - A[0])); back = B[0] < A[0]
            if back: cr.rotate(math.pi); cr.translate(0, -58)                # reading the right way up although the ship points to the right
            cr.set_source_rgba(*INK, .25); cr.rectangle((-g * s if back else 0) + 4, 8, g * s, 58); cr.fill(); cr.set_source_rgb(*MUST); cr.rectangle(-g * s if back else 0, 0, g * s, 58); cr.fill(); cr.set_source_rgb(*INK); sg = -1 if back else 1
            for i in range(int(g // 5) + 1): cr.rectangle(sg * i * 5 * s - 1.2, 0, 2.4, 30 if i % 10 == 0 else 20 if i % 2 == 0 else 12)
            cr.fill()
            for i in range(int(g // 50) + 1): i * 50 * s < g * s - 40 and put(cr, str(i * 50), sg * i * 50 * s + (-8 if back else 8), 50, 26, BOLD, INK, 1, 'r' if back else 'l')
            cr.restore(); x, y = A[0] + (B[0] - A[0]) * g / abs(f1 - f0), A[1] + (B[1] - A[1]) * g / abs(f1 - f0)
            if kv.get('num'): put_num(cr, kv, g, t)
    if kv.get('ring'): ring(cr, kv, t)
    if kv.get('turn'):
        u = ease(seg(t, float(kv['turn']), float(kv['turn']) + 1.1))
        if u > 0: px, sf = pixels(cr); c = 1 + .75 * math.sin(math.pi * u); px[:] = cv2.warpAffine(px.copy(), cv2.getRotationMatrix2D((W / 2, H / 2), 180 * u, c), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); sf.mark_dirty()
    printed(cr); words(cr, kv, t); strip(cr, kv.get('say', ''), on(t, fl(kv, 'sat', .6)), kv.get('who', '')); tag(cr, 'OFFICIAL DRAWING', kv.get('line', 'U.S. Coast Guard report, 1977. Color added by us'), on(t, .2))


def put_num(cr, kv, g, t):
    """The running number of feet, on paper, top left or right."""
    s = f'{int(round(g))}'; right = kv['num'] == 'r'; font(cr, HEAD, 150); w = max(tw(cr, s), 270) + 220; x = W - 70 - w if right else 70; cr.set_source_rgba(*PAPER, .96); cr.rectangle(x, 70, w, 170); cr.fill(); stripes(cr, x, 240, w, 5); put(cr, s, x + 26, 204, 150); put(cr, 'feet', x + w - 24, 204, 70, SEMI, INK, 1, 'r')


# ---------------------------------------------------------------- the measure of 729 feet
def debris(cr, x, y, s, a=1.0, f=1.0, seed=5, n=95, x0=CUTB - 14, x1=CUTS + 24, top=26):
    """Torn plates and mounds, no order: bigger near the lake bed."""
    r = np.random.default_rng(seed)
    for k in range(n):
        u, v = r.uniform(x0, x1), abs(r.normal(0, .42)) * top; w, h = r.uniform(5, 26), r.uniform(1.5, 8); q = r.uniform(-1.1, 1.1); c = [HULL, HULLD, mix(HULL, MUD, .5), MUD, mix(HULLD, INK, .4)][int(r.integers(0, 5))]; w0 = r.uniform(.2, .8)
        g = ease(seg(f, k / n * .7, k / n * .7 + .3))
        if g <= 0: continue
        cr.save(); cr.translate(x + u * s, y - v * s * g - (1 - g) * 160); cr.rotate(q * g); P = [(-w / 2, -h / 2), (w * (w0 - .5), -h * .75), (w / 2, -h * .3), (w * .42, h / 2), (-w * .3, h * .45)]; poly(cr, [(p * s, e * s) for p, e in P]); cr.set_source_rgba(*c, a * g); cr.fill_preserve(); cr.set_source_rgba(*INK, .8 * a * g); cr.set_line_width(1.3); cr.stroke(); cr.restore()


def bed(cr, y, c=MUDL, a=1.0, seed=2, amp=9):
    r = np.random.default_rng(seed); X = np.arange(-40, W + 80, 60); Y = y + r.uniform(-amp, amp, len(X)); cr.move_to(-40, H + 20); cr.line_to(X[0], Y[0])
    for i in range(1, len(X)): cr.curve_to(X[i] - 30, Y[i - 1], X[i] - 30, Y[i], X[i], Y[i])
    cr.line_to(W + 80, H + 20); cr.close_path(); cr.set_source_rgba(*c, a); cr.fill()


def measure(cr, t, d, kv):
    """The ship on her tape measure. go = the tape is pulled out (seconds a-b); gap = the middle falls away; bow, stern, miss = brackets come;
    fill = torn metal comes into the gap; say = a line to read. num = count shown: go, gap or none."""
    page(cr, hexc(kv['bg']) if kv.get('bg') else PAPER); s, x, y = 2.33, 110, fl(kv, 'y', 650); X = lambda ft: x + ft * s; go = [float(v) for v in kv.get('go', '-9,-8').split(',')]; g = ease(seg(t, *go)); ft = 729 * g; gp = fl(kv, 'gap', 1e9); q = seg(t, gp, gp + .9)
    if not kv.get('say'): stripes(cr, X(0), 96, 729 * s * g, 9)
    if g < 1: cr.save(); cr.rectangle(0, 0, X(ft), H); cr.clip()
    if q <= 0: side(cr, x, y, s)
    else:
        if fl(kv, 'fill', 1e9) < 1e8: debris(cr, x, y, s, 1, seg(t, fl(kv, 'fill', 0), fl(kv, 'fill', 0) + 2.2))
        side(cr, x, y, s, 'bow'); side(cr, x, y, s, 'stern'); b = ease(q); ghost(cr, x, y, s, 'mid', b * (1 - .75 * on(t, fl(kv, 'fill', 1e9), 1.5)), t)
        if q < 1: side(cr, x, y + 330 * b * b, s, 'mid', 1 - b, rot=.05 * b)
    if g < 1: cr.restore()
    ty = y + 34; tape(cr, x, ty, s, 0, ft)
    if g < 1 and g > 0: cr.set_source_rgba(*INK, 1); cr.rectangle(X(ft) - 5, ty - 12, 10, 74); cr.fill()
    miss = fl(kv, 'miss', 1e9)
    if q > 0 and miss < 1e8: tape(cr, x, ty, s, CUTB, CUTS, on(t, miss), labels=False, c=RUST)
    e_ = on(t, fl(kv, 'scar', 1e9)); e_ > 0 and (cr.set_source_rgba(*RUST, e_), cr.set_line_width(8), cr.new_path(), cr.save(), cr.translate(X(376), y - 6), cr.scale(120, 34), cr.arc(0, 0, 1, 0, 6.2832), cr.restore(), cr.stroke(), poly(cr, [(X(340), y - 12), (X(362), y - 3), (X(380), y - 13), (X(412), y - 5)], False), cr.set_line_width(6), cr.stroke())
    n = kv.get('num', 'go'); a = on(t, .1, .3); font(cr, HEAD, 230); nx = 110 + 3 * max(tw(cr, q) for q in '0123456789') + 10
    if n == 'go': put(cr, f'{int(round(ft))}', 110, 330, 230, HEAD, INK, a); put(cr, 'feet', nx, 330, 110, SEMI, INK, a)
    if n == 'gap': v = 729 - 200 * ease(q); put(cr, f'{int(round(v))}', 110, 330, 230, HEAD, RUST if q > 0 else INK, 1); put(cr, kv.get('unit', 'feet found') if q > 0 else 'feet', nx, 330, 110, SEMI, INK, 1)
    if n not in ('go', 'gap', 'no'): para(cr, n, 110, 250, fl(kv, 'ns', 120), 1650, HEAD, INK, a, 1.05)
    by = ty + 70
    for k, a0, a1, lab in (('bow', 0, CUTB, kv.get('bowlab', '276 feet')), ('stern', CUTS, 729, kv.get('sternlab', '253 feet')), ('miss', CUTB, CUTS, kv.get('misslab', '200 missing'))):
        v = kv.get(k)
        if v: bracket(cr, X(a0), X(a1), by, s, lab, 62, on(t, float(v)), RUST if k == 'miss' else INK, up=False)
    if kv.get('who') or kv.get('say'): strip(cr, kv.get('say', ''), on(t, fl(kv, 'sat', .6)), kv.get('who', ''), y=112, size=62)
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, after the plan in the 1977 report'), on(t, .2))


# ---------------------------------------------------------------- the robot, small
def robot(cr, x, y, s, a=1.0, cable=True, dirn=1):
    """CURV III as a small figure: an open frame, two floats on top, two lamps, one white arm, the cable up."""
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.scale(s * dirn, s); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    if cable: cr.set_source_rgba(*MUST, .8 * a); cr.set_line_width(2.4); cr.move_to(-6, -34); cr.curve_to(-14, -220, 60, -420, 30, -900); cr.stroke()
    for q in (-24, 0): cr.set_source_rgba(*WHITE, a); rrect(cr, -52, q - 18 + 6 * (q < 0), 92, 13, 6); cr.fill()
    cr.set_source_rgba(*INK, a); cr.set_line_width(4); [cr.stroke() for P in ([(-50, -6), (-50, 30), (38, 30), (38, -6)], [(-50, 12), (38, 12)], [(-20, -6), (-20, 30)], [(12, -6), (12, 30)]) for _ in (poly(cr, P, False),)]
    cr.set_source_rgba(*ORANGE, a); cr.rectangle(-42, 0, 18, 11); cr.rectangle(-14, 15, 20, 13); cr.fill(); cr.set_source_rgba(*WHITE, a); cr.set_line_width(5); poly(cr, [(34, 26), (52, 36), (62, 26)], False); cr.stroke()
    cr.set_source_rgba(*hexc('#FFF3C4'), a); [(cr.arc(42, q, 7, 0, 7), cr.fill()) for q in (-2, 14)]; cr.restore()


# ---------------------------------------------------------------- the hockey rink
def rink(cr, t, d, kv):
    """An ice rink of 200 by 85 feet; her missing part is laid on it (s1); it becomes a steel box, 39 feet high (s2); it is lost on the lake bed (s3)."""
    s1, s2, s3 = fl(kv, 's1', 2.2), fl(kv, 's2', 5.6), fl(kv, 's3', 9.5); u = ease(seg(t, s2, s2 + 1.6)); w = ease(seg(t, s3, s3 + 2.2)); page(cr, mix(PAPER, DEEP, w))
    if w > 0:
        g = cairo.LinearGradient(0, 0, 0, 760); g.add_color_stop_rgba(0, *TEAL, w); g.add_color_stop_rgba(1, *DEEP, w); cr.set_source(g); cr.paint(); bed(cr, 760, mix(MUD, DEEP, .40), w); lx = 210 + 34 * (t - s3); ly = 610 + 6 * math.sin(t * 1.4); v = on(t, s3 + 1.2, .9)
        q = .30 + .10 * math.sin(t * .9); g = cairo.RadialGradient(lx + 40, ly + 10, 10, lx + 40, ly + 10, 760); g.add_color_stop_rgba(0, *hexc('#FFF3C4'), .55 * v); g.add_color_stop_rgba(1, *hexc('#FFF3C4'), 0); cr.set_source(g); cr.move_to(lx + 34, ly + 8); [cr.line_to(lx + 34 + 760 * math.cos(q + e), ly + 8 + 760 * math.sin(q + e)) for e in (-.17, .17)]; cr.close_path(); cr.fill(); robot(cr, lx, ly, 1.0, v)
    sc = 6.6 * (1 - .76 * w) * (1 - .10 * u); yaw = -.42 * u; pit = math.pi / 2 - (math.pi / 2 - .50) * u; cx, cy = W / 2 - 120 * u + 420 * w, 520 + 60 * u + 200 * w; hh = 39 * u
    def P(x, y, z=0): x, y = x - 100, y - 42.5; a, b = x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw); return cx + a * sc, cy + b * math.sin(pit) * sc - z * math.cos(pit) * sc
    R = lambda x0, y0, x1, y1, r, n=9: [(x, y) for ax, ay, q in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)) for x, y in [(ax + r * math.cos(math.radians(q + 90 * i / n)), ay + r * math.sin(math.radians(q + 90 * i / n))) for i in range(n + 1)]]
    ice = R(0, 0, 200, 85, 28); a1 = on(t, s1, .8); dk = lambda c: mix(c, DEEP, .45 * w)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if u < 1:
        poly(cr, [P(*q) for q in ice]); cr.set_source_rgba(*WHITE, 1 - u); cr.fill_preserve(); cr.save(); cr.clip_preserve(); cr.new_path()
        for x, c, l in ((100, RUST, 1.0), (75, TEAL, 1.0), (125, TEAL, 1.0), (11, RUST, .35), (189, RUST, .35)): poly(cr, [P(x - l / 2, 0), P(x + l / 2, 0), P(x + l / 2, 85), P(x - l / 2, 85)]); cr.set_source_rgba(*c, .8 * (1 - u)); cr.fill()
        for x, y, c in ((100, 42.5, TEAL), (31, 20.5, RUST), (31, 64.5, RUST), (169, 20.5, RUST), (169, 64.5, RUST)): poly(cr, [P(x + 15 * math.cos(q), y + 15 * math.sin(q)) for q in np.linspace(0, 6.283, 40)]); cr.set_source_rgba(*c, .8 * (1 - u)); cr.set_line_width(4); cr.stroke()
        cr.restore(); poly(cr, [P(*q) for q in ice]); cr.set_source_rgba(*INK, 1 - u); cr.set_line_width(7); cr.stroke()
    if a1 > 0:                                                # the missing part: 200 by 75 feet, with her hatches
        y0, y1 = 5, 80; dx = (1 - out(seg(t, s1, s1 + .9))) * 260; F = lambda pts, c, a: (poly(cr, pts), cr.set_source_rgba(*dk(c), a), cr.fill_preserve(), cr.set_source_rgba(*INK, a), cr.set_line_width(3), cr.stroke()); al = a1 * (.90 + .10 * u)
        if hh > .3:
            F([P(0, y1), P(200, y1), P(200, y1, hh), P(0, y1, hh)], HULL, 1); F([P(200, y0), P(200, y1), P(200, y1, hh), P(200, y0, hh)] if yaw > 0 else [P(0, y0), P(0, y1), P(0, y1, hh), P(0, y0, hh)], HULLD, 1)
            cr.set_source_rgba(*INK, .22); cr.set_line_width(1.6); [(cr.move_to(*P(q, y1)), cr.line_to(*P(q, y1, hh)), cr.stroke()) for q in range(20, 200, 20)]; [(cr.move_to(*P(0, y1, q)), cr.line_to(*P(200, y1, q)), cr.stroke()) for q in (10, 20, 30) if q < hh]
        F([P(dx + 0, y0, hh), P(dx + 200, y0, hh), P(dx + 200, y1, hh), P(dx + 0, y1, hh)], mix(HULL, ORANGE, .12), al)
        for i in range(8): h = 14 + i * 24; F([P(dx + h - 5.5, 18.5, hh), P(dx + h + 5.5, 18.5, hh), P(dx + h + 5.5, 66.5, hh), P(dx + h - 5.5, 66.5, hh)], mix(HULLD, MUDL, .45), al)
    b = on(t, .5) * (1 - w) * (1 - on(t, s2 - .15, .35)); bracket(cr, P(0, 0)[0], P(200, 0)[0], P(0, 0)[1] - 26, 1, '200 feet', 84, b, INK); put(cr, 'An ice hockey rink', P(100, 85)[0], P(100, 85)[1] + 84, 56, SEMI, INK, b * (1 - a1), 'c'); put(cr, 'The missing part of the ship', P(100, 85)[0], P(100, 85)[1] + 84, 56, SEMI, RUST, b * a1, 'c')
    c = on(t, s2 + 1.0) * (1 - w)
    if c > 0:
        A, B = P(200, 80), P(200, 80, 39); x = A[0] + 60; m = (A[1] + B[1]) / 2; cr.set_source_rgba(*INK, c); cr.set_line_width(5); poly(cr, [(A[0] + 14, A[1]), (A[0] + 34, A[1]), (B[0] + 34, B[1]), (B[0] + 14, B[1])], False); cr.stroke()
        put(cr, 'Nearly', x, m - 34, 56, SEMI, INK, c); put(cr, '40 feet', x, m + 42, 84, HEAD, INK, c); put(cr, 'high', x, m + 100, 56, SEMI, INK, c)
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, to scale. Simplified'), on(t, .2))


# ---------------------------------------------------------------- chapter openers: what was known at that moment
CARDS = {2: ('Not the sonar operator', 'none', 'November 1975. Nobody has found her yet.'), 3: ('Three pieces', 'two', 'Found so far: two large things on the bottom'), 4: ('The ultimate witness', 'three', 'Found so far: three pieces. Nothing missing.'),
         5: ('The man in the chair', 'three', 'Spring 1976. Time to go and look.'), 6: ('Two hundred and|seventy-six feet', 'empty', 'Measured so far: 0 of 729 feet'), 7: ('The wrong way up', 'bow', 'Measured so far: 276 of 729 feet'), 8: ('Number eleven', 'both', 'Measured so far: 529 of 729 feet'),
         9: ('Two stories', 'field', 'Measured: 529 feet. The rest: a field of torn metal'), 10: ('A matter of seconds', 'field', 'Measured: 529 feet. The rest: a field of torn metal'), 11: ('Also missing', 'field', 'Not only the middle of the ship'), 12: ('Left alone', 'field', 'All of her is still down there'), 13: ('On better days', 'whole', '729 feet')}


def card_page(cr, n, u=1.0, tt=0.0):
    T, st, sub = CARDS[n]; bg = [PAPER, SEA_, MUST, PAPER][n % 4] if n != 13 else SEA_; bg = {MUST: mix(MUST, PAPER, .25)}.get(bg, bg); page(cr, bg); s, x, y = 2.2, 110, 800; X = lambda ft: x + ft * s; r = 120
    for i, c in enumerate((MUST if n % 4 != 2 else WHITE, ORANGE, RUST, TEAL)):   # stripes: in from the left, round a corner, down to the tape
        w = 22; q = r + i * w; cr.set_source_rgb(*c); cr.set_line_width(w + .8); cr.move_to(-10, 96 + (3 - i) * w); cr.line_to(W - 250, 96 + (3 - i) * w); cr.arc(W - 250, 96 + 3 * w + r, q, -math.pi / 2, 0); cr.line_to(W - 250 + q, H + 20); cr.stroke()
    L = T.split('|'); sz = 168 if max(map(len, L)) < 17 else 140; y0 = 420 if len(L) == 1 else 322; [put(cr, l, 104, y0 + i * 142, sz, HEAD, INK) for i, l in enumerate(L)]; put(cr, sub, 110, 516 if len(L) == 1 else 558, 50, SEMI, INK)
    cr.set_source_rgb(*bg); cr.rectangle(X(0) - 30, y - 250, 729 * s + 60, 380); cr.new_path()
    if st == 'whole': side(cr, x, y, s)
    if st in ('none', 'empty'): cr.save(); cr.translate(x, y); cr.scale(s, -s); hull_path(cr); cr.set_source_rgba(*INK, .9); cr.set_line_width(3 / s); cr.set_dash([12 / s, 9 / s]); cr.stroke(); cr.restore()
    if st == 'two': [(rrect(cr, X(q), y - 34 * s, 300 * s, 34 * s, 30), cr.set_source_rgba(*INK2, .75), cr.fill()) for q in (20, 400)]
    if st == 'three': [(rrect(cr, X(q), y - 34 * s, l * s, 34 * s, 24), cr.set_source_rgb(*c), cr.fill()) for q, l, c in ((0, 236, HULL), (247, 236, mix(MUST, ORANGE, .4)), (494, 235, HULL))]
    if st in ('bow', 'both', 'field'): side(cr, x, y, s, 'bow')
    if st in ('both', 'field'): side(cr, x, y, s, 'stern')
    if st == 'field': debris(cr, x, y, s); ghost(cr, x, y, s, 'mid', .35)
    if st == 'both': ghost(cr, x, y, s, 'mid', 1)
    if st == 'bow': cr.save(); cr.rectangle(X(CUTB) + 14, 0, W, H); cr.clip(); cr.translate(x, y); cr.scale(s, -s); hull_path(cr); cr.set_source_rgba(*INK, .8); cr.set_line_width(3 / s); cr.set_dash([12 / s, 9 / s]); cr.stroke(); cr.restore()
    a, b = {'none': (0, 0), 'empty': (0, 0), 'two': (0, 0), 'three': (0, 0), 'bow': (CUTB, 729), 'whole': (729, 729)}.get(st, (CUTB, CUTS)); tape(cr, x, y + 30, s, 0, 729, .28); a and tape(cr, x, y + 30, s, 0, a); b < 729 and a and tape(cr, x, y + 30, s, b, 729)


@functools.lru_cache(maxsize=2)
def _card(n): return as_page(lambda c: card_page(c, n))


def card(cr, t, d, kv): unfold(cr, _card(int(kv['n'])), seg(t, .05, 1.05))


def quote(cr, t, d, kv):
    """Words from a report, large on the page. q (| = new line), who, bg = colour, s1.. = when each line comes."""
    bg = hexc(kv['bg']) if kv.get('bg') else TEAL; page(cr, bg); light = sum(bg) > 1.6; c = INK if light else WHITE; sz = fl(kv, 'cs', 112); L = kv['q'].split('|'); y = H / 2 - (len(L) - 1) * sz * .60 + sz * .20 - (30 if kv.get('who') else 0); al = kv.get('al', 'l'); x = {'l': 150, 'c': W / 2}[al]
    stripes(cr, 150 if al == 'l' else W / 2 - 200, y - sz * 1.5, 400, 9, cols=(MUST, ORANGE, RUST, AQUA if not light else TEAL), a=on(t, .05))
    for i, l in enumerate(L): put(cr, l, x, y + i * sz * 1.20, sz, HEAD if kv.get('it') != '1' else ITAL, c, on(t, fl(kv, f's{i + 1}', .15 + .5 * i)), al)
    put(cr, kv.get('who', ''), x, y + (len(L) - 1) * sz * 1.2 + 92, 40, BODY, mix(c, bg, .25), on(t, fl(kv, 'w', .8)), al); printed(cr); tag(cr, kv.get('kind', ''), kv.get('line', ''), on(t, .2))


def ship_top(cr, X, Y, s, lw=3, lit=None, a=1.0, cols=None):
    """Her deck from above: the bow on the left. X, Y map feet to pixels; lit = {hatch: color}."""
    def out_():
        cr.move_to(X(0), Y(0)); cr.curve_to(X(8), Y(-16), X(30), Y(-37.5), X(66), Y(-37.5)); cr.line_to(X(684), Y(-37.5)); cr.curve_to(X(712), Y(-36), X(729), Y(-24), X(729), Y(0)); cr.curve_to(X(729), Y(24), X(712), Y(36), X(684), Y(37.5)); cr.line_to(X(66), Y(37.5)); cr.curve_to(X(30), Y(37.5), X(8), Y(16), X(0), Y(0)); cr.close_path()
    out_(); cr.set_source_rgba(*mix(HULL, ORANGE, .15), a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(lw); cr.stroke()
    def box(x0, y0, x1, y1, c, l=1.0): cr.rectangle(X(x0), Y(y0), X(x1) - X(x0), Y(y1) - Y(y0)); cr.set_source_rgba(*c, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(lw * .7 * l); cr.stroke()
    box(22, -24, 68, 24, WHITE); box(26, -14, 50, 14, mix(WHITE, INK, .12)); box(608, -28, 706, 28, WHITE); box(622, -17, 698, 17, mix(WHITE, INK, .10)); cr.arc(X(656), Y(0), 9 * s, 0, 7); cr.set_source_rgba(*HULLD, a); cr.fill()
    for i, c in enumerate(HATCH): box(c - 5.5, -24, c + 5.5, 24, (lit or {}).get(i + 1, mix(HULLD, MUDL, .55)))


def deck(cr, t, d, kv):
    """Her 21 hatches from above. l = when number 11 lights up, f = the ten in front, b = the ten behind, m = the middle one."""
    page(cr, hexc(kv['bg']) if kv.get('bg') else SEA_); s, x, y = 2.33, 110, 560; X, Y = lambda ft: x + ft * s, lambda ft: y + ft * s; l, f, b, m = [on(t, fl(kv, k, 1e9), .35) for k in 'lfbm']; base = mix(HULLD, MUDL, .55); C = {11: mix(base, MUST, l)}
    for i in range(1, 11): k = ease(seg(t, fl(kv, 'f', 1e9) + (10 - i) * .05, fl(kv, 'f', 1e9) + (10 - i) * .05 + .3)); C[i] = mix(base, WHITE, .85 * k)
    for i in range(12, 22): k = ease(seg(t, fl(kv, 'b', 1e9) + (i - 12) * .05, fl(kv, 'b', 1e9) + (i - 12) * .05 + .3)); C[i] = mix(base, WHITE, .85 * k)
    g_, q8 = on(t, fl(kv, 'gap', 1e9), .8), on(t, fl(kv, 'q8', 1e9), .8); ship_top(cr, X, Y, s, 3, C); stripes(cr, 110, 96, 729 * s, 9)
    if g_ > 0:
        cr.save(); cr.rectangle(X(CUTB + 2), Y(-60), (CUTS + 16 - CUTB) * s, 120 * s); cr.clip(); cr.set_source_rgba(*(hexc(kv['bg']) if kv.get('bg') else SEA_), g_ * .97); cr.rectangle(X(CUTB + 2), Y(-39), (CUTS + 16 - CUTB) * s, 78 * s); cr.fill(); cr.set_source_rgba(*RUST, .30 * g_); cr.set_line_width(3); [(cr.move_to(X(q), Y(38)), cr.line_to(X(q + 60), Y(-38)), cr.stroke()) for q in range(200, 500, 10)]; cr.restore()
        cr.set_source_rgba(*RUST, g_); cr.set_line_width(6); cr.set_dash([18, 12], -t * 12); cr.rectangle(X(CUTB + 2), Y(-37.5), (CUTS + 16 - CUTB) * s, 75 * s); cr.stroke(); cr.set_dash([]); gh = on(t, fl(kv, 'gh', 1e9), .4); put(cr, kv.get('gaplab', 'The gap'), X(383), Y(0) + 32, 92, HEAD, RUST, g_ * (1 - gh), 'c')
        for i in range(8, 18): e_ = on(t, fl(kv, 'gh', 1e9) + (i - 8) * .09, .25); e_ > 0 and (cr.set_source_rgba(*INK, e_), cr.set_line_width(3.4), cr.set_dash([9, 6]), cr.rectangle(X(HATCH[i] - 5.5), Y(-24), 11 * s, 48 * s), cr.stroke(), cr.set_dash([]))
    if q8 > 0: cr.set_source_rgba(*INK, .82 * q8); cr.rectangle(X(HATCH[0] - 9), Y(-28), (HATCH[7] - HATCH[0] + 18) * s, 56 * s); cr.fill(); put(cr, '?', X((HATCH[0] + HATCH[7]) / 2), Y(0) + 46, 130, HEAD, MUST, q8, 'c')
    for i, c in enumerate(HATCH): put(cr, str(i + 1), X(c), Y(37.5) + 46, 30 if i != 10 else 30 + 12 * l, BOLD, INK, .85 if i != 10 else 1, 'c')
    if l > 0: r = 1 + .03 * math.sin(t * 3); cr.set_source_rgba(*RUST, l); cr.set_line_width(7); cr.save(); cr.translate(X(HATCH[10]), Y(0)); cr.scale(24 * r, 84 * r); cr.new_path(); cr.arc(0, 0, 1, 0, 6.2832); cr.restore(); cr.stroke(); put(cr, 'Number 11', X(HATCH[10]), 380, 92, HEAD, INK, l, 'c')
    bracket(cr, X(HATCH[0] - 9), X(HATCH[9] + 9), Y(37.5) + 72, s, '10 in front', 72, f, INK, up=False); bracket(cr, X(HATCH[11] - 9), X(HATCH[20] + 9), Y(37.5) + 72, s, '10 behind', 72, b, INK, up=False)
    if m > 0: put(cr, kv.get('mlab', 'The middle one'), X(HATCH[10]), Y(37.5) + 270, 84, HEAD, RUST, m, 'c')
    if kv.get('top'): put(cr, kv['top'], 110, 250, 104, HEAD, INK, on(t, .1) * (1 - l))
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, after the plan in the 1977 report'), on(t, .2))


SHOTS = dict(deck=deck, pic=pic, plate=plate, film=film, file=file_, sketch=sketch, fig=fig, measure=measure, rink=rink, card=card, quote=quote)


# ---------------------------------------------------------------- pages of the 1977 report
@functools.lru_cache(maxsize=4)
def report_page(p):
    g = cv2.imread(os.path.join(FILE, 'report', f'p{int(p):03d}.jpg'), 0).astype(np.float32) / 255
    a = np.array(WHITE, np.float32) * 255; b = np.array(INK, np.float32) * 255; return np.clip(b + (a - b) * g[..., None], 0, 255).astype(np.uint8)


def report(cr, t, d, kv):
    if kv.get('ya'): L = [w for w in page_words(f"report{int(kv['p'])}") if len(w[0]) > 3 and .02 < w[2] < .90]; x0, x1 = np.percentile([w[1] for w in L], 2), np.percentile([w[3] for w in L], 98); c, wd = (x0 + x1) / 2, (x1 - x0) * 1.17; kv = dict(kv, a=f"{c:.4f},{kv['ya']},{wd * 1.10:.4f}", b=f"{c:.4f},{kv['yb']},{wd * fl(kv, 'zb', 1.0):.4f}")
    P = camera(cr, report_page(kv['p']), t, d, kv, RUST); mark(cr, P, kv.get('hl', ''), t, f"report{int(kv['p'])}"); printed(cr); strip(cr, kv.get('say', ''), on(t, fl(kv, 'sat', .6)), kv.get('who', '')); tag(cr, 'REPORT', kv.get('line', f"U.S. Coast Guard report, 1977, page {int(kv['p'])}"), on(t, .2))


# ---------------------------------------------------------------- the wreck from above: what each look saw
# feet, x to the right, y down, after figure 6 of the report. The stern's round end is foot 729, the bow's tip is foot 0.
STERN_ = ((-284, -91), (-34, -159)); BOW_ = ((194, 220), (-29, 64))


def piece(cr, cx, cy, s, which, a=1.0, plain=None):
    """The bow piece (deck up) or the stern piece (upside down), from above."""
    (x0, y0), (x1, y1) = (BOW_ if which == 'bow' else STERN_); q = math.atan2(y1 - y0, x1 - x0); cr.save(); cr.translate(cx + x0 * s, cy + y0 * s); cr.rotate(q); L = CUTB if which == 'bow' else 729 - CUTS; r = np.random.default_rng(3); X = lambda f: f * s; Y = lambda f: f * s
    e = [(L + r.uniform(-7, 7), y) for y in np.arange(-37.5, 38, 7.5)]
    if which == 'bow': cr.move_to(0, 0); cr.curve_to(X(8), Y(-16), X(30), Y(-37.5), X(66), Y(-37.5)); [cr.line_to(X(u), Y(v)) for u, v in e]; cr.line_to(X(66), Y(37.5)); cr.curve_to(X(30), Y(37.5), X(8), Y(16), 0, 0)
    else: cr.move_to(X(2), 0); cr.curve_to(X(2), Y(-22), X(26), Y(-36), X(70), Y(-37.5)); [cr.line_to(X(u), Y(v)) for u, v in e]; cr.line_to(X(70), Y(37.5)); cr.curve_to(X(26), Y(36), X(2), Y(22), X(2), 0)
    cr.close_path(); cr.set_source_rgba(*(plain or mix(HULL, ORANGE, .12)), a); cr.fill_preserve(); cr.set_source_rgba(*INK, a if not plain else 0); cr.set_line_width(max(2, .9 * s)); cr.stroke()
    if not plain:
        def box(x0, y0, x1, y1, c): cr.rectangle(X(x0), Y(y0), X(x1 - x0), Y(y1 - y0)); cr.set_source_rgba(*c, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(max(1.4, .6 * s)); cr.stroke()
        if which == 'bow': box(22, -24, 68, 24, WHITE); box(26, -14, 50, 14, mix(WHITE, INK, .14)); [box(c - 5.5, -24, c + 5.5, 24, mix(HULLD, MUDL, .5)) for c in HATCH[:8]]
        else:
            cr.set_source_rgba(*INK, .55 * a); cr.set_line_width(max(1.4, .6 * s)); poly(cr, [(X(20), 0), (X(150), Y(-34))], False); cr.stroke(); poly(cr, [(X(20), 0), (X(150), Y(34))], False); cr.stroke()
            cr.set_source_rgba(*BRONZE, a); [(cr.save(), cr.translate(X(28), Y(v)), cr.scale(3.4 * s, 8 * s), cr.arc(0, 0, 1, 0, 7), cr.restore(), cr.fill()) for v in (-9, 9)]; box(8, -2, 22, 2, HULLD)
    cr.restore()


def field(cr, cx, cy, s, a=1.0, f=1.0, seed=11, n=270):
    """The field of torn metal: between the halves and out to both sides."""
    r = np.random.default_rng(seed + 50)
    for k in range(26): q, m = r.uniform(0, 6.283), math.sqrt(r.uniform(0, 1)) * 165; R = r.uniform(12, 34) * s; g = ease(seg(f, 0, .5)); cr.save(); cr.translate(cx + (40 + m * math.cos(q)) * s, cy + (-46 + m * math.sin(q)) * s); cr.scale(1, .72); cr.set_source_rgba(*mix(MUD, MUDD, r.uniform(0, .5)), .75 * g * a); cr.arc(0, 0, R, 0, 7); cr.fill(); cr.set_source_rgba(*MUDL, .5 * g * a); cr.arc(-R * .2, -R * .3, R * .6, 0, 7); cr.fill(); cr.restore()
    r = np.random.default_rng(seed)
    for k in range(n):
        q, m = r.uniform(0, 6.283), math.sqrt(r.uniform(0, 1)) * 178; x, y = 40 + m * math.cos(q) * 1.02, -46 + m * math.sin(q); w, h = r.uniform(5, 34) * (1.25 - m / 260), r.uniform(2, 9); rot = r.uniform(0, 3.14); c = [HULL, HULLD, mix(HULL, MUD, .5), MUDD, mix(HULLD, INK, .4)][int(r.integers(0, 5))]; w0 = r.uniform(.2, .8); g = ease(seg(f, k / n * .75, k / n * .75 + .25))
        if g <= 0: continue
        cr.save(); cr.translate(cx + x * s, cy + y * s); cr.rotate(rot); poly(cr, [(-w / 2 * s, -h / 2 * s), (w * (w0 - .5) * s, -h * .8 * s), (w / 2 * s, -h * .3 * s), (w * .4 * s, h / 2 * s), (-w * .3 * s, h * .4 * s)]); cr.set_source_rgba(*c, a * g); cr.fill_preserve(); cr.set_source_rgba(*INK, .7 * a * g); cr.set_line_width(1.2); cr.stroke(); cr.restore()


@functools.lru_cache(None)
def sonar_paper():
    """Brown recorder paper: fine lines across, the blank track of the sonar in the middle."""
    r = np.random.default_rng(80); a = r.normal(0, 1, (H, W)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), sigmaX=9, sigmaY=.5); b = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 26); v = .80 + .05 * a / a.std() + .05 * b / b.std(); y, x = np.mgrid[0:H, 0:W]
    v = np.clip(v, .4, 1); base = np.array(hexc('#D8B98A'), np.float32) * 255; return np.clip(base * v[..., None], 0, 255).astype(np.uint8)


@functools.lru_cache(None)
def smear():
    r = np.random.default_rng(81); a = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=16, sigmaY=.6); b = r.normal(0, 1, (H, 1)).astype(np.float32); v = 208 + 16 * a / a.std() + 7 * b; return cv2.merge([np.clip(v, 90, 255).astype(np.uint8)] * 4)


def blob(cr, P, c, a, soft=0):
    poly(cr, P); cr.set_source_rgba(*c, a); cr.fill()


def rough(x0, y0, x1, y1, w, seed, n=15, j=.07):
    """A long shape with uneven edges between two points."""
    r = np.random.default_rng(seed); L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; a = [(u, w / 2 * (1 - (2 * abs(u - .5)) ** 6) * (1 + r.uniform(-j, j) * 2)) for u in np.linspace(0, 1, n)]; b = [(u, -w / 2 * (1 - (2 * abs(u - .5)) ** 6) * (1 + r.uniform(-j, j) * 2)) for u in np.linspace(1, 0, n)]
    return [(x0 + ux * L * u - uy * v, y0 + uy * L * u + ux * v) for u, v in a + b]


def wreck(cr, t, d, kv):
    """look = one (the plane), two and three (sonar), real (the robot). big = the number on the left. morph = from look 'two' the rough patch turns into the field (s1)."""
    look = kv.get('look', 'real'); s = fl(kv, 's', 1.75); cx, cy = fl(kv, 'cx', 1190), fl(kv, 'cy', 520); z = 1 + .03 * t / max(d, .1); s *= z
    if look == 'one':
        page(cr, DEEP); r = np.random.default_rng(4); f = seg(t, .3, 2.6)
        for k in range(9): q = ease(seg(f, k / 9, k / 9 + .3)); R = 40 + k * 56; cr.set_source_rgba(*mix(MUST, AQUA, k / 8), .95 * q * (1 - k * .07)); cr.set_line_width(6 - k * .35); cr.save(); cr.translate(cx, cy); cr.rotate(-.35); cr.scale(1.35, 1); cr.new_path(); [cr.line_to((R * (1 + .06 * math.sin(3 * u + k))) * math.cos(u), (R * (1 + .06 * math.sin(3 * u + k))) * math.sin(u)) for u in np.linspace(0, 6.283, 80)]; cr.close_path(); cr.restore(); cr.stroke()
        cr.set_source_rgba(*MUST, ease(f * 3)); cr.arc(cx, cy, 16 + 3 * math.sin(t * 4), 0, 7); cr.fill(); ink = WHITE
    elif look in ('two', 'three'):
        blit(cr, sonar_paper()); ink = INK; f = seg(t, fl(kv, 'p0', .1), fl(kv, 'p1', 2.6)); cr.save(); cr.rectangle(0, 0, W, H * (1.02 * f if f < 1 else 2)); cr.clip(); dk = hexc('#4A3624'); sh = hexc('#F3E4C4'); T = lambda x, y: (cx + x * s, cy + y * s)
        for k, (a, b, w, sd) in enumerate(((STERN_[0], STERN_[1], 78, 1), (BOW_[0], BOW_[1], 78, 2))):
            A, B = T(*a), T(*b)
            if look == 'three' and k == 0: pass
            blob(cr, rough(A[0] + 46 * s * .8, A[1] + 30 * s, B[0] + 46 * s * .8, B[1] + 30 * s, w * s, sd + 20), sh, .85); blob(cr, rough(*A, *B, w * s, sd), dk, .92)
        if look == 'two':
            r = np.random.default_rng(12)
            for _ in range(150): q, m = r.uniform(0, 6.28), math.sqrt(r.uniform(0, 1)) * 150; x, y = T(46 + m * math.cos(q), -46 + m * math.sin(q) * .9); cr.set_source_rgba(*(dk if r.random() < .6 else sh), r.uniform(.25, .7)); cr.save(); cr.translate(x, y); cr.rotate(r.uniform(0, 3)); cr.rectangle(0, 0, r.uniform(8, 34) * s * .7, r.uniform(3, 9) * s * .7); cr.restore(); cr.fill()
        else: A, B = T(-6, -136), T(140, -30); blob(cr, rough(A[0] + 40 * s, A[1] + 28 * s, B[0] + 40 * s, B[1] + 28 * s, 76 * s, 33), sh, .85); blob(cr, rough(*A, *B, 76 * s, 3), dk, .92)
        cr.restore(); a, sf = pixels(cr); q = cv2.GaussianBlur(cv2.GaussianBlur(a, (0, 0), 4.2), (0, 0), sigmaX=9, sigmaY=.8); st = smear(); a[:] = cv2.multiply(q, st, scale=1 / 210); a[:, :, 3] = 255; sf.mark_dirty()
        if f < 1: cr.set_source_rgba(*INK, .8); cr.rectangle(0, H * f, W, 4); cr.fill()
        if look == 'two' and kv.get('lab') == '1':
            for (a, b), e in ((STERN_, -1), (BOW_, 1)): A, B = T(*a), T(*b); put(cr, 'about 300 feet', (A[0] + B[0]) / 2 + (0 if e < 0 else 10), (A[1] + B[1]) / 2 + (-66 * s if e < 0 else 112 * s), 46, SEMI, INK, on(t, fl(kv, 'l1', 3)), 'c')
        if kv.get('ring'): ring(cr, kv, t)
    else:
        page(cr, mix(MUDL, SEA_, .42)); ink = INK; r = np.random.default_rng(8)
        for _ in range(70): x, y, q = r.uniform(0, W), r.uniform(0, H), r.uniform(20, 90); cr.set_source_rgba(*MUD, .16); cr.save(); cr.translate(x, y); cr.scale(q, q * .32); cr.arc(0, 0, 1, 0, 7); cr.restore(); cr.fill()
        field(cr, cx, cy, s, 1, seg(t, fl(kv, 'f0', .2), fl(kv, 'f1', 2.4))); h = kv.get('halves', 'both'); [piece(cr, cx, cy, s, w) for w in ('stern', 'bow') if h in ('both', w)]
        if kv.get('names') != '0': put(cr, 'Stern', cx + STERN_[0][0] * s - 24, cy + STERN_[0][1] * s + 34, 52, HEAD, INK, on(t, .3), 'r'); put(cr, 'Bow', cx + BOW_[0][0] * s + 26, cy + BOW_[0][1] * s + 10, 52, HEAD, INK, on(t, .3))
        if kv.get('span'):                                  # end to end, against the whole ship at the same scale
            e = float(kv['span']); a = on(t, e); A, B = (cx + (STERN_[0][0] - 6) * s, cy + STERN_[0][1] * s), (cx + BOW_[0][0] * s, cy + BOW_[0][1] * s); y0 = cy + 262 * s; f = ease(seg(t, e, e + 1.0)); L = 540 * s; x0 = 110
            if a > 0: tape(cr, x0, y0, s, 0, 729 * f, 1, 44, labels=False); put(cr, 'The whole ship', x0 + 4, y0 - 16, 40, SEMI, INK, a); b = on(t, e + 1.6); tape(cr, x0, y0 + 62, s, 0, 540 * ease(seg(t, e + 1.6, e + 2.6)), b, 44, labels=False, c=RUST); put(cr, 'The wreck, from end to end', x0 + 4, y0 + 146, 40, SEMI, RUST, b)
    if kv.get('big'):
        a = on(t, fl(kv, 'b1', .5)); L = kv['big']; put(cr, L, 96, 420, fl(kv, 'bs', 400 if len(L) < 3 else 150), HEAD, ink, a); para(cr, kv.get('sub', ''), 104, 520, 54, 520, SEMI, ink, on(t, fl(kv, 'b2', 1.0)), 1.18)
    printed(cr); strip(cr, kv.get('say', ''), on(t, fl(kv, 'sat', .6)), kv.get('who', '')); tag(cr, 'DRAWING', kv.get('line', {'one': 'Ours. What the instrument noticed: a lot of iron, in one place', 'two': 'Ours. The first sonar pictures, November 1975. Not the real print', 'three': 'Ours. What the sonar man thought was there', 'real': 'Ours, after the plan in the 1977 report'}[look]), on(t, .2))


def passes(cr, t, d, kv):
    """80 runs over the wreck in three days."""
    page(cr, TEAL); cx, cy, s = 1190, 540, 1.25; n = 80; f = seg(t, .3, fl(kv, 'end', d - .6)); m = f * n; r = np.random.default_rng(80)
    for k in range(int(math.ceil(m))):
        q = [-.60, .52, 1.57][k % 3] + r.uniform(-.05, .05); o = r.uniform(-300, 300); g = min(1, m - k); dx, dy = math.cos(q), math.sin(q); x0, y0 = cx - dx * 640 - dy * o, cy - dy * 640 + dx * o; x1, y1 = x0 + dx * 1280 * g, y0 + dy * 1280 * g; cr.set_source_rgba(*(MUST if k >= m - 1 else AQUA), .95 if k >= m - 1 else .34); cr.set_line_width(5 if k >= m - 1 else 2.4); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
        if k >= m - 1: cr.set_source_rgba(*WHITE, 1); cr.arc(x1, y1, 11, 0, 7); cr.fill()
    [blob(cr, rough(cx + a[0] * s, cy + a[1] * s, cx + b[0] * s, cy + b[1] * s, 74 * s, i), INK, .75) for i, (a, b) in enumerate((STERN_, BOW_))]
    cr.set_source_rgba(*TEAL, 1); cr.rectangle(0, 0, 545, H); cr.fill(); put(cr, str(int(round(min(n, m)))), 92, 440, 330, HEAD, WHITE); para(cr, kv.get('sub', 'runs past the wreck, in three days'), 100, 530, 54, 420, SEMI, WHITE, 1, 1.18); printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. The number of runs is from the 1977 report'), on(t, .2))


# ---------------------------------------------------------------- how side-scan sonar sees: seen from behind the ship
def cutter(cr, x, y, s, a=1.0, c=INK):
    """The Woodrush from the side, small: black hull, white house, one funnel, the boom over her front deck. x, y = middle at the waterline."""
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    def b(P, f): poly(cr, P); cr.set_source_rgba(*f, a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(2.2); cr.stroke()
    b([(-14, -26), (-14, -58), (34, -58), (34, -26)], WHITE); b([(-8, -58), (-8, -76), (16, -76), (16, -58)], WHITE); b([(38, -30), (38, -66), (50, -66), (52, -30)], MUST); cr.set_source_rgba(*INK, a); cr.set_line_width(3.4); poly(cr, [(-26, -26), (-26, -104)], False); cr.stroke(); poly(cr, [(-26, -40), (-76, -84)], False); cr.stroke(); cr.set_line_width(1.4); poly(cr, [(-26, -102), (-76, -84)], False); cr.stroke()
    b([(-104, -40), (-92, 14), (84, 14), (98, -28), (60, -26), (-60, -28)], hexc('#22282C')); cr.set_source_rgba(*WHITE, a); cr.rectangle(-84, -14, 160, 3); cr.fill(); cr.restore()


def water(cr, y, t, a=1.0, c=WHITE, amp=7, n=2):
    for k in range(n): cr.set_source_rgba(*c, a * (.85 - .35 * k)); cr.set_line_width(4 - k); cr.new_path(); [cr.line_to(x, y + k * 16 + amp * math.sin(x * .012 + t * 1.2 + k) + amp * .4 * math.sin(x * .031 - t)) for x in range(-20, W + 40, 16)]; cr.stroke()


def sonar(cr, t, d, kv):
    """The fish hangs low over the bottom; sound goes out to both sides; what stands up on the bottom throws a shadow of no sound. s1 beams, s2 shadow, s3 words."""
    g = cairo.LinearGradient(0, 200, 0, H); g.add_color_stop_rgb(0, *TEAL); g.add_color_stop_rgb(1, *DEEP); page(cr, SEA_); cr.set_source(g); cr.rectangle(0, 200, W, H); cr.fill(); water(cr, 200, t); fx, fy, by = 640, 600, 860; s1, s2 = fl(kv, 's1', .8), fl(kv, 's2', 2.6); a = on(t, s1)
    cutter(cr, fx + 10, 206 + 3 * math.sin(t * 1.3), 1.5); cr.set_source_rgba(*MUST, 1); cr.set_line_width(4); cr.move_to(fx + 40, 230); cr.curve_to(fx + 30, 380, fx + 6, 480, fx, fy - 16); cr.stroke()
    ox, ow, oh = 1180, 190, 130
    if a > 0:
        for sg in (-1, 1): G_ = cairo.LinearGradient(fx, fy, fx + sg * 1100, by); G_.add_color_stop_rgba(0, *hexc('#FFF3C4'), .60 * a); G_.add_color_stop_rgba(1, *hexc('#FFF3C4'), .06 * a); cr.set_source(G_); poly(cr, [(fx, fy), (fx + sg * 150, by + 30), (fx + sg * 1300, by + 30), (fx + sg * 1300, by - 40)]); cr.fill()
        b = on(t, s2)
        if b > 0: k = (by + 30 - fy) / (by - oh - fy); xs = fx + (ox + ow - fx) * k; poly(cr, [(ox + ow, by + 30), (ox + ow, by - oh + 6), (min(xs, 1920), by + 30)]); cr.set_source_rgba(*mix(DEEP, INK, .6), .92 * b); cr.fill()
        cr.save(); poly(cr, [(fx, fy), (fx + 1300, by - 40), (fx + 1300, by + 30), (fx + 150, by + 30)]); cr.clip()
        for k in range(4): u = ((t - s1) * .55 + k / 4) % 1; cr.set_source_rgba(*WHITE, .55 * a * (1 - u)); cr.set_line_width(5); cr.new_path(); cr.arc(fx, fy, 90 + 760 * u, 0, 1.4); cr.stroke()
        cr.restore()
    cr.rectangle(ox, by - oh, ow, oh + 40); cr.set_source_rgb(*HULL); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); bed(cr, by + 6, mix(MUD, DEEP, .18))
    cr.save(); cr.translate(fx, fy); cr.set_source_rgb(*MUST); rrect(cr, -18, -16, 36, 32, 14); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); cr.restore()
    b = on(t, s2 + .3); put(cr, 'No sound gets here:', 1420, by - 210, 44, SEMI, WHITE, b); put(cr, 'the shadow', 1420, by - 138, 78, HEAD, MUST, b); put(cr, 'Sonar', fx - 60, fy + 12, 50, HEAD, WHITE, on(t, .4), 'r'); printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. Simplified, not to scale'), on(t, .2))


# ---------------------------------------------------------------- four ways to look, twenty minutes and four hours
def ways(cr, t, d, kv):
    """on = 1@s|2@s|...: which of the four is being talked about; the last one that has started is lit."""
    page(cr, PAPER); L = [(int(q.split('@')[0]), float(q.split('@')[1])) for q in kv.get('on', '').split('|') if q]; cur = [k for k, s in L if s <= t]; cur = cur[-1] if cur else 0; put(cr, kv.get('top', 'Four ways to look'), 80, 176, 100, HEAD, INK, on(t, .05)); stripes(cr, 80, 214, 1760, 7); w, h, y = 415, 560, 262
    for k, name in enumerate(('A camera|on a line', 'A small|submarine', 'Divers', 'A machine,|nobody in it')):
        x = 80 + k * 448; o = cur == k + 1; since = t - ([s for q, s in L if q == k + 1] + [1e9])[0]; f = ease(seg(since, 0, .35)) if o else 0; seen = any(q == k + 1 and s <= t for q, s in L); dim = 0 if (o or cur == 0) else (.42 if seen else .55)
        g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *TEAL); g.add_color_stop_rgb(1, *DEEP); cr.save(); cr.rectangle(x, y, w, h); cr.clip(); cr.set_source(g); cr.paint(); cr.set_source_rgb(*mix(MUD, DEEP, .3)); cr.rectangle(x, y + h - 74, w, 80); cr.fill(); cr.set_source_rgb(*mix(HULL, DEEP, .2)); poly(cr, [(x + 230, y + h - 60), (x + 262, y + h - 190), (x + 420, y + h - 226), (x + 420, y + h - 60)]); cr.fill(); m = x + w / 2; b = 5 * math.sin(t * 1.4 + k)
        if k == 0: cr.set_source_rgb(*MUST); cr.set_line_width(4); cr.move_to(m - 40, y); cr.line_to(m - 40 + b, y + 270); cr.stroke(); cr.set_source_rgb(*WHITE); rrect(cr, m - 78 + b, y + 270, 76, 56, 8); cr.fill(); cr.set_source_rgb(*INK); cr.arc(m - 40 + b, y + 304, 17, 0, 7); cr.fill()
        if k == 1:
            for j, (u, v, s_) in enumerate(((m - 60, y + 330, 1.0), (m - 96, y + 130, .8))):
                a2 = 1 if j == 0 else (ease(seg(since, fl(kv, 'sub2', 3.5), fl(kv, 'sub2', 3.5) + .5)) if o else (1 if seen or cur == 0 else .0)); cr.save(); cr.translate(u + b, v); cr.scale(s_, s_); cr.set_source_rgba(*MUST, a2); cr.arc(0, 0, 58, 0, 7); cr.fill(); cr.rectangle(-104, -22, 70, 44); cr.fill(); cr.set_source_rgba(*hexc('#D9F0EA'), a2); cr.arc(18, 0, 30, 0, 7); cr.fill(); cr.set_source_rgba(*INK, a2); cr.set_line_width(5); cr.arc(18, 0, 30, 0, 7); cr.stroke(); cr.restore()
        if k == 2:
            cr.set_source_rgb(*MUST); cr.set_line_width(4); cr.move_to(m - 110, y); cr.line_to(m - 110, y + 250); cr.stroke(); cr.set_source_rgb(*MUDL); rrect(cr, m - 158, y + 250, 96, 110, 40); cr.fill(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.move_to(m - 80, y + 340); cr.curve_to(m - 60, y + 420, m - 40, y + 380, m - 14, y + 392); cr.stroke()
            cr.set_source_rgb(*WHITE); cr.arc(m, y + 372 + b, 21, 0, 7); cr.fill(); rrect(cr, m - 22, y + 392 + b, 44, 62, 14); cr.fill(); cr.set_line_width(13); cr.set_line_cap(cairo.LINE_CAP_ROUND); [(cr.move_to(m + e * 10, y + 448 + b), cr.line_to(m + e * 14, y + 490), cr.stroke()) for e in (-1, 1)]; cr.move_to(m + 18, y + 410 + b); cr.line_to(m + 46, y + 430 + b); cr.stroke(); cr.set_source_rgb(*hexc('#24404A')); cr.arc(m + 6, y + 370 + b, 10, 0, 7); cr.fill()
        if k == 3: robot(cr, m - 50 + b, y + 380, 1.35)
        dim and (cr.set_source_rgba(*PAPER, dim), cr.paint()); cr.restore(); [put(cr, l, x, y + h + 62 + j * 54, 50, HEAD, INK, 1 - .55 * (dim > 0)) for j, l in enumerate(name.split('|'))]
        if o: cr.set_source_rgba(*MUST, f); cr.set_line_width(14); cr.rectangle(x - 3, y - 3, w + 6, h + 6); cr.stroke()
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, after the slide talk'), on(t, .2))


def clock(cr, t, d, kv):
    """Twenty minutes of work, four hours of rest, to scale. s1, s2."""
    page(cr, SEA_); a, b = seg(t, fl(kv, 's1', .5), fl(kv, 's1', .5) + .7), seg(t, fl(kv, 's2', 3), fl(kv, 's2', 3) + 2.2); x, w = 110, 1700; u = w / 260; stripes(cr, 110, 110, 1700, 9)
    cr.set_source_rgb(*mix(SEA_, INK, .10)); cr.rectangle(x, 560, w, 170); cr.fill(); cr.set_source_rgb(*MUST); cr.rectangle(x, 560, 20 * u * ease(a), 170); cr.fill(); cr.set_source_rgb(*TEAL); cr.rectangle(x + 20 * u, 560, 240 * u * ease(b), 170); cr.fill(); cr.set_source_rgba(*INK, .7); [(cr.rectangle(x + (20 + 60 * k) * u - 1.5, 560, 3, 170), cr.fill()) for k in range(5) if b > 0 and 60 * k <= 240 * ease(b)]
    put(cr, '20 minutes', x, 420, 112, HEAD, INK, on(t, fl(kv, 's1', .5))); put(cr, 'of work', x, 500, 56, SEMI, INK, on(t, fl(kv, 's1', .5) + .2)); put(cr, 'about 4 hours', W - 110, 420, 112, HEAD, TEAL, on(t, fl(kv, 's2', 3)), 'r'); put(cr, 'of rest in the diving bell', W - 110, 500, 56, SEMI, TEAL, on(t, fl(kv, 's2', 3) + .2), 'r')
    printed(cr); strip(cr, kv.get('say', ''), on(t, fl(kv, 'sat', 1e9)), kv.get('who', ''), y=790, size=56); tag(cr, 'DRAWING', kv.get('line', 'Ours, to scale. The numbers are from the slide talk'), on(t, .2))


SHOTS.update(report=report, wreck=wreck, passes=passes, sonar=sonar, ways=ways, clock=clock)


# ---------------------------------------------------------------- CURV III with its parts
def curv(cr, t, d, kv):
    """The robot, about 15 feet long, beside a car at the same scale. s1 lamps, s2 motors, s3 cameras, s4 arm, s5 cable = seconds."""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *TEAL); g.add_color_stop_rgb(1, *DEEP); page(cr, TEAL); cr.set_source(g); cr.paint(); S = [on(t, fl(kv, f's{i}', 1e9), .4) for i in range(1, 6)]; c = on(t, fl(kv, 'car', 1e9)) * (1 - on(t, fl(kv, 'car2', 1e9))); cx, cy = 960, 560 + 5 * math.sin(t * 1.1)
    if c > 0:                                               # a sedan of the 1970s, 16 feet
        cr.save(); cr.translate(cx - 496, cy + 236); cr.set_source_rgba(*WHITE, .9 * c); cr.set_line_width(6); cr.set_dash([18, 12]); P = [(0, -60), (10, -130), (190, -150), (300, -250), (610, -252), (742, -156), (960, -140), (992, -110), (988, -52)]; cr.move_to(*P[0]); [cr.line_to(*q) for q in P[1:]]; cr.line_to(860, -46); cr.arc_negative(790, -46, 70, 0, math.pi); cr.line_to(270, -46); cr.arc_negative(200, -46, 70, 0, math.pi); cr.line_to(0, -60); cr.stroke(); cr.set_dash([]); [(cr.new_sub_path(), cr.arc(q, -46, 52, 0, 7), cr.stroke()) for q in (200, 790)]; cr.restore(); put(cr, 'A car', cx - 520, cy + 150, 60, HEAD, WHITE, c, 'r')
    cr.save(); cr.translate(cx, cy); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    def bar(P, w=13, col=hexc('#2A3338')): poly(cr, P, False); cr.set_source_rgb(*INK); cr.set_line_width(w + 5); cr.stroke_preserve(); cr.set_source_rgb(*col); cr.set_line_width(w); cr.stroke()
    def can(x, y, w, h, col): rrect(cr, x, y, w, h, h / 2); cr.set_source_rgb(*col); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    cr.set_source_rgb(*mix(MUST, WHITE, .15 + .85 * 0)); cr.set_line_width(9); cr.move_to(-150, -190); cr.curve_to(-190, -320, -120, -430, -150, -700); cr.stroke()
    can(-440, -196, 880, 60, mix(WHITE, MUST, .25)); fr = hexc('#3C474C'); [bar(P, 13, fr) for P in ([(-430, -120), (430, -120)], [(-430, 180), (430, 180)], [(-430, -120), (-430, 180)], [(430, -120), (430, 180)], [(-140, -120), (-140, 180)], [(150, -120), (150, 180)], [(-430, 40), (430, 40)])]
    can(-400, 62, 230, 92, ORANGE); can(-110, 70, 230, 80, hexc('#9FB2B2')); can(-396, -88, 214, 66, hexc('#C9D2CE')); can(190, 70, 190, 72, ORANGE); [(cr.save(), cr.translate(-424, y), cr.scale(.32, 1), cr.arc(0, 0, 50, 0, 7), cr.restore(), cr.set_source_rgb(*BRONZE), cr.fill_preserve(), cr.set_source_rgb(*INK), cr.set_line_width(4), cr.stroke()) for y in (108,)]
    cr.rectangle(-46, -96, 92, 110); cr.set_source_rgb(*ORANGE); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke(); cr.save(); cr.translate(0, -98); cr.scale(1, .28); cr.arc(0, 0, 60, 0, 7); cr.restore(); cr.set_source_rgb(*BRONZE); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.stroke()
    for y in (-150, 20):                                    # lamps
        bar([(430, y + 24), (500, y)], 8, fr); G_ = cairo.LinearGradient(520, y, 900, y); G_.add_color_stop_rgba(0, *hexc('#FFF3C4'), .60 * S[0]); G_.add_color_stop_rgba(1, *hexc('#FFF3C4'), 0); cr.set_source(G_); poly(cr, [(520, y - 26), (930, y - 150), (930, y + 170), (520, y + 26)]); cr.fill(); poly(cr, [(486, y - 14), (528, y - 38), (528, y + 38), (486, y + 14)]); cr.set_source_rgb(*mix(MUDL, hexc('#FFF3C4'), S[0])); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(4); cr.stroke()
    for y in (-84, -34): can(392, y - 17, 104, 34, hexc('#DDE5E1')); cr.arc(494, y, 13, 0, 7); cr.set_source_rgb(*INK); cr.fill()   # television cameras
    w = .10 * math.sin(t * .9) * S[3]; bar([(400, 180), (520, 230 - 60 * w), (630, 176 + 80 * w)], 20, WHITE); bar([(630, 176 + 80 * w), (676, 150 + 80 * w)], 10, WHITE); bar([(630, 176 + 80 * w), (684, 192 + 80 * w)], 10, WHITE); cr.restore()
    for a, s, x, y, X, Y, al, ex, ey in ((S[0], 'Lamps', 524, -166, 1650, 330, 'l', 1636, 316), (S[1], 'Motors', -300, 150, 330, 900, 'r', 346, 884), (S[2], 'Two television cameras', 470, -96, 1850, 170, 'r', 1500, 190), (S[3], 'A mechanical arm', 600, 200, 1850, 930, 'r', 1600, 880), (S[4], 'The cable to the ship', -158, -330, 700, 180, 'r', 716, 164)):
        if a > 0: x0, y0 = cx + x, cy + y; cr.set_source_rgba(*MUST, a); cr.set_line_width(4); cr.move_to(x0, y0); cr.line_to(x0 + (ex - x0) * ease(a), y0 + (ey - y0) * ease(a)); cr.stroke(); cr.arc(x0, y0, 8, 0, 7); cr.fill(); put(cr, s, X, Y, 52, SEMI, WHITE, a, al)
    if kv.get('top'): put(cr, kv['top'], 80, 176, 120, HEAD, WHITE, on(t, fl(kv, 'tt', .1))); put(cr, kv.get('sub', ''), 84, 240, 44, BODY, AQUA, on(t, fl(kv, 'tt', .1) + .4))
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. Simplified, after the Navy’s description of CURV III'), on(t, .2))


# ---------------------------------------------------------------- how deep she sits
def draft(cr, t, d, kv):
    """The numbers on her bow. s1 = the water when she left, 27 feet 2 inches; s2 = the mud now, 28 feet."""
    a, b = on(t, .15, .8), on(t, fl(kv, 's2', 4), 1.2); page(cr, mix(SEA_, TEAL, .55 * b)); u = 92; Y = lambda ft: 560 - (ft - 27.6) * u
    cr.move_to(700, -20); cr.line_to(742, H + 20); cr.line_to(W + 20, H + 20); cr.line_to(W + 20, -20); cr.close_path(); g = cairo.LinearGradient(700, 0, 1300, 0); g.add_color_stop_rgb(0, *HULLD); g.add_color_stop_rgb(.35, *HULL); g.add_color_stop_rgb(1, *mix(HULL, ORANGE, .12)); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgb(*INK); cr.set_line_width(6); cr.stroke()
    cr.set_source_rgba(*INK, .20); cr.set_line_width(2.4); [(cr.move_to(700, y), cr.line_to(W, y - 6), cr.stroke()) for y in (170, 480, 800)]
    for f in range(22, 34): put(cr, str(f), 830, Y(f), 58, BOLD, WHITE); cr.set_source_rgba(*WHITE, .8); cr.rectangle(778, Y(f) - 3, 34, 5); cr.fill()
    y = Y(27.17)
    if a > 0 and b < 1: cr.set_source_rgba(*TEAL, .62 * a * (1 - b)); cr.rectangle(-10, y, W + 20, H); cr.fill(); cr.push_group(); water(cr, y, t, a, WHITE, 6, 2); cr.pop_group_to_source(); cr.paint_with_alpha(1 - b)
    if b > 0: cr.push_group(); bed(cr, Y(28) + (1 - b) * 420, mix(MUDL, MUD, .5), 1, 6, 11); bed(cr, Y(28) + 70 + (1 - b) * 420, mix(MUD, MUDD, .3), .55, 9, 16); cr.pop_group_to_source(); cr.paint()
    s2_ = fl(kv, 's2', 4); a_, b_ = on(t, fl(kv, 's1', .8)) * (1 - on(t, s2_ - .1, .3)), on(t, s2_ + .35, .4); x = 1010; put(cr, 'When she left the dock', x, Y(27.17) - 190, 50, SEMI, WHITE, a_); put(cr, '27 feet 2 inches', x, Y(27.17) - 96, 100, HEAD, WHITE, a_); put(cr, 'In the mud, 1976', x, Y(28) - 190, 50, SEMI, WHITE, b_); put(cr, '28 feet', x, Y(28) - 76, 130, HEAD, MUST, b_)
    if b > 0: cr.set_source_rgba(*MUST, b); cr.set_line_width(6); cr.move_to(764, Y(28)); cr.line_to(980, Y(28)); cr.stroke()
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. The numbers are from the 1977 report'), on(t, .2))


# ---------------------------------------------------------------- how steel breaks
def steel(cr, t, d, kv):
    """Two strips are pulled. s1 = the brittle one snaps, s2 = the other one stretches, s3 = it tears, s4 = what they found."""
    page(cr, PAPER); s1, s2, s3, s4 = [fl(kv, f's{i}', v) for i, v in ((1, 2), (2, 5), (3, 8), (4, 1e9))]; x0, x1, m = 730, 1700, 1215; h = 118
    for k, (y, nm, sub) in enumerate(((300, 'Brittle', 'It snaps.'), (680, 'Ductile', 'It bends and stretches first.'))):
        put(cr, nm, 80, y + 10, 104, HEAD, INK, on(t, .1 if k == 0 else s2 - .4)); a = on(t, (s1 if k == 0 else s2) + .1); para(cr, sub, 84, y + 76, 44, 370, SEMI, INK2, a, 1.15)
        if k == 1 and t < s2 - .5: continue
        vis = 1 if k == 0 else on(t, s2 - .4); f = out(seg(t, s1, s1 + .25)) if k == 0 else 0; q = ease(seg(t, s2, s3)) if k else 0; br = out(seg(t, s3, s3 + .4)) if k else 0; gap = 60 * f if k == 0 else 50 * br; e = 46 * q if k else 0; r = np.random.default_rng(3); n = 22
        for sg in (-1, 1):
            X = x0 - e if sg < 0 else x1 + e; edge = m + sg * gap; top = []; bot = []
            for i in range(41): u = i / 40; x = X + (edge - X) * u; neck = 1 - .62 * q * math.exp(-((1 - u) / .20) ** 2) if k else 1; top.append((x, y - h / 2 * neck)); bot.append((x, y + h / 2 * neck))
            if k == 0: E = [(edge, y - h / 2), (edge, y + h / 2)]
            else: hn = h / 2 * (1 - .62 * q); E = [(edge - sg * br * (6 + 30 * abs(math.sin(i * 1.3 + (0 if sg < 0 else 1.6)))) + sg * -8 * math.sin(math.pi * i / 10) * br, y - hn + 2 * hn * i / 10) for i in range(11)]
            poly(cr, top + E + bot[::-1]); g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgba(0, *hexc('#B9C3C6'), vis); g.add_color_stop_rgba(1, *hexc('#7C888D'), vis); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgba(*INK, vis); cr.set_line_width(4); cr.stroke()
            ax = X + sg * 34; cr.set_source_rgba(*RUST, vis); cr.set_line_width(12); cr.move_to(ax, y); cr.line_to(ax + sg * 74, y); cr.stroke(); poly(cr, [(ax + sg * 112, y), (ax + sg * 66, y - 30), (ax + sg * 66, y + 30)]); cr.fill()
        if gap < .5: g = cairo.LinearGradient(0, y - h / 2, 0, y + h / 2); g.add_color_stop_rgba(0, *hexc('#B9C3C6'), vis); g.add_color_stop_rgba(1, *hexc('#7C888D'), vis); hn = h / 2 * (1 - .62 * q) - 2.4; cr.set_source(g); cr.rectangle(m - 5, y - hn, 10, 2 * hn); cr.fill()
        put(cr, 'A straight, flat edge' if k == 0 else 'A curved, twisted edge', m, y + 150, 52, SEMI, INK, on(t, (s1 if k == 0 else s3) + .3), 'c')
    if t > s4 - .1: a = on(t, s4); cr.set_source_rgba(*RUST, a); cr.set_line_width(10); cr.save(); cr.translate(m, 712); cr.scale(600, 172); cr.new_path(); cr.arc(0, 0, 1, -1.2, -1.2 + 6.4 * a); cr.restore(); cr.stroke(); put(cr, 'What they found on the wreck', m, 956, 58, HEAD, RUST, a, 'c')
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. Simplified'), on(t, .2))


# ---------------------------------------------------------------- the two stories and the sinking, to scale: 729 feet of ship, 530 feet of water
class Sea:
    def __init__(z, s, y0): z.s, z.y0, z.yb = s, y0, y0 + 530 * s


def scene(cr, z, t, storm=1.0):
    page(cr, mix(hexc('#5C6F78'), SEA_, 1 - storm)); g = cairo.LinearGradient(0, z.y0, 0, z.yb); g.add_color_stop_rgb(0, *mix(TEAL, AQUA, .12)); g.add_color_stop_rgb(1, *DEEP); A = 13 * storm + 3; f = lambda x, k=0: z.y0 + k + A * math.sin(x * .0105 + t * 1.5) + A * .5 * math.sin(x * .027 - t * 1.1)
    cr.new_path(); cr.move_to(-10, H + 10); [cr.line_to(x, f(x)) for x in range(-10, W + 20, 14)]; cr.line_to(W + 10, H + 10); cr.close_path(); cr.set_source(g); cr.fill(); cr.set_source_rgba(*WHITE, .9); cr.set_line_width(4); [cr.line_to(x, f(x)) for x in range(-10, W + 20, 14)]; cr.stroke()
    if storm > .3:
        r = np.random.default_rng(6)
        for k in range(70): x = (r.uniform(0, W) - t * r.uniform(260, 420)) % (W + 80) - 40; y = (r.uniform(0, z.y0) + t * r.uniform(60, 120)) % max(40, z.y0 - 10); cr.set_source_rgba(*WHITE, .55); cr.arc(x, y, r.uniform(1.4, 3.2), 0, 7); cr.fill()


def part(cr, z, which, x, y, rot=0.0, roll=1.0, px=0, py=0, a=1.0):
    """One part of the ship with foot (px, py) at the pixel (x, y); rot > 0 = bow down; roll 1 = upright, -1 = upside down."""
    cr.save(); cr.translate(x, y); cr.rotate(-rot); cr.scale(z.s, -z.s * (roll if abs(roll) > .04 else .04)); cr.translate(-px, -py); ship(cr, z.s, which, a, name=False, lw=1.5); cr.restore()


def chips(cr, z, t, t0, x, y, spread, seed=21, n=60, dur=1.8, drift=0):
    """The middle goes to pieces: every piece flies from the hull to the bottom."""
    r = np.random.default_rng(seed)
    for k in range(n):
        u = seg(t, t0 + .5 * k / n, t0 + .5 * k / n + dur); q = out(u); x0, y0 = x + r.uniform(-90, 90) * z.s, y + r.uniform(-24, 24) * z.s; x1, y1 = x + drift + r.normal(0, 1) * spread * z.s, z.yb + r.uniform(-4, 18) - abs(r.normal(0, 7)) * z.s * .8; w, h = r.uniform(7, 30) * z.s, r.uniform(2, 9) * z.s; c = [HULL, HULLD, mix(HULL, MUD, .5), mix(HULLD, INK, .4)][int(r.integers(0, 4))]; w0 = r.uniform(.2, .8)
        if u <= 0: continue
        px, py = x0 + (x1 - x0) * q, y0 + (y1 - y0) * u ** 1.6 - 50 * math.sin(math.pi * u) * z.s; cr.save(); cr.translate(px, py); cr.rotate(r.uniform(-3, 3) * u); poly(cr, [(-w / 2, -h / 2), (w * (w0 - .5), -h * .8), (w / 2, -h * .3), (w * .4, h / 2), (-w * .3, h * .4)]); cr.set_source_rgb(*c); cr.fill_preserve(); cr.set_source_rgba(*INK, .8); cr.set_line_width(1.2); cr.stroke(); cr.restore()


def cloud(cr, x, y, t, t0, s=1.0, seed=2):
    """Mud that comes up when she hits the bottom."""
    u = seg(t, t0, t0 + 2.6)
    if u <= 0: return
    r = np.random.default_rng(seed)
    for k in range(22):
        R = (40 + 120 * out(u) * r.uniform(.5, 1.1)) * s; px, py = x + r.normal(0, 1) * 150 * out(u) * s, y - r.uniform(0, 70) * out(u) * s; g = cairo.RadialGradient(px, py, 0, px, py, R); c = mix(mix(MUDL, MUD, r.uniform(0, 1)), DEEP, .22); g.add_color_stop_rgba(0, *c, .42 * (1 - u) ** .8); g.add_color_stop_rgba(1, *c, 0); cr.set_source(g); cr.arc(px, py, R, 0, 7); cr.fill()


def story(cr, t, d, kv):
    """n = 1: she breaks on the surface (s1 = the break, s2 = the halves drift, s3 = they go down). n = 2: she goes down whole and breaks at the bottom (s1 = down, s2 = the bottom, s3 = at rest)."""
    n = kv.get('n', '1'); z = Sea(1.28, 185); s1, s2, s3 = fl(kv, 's1', 1.5), fl(kv, 's2', 3), fl(kv, 's3', 6); scene(cr, z, t); bob = 5 * math.sin(t * 1.5); L = 729 * z.s; mx = W / 2
    if n == '1':
        b = ease(seg(t, s1, s1 + .8)); dr = ease(seg(t, s2, s3 + 1.5)); f1, f2 = ease(seg(t, s3, s3 + 3.0)), ease(seg(t, s3 + .8, s3 + 4.0)); bend = .020 * math.sin(t * 1.5) * (1 - b); cut_ = 376; keel = z.y0 + 27 * z.s + bob
        cr.save(); cr.rectangle(0, 0, W, H); cr.clip()
        xa = mx - 420 * dr - 30 * b; xb = mx + 420 * dr + 30 * b; ra, rb = -.10 * b + .55 * math.sin(math.pi * f1), .10 * b - .55 * math.sin(math.pi * f2)
        for (w, x, rot, f, side_) in (('front', xa, -ra, f1, -1), ('back', xb, -rb, f2, 1)):
            y = keel + (z.yb - 6 - keel) * f; cr.save(); cr.translate(x, y); cr.rotate(-rot - bend * side_ * 0); cr.scale(z.s, -z.s); cr.translate(-cut_, 0); r = np.random.default_rng(4); E = [(cut_ + (r.uniform(-7, 7) if b > 0 else 0), v) for v in np.arange(-6, 60, 4)]; poly(cr, ([(-60, -40)] + E + [(cut_, 160), (-60, 160)]) if w == 'front' else ([(800, -40)] + E + [(cut_, 160), (800, 160)])); cr.clip(); ship(cr, z.s, 'all', 1, name=False, lw=1.5); cr.restore()
        cr.restore(); bed(cr, z.yb, mix(MUD, DEEP, .25))
        a = on(t, s2 + .2) * (1 - on(t, s3 + 3.2)); cr.set_source_rgba(*MUST, a); cr.set_line_width(8); [(cr.move_to(mx + e * 60, z.y0 - 66), cr.line_to(mx + e * 230, z.y0 - 66), cr.stroke(), poly(cr, [(mx + e * 268, z.y0 - 66), (mx + e * 224, z.y0 - 90), (mx + e * 224, z.y0 - 42)]), cr.fill()) for e in (-1, 1)] if a > 0 else None
        c = on(t, s3 + 4.0); bracket(cr, xa, xb, z.yb - 130, 1, 'far apart', 70, c, WHITE)
    else: dive(cr, z, t, s1, s2, s3, mx - 380 * z.s, bob); bed(cr, z.yb, mix(MUD, DEEP, .25))
    e_ = on(t, fl(kv, 'cross', 1e9), .5)
    if e_ > 0: cr.set_source_rgba(*RUST, 1); cr.set_line_width(34); cr.set_line_cap(cairo.LINE_CAP_ROUND); [(cr.move_to(mx - 330, y0_), cr.line_to(mx - 330 + 660 * min(1, max(0, e_ * 2 - k_)), y0_ + (y1_ - y0_) * min(1, max(0, e_ * 2 - k_))), cr.stroke()) for k_, (y0_, y1_) in enumerate(((330, 730), (730, 330))) if e_ * 2 > k_]
    put(cr, kv.get('head', 'Story 1: she breaks on the surface' if n == '1' else 'Story 2: she breaks at the bottom'), W / 2, 982, 76, HEAD, WHITE, on(t, .1), 'c'); printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. To scale: 729 feet of ship, 530 feet of water'), on(t, .2))


def dive(cr, z, t, s1, s2, s3, xl, bob=0.0, ore=0.0, s0=None, rollat=None):
    """She goes down whole, bow first (s1), the bow meets the bottom (s2), everything lies still (s3). xl = where her bow is at the start."""
    f = seg(t, s1, s2); h = ease(seg(t, s2, s2 + 1.2)); s0 = s1 if s0 is None else s0; tilt = math.radians(2.6) * on(t, s0 - 2, 2); end = math.radians(38); q = ease(min(1, f * 1.08))
    th = tilt + (end - tilt) * q; low = 27 + bob * (1 - f) / z.s + (530 + 12 - 729 * math.sin(end) - 27) * f ** 1.6; bx0, by0 = xl + (729 * (1 - math.cos(th))) * z.s * .55 - 40 * f * z.s, z.y0 + (low + 729 * math.sin(th)) * z.s
    if h <= 0: part(cr, z, 'all', bx0, by0, th); return bx0, by0, th
    fin = math.radians(4); tb = th + (fin - th) * h; bx1 = bx0 - 26 * h * z.s; by1 = by0 + (z.yb + 27 * z.s - by0) * h; cx, cy = bx0 + 376 * z.s * math.cos(th), by0 - 376 * z.s * math.sin(th)
    u = ease(seg(t, s2 + .5, s3)); roll = math.cos(math.pi * ease(seg(t, s2 + .9 if rollat is None else rollat, s3 - .1 if rollat is None else min(rollat + 2.6, s3 - .1) if rollat < s3 - 1 else 1e9))); sx0, sy0 = bx0 + 602 * z.s * math.cos(th), by0 - 602 * z.s * math.sin(th); sx1, sy1 = bx0 + 470 * z.s, z.yb - 30 * z.s; q = math.sin(math.pi * u) * 26 * z.s; ts = th + (math.radians(-6) - th) * u
    cloud(cr, bx1 + 60 * z.s, z.yb, t, s2 + .1, z.s); chips(cr, z, t, s2 + .3, cx, cy, 95, drift=(bx0 + 330 * z.s) - cx); part(cr, z, 'bow', bx1, by1, tb); part(cr, z, 'stern', sx0 + (sx1 - sx0) * u, sy0 + (sy1 - sy0) * u - q, ts, roll, 602, 14 if roll > 0 else 14); cloud(cr, sx1, z.yb, t, s3 - .3, z.s, 5); return bx1, by1, tb


def sink(cr, t, d, kv):
    """The Coast Guard's picture of it. w = water in the hold (seconds), s1 = the bow goes under, s2 = the bow meets the bottom, s3 = at rest; ore = the ore runs forward; dims, deep = words."""
    z = Sea(1.28, 185); s1, s2, s3 = fl(kv, 's1', 4), fl(kv, 's2', 9), fl(kv, 's3', 13); scene(cr, z, t); xl = W / 2 - 380 * z.s; x, y, th = dive(cr, z, min(t, fl(kv, 'stop', 1e9)), s1, s2, s3, xl, 5 * math.sin(t * 1.5), s0=s1, rollat=float(kv['rollat']) if kv.get('rollat') else None)
    o = fl(kv, 'ore', 1e9)
    if t > o - .6 and t < s2 + .6:                          # the hold laid open: pellets run to the front
        f = ease(seg(t, o, o + 2.2)); a = on(t, o - .6, .5) * (1 - on(t, s2 + .1, .5)); r = np.random.default_rng(9); cr.save(); cr.translate(x, y); cr.rotate(-th); cr.scale(z.s, -z.s); cr.rectangle(84, 7, 516, 29); cr.clip(); cr.set_source_rgba(*mix(PAPER, MUDL, .3), .96 * a); cr.paint()
        for _ in range(900): u, v = r.uniform(84, 600), r.uniform(7, 22); u2 = 84 + (r.uniform(0, 1) ** 1.7) * 330; v2 = 7 + r.uniform(0, 1) * 28 * max(.15, 1 - (u2 - 84) / 360); q = ease(seg(f, r.uniform(0, .3), r.uniform(.6, 1))); cr.arc(u + (u2 - u) * q, v + (v2 - v) * q, 2.3, 0, 7); cr.set_source_rgba(*(HULLD if r.random() < .5 else hexc('#4A2C22')), a); cr.fill()
        cr.restore()
    bed(cr, z.yb, mix(MUD, DEEP, .25)); D = fl(kv, 'dims', 1e9); a = on(t, D) * (1 - on(t, fl(kv, 'dims2', 1e9)))
    if a > 0: cr.set_source_rgba(*WHITE, a); cr.set_line_width(5); X = 1700; poly(cr, [(X - 20, z.y0 + 6), (X, z.y0 + 6), (X, z.yb - 6), (X - 20, z.yb - 6)], False); cr.stroke(); put(cr, '530', X + 24, (z.y0 + z.yb) / 2, 84, HEAD, WHITE, a); put(cr, 'feet', X + 26, (z.y0 + z.yb) / 2 + 58, 50, SEMI, WHITE, a); put(cr, 'She was 729 feet long. The water was 530 feet deep.', W / 2, 982, 60, HEAD, MUST, a, 'c')
    b = on(t, fl(kv, 'big1', 1e9)); put(cr, kv.get('head', ''), W / 2, 982, 76, HEAD, WHITE, on(t, fl(kv, 'h1', .1)) * (1 - b), 'c'); b > 0 and put(cr, kv.get('big', ''), W / 2, 986, 88, HEAD, MUST, b, 'c')
    if kv.get('lab'): [put(cr, q.split('@')[0], float(q.split('@')[2]), float(q.split('@')[3]), 54, HEAD, WHITE, on(t, float(q.split('@')[1]))) for q in kv['lab'].split('|')]
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, after the Coast Guard’s report. To scale. Nobody saw it'), on(t, .2))


# ---------------------------------------------------------------- the passages, the circle, numbers, a date
def passage(cr, t, d, kv):
    """The two passages under her deck; a man walks from the front to his supper at the back. s1 = the passages, s2 = he walks, s3 = the missing part."""
    page(cr, SEA_); s, x, y = 2.33, 110, 560; X, Y = lambda ft: x + ft * s, lambda ft: y + ft * s; a = on(t, fl(kv, 's1', .5)); stripes(cr, 110, 96, 729 * s, 9); ship_top(cr, X, Y, s, 3); m = on(t, fl(kv, 's3', 1e9)); f = ease(seg(t, fl(kv, 's1', .5), fl(kv, 's1', .5) + 1.2))
    for v in (-31, 31): cr.set_source_rgba(*MUST, a); cr.rectangle(X(68), Y(v) - 6, (612 - 68) * s * f, 12); cr.fill()
    if m > 0: cr.set_source_rgba(*SEA_, .80 * m); cr.rectangle(X(CUTB), Y(-40), (CUTS - CUTB) * s, 80 * s); cr.fill(); cr.set_source_rgba(*INK, m); cr.set_line_width(4); cr.set_dash([14, 10]); cr.rectangle(X(CUTB), Y(-40), (CUTS - CUTB) * s, 80 * s); cr.stroke(); cr.set_dash([])
    s2 = fl(kv, 's2', 2); w = on(t, s2, .3); q = seg(t, s2, fl(kv, 's2b', s2 + 5)); px = X(68 + 540 * q); w > 0 and (cr.set_source_rgba(*INK, w), cr.arc(px, Y(31), 17, 0, 7), cr.fill(), cr.set_source_rgba(*WHITE, w), cr.arc(px, Y(31), 9, 0, 7), cr.fill())
    put(cr, 'His bed', X(14), Y(37.5) + 84, 60, HEAD, INK, w); put(cr, 'His supper', X(729), Y(37.5) + 84, 60, HEAD, INK, on(t, s2 + .5), 'r'); put(cr, kv.get('top', 'Two passages, just below the deck'), 110, 290, 84, HEAD, INK, a); printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, after the plan in the 1977 report. Simplified'), on(t, .2))


def circle(cr, t, d, kv):
    """The closed circle: 500 metres, about a third of a mile, in every direction. s1..s5 = the lines on the right."""
    page(cr, DEEP); cx, cy, s = 560, 540, .295; f = ease(seg(t, fl(kv, 'c0', .3), fl(kv, 'c0', .3) + 1.6)); R = 1640 * s; cr.set_source_rgba(*TEAL, 1); cr.arc(cx, cy, R, 0, 7); cr.fill(); field(cr, cx, cy, s, 1, 1, n=120); [piece(cr, cx, cy, s, w) for w in ('stern', 'bow')]; cr.set_source_rgba(*MUST, 1); cr.set_line_width(9); cr.set_dash([26, 16], -t * 12); cr.new_path(); cr.arc(cx, cy, R, -1.57, -1.57 + 6.2832 * f); cr.stroke(); cr.set_dash([])
    a = on(t, fl(kv, 'c0', .3) + 1.4); cr.set_source_rgba(*WHITE, a); cr.set_line_width(4); cr.move_to(cx + 30, cy - 90); cr.line_to(cx + 30 + (R - 34) * .82 * ease(a), cy - 90 - (R - 34) * .52 * ease(a)); cr.stroke(); put(cr, 'a third of a mile', cx + 40, cy - 330, 44, SEMI, WHITE, a, 'c')
    put(cr, kv.get('top', 'Not without a license'), 1110, 210, 66, HEAD, MUST, on(t, fl(kv, 'st', .2)))
    for i, l in enumerate(('Diving', 'A submarine', '“remotely operated vehicle”', '“side scan sonar”', '“camera”')):
        b = on(t, fl(kv, f's{i + 1}', 1e9)); y = 350 + i * 118
        if b > 0: cr.set_source_rgba(*RUST, b); cr.set_line_width(9); cr.new_path(); cr.arc(1138, y - 16, 28, 0, 7); cr.stroke(); cr.move_to(1118, y + 4); cr.line_to(1158, y - 36); cr.stroke(); put(cr, l, 1190, y, 48, SEMI, WHITE, b)
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, to scale. Ontario Regulation 11/06'), on(t, .2))


def nums(cr, t, d, kv):
    """Up to three big numbers: n1..n3, l1..l3 (words, | = new line), s1..s3 = seconds."""
    bg = hexc(kv['bg']) if kv.get('bg') else TEAL; page(cr, bg); c = INK if sum(bg) > 1.6 else WHITE; k = [i for i in (1, 2, 3) if kv.get(f'n{i}')]; w = 1700 / len(k); stripes(cr, 110, 150, 1700, 9, cols=(MUST, ORANGE, RUST, AQUA if c == WHITE else TEAL))
    for j, i in enumerate(k): x = 110 + j * w; a = on(t, fl(kv, f's{i}', .2 + .8 * j)); s = kv[f'n{i}']; put(cr, s, x, 600 + 24 * (1 - a), fl(kv, 'cs', 330 if len(s) < 3 else 250), HEAD, MUST if c == WHITE else RUST, a); para(cr, kv.get(f'l{i}', ''), x + 6, 704, 58, w - 70, SEMI, c, a, 1.16)
    if kv.get('top'): put(cr, kv['top'], 112, 268, 72, SEMI, c, on(t, .05))
    printed(cr); tag(cr, kv.get('kind', ''), kv.get('line', ''), on(t, .2))


SHOTS.update(curv=curv, draft=draft, steel=steel, story=story, sink=sink, passage=passage, circle=circle, nums=nums)


# ---------------------------------------------------------------- the map (NOAA's depths of Lake Superior: video-19/superior.npz, made by tools/gfx/video19_geo.py)
PLACES = {'point': (-84.964, 46.7685), 'wreck': (-85.110, 46.998), 'caribou': (-85.80, 47.36), 'michi': (-85.76, 47.76), 'dock': (-92.05, 46.71), 'shoal': (-85.84, 47.46)}
ROUTE = [(-92.02, 46.72), (-91.2, 47.02), (-90.0, 47.52), (-89.0, 47.72), (-88.2, 47.78), (-87.3, 47.98), (-86.6, 48.10), (-86.20, 47.98), (-86.08, 47.74), (-85.92, 47.62), (-85.66, 47.50), (-85.45, 47.36), (-85.28, 47.18), (-85.11, 46.998)]
VIEWS = {'lake': (-88.35, 47.65, 9.6), 'east': (-85.55, 47.22, 2.9), 'near': (-85.12, 46.90, 1.05), 'site': (-85.11, 46.998, .30)}


@functools.lru_cache(None)
def lake(which='whole'):
    """Printed map: land in paper color, water in six blues by depth, a thin shoreline. Gives the picture and its corner. Kept in the build folder."""
    x0, y1, st = [float(v) for v in np.load(os.path.join(V19, 'superior.npz'))[which + '_geo']]; p = os.path.join(V19, 'build', f'lake-{which}.png')
    if not os.path.exists(p):
        q = np.load(os.path.join(V19, 'superior.npz'))[which]; dry = q == 0; k = np.ones((3, 3), np.uint8); dry = cv2.morphologyEx(dry.astype(np.uint8), cv2.MORPH_CLOSE, k); dry = cv2.morphologyEx(dry, cv2.MORPH_OPEN, k); d = cv2.GaussianBlur(np.where(dry > 0, 0, (q.astype(np.float32) - 1) * 2), (0, 0), 1.6 if which == 'whole' else 3.0)
        cols = [mix(SEA_, WHITE, .35), mix(SEA_, WHITE, .05), mix(SEA_, AQUA, .50), AQUA, mix(AQUA, TEAL, .28), mix(AQUA, TEAL, .50)]; im = np.empty(q.shape + (3,), np.uint8); im[:] = [int(255 * c) for c in cols[0]]
        for lim, c in zip((18, 60, 120, 180, 250), cols[1:]): im[d > lim] = [int(255 * v) for v in c]
        im = cv2.GaussianBlur(im, (0, 0), .8); im[dry > 0] = [int(255 * c) for c in mix(PAPER, PAPER2, .55)]; e = cv2.morphologyEx(dry, cv2.MORPH_GRADIENT, k); im[e > 0] = [int(255 * c) for c in mix(INK, AQUA, .22)]; im = cv2.GaussianBlur(im, (0, 0), .7)
        os.makedirs(os.path.dirname(p), exist_ok=True); cv2.imwrite(p + f'.{os.getpid()}.png', im[:, :, ::-1], [16, 2]); os.replace(p + f'.{os.getpid()}.png', p)
    return cv2.imread(p)[:, :, ::-1], x0, y1, st


class Chart:
    def __init__(s, lon, lat, span): s.lon, s.lat, s.k = lon, lat, W / span; s.ky = s.k / math.cos(math.radians(lat))
    def __call__(s, lon, lat): return W / 2 + (lon - s.lon) * s.k, H / 2 - (lat - s.lat) * s.ky


def pin(cr, P, t, a, c=RUST, r=15):
    if a <= 0: return
    q = (t * .6) % 1; cr.set_source_rgba(*c, .6 * a * (1 - q)); cr.set_line_width(5); cr.new_path(); cr.arc(*P, r + 46 * q, 0, 7); cr.stroke(); cr.new_path(); cr.arc(*P, r, 0, 7); cr.set_source_rgba(*c, a); cr.fill_preserve(); cr.set_source_rgba(*WHITE, a); cr.set_line_width(5); cr.stroke()


def map_(cr, t, d, kv):
    """v > v2 = views (m0, m1 = the move); names = place,Text,dx,dy,size,al@time | ...; route = a-b; miles = time; ring = time (Caribou shoals); pin = time."""
    a, b = VIEWS[kv.get('v', 'lake')], VIEWS[kv.get('v2', kv.get('v', 'lake'))]; f = ease(seg(t, fl(kv, 'm0', .3), fl(kv, 'm1', d))); sp = a[2] * (b[2] / a[2]) ** f * (1 - .03 * t / max(d, .1)); g = (a[2] - a[2] * (b[2] / a[2]) ** f) / (a[2] - b[2]) if a[2] != b[2] else f
    C = Chart(a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, sp); which = 'east' if sp < 3.0 else 'whole'; im, x0, y1, st = lake(which); s = C.k * st; sy = C.ky * st; ox, oy = C(x0, y1); page(cr, mix(PAPER, PAPER2, .55)); px, sf = pixels(cr); fr = cv2.cvtColor(px, cv2.COLOR_BGRA2BGR); M = np.array([[s, 0, ox], [0, sy, oy]]); src = im[:, :, ::-1]
    if s < .5: k = (which, 'h'); _HALF.setdefault(k, cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)); src = _HALF[k][:, :, ::-1]; M[:, :2] *= 2
    cv2.warpAffine(src, M, (W, H), fr, flags=cv2.INTER_LINEAR if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_TRANSPARENT); px[:, :, :3] = fr; sf.mark_dirty()
    if kv.get('route'):
        r0, r1 = [float(v) for v in kv['route'].split('-')]; q = ease(seg(t, r0, r1)); P = np.array([C(*p) for p in ROUTE]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = D[-1] * q; u = np.r_[np.arange(0, L, 7), L]; X, Y = np.interp(u, D, P[:, 0]), np.interp(u, D, P[:, 1])
        if q > 0: cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_dash([3, 19]); poly(cr, list(zip(X, Y)), False); cr.set_source_rgba(*RUST, 1); cr.set_line_width(9); cr.stroke(); cr.set_dash([])
    if kv.get('ring'):
        e = on(t, float(kv['ring'])); x, y = C(*PLACES['shoal']); R = .15 * C.k
        if e > 0: cr.save(); cr.translate(x, y); cr.scale(R, R * 1.25); cr.new_path(); cr.arc(0, 0, 1, -1.5, -1.5 + 6.4 * e); cr.restore(); cr.set_source_rgba(*RUST, 1); cr.set_line_width(8); cr.stroke(); put(cr, kv.get('rlab', 'Shoals'), x - R - 26, y - 10, 66, HEAD, RUST, e, 'r')
    if kv.get('miles'):
        e = on(t, float(kv['miles']), 1.0); A, B = C(*PLACES['point']), C(*PLACES['wreck'])
        if e > 0: cr.set_source_rgba(*INK, 1); cr.set_line_width(6); cr.set_dash([16, 11]); cr.move_to(*A); cr.line_to(A[0] + (B[0] - A[0]) * e, A[1] + (B[1] - A[1]) * e); cr.stroke(); cr.set_dash([]); put(cr, '17 miles', (A[0] + B[0]) / 2 + 40, (A[1] + B[1]) / 2 + 20, 92, HEAD, INK, on(t, float(kv['miles']) + .5))
    for n in [q for q in kv.get('names', '').split('|') if q]:
        q, _, t0 = n.partition('@'); k, s_, dx, dy, sz, al = [x.strip() for x in q.split(',')]; x, y = C(*PLACES[k]); e = on(t, float(t0 or .3)); k != 'shoal' and k != 'wreck' and (cr.new_path(), cr.arc(x, y, 8, 0, 7), cr.set_source_rgba(*INK, e), cr.fill()); put(cr, s_, x + float(dx), y + float(dy), float(sz), SEMI, INK, e, al)
    if kv.get('aim'):
        e_ = on(t, float(kv['aim']), .9); A, B = C(*PLACES['wreck']), C(*PLACES['point']); k_ = .72 * e_; q_ = math.atan2(B[1] - A[1], B[0] - A[0]); P_ = (A[0] + (B[0] - A[0]) * k_, A[1] + (B[1] - A[1]) * k_)
        if e_ > 0: cr.set_source_rgba(*RUST, 1); cr.set_line_width(12); cr.move_to(*A); cr.line_to(*P_); cr.stroke(); poly(cr, [(P_[0] + 46 * math.cos(q_), P_[1] + 46 * math.sin(q_)), (P_[0] + 26 * math.cos(q_ + 1.9), P_[1] + 26 * math.sin(q_ + 1.9)), (P_[0] + 26 * math.cos(q_ - 1.9), P_[1] + 26 * math.sin(q_ - 1.9))]); cr.fill()
    if kv.get('pin'): pin(cr, C(*PLACES['wreck']), t, on(t, float(kv['pin'])))
    printed(cr); words(cr, kv, t); tag(cr, 'MAP', kv.get('line', 'Depths and shores: NOAA. The place is approximate'), on(t, .2))


# ---------------------------------------------------------------- our Atlas, the last page
def qr(cr, x0, y0, size, a):
    import segno
    m = [[bool(c) for c in row] for row in segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m').matrix]; n = len(m); c = size / (n + 6); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill(); cr.set_source_rgba(*INK, a)
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            if v: cr.rectangle(x0 + (j + 3) * c, y0 + (i + 3) * c, c + .4, c + .4)
    cr.fill()


def paste(cr, im, x, y, w, rot=0.0, sh=1.0):
    k = (id(im), int(w))
    if k not in _HALF: _HALF[k] = cv2.resize(im, (int(w), int(im.shape[0] * w / im.shape[1])), interpolation=cv2.INTER_AREA)
    q = _HALF[k]; h = q.shape[0]; cr.save(); cr.translate(x, y); cr.rotate(rot); cr.set_source_rgba(*INK, .30 * sh); cr.rectangle(12, 14, w, h); cr.fill(); blit(cr, q, 0, 0); cr.restore()


def atlas(cr, t, d, kv):
    """Her page (its upper part) and the wall map; the camera of the map goes to the place. mp = the map moves, qr = the code comes."""
    page(cr, mix(MUST, PAPER, .25)); a = out(seg(t, .1, .9)); paste(cr, load('video-19/atlas/page-07.jpg'), 84, 250 + 1000 * (1 - a), 850, -.03); x, y, w, h = 1010, 84, 820, 610; f = ease(seg(t, fl(kv, 'mp', 3), fl(kv, 'mp', 3) + 2.4)); im = load('video-19/atlas/wall-map.jpg'); z = 1 + 5.2 * f
    fx, fy = .50 + (.4546 - .50) * min(1, f * 1.25), .50 + (.289 - .50) * min(1, f * 1.25); b = out(seg(t, .5, 1.3)); cr.save(); cr.translate(1200 * (1 - b), 0); cr.set_source_rgba(*INK, .30); cr.rectangle(x + 12, y + 14, w, h); cr.fill(); blit(cr, kenburns(im, 1, 1, z, z, fx, fy, size=(w, h)), x, y); cr.set_source_rgb(*WHITE); cr.set_line_width(14); cr.rectangle(x, y, w, h); cr.stroke()
    g = on(t, fl(kv, 'mp', 3) + 2.2); g > 0 and (cr.new_path(), cr.set_source_rgba(*RUST, g), cr.set_line_width(9), cr.arc(x + w / 2, y + h / 2, 92, -1.5, -1.5 + 6.4 * g), cr.stroke()); cr.restore(); q = out(seg(t, fl(kv, 'qr', 6), fl(kv, 'qr', 6) + .6))
    if q > 0: Y = 742 + 420 * (1 - q); cr.set_source_rgba(*INK, .30); cr.rectangle(1013, Y + 12, 834, 272); cr.fill(); cr.set_source_rgb(*WHITE); cr.rectangle(1003, Y, 834, 272); cr.fill(); stripes(cr, 1003, Y, 834, 6); qr(cr, 1022, Y + 38, 220, 1); put(cr, 'Great Lakes', 1268, Y + 92, 54, HEAD); put(cr, 'Shipwreck Atlas', 1268, Y + 152, 54, HEAD); put(cr, 'The link is under this video', 1270, Y + 218, 40, SEMI, RUST)
    printed(cr); tag(cr, 'OUR ATLAS', 'Her page and the wall map', on(t, .2) * (1 - 0))


def end(cr, t, d, kv):
    """The last twenty seconds: two frames for the next films, the code, and all 729 feet of her."""
    page(cr, SEA_); a = on(t, .1); put(cr, 'Watch next', 110, 150, 104, HEAD, INK, a); stripes(cr, 110, 184, 1700, 8, a=a)
    for x, n in ((110, kv.get('n1', '')), (850, kv.get('n2', ''))): cr.set_source_rgba(*INK, .9 * a); cr.rectangle(x - 8, 232, 706, 404); cr.fill(); cr.set_source_rgba(*DEEP, a); cr.rectangle(x, 240, 690, 388); cr.fill(); put(cr, n, x, 702, 46, SEMI, INK, a)
    qr(cr, 1600, 240, 210, a); put(cr, 'The Atlas:', 1600, 504, 40, HEAD, INK, a); para(cr, 'link under|this video', 1600, 550, 34, 230, BODY, INK, a, 1.2); f = ease(seg(t, .6, 4.5)); side(cr, 110, 1004, 2.33); tape(cr, 110, 1018, 2.33, 0, 729 * f, 1, 34, labels=False); printed(cr)


def tags(cr, t, d, kv):
    """What the labels mean. s1 FILE, s2 ILLUSTRATION."""
    page(cr, PAPER); put(cr, 'In this film', 170, 168, 84, HEAD, INK, on(t, .05)); stripes(cr, 170, 200, 520, 7, a=on(t, .05))
    for i, (k, c, l) in enumerate((('FILE', RUST, 'From the Coast Guard’s file'), ('ILLUSTRATION', ORANGE, 'Painted for this film'))):
        a = out(seg(t, fl(kv, f's{i + 1}', .2 + i), fl(kv, f's{i + 1}', .2 + i) + .5)); y = 310 + i * 300; x = 170 - 500 * (1 - a)
        if a <= 0: continue
        font(cr, BOLD, 92); w = tw(cr, k, 8) + 110; cr.set_source_rgba(*INK, .2 * a); cr.rectangle(x + 10, y + 12, w, 170); cr.fill(); cr.set_source_rgba(*c, a); cr.rectangle(x, y, w, 170); cr.fill(); put(cr, k, x + 55, y + 118, 92, BOLD, WHITE, a, ls=8); put(cr, l, x + w + 50, y + 108, 64, SEMI, INK, a)
    printed(cr)


def covers(cr, t, d, kv):
    """The two reports, as booklets. s1, s2."""
    page(cr, SEA_); stripes(cr, 0, 940, W, 9)
    for i, (c, y0, h1, body, who, yr) in enumerate(((mix(PAPER, WHITE, .3), 110, 'MARINE CASUALTY REPORT', 'SS EDMUND FITZGERALD|Sinking in Lake Superior|on 10 November 1975|with loss of life', 'U.S. COAST GUARD', '1977'), (mix(MUST, PAPER, .45), 110, 'MARINE ACCIDENT REPORT', 'SS EDMUND FITZGERALD|Sinking in Lake Superior|November 10, 1975', 'NATIONAL TRANSPORTATION|SAFETY BOARD', '1978'))):
        a = out(seg(t, fl(kv, f's{i + 1}', .2 + i), fl(kv, f's{i + 1}', .2 + i) + .6)); x = 330 + i * 660; cr.save(); cr.translate(x + 300, 480 + 900 * (1 - a)); cr.rotate((-.045, .035)[i]); cr.translate(-300, -390); cr.set_source_rgba(*INK, .28); cr.rectangle(12, 16, 600, 780); cr.fill(); cr.set_source_rgb(*c); cr.rectangle(0, 0, 600, 780); cr.fill(); cr.set_source_rgba(*INK, .5); cr.set_line_width(2.5); cr.rectangle(26, 26, 548, 728); cr.stroke()
        put(cr, h1, 300, 116, 33, TYPE, INK, 1, 'c'); cr.set_source_rgb(*INK); cr.rectangle(120, 146, 360, 3); cr.fill(); [put(cr, l, 300, 260 + j * 56, 40 if j else 38, TYPE, INK, 1, 'c') for j, l in enumerate(body.split('|'))]; [put(cr, l, 300, 600 + j * 42, 32, TYPE, INK, 1, 'c') for j, l in enumerate(who.split('|'))]; put(cr, yr, 300, 710, 44, TYPE, INK, 1, 'c'); cr.restore()
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. The titles are the real ones'), on(t, .2))


def roll(cr, t, d, kv):
    """The back of the ship from the side: galley and mess room (s1), then she turns over (s2) and all of that is in the mud (s3)."""
    g = cairo.LinearGradient(0, 0, 0, 800); g.add_color_stop_rgb(0, *AQUA); g.add_color_stop_rgb(1, *mix(TEAL, AQUA, .3)); page(cr, AQUA); cr.set_source(g); cr.paint(); s = 5.4; s1, s2, s3 = fl(kv, 's1', .5), fl(kv, 's2', 4), fl(kv, 's3', 6); u = ease(seg(t, s2, s2 + 1.7)); c = math.cos(math.pi * u); x0 = 250; yb = 760; y = 545 + (yb - 97 - 545) * u
    cr.save(); cr.translate(x0, y); cr.scale(s, -s * (c if abs(c) > .04 else .04)); cr.translate(-CUTS, -20); ship(cr, s, 'stern', 1, name=False, lw=2.4)
    a = on(t, s1) * (1 - on(t, s2 - .1, .3))
    if a > 0: cr.set_source_rgba(*MUST, .85 * a); cr.rectangle(610, 41, 102, 9); cr.fill(); cr.set_source_rgba(*INK, a); cr.set_line_width(.5); cr.rectangle(610, 41, 102, 9); cr.stroke()
    cr.restore(); bed(cr, yb, mix(MUD, MUDL, .35), 1, 4, 12); b = on(t, s3)
    put(cr, 'The galley and the mess room', 90, 220, 64, HEAD, INK, a)
    if a > 0: cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.move_to(860, 244); cr.line_to(1010, 400); cr.stroke()
    if b > 0: cr.set_source_rgba(*MUST, .85 * b); cr.rectangle(x0 + (661 - CUTS) * s - 320, yb + 20, 640, 62); cr.fill(); put(cr, 'The galley and the mess room', x0 + (661 - CUTS) * s, yb + 64, 40, HEAD, INK, b, 'c'); put(cr, 'in the mud', x0 + (661 - CUTS) * s, yb + 150, 58, HEAD, WHITE, b, 'c')
    for k, l, x, y1, tx, ty in (('s4', 'Rudder', 1556, 556, 1700, 400), ('s5', 'Propeller', 1492, 574, 1290, 380)):
        e = on(t, fl(kv, k, 1e9)); e > 0 and (cr.set_source_rgba(*INK, e), cr.set_line_width(4), cr.move_to(tx, ty + 16), cr.line_to(x, y1), cr.stroke(), put(cr, l, tx, ty, 56, HEAD, INK, e, 'c'))
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours. Simplified'), on(t, .2))


def missing_list(cr, t, d, kv):
    """What the robot didn't find in 1976. s1..s4; back = the bell was there after all."""
    page(cr, PAPER); put(cr, kv.get('top', 'Also missing in 1976'), 150, 220, 120, HEAD, INK, on(t, .1)); stripes(cr, 150, 262, 1620, 8)
    for i, l in enumerate(('The middle of the ship', 'The crane for the hatch covers', 'The spare propeller blade', 'The antennas on the pilothouse', 'The ship’s bell')):
        s_ = fl(kv, f's{i}', 1e9 if i else .5); a = on(t, s_); y = 392 + i * 128; bk = fl(kv, 'back', 1e9) if i == 4 else 1e9; k = on(t, bk + .3)
        if a <= 0: continue
        cr.set_source_rgba(*INK, a); cr.set_line_width(5); cr.rectangle(154, y - 50, 56, 56); cr.stroke(); put(cr, l, 256, y, 68, SEMI, INK, a); put(cr, 'not found' if i else 'called missing', 1764, y, 54, ITAL, RUST, on(t, s_ + .5) * (1 - on(t, bk, .25)), 'r')
        if k > 0: cr.set_source_rgba(*TEAL, k); cr.set_line_width(12); poly(cr, [(162, y - 26), (180, y - 4), (224, y - 64)], False); cr.stroke(); put(cr, 'still there', 1764, y, 60, HEAD, TEAL, k, 'r')
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Our list, after the two reports'), on(t, .2))


SHOTS.update(map=map_, atlas=atlas, end=end, tags=tags, covers=covers, roll=roll, missing=missing_list)


# ---------------------------------------------------------------- putting it together
def render_spec(desc, key):
    kind, kv = spec(desc); kv['_kind'] = kind; fn = SHOTS[kind]

    def go(cr, t, d): cr.new_path(); fn(cr, t, d, kv)
    return go


def _find(words_, p, k0=0, n=1):
    p = p.split(); c = 0
    for k in range(k0, len(words_) - len(p) + 1):
        if words_[k:k + len(p)] == p:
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
    words_ = al[str(shot['sec'])]['words']; k0 = shot.get('word', 0)

    def f(m):
        try: k = _find(words_, m[1].replace('_', ' '), k0, int(m[2] or 1))
        except KeyError: raise KeyError((shot.get('gid'), m[0]))
        return '%.2f' % max(.05, _when(tl, al, shot['sec'], k) - shot['T'] + float(m[3] or 0))
    return re.sub(r"~([a-z']+(?:_[a-z']+)*)(?:#(\d))?([+-][\d.]+)?", f, desc)


_DESC = {}


def fx(g):
    """Quiet sounds for a shot: [(seconds, kind)], from the same word-synced spec as the picture."""
    kind, kv = spec(_DESC[g['gid']]); d = g['dur_final']; ev = []; at = lambda *K: [float(kv[k]) for k in K if kv.get(k)]
    if kind == 'card': ev += [(.05, 'paper'), (.50, 'paper')]
    if kind == 'film': ev.append((0.0, 'projector:%.2f' % d))
    if kind in ('file', 'report', 'fig', 'plate', 'atlas'): ev.append((0.0, 'paper'))
    if kind in ('file', 'report'): ev += [(float(h.partition('@')[2] or .8), 'pencil') for h in kv.get('hl', '').split('|') if h]
    if kind == 'sketch' and fl(kv, 'd1', 1.7) > 0: n = max(1, int((fl(kv, 'd1', 1.7) - fl(kv, 'd0', .15)) / .62)); ev += [(fl(kv, 'd0', .15) + i * .62, 'pencil') for i in range(n)]
    if kind == 'measure' and kv.get('go'): a, b = [float(v) for v in kv['go'].split(',')]; ev += [(a + (b - a) * i / 10, 'tick') for i in range(1, 11)]
    if kind == 'measure': ev += [(q, 'knock') for q in at('gap')] + [(q, 'flap') for q in at('bow', 'stern', 'miss')]
    if kind == 'fig' and kv.get('tape'): a, b = [float(v) for v in kv['tape'].partition('@')[2].split('-')]; ev += [(a + (b - a) * i / 8, 'tick') for i in range(1, 9)]
    if kind == 'wreck' and kv.get('look') in ('one', 'two', 'three'): ev += [(.2, 'ping')] + ([(2.6, 'ping')] if d > 5 else [])
    if kind in ('sonar', 'passes'): ev += [(q, 'ping') for q in np.arange(fl(kv, 's1', .5), d - 1, 2.4)]
    if kind == 'rink': ev += [(fl(kv, 's1', 2.2), 'flap'), (fl(kv, 's2', 5.6), 'knock')]
    if kind == 'deck': ev += [(q, 'flap') for q in at('l', 'f', 'b', 'm')]
    if kind == 'steel': ev += [(fl(kv, 's1', 2), 'knock'), (fl(kv, 's3', 8), 'knock')]
    if kind == 'nums': ev += [(q, 'flap') for q in at('s1', 's2', 's3')]
    if kind == 'ways': ev += [(float(q.split('@')[1]), 'flap') for q in kv.get('on', '').split('|') if q]
    if kind == 'circle': ev += [(q, 'pencil') for q in at('s1', 's2', 's3', 's4', 's5')]
    if kv.get('ring') and '@' in kv['ring']: ev.append((float(kv['ring'].partition('@')[2]), 'pencil'))
    return [(t, k) for t, k in ev if 0 <= t < d - .05]


def _build():
    a = os.path.join(V19, 'voice', 'word-timings.json'); p = os.path.join(os.environ.get('BUILD_DIR', os.path.join(V19, 'build')), 'timeline.json')
    if not (os.path.exists(a) and os.path.exists(p)): return
    al, tl = json.load(open(a)), json.load(open(p))
    for s in tl['shots']:
        if s.get('kind') == 'G': d = sync(s['desc'], s, tl, al); _DESC[s['gid']] = d; G[s['gid']] = render_spec(d, s['gid'])


_build()
