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


def mark(cr, P, boxes, t):
    """Yellow marker: x0,y0,x1,y1@time | ... in page fractions."""
    for b in [q for q in boxes.split('|') if q]:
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
    P = camera(cr, scan(int(kv['p'])), t, d, kv, TEAL); mark(cr, P, kv.get('hl', ''), t); printed(cr)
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


def sketch(cr, t, d, kv):
    """One small pen drawing, large, drawn again on the page. p, box (page fractions); w; big, sub = words; al = where the drawing is."""
    page(cr, hexc(kv['bg']) if kv.get('bg') else PAPER); w = fl(kv, 'w', 1000); al = kv.get('al', 'c'); x = {'l': 110, 'c': (W - w) / 2, 'r': W - 110 - w}[al]; b = bx(kv); f = seg(t, fl(kv, 'd0', .15), fl(kv, 'd1', 1.7)); z = 1 + .035 * (t / max(d, .1))
    I = pen(kv['p'], b)[0]; h = w * I.shape[0] / I.shape[1]; y = fl(kv, 'y', (H - 90 - h) / 2 + 10); cr.save(); cr.translate(x + w / 2, y + h / 2); cr.scale(z, z); cr.translate(-x - w / 2, -y - h / 2)
    if kv.get('card', '1') == '1': cr.set_source_rgba(*INK, .16); cr.rectangle(x - 26, y - 20, w + 70, h + 64); cr.fill(); cr.set_source_rgba(*WHITE, 1); cr.rectangle(x - 40, y - 34, w + 80, h + 68); cr.fill()
    inked(cr, kv['p'], b, x, y, w, f); cr.restore(); tx = {'l': x + w + 90, 'r': 110, 'c': 110}[al]; wd = W - w - 330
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
    '06': [('bg', mix(MUDL, SEA_, .55)), ('circle', mix(MUD, MUDL, .45), (820, 466, 246)),
           (HULL, [(405, 446), (412, 424), (440, 400), (480, 381), (600, 348), (706, 317), (722, 352), (731, 406), (650, 431), (540, 460), (460, 473), (420, 465)]),
           (mix(HULL, ORANGE, .15), [(748, 600), (960, 745), (985, 780), (1004, 836), (960, 839), (918, 828), (880, 805), (700, 680)]), (mix(WHITE, HULL, .1), [(940, 748), (962, 762), (986, 800), (978, 822), (945, 826), (912, 808)])],
}


ERASE = {'07': [(60, 500, 118, 640)], '11': [(100, 660, 162, 730)], '10': [(60, 760, 140, 930)], '06': [(100, 640, 240, 800)]}                     # the page numbers printed beside them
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
        poly(cr, e[1]); cr.set_source_rgb(*e[0]); cr.fill()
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
    n = kv.get('num', 'go'); a = on(t, .1, .3); font(cr, HEAD, 230); nx = 110 + 3 * max(tw(cr, q) for q in '0123456789') + 10
    if n == 'go': put(cr, f'{int(round(ft))}', 110, 330, 230, HEAD, INK, a); put(cr, 'feet', nx, 330, 110, SEMI, INK, a)
    if n == 'gap': v = 729 - 200 * ease(q); put(cr, f'{int(round(v))}', 110, 330, 230, HEAD, RUST if q > 0 else INK, 1); put(cr, kv.get('unit', 'feet found'), nx, 330, 110, SEMI, INK, 1)
    if n not in ('go', 'gap', 'no'): para(cr, n, 110, 250, fl(kv, 'ns', 120), 1650, HEAD, INK, a, 1.05)
    by = ty + 70
    for k, a0, a1, lab in (('bow', 0, CUTB, '276 feet'), ('stern', CUTS, 729, '253 feet'), ('miss', CUTB, CUTS, kv.get('misslab', '200 missing'))):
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
    b = on(t, .5) * (1 - w) * (1 - u); bracket(cr, P(0, 0)[0], P(200, 0)[0], P(0, 0)[1] - 26, 1, '200 feet', 84, b, INK); put(cr, 'An ice hockey rink', P(100, 85)[0], P(100, 85)[1] + 84, 56, SEMI, INK, b * (1 - a1), 'c'); put(cr, 'The missing part of the ship', P(100, 85)[0], P(100, 85)[1] + 84, 56, SEMI, RUST, b * a1, 'c')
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
    ship_top(cr, X, Y, s, 3, C); stripes(cr, 110, 96, 729 * s, 9)
    for i, c in enumerate(HATCH): put(cr, str(i + 1), X(c), Y(37.5) + 46, 30 if i != 10 else 30 + 12 * l, BOLD, INK, .85 if i != 10 else 1, 'c')
    if l > 0: r = 1 + .03 * math.sin(t * 3); cr.set_source_rgba(*RUST, l); cr.set_line_width(7); cr.save(); cr.translate(X(HATCH[10]), Y(0)); cr.scale(24 * r, 84 * r); cr.new_path(); cr.arc(0, 0, 1, 0, 6.2832); cr.restore(); cr.stroke(); put(cr, 'Number 11', X(HATCH[10]), 380, 92, HEAD, INK, l, 'c')
    bracket(cr, X(HATCH[0] - 9), X(HATCH[9] + 9), Y(37.5) + 72, s, '10 in front', 72, f, INK, up=False); bracket(cr, X(HATCH[11] - 9), X(HATCH[20] + 9), Y(37.5) + 72, s, '10 behind', 72, b, INK, up=False)
    if m > 0: put(cr, kv.get('mlab', 'The middle one'), X(HATCH[10]), Y(37.5) + 270, 84, HEAD, RUST, m, 'c')
    if kv.get('top'): put(cr, kv['top'], 110, 250, 104, HEAD, INK, on(t, .1) * (1 - l))
    printed(cr); tag(cr, 'DRAWING', kv.get('line', 'Ours, after the plan in the 1977 report'), on(t, .2))


SHOTS = dict(deck=deck, pic=pic, plate=plate, film=film, file=file_, sketch=sketch, fig=fig, measure=measure, rink=rink, card=card, quote=quote)
