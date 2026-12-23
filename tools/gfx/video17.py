"""Video 17 graphics: "the open file".

What the Coast Guard Found on the Edmund Fitzgerald 10 Days Before She Sank. Real pages of the Coast Guard's own file
(National Archives, NAID 580061499) lie on a reading table and the camera moves over them; our marks are always orange,
so nobody can take them for marks on the page; a clean reading line repeats hard handwriting in type. One drawing of the
ship returns through the film and collects a mark for every find.
  page      one real page: camera a > b, highlights (hl), a reading line (read)
  desk      several pages on the table, dropped in one after another
  ship      our deck plan, 21 hatches, bow to the left; marks collect
  side      our side view: load line, tanks, knocks
  ill / photo   the owner's Flow pictures (ILLUSTRATION) and real photographs (PHOTO)
  quote, clamps, weigh, hatch, form, knocks, shoal, lakemap, twoend, end    our diagrams (DRAWING)
Names of people on the pages are blurred. Every frame carries a tag: FILE, REPORT, DRAWING, PHOTO or ILLUSTRATION.
Spec: "kind; key=value; ...".
"""
import os, json, math, functools
import numpy as np
import cairo
import cv2
from PIL import Image

cv2.setNumThreads(1)
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V17 = os.path.join(ROOT, 'video-17')
PAGES = os.path.join(V17, 'pages')
W, H, FPS = 1920, 1080, 30
G = {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


TABLE = hexc('#2B2A28'); TABLE2 = hexc('#4A4540'); INK = hexc('#F4EFE6'); INK2 = hexc('#C2BAAC'); INK3 = hexc('#8C8478')
PAPER = hexc('#F3EEE2'); PAPER2 = hexc('#E6DFCF'); PEN = hexc('#1F2A33'); PEN2 = hexc('#5A6670'); MARK = hexc('#EE7A1B')
WATER = hexc('#3E7C93'); STEEL = hexc('#8E3B2C'); DARK = hexc('#171614')
SANS, DISP, MONO = 'Inter', 'Inter Display', 'JetBrains Mono'


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a))) if b > a else float(t >= a)


def spec(desc):
    parts = [p.strip() for p in desc.split(';')]
    kv = {}
    for p in parts[1:]:
        if '=' in p:
            k, v = p.split('=', 1); kv[k.strip()] = v.strip()
    return parts[0], kv


def fl(kv, k, d):
    return float(kv.get(k, d))


# ---------------------------------------------------------------- text
def font(cr, fam, size, bold=False, it=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_ITALIC if it else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def tw(cr, s, ls=0):
    return sum(cr.text_extents(ch).x_advance for ch in s) + ls * max(0, len(s) - 1) if ls else cr.text_extents(s).x_advance


def text(cr, s, x, y, ls=0):
    if not ls:
        cr.move_to(x, y); cr.show_text(s); return
    for ch in s:
        cr.move_to(x, y); cr.show_text(ch); x += cr.text_extents(ch).x_advance + ls


def ctext(cr, s, cx, y, ls=0): text(cr, s, cx - tw(cr, s, ls) / 2, y, ls)
def rtext(cr, s, rx, y, ls=0): text(cr, s, rx - tw(cr, s, ls), y, ls)


def wrap(cr, s, width):
    out, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if tw(cr, t) > width and line: out.append(line); line = w
        else: line = t
    if line: out.append(line)
    return out


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); cr.close_path()


def surf_from_rgb(a):
    a = np.ascontiguousarray(a)
    bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)])
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, a.shape[1], a.shape[0], a.shape[1] * 4)


# ---------------------------------------------------------------- the table
@functools.lru_cache(None)
def table_tex():
    """A dark, slightly warm cloth table, lit from the upper left. Twice the frame, so the camera can move over it."""
    rng = np.random.default_rng(17); h, w = 1620, 2880
    n = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.9)
    n += 1.6 * cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 26) * 9
    n = n / n.std()
    base = np.array(TABLE, np.float32) * 255 * 0.55 + np.array(TABLE2, np.float32) * 255 * 0.45
    return np.clip(base[None, None, :] + n[:, :, None] * 2.0, 0, 255).astype(np.uint8)


@functools.lru_cache(None)
def light():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - 760) / 1500) ** 2 + ((y - 380) / 1000) ** 2)
    return np.clip(1.16 - 0.52 * r ** 1.6, 0.42, 1.16)[:, :, None]


@functools.lru_cache(None)
def lit3(k):
    return cv2.merge([(0.90 + 0.10 * light() if k == 'page' else light())[:, :, 0].astype(np.float32)] * 3)


@functools.lru_cache(maxsize=24)
def page_levels(name):
    """The page at 2x (sharpened), 1x, 1/2 and 1/4 size, each with a soft transparent rim, for a shimmer-free zoom."""
    p = os.path.join(PAGES, name + '.jpg')
    im = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    big = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    big = np.clip(cv2.addWeighted(big, 1.45, cv2.GaussianBlur(big, (0, 0), 2.2), -0.45, 0), 0, 255).astype(np.uint8)
    lv = [big]
    for _ in range(3): lv.append(cv2.resize(lv[-1], None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
    out = []
    for L in lv:
        a = np.full(L.shape[:2], 255, np.uint8); L = cv2.copyMakeBorder(L, 3, 3, 3, 3, cv2.BORDER_REPLICATE); a = cv2.copyMakeBorder(a, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=0)
        out.append((L, a))
    return im.shape[1], im.shape[0], out


def draw_page(fr, name, cx, cy, wpx, rot, a=1.0, sh=1.0):
    """Paste a page centred at (cx, cy) in the frame, wpx wide, turned by rot degrees, with a soft shadow. Returns page->frame."""
    pw, ph, lv = page_levels(name); s = wpx / pw
    c, n = math.cos(math.radians(rot)) * s, math.sin(math.radians(rot)) * s
    M = np.array([[c, -n, cx - c * pw / 2 + n * ph / 2], [n, c, cy - n * pw / 2 - c * ph / 2]], np.float64)
    if a <= 0: return M
    q = np.array([[0, 0], [pw, 0], [pw, ph], [0, ph]], np.float64) @ M[:, :2].T + M[:, 2]; off = 0.012 * wpx * sh + 5; pad = int(off + 0.04 * wpx + 24)
    x0, y0 = max(0, int(q[:, 0].min()) - pad), max(0, int(q[:, 1].min()) - pad); x1, y1 = min(W, int(q[:, 0].max()) + pad), min(H, int(q[:, 1].max()) + pad)
    if x1 <= x0 or y1 <= y0: return M
    x0 -= x0 % 4; y0 -= y0 % 4; w, h = x1 - x0, y1 - y0; R = fr[y0:y1, x0:x1]; O = np.array([x0, y0], np.float64)      # work only where the page is
    x = math.log2(max(1e-6, 2 / s)) if s < 2 else 0; x = min(3, max(0, x)); k = int(x); f = x - k
    k2 = min(3, k + 1); parts = [(k, 1 - f)] + ([(k2, f)] if f > 0.06 and k2 != k else [])
    if len(parts) == 1: parts = [(k if f <= 0.5 else k2, 1.0)] if f <= 0.06 or k2 == k else parts
    if f > 0.94 and k2 != k: parts = [(k2, 1.0)]
    P, A8 = [], []
    for kk, wt in parts:
        L, A = lv[kk]; sc = 2 / 2 ** kk; T = np.array([[1 / sc, 0, -3 / sc], [0, 1 / sc, -3 / sc], [0, 0, 1]]); MM = (np.vstack([M, [0, 0, 1]]) @ T)[:2]; MM[:, 2] -= O
        P.append(cv2.warpAffine(L, MM, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)); A8.append(cv2.warpAffine(A, MM, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0))
    acc = P[0] if len(P) == 1 else cv2.addWeighted(P[0], parts[0][1], P[1], parts[1][1], 0); al = A8[0] if len(P) == 1 else cv2.addWeighted(A8[0], parts[0][1], A8[1], parts[1][1], 0)
    if a >= 1 and cv2.minMaxLoc(al)[0] >= 254: R[...] = acc; return M                                 # the page fills this part of the frame
    if sh > 0:
        m = np.zeros((h // 4 + 1, w // 4 + 1), np.float32); cv2.fillPoly(m, [np.round((q - O + [off * 0.7, off]) / 4 * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
        m = cv2.GaussianBlur(m, (0, 0), max(1.5, 0.010 * wpx / 4 + 1.5)); m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
        cv2.multiply(R, cv2.merge([1 - 0.62 * a * m] * 3), dst=R)
    al3 = cv2.merge([cv2.multiply(al, a / 255, dtype=cv2.CV_32F)] * 3); cv2.multiply(R, 1 - al3, dst=R); cv2.add(R, cv2.multiply(acc, al3, dtype=cv2.CV_32F), dst=R)
    return M


def table(dx=0.0, dy=0.0, z=1.0):
    T = table_tex(); th, tw_ = T.shape[:2]
    M = np.array([[z, 0, W / 2 - z * tw_ / 2 + dx], [0, z, H / 2 - z * th / 2 + dy]], np.float64)
    return cv2.warpAffine(T, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


def put(cr, fr, lit=True):
    u = cv2.multiply(fr, lit3('page' if lit == 'page' else 'table'), dtype=cv2.CV_8U) if lit else cv2.convertScaleAbs(np.maximum(fr, 0))
    b = cv2.cvtColor(u, cv2.COLOR_RGB2BGRA); cr.set_source_surface(cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, W, H, W * 4), 0, 0); cr.paint()


def tag(cr, kind, line, a=1.0):
    if a <= 0 or not kind: return
    x, y = 56, H - 52
    font(cr, MONO, 17, True); kw = tw(cr, kind, 1.5); font(cr, SANS, 17); lw = tw(cr, line, 0.3) if line else 0
    cr.set_source_rgba(*DARK, 0.80 * a); rrect(cr, x - 14, y - 26, kw + lw + (58 if line else 36), 40, 6); cr.fill()
    cr.set_source_rgba(*(MARK if kind in ('DRAWING', 'ILLUSTRATION') else INK), a); font(cr, MONO, 17, True); text(cr, kind, x + 4, y + 1, 1.5)
    if line: cr.set_source_rgba(*INK2, a); font(cr, SANS, 17); text(cr, line, x + kw + 26, y + 1, 0.3)


def reading(cr, s, a, who='IT READS', size=44, y=None, width=1500):
    """The reading line: the page's own words, in type, on a paper strip."""
    if a <= 0: return
    font(cr, DISP, size, True); ln = wrap(cr, s, width); lh = size * 1.24
    h = len(ln) * lh + 76; w = max(tw(cr, x) for x in ln) + 100; w = max(w, 420)
    x = (W - w) / 2; y = (H - 120 - h) if y is None else y; y += (1 - a) * 18
    cr.set_source_rgba(0, 0, 0, 0.45 * a); rrect(cr, x + 5, y + 9, w, h, 5); cr.fill()
    cr.set_source_rgba(*PAPER, a); rrect(cr, x, y, w, h, 5); cr.fill()
    cr.set_source_rgba(*MARK, a); cr.rectangle(x, y, 9, h); cr.fill()
    font(cr, MONO, 17, True); cr.set_source_rgba(*PEN2, a); text(cr, who, x + 50, y + 38, 2)
    font(cr, DISP, size, True); cr.set_source_rgba(*PEN, a)
    for i, l in enumerate(ln): text(cr, l, x + 50, y + 46 + (i + 0.80) * lh)


@functools.lru_cache(None)
def boxes():
    p = os.path.join(PAGES, 'boxes.json'); return json.load(open(p)) if os.path.exists(p) else {}


def expand(items):
    out = []
    for it in items:
        if not it.startswith('key:'): out.append(it); continue
        k, _, t0 = it[4:].partition('@'); t0 = float(t0 or 0.6)
        for i, b in enumerate(boxes()[k]): out.append('box:%.3f,%.3f,%.3f,%.3f@%.2f' % (*b, t0 + 0.55 * i))
    return out


def wob(k): return 1.6 * math.sin(k * 2.1) + 1.1 * math.sin(k * 5.3 + 1)


def draw_hl(cr, M, pw, ph, items, t):
    """Our marks on a page, always orange. box | under | circle | arrow, page fractions, drawn from time T."""
    items = expand(items)
    P = lambda x, y: (M[0, 0] * x * pw + M[0, 1] * y * ph + M[0, 2], M[1, 0] * x * pw + M[1, 1] * y * ph + M[1, 2])
    for it in items:
        k, rest = it.split(':', 1); xy, _, t0 = rest.partition('@'); t0 = float(t0 or 0.6); v = [float(q) for q in xy.split(',')]
        f = ease(seg(t, t0, t0 + 0.8))
        if f <= 0: continue
        cr.set_source_rgba(*MARK, 0.95); cr.set_line_width(7); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        if k == 'under':
            x0, y0 = P(v[0], v[1]); x1, y1 = P(v[2], v[1] if len(v) < 4 else v[3]); n = 24; cr.move_to(x0, y0)
            for i in range(1, int(n * f) + 1): u = i / n; cr.line_to(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + wob(i))
            cr.stroke()
        elif k == 'circle':
            x0, y0 = P(v[0], v[1]); x1, y1 = P(v[2], v[3]); cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, abs(x1 - x0) / 2, abs(y1 - y0) / 2; n = 64
            for i in range(int(n * 1.04 * f) + 1):
                u = -2.2 + 2 * math.pi * i / n; r = 1 + 0.02 * math.sin(3 * u) + 0.0016 * i * 0.4
                (cr.line_to if i else cr.move_to)(cx + rx * r * math.cos(u), cy + ry * r * math.sin(u))
            cr.stroke()
        elif k == 'box':
            x0, y0 = P(v[0], v[1]); x1, y1 = P(v[2], v[3])
            cr.set_source_rgba(*MARK, 0.20 * f); cr.rectangle(x0, y0, (x1 - x0) * f, y1 - y0); cr.fill()
            cr.set_source_rgba(*MARK, 0.95 * f); cr.set_line_width(4); cr.move_to(x0, y1); cr.line_to(x0 + (x1 - x0) * f, y1); cr.stroke()
        elif k == 'arrow':
            x0, y0 = P(v[0], v[1]); x1, y1 = P(v[2], v[3]); xe, ye = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f; an = math.atan2(y1 - y0, x1 - x0)
            cr.move_to(x0, y0); cr.line_to(xe, ye); cr.stroke()
            if f > 0.6:
                for da in (2.6, -2.6): cr.move_to(xe, ye); cr.line_to(xe + 30 * math.cos(an + da), ye + 30 * math.sin(an + da)); cr.stroke()


def cam(kv, t, d):
    a = [float(x) for x in kv.get('a', '0.5,0.5,2.4').split(',')]; b = [float(x) for x in kv.get('b', kv.get('a', '0.5,0.5,2.25')).split(',')]
    t0, t1 = fl(kv, 'm0', 0.0), fl(kv, 'm1', d)
    f = seg(t, t0, t1); f = ease(f) * 0.7 + f * 0.3
    w = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * f)
    # keep the pan in step with the zoom, so the target never slides
    g = (a[2] - w) / (a[2] - b[2]) if abs(a[2] - b[2]) > 1e-3 else f
    return a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g, w


def page(cr, t, d, kv):
    n = kv['p']; cx, cy, w = cam(kv, t, d); pw, ph, _ = page_levels(n); wpx = W / w; r = fl(kv, 'r', -0.6)
    fr = table((0.5 - cx) * wpx, (0.5 - cy) * wpx * ph / pw, max(1.0, 1.0 + 0.10 * (2.4 - w)))
    rr = math.radians(r); ox, oy = (0.5 - cx) * wpx, (0.5 - cy) * wpx * ph / pw
    M = draw_page(fr, n, W / 2 + ox * math.cos(rr) - oy * math.sin(rr), H / 2 + fl(kv, 'dy', 0) + ox * math.sin(rr) + oy * math.cos(rr), wpx, r)
    put(cr, fr, True if w > 1.5 else 'page')
    if kv.get('hl'): draw_hl(cr, M, pw, ph, kv['hl'].split('|'), t)
    if kv.get('read'): reading(cr, kv['read'], ease(seg(t, fl(kv, 'rat', 0.8), fl(kv, 'rat', 0.8) + 0.5)), kv.get('who', 'IT READS'), int(kv.get('rs', 44)), fl(kv, 'ry', 0) or None)
    over(cr, t, d, kv)
    stamp(cr, t, kv)
    tag(cr, kv.get('kind', 'FILE'), kv.get('line', ''), ease(seg(t, 0.2, 0.7)))


def desk(cr, t, d, kv):
    """items = page,x,y,width,rot,time | ...   x, y, width in frame widths; pages drop in at their times."""
    z = 1.0 + fl(kv, 'push', 0.035) * (t / max(d, 0.1)); fr = table(0, 0, z)
    Ms = {}
    for it in kv['items'].split('|'):
        n, x, y, w, r, t0 = it.split(','); x, y, w, r, t0 = [float(v) for v in (x, y, w, r, t0)]
        f = seg(t, t0, t0 + 0.45); e = 1 - (1 - f) ** 3
        if f <= 0: continue
        cx = W / 2 + (x - 0.5) * W * z; cy = H / 2 + (y - 0.28125) * W * z - (1 - e) * 60
        Ms[n] = (draw_page(fr, n, cx, cy, w * W * z * (1 + 0.06 * (1 - e)), r + (1 - e) * 3, min(1, f * 2.5), 1 + 2 * (1 - e)))
    put(cr, fr, True)
    for h in [x for x in kv.get('hl', '').split('|') if x]:
        n, rest = h.split('/', 1)
        if n in Ms: pw, ph, _ = page_levels(n); draw_hl(cr, Ms[n], pw, ph, [rest], t)
    if kv.get('read'): reading(cr, kv['read'], ease(seg(t, fl(kv, 'rat', 0.8), fl(kv, 'rat', 0.8) + 0.5)), kv.get('who', 'IT READS'), int(kv.get('rs', 44)), fl(kv, 'ry', 0) or None)
    over(cr, t, d, kv)
    tag(cr, kv.get('kind', 'FILE'), kv.get('line', ''), ease(seg(t, 0.2, 0.7)))


# ---------------------------------------------------------------- pictures
_IMG = {}
def load(path):
    if path not in _IMG: _IMG[path] = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB)
    return _IMG[path]


def kenburns(cr, im, t, d, z0, z1, fx, fy, k=1.0):
    f = ease(t / d) * 0.5 + (t / d) * 0.5 if d > 0 else 0; z = z0 + (z1 - z0) * f; ih, iw = im.shape[:2]; s = max(W / iw, H / ih) * z
    cw, ch = W / s, H / s; cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    M = np.array([[s, 0, -(cx - cw / 2) * s], [0, s, -(cy - ch / 2) * s]], np.float64)
    fr = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 0.6 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if k != 1: fr = np.clip(fr.astype(np.float32) * k, 0, 255).astype(np.uint8)
    cr.set_source_surface(surf_from_rgb(fr), 0, 0); cr.paint(); return (cx - cw / 2, cy - ch / 2, s)


def pic(cr, t, d, kv):
    if not os.path.exists(os.path.join(ROOT, kv['file'])):   # a Flow picture that has not arrived yet
        cr.set_source_rgb(0.30, 0.33, 0.36); cr.paint(); font(cr, DISP, 90, True); cr.set_source_rgba(1, 1, 1, 0.8); ctext(cr, 'FLOW IMAGE ' + kv['file'].split('/')[-1][:3], W / 2, H / 2); over(cr, t, d, kv); return
    im = load(os.path.join(ROOT, kv['file'])); z0, z1 = [float(v) for v in kv.get('z', '1.02>1.10').split('>')]
    if kv.get('yr') or kv.get('hit'): u = t - fl(kv, 'hit', 0.4); sh = 15 * math.exp(-6.5 * u) * math.sin(48 * u) if u > 0 else 0; cr.save(); cr.translate(W / 2 + sh, H / 2 + 0.4 * sh); cr.scale(1.025, 1.025); cr.translate(-W / 2, -H / 2)
    kenburns(cr, im, t, d, z0, z1, fl(kv, 'fx', 0.5), fl(kv, 'fy', 0.5), fl(kv, 'k', 1.0))
    if kv.get('yr') or kv.get('hit'): cr.restore()
    stamp(cr, t, kv)
    if kv.get('read'): reading(cr, kv['read'], ease(seg(t, fl(kv, 'rat', 0.8), fl(kv, 'rat', 0.8) + 0.5)), kv.get('who', ''), int(kv.get('rs', 44)))
    over(cr, t, d, kv); tag(cr, kv.get('kind', 'ILLUSTRATION'), kv.get('line', ''), ease(seg(t, 0.2, 0.7)))


def counter(cr, n, hit, t, light=False):
    """Eleven small bars, top right: how many knocks so far."""
    x0, y0 = W - 92 - 11 * 34 + 12, 78; a = ease(seg(t, 0.0, 0.25)); font(cr, SANS, 30, True); s_ = '%d of 11' % n
    if not light: cr.set_source_rgba(*DARK, 0.80 * a); rrect(cr, x0 - 34, 44, W - 92 - x0 + 56, 118, 8); cr.fill()
    for i in range(11):
        on = i < n - 1 or (i == n - 1 and t >= hit); cr.set_source_rgba(*(MARK if on else (PEN2 if light else INK2)), (1 if on else 0.35) * a); g = 7 * math.exp(-6 * (t - hit)) if (i == n - 1 and t >= hit) else 0; cr.rectangle(x0 + i * 34 - g / 2, y0 - g, 22 + g, 16 + 2 * g); cr.fill()
    cr.set_source_rgba(*(PEN if light else INK), a); text(cr, s_, x0, y0 + 60)


def stamp(cr, t, kv):
    """Year, what happened, where, and the running count, over a picture or a page: yr, hit, what, where, n."""
    if not kv.get('yr'): return
    h = fl(kv, 'hit', 0.4); a = 1.0 if kv.get('keep') else ease(seg(t, 0.0, 0.22)); g = cairo.LinearGradient(0, H - 470, 0, H)
    for o, v in ((0, 0), (0.42, 0.55), (0.72, 0.86), (1, 0.93)): g.add_color_stop_rgba(o, *DARK, v * a)
    cr.set_source(g); cr.rectangle(0, H - 470, W, 470); cr.fill(); big_(cr, kv['yr'], 86, H - 118, 170, a, INK); font(cr, DISP, 170, True); x = 86 + tw(cr, kv['yr']) + 46
    u = 1.0 if kv.get('keep') else ease(seg(t, h, h + 0.16))
    if u > 0:
        cr.save(); cr.translate(x, H - 172); k = 1.22 - 0.22 * u; cr.scale(k, k); big_(cr, kv['what'], 0, 0, 74, u, MARK); cr.restore()
        if kv.get('where'): lab(cr, kv['where'], x + 2, H - 122, 34, u, True, INK2)
    counter(cr, int(kv.get('n', 1)), -9 if kv.get('keep') else h, t)


# ---------------------------------------------------------------- overlays
def over(cr, t, d, kv):
    if kv.get('big'):
        a = ease(seg(t, fl(kv, 'at', 0.5), fl(kv, 'at', 0.5) + 0.5)); lines = kv['big'].split('|'); bs = int(kv.get('bs', 96)); y0 = fl(kv, 'by', H / 2 - (len(lines) - 1) * bs * 0.56 + bs * 0.33)
        g = cairo.LinearGradient(0, y0 - bs * 1.8, 0, y0 + bs * (1.2 * len(lines) + 0.6)); c = DARK
        for o, v in ((0, 0), (0.25, 0.74 * a), (0.8, 0.74 * a), (1, 0)): g.add_color_stop_rgba(o, *c, v)
        cr.set_source(g); cr.rectangle(0, y0 - bs * 1.8, W, bs * (1.2 * len(lines) + 2.4)); cr.fill()
        font(cr, DISP, bs, True); cr.set_source_rgba(*INK, a)
        for i, l in enumerate(lines): ctext(cr, l, W / 2, y0 + i * bs * 1.12)
        if kv.get('sub'): font(cr, SANS, 28, True); cr.set_source_rgba(*INK2, a); ctext(cr, kv['sub'], W / 2, y0 + (len(lines) - 1) * bs * 1.12 + 62)
    if kv.get('note'):
        a = ease(seg(t, fl(kv, 'nat', 0.4), fl(kv, 'nat', 0.4) + 0.4)); font(cr, SANS, 27, True); w = tw(cr, kv['note'])
        ny = fl(kv, 'ny', 52); cr.set_source_rgba(*DARK, 0.88 * a); rrect(cr, 92 if ny > 200 else 56, ny, w + 60, 62, 6); cr.fill(); cr.set_source_rgba(*MARK, a); cr.rectangle(92 if ny > 200 else 56, ny, 8, 62); cr.fill()
        cr.set_source_rgba(*INK, a); text(cr, kv['note'], 124 if ny > 200 else 88, ny + 41)


# ---------------------------------------------------------------- the ship, from above (our drawing, after the official plan)
FT0, FTL = 0.0, 729.0
HATCH = [98 + 24 * i for i in range(21)]           # centre of hatch i+1, feet from the bow (24 ft apart)


def sheet(cr, x, y, w, h, a=1.0):
    cr.set_source_rgba(0, 0, 0, 0.18 * a)
    for i in range(8): rrect(cr, x - i + 6, y - i + 10, w + 2 * i, h + 2 * i, 4 + i); cr.set_source_rgba(0, 0, 0, 0.055 * a); cr.fill()
    cr.set_source_rgba(*PAPER, a); rrect(cr, x, y, w, h, 3); cr.fill()
    cr.set_source_rgba(*PAPER2, a); cr.set_line_width(1)
    for gx in np.arange(x + 40, x + w, 40): cr.move_to(gx, y); cr.line_to(gx, y + h)
    for gy in np.arange(y + 40, y + h, 40): cr.move_to(x, gy); cr.line_to(x + w, gy)
    cr.stroke()


def hull_path(cr, X, Y):
    """Deck outline, bow at the left. X(ft from bow), Y(ft from the centre line, + = port = down)."""
    cr.move_to(X(0), Y(0)); cr.curve_to(X(6), Y(-17), X(26), Y(-37.5), X(64), Y(-37.5)); cr.line_to(X(676), Y(-37.5))
    cr.curve_to(X(708), Y(-37.5), X(727), Y(-20), X(729), Y(0)); cr.curve_to(X(727), Y(20), X(708), Y(37.5), X(676), Y(37.5)); cr.line_to(X(64), Y(37.5))
    cr.curve_to(X(26), Y(37.5), X(6), Y(17), X(0), Y(0)); cr.close_path()


def deckplan(cr, X, Y, lw=2.2, num=True, dim_=1.0, only=None):
    cr.set_source_rgba(*hexc('#FBF8F0'), 1); hull_path(cr, X, Y); cr.fill()
    cr.set_source_rgba(*PEN, dim_); cr.set_line_width(lw); hull_path(cr, X, Y); cr.stroke()
    s = X(1) - X(0); cr.set_line_width(lw * 0.7)
    # forward house, after house, funnel
    for x0, x1, b in ((14, 62, 24), (20, 48, 15)):
        cr.move_to(X(x0 + 8), Y(-b)); cr.line_to(X(x1), Y(-b)); cr.line_to(X(x1), Y(b)); cr.line_to(X(x0 + 8), Y(b)); cr.curve_to(X(x0), Y(b * 0.5), X(x0), Y(-b * 0.5), X(x0 + 8), Y(-b)); cr.stroke()
    for x0, x1, b in ((612, 704, 27), (630, 690, 17)): cr.rectangle(X(x0), Y(-b), (x1 - x0) * s, 2 * b * s); cr.stroke()
    cr.arc(X(655), Y(0), 7 * s, 0, 2 * math.pi); cr.stroke()
    for i, c in enumerate(HATCH):
        cr.set_source_rgba(*hexc('#D9D2C2'), 1); cr.rectangle(X(c - 5.5), Y(-24), 11 * s, 48 * s); cr.fill()
        cr.set_source_rgba(*PEN, dim_); cr.set_line_width(lw * 0.8); cr.rectangle(X(c - 5.5), Y(-24), 11 * s, 48 * s); cr.stroke()
        if num and (only is None or i + 1 in only):
            font(cr, SANS, max(13, 7.4 * s), True); cr.set_source_rgba(*PEN, dim_); ctext(cr, str(i + 1), X(c), Y(0) + max(13, 7.4 * s) * 0.35)


def sideview(cr, X, K, s, lw=2.2, wl=None, load_ft=27.3, water=True):
    """Side view, bow at the left. K = y of the keel, s = px per foot."""
    U = lambda ft: K - ft * s; D = 39.0; L = 26.0
    def line(*p):
        cr.move_to(X(p[0][0]), U(p[0][1]))
        for q in p[1:]: cr.line_to(X(q[0]), U(q[1]))
    def hull():
        cr.move_to(X(4), U(D + 13)); cr.line_to(X(9), U(3)); cr.curve_to(X(10), U(0), X(14), U(0), X(20), U(0)); cr.line_to(X(690), U(0)); cr.curve_to(X(706), U(2), X(712), U(14), X(722), U(20)); cr.line_to(X(729), U(D + 3)); cr.line_to(X(700), U(D)); cr.line_to(X(88), U(D)); cr.line_to(X(80), U(D + 11)); cr.close_path()
    hull(); cr.set_source_rgba(*hexc('#FBF8F0'), 1); cr.fill()
    if water:
        cr.save(); hull(); cr.clip(); cr.set_source_rgba(*STEEL, 0.13); cr.rectangle(X(0), U(load_ft), X(729) - X(0), load_ft * s); cr.fill(); cr.restore()
    cr.set_source_rgba(*PEN, 1); cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); hull(); cr.stroke(); cr.set_line_width(lw * 0.75)
    line((22, D + 13), (22, D + 23), (70, D + 23), (70, D + 11)); cr.stroke(); line((26, D + 23), (26, D + 32), (52, D + 32), (52, D + 23)); cr.stroke(); line((29, D + 32), (29, D + 41), (47, D + 41), (47, D + 32)); cr.stroke()
    for i in range(5): cr.rectangle(X(30.5 + i * 3.3), U(D + 39), 2.2 * s, 3.4 * s); cr.stroke()
    line((38, D + 41), (38, D + 62)); cr.stroke()
    line((604, D), (604, D + 12), (712, D + 12), (712, D + 1)); cr.stroke(); line((612, D + 12), (612, D + 22), (700, D + 22), (700, D + 12)); cr.stroke()
    line((648, D + 22), (650, D + 46), (664, D + 46), (666, D + 22)); cr.stroke(); line((684, D + 22), (684, D + 52)); cr.stroke()
    for c in HATCH: cr.rectangle(X(c - 5.5), U(D + 2.4), 11 * s, 2.4 * s); cr.stroke()
    if water:
        cr.set_source_rgba(*WATER, 0.9); cr.set_line_width(lw); cr.move_to(X(-30), U(load_ft)); cr.line_to(X(6), U(load_ft)); cr.move_to(X(724), U(load_ft)); cr.line_to(X(760), U(load_ft)); cr.stroke()


MARKS = {'13': (HATCH[12], 24, 'NOTCH'), '15': (HATCH[14], 24, 'GOUGE'), '16': (HATCH[15], 24, 'CRACK'), '21': (HATCH[20] + 5.5, -24, 'CRACK'),
         '14': (HATCH[13], 37.5, 'CRACK, 1970')}


def cross(cr, x, y, r, a, f=1.0):
    cr.set_source_rgba(*MARK, a); cr.set_line_width(max(5, r * 0.28)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    f1, f2 = min(1, f * 2), max(0, f * 2 - 1)
    cr.move_to(x - r, y - r); cr.line_to(x - r + 2 * r * f1, y - r + 2 * r * f1); cr.stroke()
    if f2 > 0: cr.move_to(x + r, y - r); cr.line_to(x + r - 2 * r * f2, y - r + 2 * r * f2); cr.stroke()


def ship(cr, t, d, kv):
    """marks = 13@0.5|15@1.2...  ; za, zb = camera: centre foot, feet across the frame; labels=1. Wide views add the side view."""
    fr = table(); put(cr, fr, True); sheet(cr, 50, 70, W - 100, H - 170)
    za = [float(v) for v in kv.get('za', '364,800').split(',')]; zb = [float(v) for v in kv.get('zb', kv.get('za', '364,800')).split(',')]
    f = ease(seg(t, fl(kv, 'm0', 0.2), fl(kv, 'm1', min(d, 2.4)))); c = za[0] + (zb[0] - za[0]) * f; w = math.exp(math.log(za[1]) + (math.log(zb[1]) - math.log(za[1])) * f)
    s = (W - 100) / w; X = lambda ft: W / 2 + (ft - c) * s; wide = seg(w, 420, 760); Yc = 512 - 152 * ease(wide); Y = lambda ft: Yc + ft * s
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip()
    deckplan(cr, X, Y, 2.2 + min(2.2, 0.5 * (s - 2)))
    sideview(cr, X, 836 + 900 * (1 - ease(wide)), s)
    font(cr, MONO, 19, True); cr.set_source_rgba(*PEN2, 1); text(cr, 'STARBOARD SIDE', 92, 122, 2); rtext(cr, 'SEEN FROM ABOVE', W - 92, 122, 2); text(cr, 'PORT SIDE', 92, (Y(37.5) + 46) if wide > 0.5 else H - 130, 2)
    if wide > 0.6: cr.set_source_rgba(*PEN2, wide); text(cr, 'BOW', 92, Yc + 6, 2)
    many = w > 600
    for m in [x for x in kv.get('marks', '').split('|') if x]:
        k, _, t0 = m.partition('@'); t0 = float(t0 or -9); ft, y0, lab = MARKS[k]; a = ease(seg(t, t0, t0 + 0.25)); r = max(13, 4.6 * s)
        if a <= 0: continue
        cross(cr, X(ft), Y(y0), r, a, ease(seg(t, t0, t0 + 0.45)))
        if kv.get('labels') == '1':
            up = y0 < 0; e = Y(-37.5) - 74 if up else Y(37.5) + 66; e += (66 if (many and k == '15') else 0); b = ease(seg(t, t0 + 0.3, t0 + 0.7))
            cr.set_source_rgba(*MARK, b); cr.set_line_width(3); cr.move_to(X(ft), Y(y0) + (-1 if up else 1) * (r + 8)); cr.line_to(X(ft), e + (42 if up else -34)); cr.stroke()
            font(cr, SANS, 30, True); cr.set_source_rgba(*PEN, b); ctext(cr, lab, X(ft), e); font(cr, SANS, 21); cr.set_source_rgba(*PEN2, b); ctext(cr, 'hatch ' + k, X(ft), e + 29)
    if kv.get('ring'):
        k, _, t0 = kv['ring'].partition('@'); u = ease(seg(t, float(t0 or 0.5), float(t0 or 0.5) + 0.7)); cx = X(HATCH[int(k) - 1])
        if u > 0:
            cr.save(); cr.translate(cx, Yc); cr.scale(11.5 * s, 31 * s); cr.arc(0, 0, 1, -math.pi / 2, -math.pi / 2 + 2 * math.pi * u); cr.restore(); cr.set_source_rgba(*MARK, 1); cr.set_line_width(max(5, 1.3 * s)); cr.stroke()
    cr.restore(); over(cr, t, d, kv)
    tag(cr, 'DRAWING', kv.get('line', 'Ours, after the plan in the 1977 report. Not exact.'), ease(seg(t, 0.2, 0.7)))


# ---------------------------------------------------------------- clamps
def clampicon(cr, x, y, s, state, a=1.0):
    """One hatch clamp seen from the side: base on the coaming, arm, bolt. shut | open | bent"""
    c = PEN if state != 'bent' else MARK; cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.set_source_rgba(*c, a); cr.set_line_width(0.16 * s); cr.move_to(x - 0.10 * s, y + 0.55 * s); cr.line_to(x - 0.10 * s, y); cr.stroke()
    cr.arc(x - 0.10 * s, y, 0.13 * s, 0, 2 * math.pi); cr.fill()
    if state == 'shut': p = [(-0.10, 0), (0.10, -0.42), (0.48, -0.42), (0.48, -0.02)]
    elif state == 'open': p = [(-0.10, 0), (-0.34, -0.42), (-0.62, -0.62), (-0.88, -0.34)]
    else: p = [(-0.10, 0), (0.02, -0.40), (-0.22, -0.66), (0.20, -0.86), (0.05, -1.05)]
    cr.move_to(x + p[0][0] * s, y + p[0][1] * s)
    for q in p[1:]: cr.line_to(x + q[0] * s, y + q[1] * s)
    cr.stroke()


def hatch5(cr, t, d, kv):
    fr = table(); put(cr, fr, True); sheet(cr, 50, 70, W - 100, H - 170)
    font(cr, MONO, 21, True); cr.set_source_rgba(*PEN2, 1); text(cr, 'HATCH 5, ON THE WRECK: SIXTEEN CLAMPS IN A ROW', 110, 146, 2)
    x0, dx, y = 200, (W - 400) / 15, 520
    cr.set_source_rgba(*PEN, 1); cr.rectangle(110, y + 0.55 * 92 - 4, W - 220, 26); cr.fill(); font(cr, SANS, 22); cr.set_source_rgba(*PEN2, 1); text(cr, 'raised steel rim of the hatch', 110, y + 116)
    n2 = nb = 0
    for i in range(16):
        st = 'bent' if i in (0, 7) else 'open'; t0 = fl(kv, 'c0', 0.5) + i * fl(kv, 'cs', 0.16); a = ease(seg(t, t0, t0 + 0.2))
        if a <= 0: continue
        clampicon(cr, x0 + i * dx + 14, y, 92, st, a); font(cr, SANS, 20, True); cr.set_source_rgba(*(MARK if st == 'bent' else PEN2), a); ctext(cr, str(i + 1), x0 + i * dx, y + 162)
        nb += st == 'bent'; n2 += st == 'open'
    a = ease(seg(t, fl(kv, 'r0', 3.6), fl(kv, 'r0', 3.6) + 0.5))
    font(cr, DISP, 58, True); cr.set_source_rgba(*MARK, a); text(cr, '2 bent or broken', 200, 836); b = ease(seg(t, fl(kv, 'r1', 5.0), fl(kv, 'r1', 5.0) + 0.5)); cr.set_source_rgba(*PEN, b); text(cr, '14 undamaged, and open', 900, 836)
    tag(cr, 'DRAWING', 'After the 1978 report, page 12. The clamp shapes are simplified.', ease(seg(t, 0.2, 0.7)))


# ---------------------------------------------------------------- helpers for drawn sheets
def paper(cr, title_=None, sub=None):
    fr = table(); put(cr, fr, True); sheet(cr, 50, 70, W - 100, H - 170)
    if title_: font(cr, MONO, 21, True); cr.set_source_rgba(*PEN2, 1); text(cr, title_, 110, 140, 2)
    if sub: font(cr, SANS, 22); cr.set_source_rgba(*PEN2, 1); text(cr, sub, 110, 174)


def lab(cr, s, x, y, size=28, a=1.0, bold=True, c=None, al='l'):
    font(cr, SANS, size, bold); cr.set_source_rgba(*(c or PEN), a); (text if al == 'l' else ctext if al == 'c' else rtext)(cr, s, x, y)


def big_(cr, s, x, y, size, a=1.0, c=None, al='l'):
    font(cr, DISP, size, True); cr.set_source_rgba(*(c or PEN), a); (text if al == 'l' else ctext if al == 'c' else rtext)(cr, s, x, y)


def waves(cr, x0, x1, y, t, amp=5, lw=4, a=1.0, fill=None):
    cr.new_path(); xs = np.linspace(x0, x1, 90)
    ys = [y + amp * math.sin(x / 46 + t * 1.5) + 0.5 * amp * math.sin(x / 21 - t * 2.2) for x in xs]
    cr.move_to(xs[0], ys[0])
    for x, yy in zip(xs, ys): cr.line_to(x, yy)
    if fill: 
        p = cr.copy_path(); cr.line_to(x1, fill); cr.line_to(x0, fill); cr.close_path(); cr.set_source_rgba(*WATER, 0.26 * a); cr.fill(); cr.append_path(p)
    cr.set_source_rgba(*WATER, a); cr.set_line_width(lw); cr.stroke()


def interp(t, pts):
    """pts = [(time, value)...]; eased steps of 0.9 s that start at each time."""
    v = pts[0][1]
    for (t0, a) in pts[1:]: v = v + (a - v) * ease(seg(t, t0, t0 + 0.9))
    return v


# ---------------------------------------------------------------- the load line
FB = [('1958', 14 + 9.25 / 12, '14 ft 9 1/4 in'), ('1969', 14 + 3.5 / 12, '14 ft 3 1/2 in'), ('1971', 13 + 2 / 12, '13 ft 2 in'), ('1973', 11.5, '11 ft 6 in')]


def loadline(cr, t, d, kv):
    """t1,t2,t3 = when 1969, 1971, 1973 arrive; t4 = the total."""
    paper(cr, 'HOW FAR HER DECK HAD TO STAND ABOVE THE WATER IN WINTER')
    T = [fl(kv, 't1', 2.0), fl(kv, 't2', 3.4), fl(kv, 't3', 4.8)]; t4 = fl(kv, 't4', 7.0); px = 37.0; yd = 262
    fb = interp(t, [(0, FB[0][1])] + [(T[i], FB[i + 1][1]) for i in range(3)]); k = sum(t >= x + 0.3 for x in T); yw = yd + fb * px
    cr.set_source_rgba(*STEEL, 1); cr.rectangle(330, yd, 760, H - 100 - yd); cr.fill()
    cr.set_source_rgba(*hexc('#6F2C20'), 0.6); cr.set_line_width(2)
    for y in range(yd + 90, 900, 90): cr.move_to(330, y); cr.line_to(1090, y); cr.stroke()
    cr.set_source_rgba(*PEN, 1); cr.set_line_width(6); cr.move_to(318, yd); cr.line_to(1102, yd); cr.stroke()
    for x in (430, 560, 690, 820, 950): cr.set_line_width(3); cr.move_to(x, yd); cr.line_to(x, yd - 40); cr.stroke()
    cr.move_to(430, yd - 40); cr.line_to(950, yd - 40); cr.stroke(); lab(cr, 'deck', 1112, yd + 9, 26)
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip(); waves(cr, 50, W - 50, yw, t, 5, 5, 1, H - 100)
    y0 = yd + FB[0][1] * px; cr.set_source_rgba(*PEN, 0.75); cr.set_line_width(3); cr.set_dash([12, 9]); cr.move_to(330, y0); cr.line_to(1090, y0); cr.stroke(); cr.set_dash([])
    if k: font(cr, SANS, 22, True); cr.set_source_rgba(*INK, 1); text(cr, 'the 1958 line', 346, y0 + 30)
    cr.restore()
    cr.set_source_rgba(*INK, 1); cr.set_line_width(4); cr.move_to(1010, yd + 12); cr.line_to(1010, yw - 12); cr.stroke()
    for y, s_ in ((yd + 12, 1), (yw - 12, -1)): cr.move_to(998, y + 16 * s_); cr.line_to(1010, y); cr.line_to(1022, y + 16 * s_); cr.stroke()
    big_(cr, FB[k][0], 1240, 400, 120); big_(cr, FB[k][2].replace(' 1/4', '\u00bc').replace(' 1/2', '\u00bd'), 1240, 490, 62, 1, PEN2)
    a = ease(seg(t, t4, t4 + 0.5))
    if a > 0:
        font(cr, DISP, 66, True); cr.set_source_rgba(*MARK, a); text(cr, '3 ft 3\u00bc in', 1240, 604); lab(cr, 'closer to the water', 1240, 650, 32, a)
    tag(cr, 'DRAWING', 'Winter figures from the 1978 report, page 8', ease(seg(t, 0.2, 0.7)))


# ---------------------------------------------------------------- a hatch, cut through
def hatchx(cr, t, d, kv):
    """mode = parts | off | wet | give. Cut across one hatch: rim, gasket, cover, clamps, hold."""
    m = kv.get('mode', 'parts'); paper(cr, kv.get('head', 'ONE HATCH, CUT THROUGH')); yk = 560; xl, xr = 520, 1400; rim = 118
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip()
    # deck, rims, hold
    cr.set_source_rgba(*hexc('#DAD2C0'), 1); cr.rectangle(xl, yk, xr - xl, 400); cr.fill()
    rng = np.random.default_rng(4); cr.set_source_rgba(*hexc('#6A4A3C'), 1)
    if m != 'off' or kv.get('ore', '1') == '1':
        for x, y in zip(rng.uniform(xl + 14, xr - 14, 620), rng.uniform(0, 1, 620)): cr.arc(x, 800 - 60 * math.cos((x - 960) / 300) + y * 220, 8, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*PEN, 1); cr.set_line_width(13); cr.move_to(50, yk); cr.line_to(xl, yk); cr.line_to(xl, yk - rim); cr.move_to(xr, yk - rim); cr.line_to(xr, yk); cr.line_to(W - 50, yk); cr.stroke()
    cr.set_line_width(9); cr.move_to(xl, yk); cr.line_to(xl, 980); cr.move_to(xr, yk); cr.line_to(xr, 980); cr.stroke()
    off = ease(seg(t, fl(kv, 'c0', 0.6), fl(kv, 'c0', 0.6) + 1.2)); cy = yk - rim - 12
    sag = 0
    if m == 'off': cx, cy2 = 0, -230
    elif m == 'parts': cx, cy2 = 0, -230 * (1 - off)
    else: cx, cy2 = 0, 0
    if m == 'give': sag = 150 * ease(seg(t, fl(kv, 'g', 2.4), fl(kv, 'g', 2.4) + 0.5))
    # gasket and cover
    for x in (xl, xr): cr.set_source_rgba(*DARK, 1); cr.rectangle(x - 15, cy + cy2 - 2, 30, 14); cr.fill()
    cr.set_source_rgba(*STEEL, 1); cr.set_line_width(20); cr.move_to(xl - 40, cy + cy2 - 12); cr.curve_to(xl + 220, cy + cy2 - 12 + sag * 0.6, xl + 330, cy + cy2 - 12 + sag * 1.5, 960, cy + cy2 - 12 + sag * 1.5); cr.curve_to(xr - 330, cy + cy2 - 12 + sag * 1.5, xr - 220, cy + cy2 - 12 + sag * 0.6, xr + 40, cy + cy2 - 12); cr.stroke()
    if m == 'parts':
        a = ease(seg(t, fl(kv, 'k', 2.6), fl(kv, 'k', 2.6) + 0.5))
        if a > 0:
            for x, sg in ((xl, -1), (xr, 1)):
                cr.set_source_rgba(*MARK, a); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(x + sg * 12, yk - 62); cr.line_to(x + sg * 62, yk - 90); cr.line_to(x + sg * 62, cy - 44); cr.line_to(x + sg * 16, cy - 44); cr.line_to(x + sg * 16, cy - 22); cr.stroke()
        for s_, x, y, a0 in (('cover', 960, cy + cy2 - 48, 0.3), ('gasket', xl - 170, cy + cy2 + 16, 0.9), ('raised rim, 24 inches', xr + 180, yk - 18, 1.2)): lab(cr, s_, x, y, 27, ease(seg(t, a0, a0 + 0.4)), al='c')
        lab(cr, 'clamp', xr + 118, cy - 40, 27, a, c=MARK)
        lab(cr, 'cargo hold', 960, 660, 27, 1, al='c')
    if m == 'off':
        a1 = ease(seg(t, fl(kv, 's1', 0.8), fl(kv, 's1', 0.8) + 0.5)); a2 = ease(seg(t, fl(kv, 's2', 3.4), fl(kv, 's2', 3.4) + 0.5))
        for x in (xl, xr): cr.set_source_rgba(*MARK, a1); cr.set_line_width(7); cr.arc(x, yk + 30, 74, 0, 2 * math.pi * a1 + 0.001); cr.stroke()
        lab(cr, 'covers off: you can see this steel', 960, 690, 34, a1, al='c')
        lab(cr, 'but not whether the covers keep the water out', 960, cy - 150, 34, a2, al='c', c=MARK)
    if m in ('wet', 'give'):
        w = ease(seg(t, 0.2, 1.4)); yw = yk + 6 - 150 * w - (70 * ease(seg(t, 1.6, 2.6)) if m == 'give' else 0)
        for x0, x1 in ((50, xl - 6), (xr + 6, W - 50)): waves(cr, x0, x1, yw, t, 9, 5, w, yk - 6)
        if m == 'give': waves(cr, xl - 40, xr + 40, yw - 6, t, 9, 5, w, None)
        for x, sg in ((xl, 1), (xr, -1)):
            n = 26
            for i in range(n):
                u = ((t * 0.62 + i / n * 1.7) % 1.7) / 1.7; a = w * (1 - u) * 0.95
                if m == 'wet' or t < fl(kv, 'g', 2.4) + 0.2: cr.set_source_rgba(*WATER, a); cr.arc(x + sg * (18 + 26 * u + (i % 5) * 3), yk - rim + 6 + 330 * u * u, 6.5, 0, 2 * math.pi); cr.fill()
        if m == 'give' and sag > 0:
            u = seg(t, fl(kv, 'g', 2.4) + 0.2, fl(kv, 'g', 2.4) + 1.8); cr.set_source_rgba(*WATER, 0.55 * ease(u)); cr.rectangle(xl + 8, 960 - 420 * ease(u), xr - xl - 16, 420 * ease(u)); cr.fill()
        if kv.get('txt'): lab(cr, kv['txt'], 960, 690, 34, ease(seg(t, fl(kv, 'tt', 2.0), fl(kv, 'tt', 2.0) + 0.5)), al='c')
    cr.restore(); over(cr, t, d, kv)
    tag(cr, 'DRAWING', kv.get('line', 'Simplified. The leak is drawn larger than life.' if m == 'wet' else 'Simplified, not to scale'), ease(seg(t, 0.2, 0.7)))


def count(cr, t, d, kv):
    """One cover with its 68 clamps, then all 21."""
    paper(cr, 'EVERY CLAMP WAS SET BY HAND'); t2, t3 = fl(kv, 't2', 3.4), fl(kv, 't3', 5.2); f = ease(seg(t, t2, t2 + 0.9))
    def cover(x, y, w, h, n, r, a=1.0):
        cr.set_source_rgba(*hexc('#D9D2C2'), a); cr.rectangle(x, y, w, h); cr.fill(); cr.set_source_rgba(*PEN, a); cr.set_line_width(max(1.5, r * 0.4)); cr.rectangle(x, y, w, h); cr.stroke()
        per = 2 * (w + h)
        for i in range(int(n)):
            q = (i + 0.5) / 68 * per
            if q < w: px_, py = x + q, y
            elif q < w + h: px_, py = x + w, y + q - w
            elif q < 2 * w + h: px_, py = x + w - (q - w - h), y + h
            else: px_, py = x, y + h - (q - 2 * w - h)
            cr.set_source_rgba(*MARK, a); cr.arc(px_, py, r, 0, 2 * math.pi); cr.fill()
    if f < 1: cover(260, 330, 640, 330, 68 * seg(t, 0.4, 2.4), 10, 1 - f); big_(cr, str(int(68 * seg(t, 0.4, 2.4))), 1040, 520, 190, 1 - f); lab(cr, 'clamps on one cover', 1048, 590, 36, 1 - f)
    if f > 0:
        for i in range(21): b = ease(seg(t, t2 + 0.3 + i * 0.05, t2 + 0.6 + i * 0.05)); cover(130 + (i % 7) * 150, 240 + (i // 7) * 205, 112, 150, 68, 3.4, b)
        a = ease(seg(t, t3, t3 + 0.4)); n = int(1428 * ease(seg(t, t3, t3 + 1.0))); big_(cr, f'{n:,}', 1240, 500, 200, a, MARK); lab(cr, '21 covers \u00d7 68 clamps', 1250, 580, 36, a)
    tag(cr, 'DRAWING', '68 clamps on each cover: 1977 report. The multiplication is ours', ease(seg(t, 0.2, 0.7)))


def weigh(cr, t, d, kv):
    paper(cr, 'WHAT WOULD KEEP THE WATER OUT?'); t1, t2 = fl(kv, 't1', 0.8), fl(kv, 't2', 4.6); y0 = 850; px = 6.6
    for x, v, t0, c, a1, a2 in ((560, 7, t1, PEN2, 'about 7 tons', 'what a cover weighed'), (1240, 89, t2, MARK, 'nearly 90 tons', 'what the sums said it needed')):
        f = ease(seg(t, t0, t0 + 1.1)); h = v * px * f
        if f <= 0: continue
        cr.set_source_rgba(*c, 1); cr.rectangle(x - 130, y0 - h, 260, h); cr.fill()
        big_(cr, a1, x, y0 - h - 74, 64, f, None if c == PEN2 else MARK, 'c'); lab(cr, a2, x, y0 - h - 26, 30, f, al='c')
    cr.set_source_rgba(*PEN, 1); cr.set_line_width(5); cr.move_to(280, y0); cr.line_to(1640, y0); cr.stroke()
    tag(cr, 'DRAWING', "14,000 and 178,000 pounds: the chairman's statement, 1978 report, page 29", ease(seg(t, 0.2, 0.7)))


def joints(cr, t, d, kv):
    paper(cr, 'THE WELDS THAT JOIN THE HATCH RIMS TO THE SIDE BEAMS, BEFORE THE WINTER OF 1973'); t2 = fl(kv, 't2', 2.8); rng = np.random.default_rng(73); bad = set(rng.permutation(84)[:20])
    for i in range(84):
        x = 190 + (i % 21) * 77; y = 330 + (i // 21) * 92; a = ease(seg(t, 0.3 + (i % 21) * 0.05, 0.5 + (i % 21) * 0.05)); k = i in bad and t > t2 + 0.04 * sorted(bad).index(i)
        cr.set_source_rgba(*(MARK if k else PEN2), a); cr.set_line_width(7); cr.move_to(x - 14, y + 20); cr.line_to(x - 14, y - 18); cr.line_to(x + 18, y - 18); cr.stroke()
        if k: cr.set_line_width(5); cr.move_to(x - 22, y - 4); cr.line_to(x + 6, y - 32); cr.stroke()
    big_(cr, '84 welds', 180, 840, 72, ease(seg(t, 0.9, 1.4))); big_(cr, '20 with hairline cracks', 640, 840, 72, ease(seg(t, t2 + 0.4, t2 + 0.9)), MARK)
    tag(cr, 'DRAWING', 'Counts from the 1977 report, page 63. Which welds they were is not recorded', ease(seg(t, 0.2, 0.7)))


def keel(cr, t, d, kv):
    """The keelsons under the cargo: mode what | crack"""
    m = kv.get('mode', 'what'); paper(cr, 'UNDER THE CARGO'); y1, y2 = 420, 800
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip(); rng = np.random.default_rng(2); cr.set_source_rgba(*hexc('#6A4A3C'), 1)
    for x, y in zip(rng.uniform(170, W - 170, 800), rng.uniform(0, 1, 800)): cr.arc(x, y1 - 16 - y * (120 + 60 * math.sin(x / 210)), 8, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*PEN, 1); cr.set_line_width(13); cr.move_to(150, y1); cr.line_to(W - 150, y1); cr.stroke(); cr.set_source_rgba(*STEEL, 1); cr.set_line_width(22); cr.move_to(150, y2 + 8); cr.line_to(W - 150, y2 + 8); cr.stroke()
    waves(cr, 50, 150, 520, t, 5, 4, 1); waves(cr, W - 150, W - 50, 520, t, 5, 4, 1)
    for i, x in enumerate(np.linspace(300, W - 300, 6)):
        a = ease(seg(t, 0.3 + 0.18 * i, 0.7 + 0.18 * i)); cr.set_source_rgba(*PEN2, a); cr.set_line_width(20); cr.move_to(x, y1 + 6); cr.line_to(x, y1 + 6 + (y2 - y1 - 10) * a); cr.stroke()
        if m == 'crack' and i in (1, 2, 3, 4):
            b = ease(seg(t, 1.2 + 0.25 * i, 1.6 + 0.25 * i)); cr.set_source_rgba(*MARK, b); cr.set_line_width(7); cr.move_to(x - 26, y2 - 30); cr.line_to(x - 8, y2 - 42); cr.line_to(x + 4, y2 - 26); cr.line_to(x + 26 * b, y2 - 38); cr.stroke()
    lab(cr, 'cargo', 960, y1 - 160 + 0, 30, 1, al='c'); lab(cr, 'keelsons', 1224, 620, 30, ease(seg(t, 1.2, 1.7)), al='c') if m == 'what' else None
    lab(cr, "the ship's bottom", 960, y2 + 66, 30, 1, al='c'); cr.restore()
    if m == 'crack':
        a = ease(seg(t, 2.4, 2.9)); font(cr, SANS, 34, True); w = tw(cr, 'cracks at the foot, just above the weld'); cr.set_source_rgba(*PAPER, a); rrect(cr, 960 - w / 2 - 30, 596, w + 60, 66, 6); cr.fill(); lab(cr, 'cracks at the foot, just above the weld', 960, 640, 34, a, c=MARK, al='c')
    tag(cr, 'DRAWING', 'Cut across the ship. Simplified, not to scale', ease(seg(t, 0.2, 0.7)))


def tanks(cr, t, d, kv):
    paper(cr, 'DECEMBER 1968, DULUTH: TANKS 3 TO 7, ON BOTH SIDES'); s = 2.28; X = lambda ft: 960 + (ft - 364) * s; K = 700
    sideview(cr, X, K, s, water=False)
    for i in range(8):
        x0 = 84 + i * 65; on = 2 <= i <= 6; a = ease(seg(t, 0.5 + 0.2 * i, 0.9 + 0.2 * i)); cr.set_source_rgba(*(MARK if on else PAPER2), (0.85 if on else 1) * a); cr.rectangle(X(x0), K - 24, 63 * s, 22); cr.fill()
        cr.set_source_rgba(*PEN, 1); cr.set_line_width(2); cr.rectangle(X(x0), K - 24, 63 * s, 22); cr.stroke(); lab(cr, str(i + 1), X(x0 + 31), K + 44, 28, a, c=MARK if on else PEN2, al='c')
    lab(cr, 'tanks under the cargo holds', 960, K + 96, 28, 1, al='c'); over(cr, t, d, kv)
    tag(cr, 'DRAWING', "After the inspector's notebook. Tank positions are approximate", ease(seg(t, 0.2, 0.7)))


KN = [('1960', 'aground', 300, 0, 'b'), ('1963', 'touched bottom', 330, 0, 'b'), ('1968', 'collision', 727, 0, 'p'), ('1969', 'hit a dock', 26, 30, 'p'), ('1969', 'aground', 560, 0, 'b'), ('1970', 'collision', 506, -37.5, 'p'), ('1970', 'lock wall', 520, 37.5, 'p'),
      ('1971', 'aground', 240, 0, 'b'), ('1972', 'propeller', 722, 0, 's'), ('1973', 'lock wall', 175, 37.5, 'p'), ('1974', 'lock wall', 150, 37.5, 'p')]


def knocks(cr, t, d, kv):
    """at = 11 times. Each knock lands on the drawing; the list fills below."""
    paper(cr, None); T = [float(x) for x in kv['at'].split(',')]; s = 2.28; X = lambda ft: 960 + (ft - 364) * s; Yc = 250; Y = lambda ft: Yc + ft * s; K = 610
    last = max([i for i, x in enumerate(T) if t >= x], default=-1); sh = 0
    if last >= 0: u = t - T[last]; sh = 9 * math.exp(-7 * u) * math.sin(46 * u)
    cr.save(); cr.translate(sh, 0); deckplan(cr, X, Y, 2.2, num=False); sideview(cr, X, K, s)
    for i, (yr, w, ft, y, v) in enumerate(KN):
        if i >= len(T) or t < T[i]: continue
        u = seg(t, T[i], T[i] + 0.35); px_, py = (X(ft), Y(y)) if v == 'p' else (X(ft), K + 2) if v == 'b' else (X(ft), K - 16)
        cr.set_source_rgba(*MARK, 0.8 * (1 - u)); cr.set_line_width(5); cr.arc(px_, py, 16 + 60 * u, 0, 2 * math.pi); cr.stroke(); cross(cr, px_, py, 15, 1, u)
    cr.restore()
    for i, (yr, w, *_r) in enumerate(KN):
        if i >= len(T): break
        a = ease(seg(t, T[i], T[i] + 0.3)); c, r = i % 6, i // 6; x = 120 + c * 290; y = 742 + r * 100
        big_(cr, yr, x, y, 40, a, MARK if i == last else PEN); lab(cr, w, x, y + 36, 25, a, False, PEN2)
    if kv.get('tot'): a = ease(seg(t, float(kv['tot']), float(kv['tot']) + 0.3)); big_(cr, '11 in 15 years', 1800, 890, 60, a, MARK, 'r')
    tag(cr, 'DRAWING', 'From the file and the 1977 report. Places on the hull are approximate', ease(seg(t, 0.2, 0.7)))


def touch(cr, t, d, kv):
    """Side view: she slides in and her bottom touches at hit=."""
    paper(cr, None); h = fl(kv, 'hit', 3.0); s = 2.28; K0 = 600; u = t - h; f = seg(t, 0, h); dx = 620 * (1 - (1 - (1 - f) ** 1.6)) if u < 0 else -46 * (1 - math.exp(-1.2 * u)); sh = 8 * math.exp(-5 * u) * math.sin(44 * u) if u > 0 else 0; K = K0 - (3 * (1 - math.exp(-4 * u)) if u > 0 else 0)
    X = lambda ft: 170 + ft * s + dx + sh; xm = 170 + 46 * s; ys = K0 - 27.3 * s; yb = K0 + 74
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip()
    B_ = lambda x: yb - 73 * math.exp(-((x - xm) / 120.0) ** 2) - 7 * math.sin(x / 90.0) - 4 * math.sin(x / 37.0)
    cr.set_source_rgba(*WATER, 0.17); cr.move_to(50, ys)
    for x in range(50, W - 49, 10): cr.line_to(x, ys + 4 * math.sin(x / 46.0 + 2.4 * t))
    for x in range(W - 50, 49, -10): cr.line_to(x, B_(x))
    cr.close_path(); cr.fill(); sideview(cr, X, K, s, 2.6, water=False)
    cr.set_source_rgba(*hexc('#C9B892'), 1); cr.move_to(50, H - 100)
    for x in range(50, W - 49, 10): cr.line_to(x, B_(x))
    cr.line_to(W - 50, H - 100); cr.close_path(); cr.fill(); cr.set_source_rgba(*hexc('#8A7748'), 1); cr.set_line_width(4); cr.move_to(50, B_(50))
    for x in range(60, W - 49, 10): cr.line_to(x, B_(x))
    cr.stroke(); cr.set_source_rgba(*WATER, 0.9); cr.set_line_width(4)
    for x in range(50, W - 49, 10): (cr.move_to if x == 50 else cr.line_to)(x, ys + 4 * math.sin(x / 46.0 + 2.4 * t))
    cr.stroke()
    if u > 0:
        rng = np.random.default_rng(8)
        for i in range(46): an, v, r = rng.uniform(math.pi * 1.04, math.pi * 1.96), rng.uniform(30, 190), rng.uniform(5, 20); q = 1 - math.exp(-1.6 * u); cr.set_source_rgba(*hexc('#8A7748'), 0.42 * math.exp(-0.7 * u)); cr.arc(xm + math.cos(an) * v * q * 1.5, K0 + 4 + math.sin(an) * v * q * 0.30 + 26 * q, r * (0.6 + q), 0, 2 * math.pi); cr.fill()
        w = seg(u, 0, 0.45); cr.set_source_rgba(*MARK, 1 - 0.55 * w); cr.set_line_width(7); cr.arc(xm, K0, 24 + 66 * ease(w), 0, 2 * math.pi); cr.stroke()
    cr.restore(); big_(cr, kv.get('yr', '1963'), 112, 236, 128, ease(seg(t, 0.1, 0.5)), PEN); lab(cr, kv.get('where', ''), 116, 288, 34, ease(seg(t, fl(kv, 'wat', 0.4), fl(kv, 'wat', 0.4) + 0.4)), True, PEN2)
    if kv.get('what'): big_(cr, kv['what'], 1800, 236, 62, ease(seg(t, h, h + 0.2)), MARK, 'r')
    tag(cr, 'DRAWING', kv.get('line', 'Not to scale. After page 257 of 407'), ease(seg(t, 0.2, 0.7)))


def prop(cr, t, d, kv):
    """Her four blades, seen from behind: they turn, catch the chain and stop; each blade gets its damage."""
    paper(cr, None); h = fl(kv, 'hit', 0.5); cx, cy, R = 960, 500, 335; w = 7.0; an = w * t if t < h else w * h + (w / 9) * (1 - math.exp(-9 * (t - h))); sh = 9 * math.exp(-6 * (t - h)) * math.sin(50 * (t - h)) if t > h else 0
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip(); cr.translate(cx + sh, cy)
    for i in range(4):
        cr.save(); cr.rotate(an + i * math.pi / 2)
        cr.move_to(-26, -52); cr.curve_to(-120, -120, -150, -R + 60, -52, -R); cr.curve_to(20, -R - 16, 96, -R + 40, 104, -R + 120); cr.curve_to(108, -190, 60, -110, 26, -52); cr.close_path(); cr.set_source_rgba(*hexc('#C9A45A'), 1); cr.fill_preserve(); cr.set_source_rgba(*PEN, 1); cr.set_line_width(4); cr.stroke()
        b = ease(seg(t, h + 0.12 + 0.24 * i, h + 0.3 + 0.24 * i))
        if b > 0:
            cr.set_source_rgba(*hexc('#F3EEE2'), b)
            for q, (ox, oy, r) in enumerate((((-128, -R + 118, 26), (-112, -R + 84, 20)), ((96, -R + 96, 30),), ((-60, -R + 4, 46), (-20, -R - 6, 34), (12, -R + 2, 26)), ((104, -R + 150, 26), (100, -R + 118, 18)))[i]): cr.arc(ox, oy, r * b, 0, 2 * math.pi); cr.fill()
            mx, my = ((-122, -R + 100), (92, -R + 98), (-30, -R + 2), (100, -R + 134))[i]; cr.set_source_rgba(*MARK, b); cr.set_line_width(7); cr.arc(mx, my, 60, 0, 2 * math.pi); cr.stroke()
        cr.restore()
    cr.set_source_rgba(*hexc('#A88645'), 1); cr.arc(0, 0, 62, 0, 2 * math.pi); cr.fill_preserve(); cr.set_source_rgba(*PEN, 1); cr.set_line_width(4); cr.stroke(); cr.restore()
    if kv.get('yr'): big_(cr, kv['yr'], 112, 236, 128, 1, PEN)
    if kv.get('what'): big_(cr, kv['what'], 112, H - 158, 62, ease(seg(t, h, h + 0.2)), MARK)
    if kv.get('n'): counter(cr, int(kv['n']), -9, t, True) if False else None
    tag(cr, 'DRAWING', kv.get('line', 'After page 216 of 407, which lists the damage to each blade'), ease(seg(t, 0.1, 0.4)))


def lock(cr, t, d, kv):
    """From above, widths to scale: a 75-foot ship in an 80-foot lock. Bow at the left, coming in."""
    fr = table(); put(cr, fr, True); sheet(cr, 50, 70, W - 100, H - 170); s = 7.5; Yc = 545; hw = 40 * s; Y = lambda ft: Yc + ft * s; e = fl(kv, 'e', 3.2); f = ease(seg(t, -0.4, e)); x0 = 1500 - 1130 * f; X = lambda ft: x0 + ft * s
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip(); cr.set_source_rgba(*WATER, 0.24); cr.rectangle(50, Yc - hw, W - 100, 2 * hw); cr.fill()
    for y, hh in ((70, Yc - hw - 70), (Yc + hw, H - 100 - Yc - hw)):
        cr.set_source_rgba(*hexc('#CDC5B4'), 1); cr.rectangle(50, y, W - 100, hh); cr.fill(); cr.set_source_rgba(*PEN2, 0.25); cr.set_line_width(2)
        for x in range(170, W, 230): cr.move_to(x, y); cr.line_to(x, y + hh); cr.stroke()
    cr.set_source_rgba(*PEN, 1); cr.set_line_width(8); cr.move_to(50, Yc - hw); cr.line_to(W - 50, Yc - hw); cr.move_to(50, Yc + hw); cr.line_to(W - 50, Yc + hw); cr.stroke()
    hull_path(cr, X, Y); cr.set_source_rgba(*hexc('#FBF8F0'), 1); cr.fill(); deckplan(cr, X, Y, 4, num=False)
    def dim(x, y1, y2, s_, a, c, mid=False, dx=26):
        if a <= 0: return
        cr.set_source_rgba(*c, a); cr.set_line_width(6); cr.move_to(x, y1); cr.line_to(x, y2); cr.stroke()
        for y, k in ((y1, 1), (y2, -1)): cr.move_to(x - 13, y + 22 * k); cr.line_to(x, y + 3 * k); cr.line_to(x + 13, y + 22 * k); cr.stroke()
        font(cr, DISP, 58, True); w = tw(cr, s_); dx = -w / 2 if mid else dx; cr.set_source_rgba(*PAPER, a); rrect(cr, x + dx - 14, (y1 + y2) / 2 - 46, w + 28, 74, 6); cr.fill(); big_(cr, s_, x + dx, (y1 + y2) / 2 + 12, 58, a, c)
    dim(150, Yc - hw + 4, Yc + hw - 4, '80 ft', ease(seg(t, fl(kv, 't1', 1.0), fl(kv, 't1', 1.0) + 0.4)), PEN); dim(X(79), Y(-37.5) + 2, Y(37.5) - 2, '75 ft', ease(seg(t, fl(kv, 't2', 2.0), fl(kv, 't2', 2.0) + 0.4)), MARK, True)
    a = ease(seg(t, fl(kv, 't3', 3.4), fl(kv, 't3', 3.4) + 0.4))
    if a > 0:
        for y in (Yc - hw + 9, Yc + hw - 9): cr.set_source_rgba(*MARK, (0.75 + 0.25 * math.sin(5 * t)) * a); cr.rectangle(X(64), y - 9 + (4 if y < Yc else -4), W, 18); cr.fill()
        big_(cr, '2\u00bd feet of water on each side', 1800, 158, 54, a, PEN, 'r')
    cr.restore(); lab(cr, kv.get('head', 'THE MACARTHUR LOCK, FROM ABOVE'), 92, 124, 26, 1, True, PEN)
    tag(cr, 'DRAWING', 'Widths to scale. Lock: engineering record HAER MI-322. Ship: 1977 report', ease(seg(t, 0.2, 0.7)))


RH = [('1970', 'Collision', '30 Apr', 29 / 275, 'before the 1971 season'), ('1973', 'Lock wall', '4 May', 33 / 275, 'before the 1974 season'), ('1975', 'Four marks', '31 Oct', 213 / 275, 'before 1 April 1976')]


def rhythm(cr, t, d, kv):
    """Three hits, three deadlines. r = start time of each row; stop= the third line ends on 10 November and its box stays empty."""
    paper(cr, None); R_ = [float(x) for x in kv.get('r', '-9,-9,-9').split(',')]; xs, xe, xw = 420, 1170, 1440; bx = 1305; st = fl(kv, 'stop', 999)
    cr.set_source_rgba(*hexc('#C7D3D8'), 0.75); cr.rectangle(xe, 100, xw - xe, 760); cr.fill(); cr.set_source_rgba(*PEN2, 0.5); cr.set_line_width(2); cr.move_to(xs, 178); cr.line_to(xw, 178); cr.stroke()
    lab(cr, 'SAILING SEASON', (xs + xe) / 2, 154, 30, 1, True, PEN, 'c'); lab(cr, 'WINTER', bx, 154, 30, 1, True, PEN, 'c')
    for i, (yr, what, day, p, due) in enumerate(RH):
        r = R_[i]; y = 300 + i * 218; a = ease(seg(t, r, r + 0.3)); x = xs + p * (xe - xs); last = i == 2
        if a <= 0: continue
        big_(cr, yr, 96, y + 22, 92, a, PEN); lab(cr, what, 100, y + 66, 30, a, True, PEN2); cross(cr, x, y, 19, a, ease(seg(t, r + 0.15, r + 0.5))); lab(cr, day, x, y - 42, 27, a, True, PEN2, 'c')
        q = ease(seg(t, r + 0.5, r + 1.35)); x2 = x + 30 + (bx - 44 - x - 30) * q; dead = last and t >= st; v = ease(seg(t, st, st + 0.5)) if last else 0
        if q > 0:
            cr.set_line_cap(cairo.LINE_CAP_BUTT); cr.set_source_rgba(*PEN, a * (1 - 0.80 * v)); cr.set_line_width(7); cr.set_dash([16, 12] if last else []); cr.move_to(x + 30, y); cr.line_to(x2, y); cr.stroke(); cr.set_dash([])
        b = ease(seg(t, r + 1.3, r + 1.55)); cr.set_source_rgba(*(MARK if dead else PEN), b); cr.set_line_width(6); cr.set_dash([12, 9] if last else []); rrect(cr, bx - 36, y - 36, 72, 72, 6); cr.stroke(); cr.set_dash([])
        lab(cr, 'repairs due', 1482, y - 6, 32, b, True, PEN); lab(cr, due, 1482, y + 32, 27, b, False, PEN2)
        if not last:
            c = ease(seg(t, r + 1.6, r + 1.95))
            if c > 0: cr.set_source_rgba(*PEN, 1); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.move_to(bx - 18, y + 2); cr.line_to(bx - 18 + 13 * min(1, 2 * c), y + 2 + 14 * min(1, 2 * c)); (cr.line_to(bx - 5 + 25 * (2 * c - 1), y + 16 - 32 * (2 * c - 1)) if c > 0.5 else None); cr.stroke()
        elif v > 0:
            xn = xs + 223 / 275 * (xe - xs); cr.set_source_rgba(*MARK, v); cr.set_line_width(9); cr.move_to(x + 24, y); cr.line_to(xn, y); cr.stroke(); cr.set_line_width(12); cr.move_to(xn, y - 46 * v); cr.line_to(xn, y + 46 * v); cr.stroke(); big_(cr, '10 November', xn, y + 104, 46, v, MARK, 'c')
    over(cr, t, d, kv); tag(cr, 'DRAWING', kv.get('line', 'From pages 219, 203 and 365 of 407. The season is drawn from April to December'), ease(seg(t, 0.2, 0.7)))


def zones(cr, t, d, kv):
    """Cut across the ship: the form looked at the deck; the cracks were under the cargo."""
    paper(cr, 'CUT ACROSS THE SHIP'); s = 12.6; x1, x2 = 610 - 37.5 * s, 610 + 37.5 * s; yt, yb = 296, 296 + 39 * s; yi = yb - 86; t1, t2 = fl(kv, 't1', 1.0), fl(kv, 't2', 4.0); ho = 24 * s
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip(); cr.set_source_rgba(*hexc('#DAD2C0'), 1); cr.rectangle(x1, yt, x2 - x1, yb - yt); cr.fill(); rng = np.random.default_rng(5); cr.set_source_rgba(*hexc('#6A4A3C'), 1)
    for x, q in zip(rng.uniform(x1 + 14, x2 - 14, 1100), rng.uniform(0, 1, 1100)): cr.arc(x, yi - 12 - q * (215 - 95 * abs((x - 610) / (x2 - 610)) ** 1.6), 8, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*hexc('#F3EEE2'), 1); cr.rectangle(x1, yi, x2 - x1, yb - yi); cr.fill(); cr.set_source_rgba(*PEN2, 1); cr.set_line_width(13)
    for i in range(7): x = x1 + (i + 0.5) * (x2 - x1) / 7; cr.move_to(x, yi); cr.line_to(x, yb); cr.stroke()
    cr.set_source_rgba(*PEN, 1); cr.set_line_width(9); cr.move_to(x1, yi); cr.line_to(x2, yi); cr.stroke(); cr.set_line_width(12); cr.move_to(610 - ho, yt); cr.line_to(x1, yt); cr.line_to(x1, yb - 30); cr.curve_to(x1, yb - 6, x1 + 8, yb, x1 + 32, yb); cr.line_to(x2 - 32, yb); cr.curve_to(x2 - 8, yb, x2, yb - 6, x2, yb - 30); cr.line_to(x2, yt); cr.line_to(610 + ho, yt); cr.stroke()
    for x in (610 - ho, 610 + ho): cr.move_to(x, yt + 6); cr.line_to(x, yt - 26); cr.stroke()
    cr.set_source_rgba(*STEEL, 1); cr.rectangle(610 - ho - 16, yt - 40, 2 * ho + 32, 14); cr.fill(); lab(cr, 'cargo', 610, yi - 262, 30, 1, True, PEN, 'c'); waves(cr, 50, x1 - 8, yt + 11.7 * s, t, 5, 4, 1); waves(cr, x2 + 8, x2 + 96, yt + 11.7 * s, t, 5, 4, 1)
    for tt, y0, y1, l1, l2, yl in ((t1, yt - 30, yt + 26, 'The form looked here', 'at the deck', yt + 6), (t2, yi - 14, yb + 16, 'These cracks were here', 'under the cargo', yi + 44)):
        a = ease(seg(t, tt, tt + 0.35))
        if a > 0:
            cr.set_source_rgba(*MARK, 0.24 * a); cr.rectangle(x1 - 16, y0, x2 - x1 + 32, y1 - y0); cr.fill(); cr.set_source_rgba(*MARK, a); cr.set_line_width(6); cr.rectangle(x1 - 16, y0, x2 - x1 + 32, y1 - y0); cr.stroke(); cr.move_to(x2 + 16, (y0 + y1) / 2); cr.line_to(x2 + 16 + 78 * a, (y0 + y1) / 2); cr.stroke()
            big_(cr, l1, x2 + 114, yl, 50, a, PEN); lab(cr, l2, x2 + 116, yl + 46, 34, a, True, MARK)
    if t > t2:
        for i in (1, 2, 4, 5): x = x1 + (i + 0.5) * (x2 - x1) / 7; b = ease(seg(t, t2 + 0.3 + 0.12 * i, t2 + 0.6 + 0.12 * i)); cr.set_source_rgba(*MARK, b); cr.set_line_width(6); cr.move_to(x - 22, yb - 20); cr.line_to(x - 7, yb - 30); cr.line_to(x + 5, yb - 16); cr.line_to(x + 22 * b, yb - 27); cr.stroke()
    cr.restore(); tag(cr, 'DRAWING', 'Simplified, after the 1977 report. Not to scale', ease(seg(t, 0.2, 0.7)))


def days(cr, t, d, kv):
    """on = 0..10: the day we are on, 31 October = 0. to = move there."""
    paper(cr, None); on = fl(kv, 'on', 0); to = fl(kv, 'to', on); on = on + (to - on) * ease(seg(t, fl(kv, 'm0', 0.6), fl(kv, 'm1', 1.8))); w, g = 146, 14; x0 = (W - (11 * w + 10 * g)) / 2; y = 400; n = int(round(on))
    for i in range(11):
        x = x0 + i * (w + g); past = i < n; cur = i == n
        cr.set_source_rgba(*(MARK if cur else hexc('#D9D2C2') if past else hexc('#FBF8F0')), 1); rrect(cr, x, y, w, 176, 6); cr.fill(); cr.set_source_rgba(*PEN2, 0.8); cr.set_line_width(2); rrect(cr, x, y, w, 176, 6); cr.stroke()
        dd = 31 if i == 0 else i; big_(cr, str(dd), x + w / 2, y + 116, 78, 1, INK if cur else PEN, 'c'); lab(cr, 'OCT' if i == 0 else 'NOV', x + w / 2, y + 40, 20, 1, c=INK if cur else PEN2, al='c')
        if past: cr.set_source_rgba(*PEN2, 0.7); cr.set_line_width(4); cr.move_to(x + 20, y + 156); cr.line_to(x + w - 20, y + 20); cr.stroke()
    a = ease(seg(t, fl(kv, 'at', 0.6), fl(kv, 'at', 0.6) + 0.5)); left = 10 - n
    big_(cr, kv.get('say', f'{left} days left'), W / 2, 746, 88, a, None, 'c')
    if kv.get('say2'): lab(cr, kv['say2'], W / 2, 806, 34, ease(seg(t, fl(kv, 'at2', 1.6), fl(kv, 'at2', 1.6) + 0.5)), False, PEN2, 'c')
    lab(cr, '1975', x0, y - 34, 32, 1, c=PEN2); tag(cr, 'DRAWING', kv.get('line', ''), ease(seg(t, 0.2, 0.7)))


def depth(cr, t, d, kv):
    paper(cr, 'THE SPOT MARKED "SIX FATHOMS"'); px = 3.5; y0 = 250; t1, t2 = fl(kv, 't1', 0.6), fl(kv, 't2', 3.0)
    cr.save(); cr.rectangle(50, 70, W - 100, H - 170); cr.clip(); waves(cr, 50, W - 50, y0, t, 5, 4, 1, H - 100)
    for x, v, t0, n1, n2, c in ((560, 36, t1, 'on the chart', '36 feet', PEN), (1300, 170, t2, 'when it was measured', '170 feet', MARK)):
        f = ease(seg(t, t0, t0 + 0.9)); 
        if f <= 0: continue
        cr.set_source_rgba(*c, 1); cr.set_line_width(5); cr.move_to(x, y0); cr.line_to(x, y0 + v * px * f); cr.stroke(); cr.rectangle(x - 9, y0 + v * px * f - 4, 18, 34); cr.fill()
        cr.set_source_rgba(*hexc('#9C8E74'), f); cr.rectangle(x - 260, y0 + v * px + 30, 520, 18); cr.fill()
        big_(cr, n2, x + 40, y0 + v * px * 0.5 + 26, 78, f, c); lab(cr, n1, x + 44, y0 + v * px * 0.5 + 66, 28, f, False, PEN)
    cr.restore(); tag(cr, 'DRAWING', '28.4 fathoms: Canadian survey, in the 1978 report, pages 20 and 21', ease(seg(t, 0.2, 0.7)))


LINES = [('Stringers', 0.123, 0.143), ('Girders', 0.232, 0.255), ('Rivets', 0.186, 0.205), ('Drain holes', 0.203, 0.222), ('Winch mounts', 0.395, 0.415), ('Mooring bitts', 0.427, 0.447), ('Rails', 0.444, 0.463), ('Anything unusual', 0.492, 0.513)]


def missing(cr, t, d, kv):
    """The form's own lines, one by one, then the two that are not there. at = 8 times; n1, n2 = the empty lines."""
    T = [float(x) for x in kv['at'].split(',')]; n1, n2 = fl(kv, 'n1', 9), fl(kv, 'n2', 10.6)
    fr = table(); w = 960; cy = 640; M = draw_page(fr, 'p368', 560, cy, w, -0.8); put(cr, fr, True); pw, ph, _ = page_levels('p368')
    last = max([i for i, x in enumerate(T) if t >= x], default=-1)
    if last >= 0 and t < n1: _n, y0, y1 = LINES[last]; draw_hl(cr, M, pw, ph, [f'box:0.10,{y0},0.62,{y1}@{T[last]}'], t)
    x, y = 1130, 96; h = 890; cr.set_source_rgba(0, 0, 0, 0.35); rrect(cr, x + 6, y + 10, 720, h, 4); cr.fill(); cr.set_source_rgba(*PAPER, 1); rrect(cr, x, y, 720, h, 4); cr.fill()
    font(cr, MONO, 20, True); cr.set_source_rgba(*PEN2, 1); text(cr, 'THE FORM HAS A LINE FOR', x + 50, y + 62, 2)
    for i, (n, *_r) in enumerate(LINES):
        a = ease(seg(t, T[i], T[i] + 0.3)); yy = y + 128 + i * 72
        if a <= 0: continue
        cr.set_source_rgba(*PEN, a); cr.set_line_width(6); cr.move_to(x + 52, yy - 14); cr.line_to(x + 64, yy - 2); cr.line_to(x + 88, yy - 32); cr.stroke(); big_(cr, n, x + 116, yy, 44, a)
    for j, (n, t0) in enumerate((('Hatch covers', n1), ('Clamps', n2))):
        a = ease(seg(t, t0, t0 + 0.35)); yy = y + 128 + (8.35 + j * 1.2) * 72
        if a <= 0: continue
        cr.set_source_rgba(*MARK, a); cr.set_line_width(4); cr.set_dash([12, 8]); rrect(cr, x + 40, yy - 54, 640, 72, 6); cr.stroke(); cr.set_dash([]); big_(cr, n, x + 64, yy, 44, a, MARK); lab(cr, 'no line', x + 656, yy - 4, 28, a, c=MARK, al='r')
    tag(cr, 'FILE', 'The same printed form, 1971 copy, page 368 of 407. Names blurred', ease(seg(t, 0.2, 0.7)))


def saying(cr, t, d, kv):
    """One spoken line, big, on the dark table."""
    fr = table(0, 0, 1.0 + 0.02 * t / max(d, 1)); put(cr, fr * 0.72, True); a = ease(seg(t, fl(kv, 'at', 0.3), fl(kv, 'at', 0.3) + 0.6)); size = int(kv.get('qs', 104))
    font(cr, DISP, size, True); ln = []
    for part in kv['q'].split('|'): ln += wrap(cr, part, 1500)
    y0 = H / 2 - (len(ln) - 1) * size * 0.6 + size * 0.3; cr.set_source_rgba(*INK, a)
    for i, l in enumerate(ln): ctext(cr, l, W / 2, y0 + i * size * 1.2)
    if kv.get('who'):
        b = ease(seg(t, fl(kv, 'at', 0.3) + 0.6, fl(kv, 'at', 0.3) + 1.1)); cr.set_source_rgba(*MARK, b); cr.rectangle(W / 2 - 50, y0 + (len(ln) - 1) * size * 1.2 + 52, 100, 5); cr.fill(); font(cr, SANS, 30, True); cr.set_source_rgba(*INK2, b); ctext(cr, kv['who'], W / 2, y0 + (len(ln) - 1) * size * 1.2 + 112)
    over(cr, t, d, kv)
    if kv.get('kind'): tag(cr, kv['kind'], kv.get('line', ''), ease(seg(t, 0.2, 0.7)))


def rivet(cr, t, d, kv):
    """How the crack at hatch 14 began, after the letter of 19 March 1970. s1..s4 = stage times; s5 = the crack."""
    paper(cr, 'ONE RIVET HOLE, AS THE INVESTIGATING OFFICER BELIEVED IT WAS MADE'); T = [fl(kv, 's%d' % i, x) for i, x in ((1, 0.2), (2, 2.4), (3, 4.2), (4, 6.0), (5, 99))]; cx, cy, r = 700, 560, 150
    cr.set_source_rgba(*hexc('#B9B4A8'), 1); cr.rectangle(300, 240, 800, 640); cr.fill(); cr.set_source_rgba(*PEN, 1); cr.set_line_width(6); cr.rectangle(300, 240, 800, 640); cr.stroke()
    f2, f3, f4, f5 = [ease(seg(t, x, x + 0.8)) for x in T[1:]]; off = -92
    # the first hole, too high; then weld; then the hole cut again in the right place, with a gap left at the top
    cr.set_source_rgba(*DARK, 1); cr.arc(cx, cy + off, r, 0, 2 * math.pi); cr.fill()
    if f2 > 0:
        cr.save(); cr.arc(cx, cy + off, r + 2, 0, 2 * math.pi); cr.clip(); cr.set_source_rgba(*hexc('#8C8577'), 1); cr.rectangle(cx - r - 4, cy + off - r - 4, (2 * r + 8) * f2, 2 * r + 8); cr.fill()
        cr.set_source_rgba(*hexc('#6E685C'), f2); cr.set_line_width(5)
        for i in range(9): cr.arc(cx - r + 30 + i * 36, cy + off + 10, 60, 2.2, 4.1); cr.stroke()
        cr.restore()
    if f3 > 0: cr.set_source_rgba(*DARK, 1); cr.arc(cx, cy, r * f3, 0, 2 * math.pi); cr.fill()
    if f4 > 0:
        out = [(-128, 12), (-122, 26), (-112, 20), (-104, 38), (-95, 48), (-88, 40), (-80, 52), (-70, 30), (-62, 24), (-54, 8)]; cr.set_source_rgba(*DARK, f4)
        cr.move_to(cx + (r - 3) * math.cos(math.radians(-130)), cy + (r - 3) * math.sin(math.radians(-130)))
        for an, q in out: cr.line_to(cx + (r + q * f4) * math.cos(math.radians(an)), cy + (r + q * f4) * math.sin(math.radians(an)))
        cr.line_to(cx + (r - 3) * math.cos(math.radians(-52)), cy + (r - 3) * math.sin(math.radians(-52))); cr.arc_negative(cx, cy, r - 3, math.radians(-52), math.radians(-130)); cr.close_path(); cr.fill()
        cr.set_source_rgba(*MARK, f4); cr.set_line_width(7); cr.arc(cx + 6, cy - r - 14, 118, 0, 2 * math.pi * f4); cr.stroke()
    if f5 > 0:
        cr.set_source_rgba(*MARK, 1); cr.set_line_width(9); cr.set_line_join(cairo.LINE_JOIN_ROUND); pts = [(14, -r - 50), (4, -r - 82), (18, -r - 112), (8, -r - 142), (16, -r - 170)]; n = 1 + f5 * (len(pts) - 1); cr.move_to(cx + pts[0][0], cy + pts[0][1])
        for i in range(1, len(pts)):
            g = min(1, max(0, n - i)); a_, b_ = pts[i - 1], pts[i]; cr.line_to(cx + a_[0] + (b_[0] - a_[0]) * g, cy + a_[1] + (b_[1] - a_[1]) * g)
        cr.stroke()
    L = [('The hole does not line up', T[0]), ('It is filled with weld', T[1]), ('And cut to size again', T[2]), ('The weld leaves gaps', T[3]), ('Years later, a crack', T[4])]
    cur = max([i for i, (_n, x) in enumerate(L) if t >= x], default=0)
    for i, (n, x) in enumerate(L):
        a = ease(seg(t, x, x + 0.4))
        if a > 0: big_(cr, n, 1180, 350 + i * 104, 46, a * (1 if i == cur else 0.55), MARK if i >= 3 else PEN)
    tag(cr, 'DRAWING', 'After the letter of 19 March 1970, page 298 of 407. Not to scale', ease(seg(t, 0.2, 0.7)))


def gap(cr, t, d, kv):
    """The 1970 book on the table, and the place where the 1975 book would lie."""
    fr = table(0, 0, 1.0 + 0.012 * t); draw_page(fr, 'p002', 620, 520, 440, -2); put(cr, fr, True); a = ease(seg(t, fl(kv, 'at', 0.5), fl(kv, 'at', 0.5) + 0.7)); x, y, w, h = 1080, 108, 440, 826
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.rotate(math.radians(2)); cr.set_source_rgba(0, 0, 0, 0.18 * a); cr.rectangle(-w / 2, -h / 2, w, h); cr.fill(); cr.set_source_rgba(*MARK, a); cr.set_line_width(5); cr.set_dash([20, 14]); cr.rectangle(-w / 2, -h / 2, w, h); cr.stroke(); cr.set_dash([])
    font(cr, DISP, 120, True); cr.set_source_rgba(*INK, a); ctext(cr, '1975', 0, -10); font(cr, SANS, 32, True); cr.set_source_rgba(*INK2, a); ctext(cr, 'on the receipt,', 0, 60); ctext(cr, 'not in the scan', 0, 102); cr.restore()
    over(cr, t, d, kv); tag(cr, 'FILE', 'The 1970 hull inspection book, page 2 of 407', ease(seg(t, 0.2, 0.7)))


# ---------------------------------------------------------------- asks, QR, end screen
def asks(cr, t, d, kv):
    if kv.get('ask'):
        a = ease(seg(t, 0.7, 1.2)) * (1 - ease(seg(t, d - 0.5, d))); s_ = kv['ask'].upper(); font(cr, SANS, 34, True); w = tw(cr, s_, 3); x = W / 2 - (w + 120) / 2; y = fl(kv, 'asky', 860)
        cr.set_source_rgba(*DARK, 0.9 * a); rrect(cr, x, y, w + 120, 86, 10); cr.fill(); cr.set_source_rgba(*INK, a); cr.set_line_width(3.5); cr.rectangle(x + 30, y + 26, 34, 34); cr.stroke(); p = ease(seg(t, 1.5, 2.0))
        if p > 0: cr.set_source_rgba(*MARK, a); cr.set_line_width(7); cr.move_to(x + 34, y + 44); cr.line_to(x + 34 + 11 * min(1, p * 2), y + 44 + 11 * min(1, p * 2)); (cr.line_to(x + 45 + 26 * (p - 0.5) * 2, y + 55 - 36 * (p - 0.5) * 2) if p > 0.5 else None); cr.stroke()
        cr.set_source_rgba(*INK, a); font(cr, SANS, 34, True); text(cr, s_, x + 88, y + 55, 3)
    if kv.get('_kind') == 'hatchx' and kv.get('read'): r0 = fl(kv, 'rat', 1.0); reading(cr, kv['read'], ease(seg(t, r0, r0 + 0.35)), kv.get('who', 'IT READS'), fl(kv, 'rs', 44), float(kv['ry']) if kv.get('ry') else None)
    if kv.get('qr') == 'corner': qr_corner(cr, t, d)


@functools.lru_cache(None)
def qr_matrix():
    import segno
    return [[bool(c) for c in row] for row in segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m').matrix]


def draw_qr(cr, x0, y0, size, a):
    m = qr_matrix(); n = len(m); q = 3; cell = size / (n + 2 * q); cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill(); cr.set_source_rgba(0, 0, 0, a)
    for i, row in enumerate(m):
        for j, v in enumerate(row):
            if v: cr.rectangle(x0 + (j + q) * cell, y0 + (i + q) * cell, cell + 0.4, cell + 0.4)
    cr.fill()


def qr_corner(cr, t, d):
    a = ease(seg(t, 0.8, 1.3)) * (1 - ease(seg(t, d - 0.5, d)))
    if a <= 0: return
    size = 340; x0 = W - 60 - size; y0 = 52; cr.set_source_rgba(*DARK, 0.92 * a); rrect(cr, x0 - 344, y0 - 10, size + 354, size + 20, 8); cr.fill(); draw_qr(cr, x0, y0, size, a); xr = x0 - 30
    font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, a); rtext(cr, 'THE SHIPWRECK ATLAS', xr, y0 + 104, 1.6); font(cr, SANS, 40, True); cr.set_source_rgba(*INK, a); rtext(cr, '50 WRECKS', xr, y0 + 158, 2); cr.set_source_rgba(*MARK, a); cr.rectangle(xr - 64, y0 + 182, 64, 5); cr.fill()
    font(cr, SANS, 17, True); cr.set_source_rgba(*INK2, a); rtext(cr, 'Scan the code, or', xr, y0 + 226); rtext(cr, 'see the description', xr, y0 + 252)


def end(cr, t, d, kv):
    fr = table(0, 0, 1.0); draw_page(fr, 'p001', 560, 560, 1020, -3, 1.0); put(cr, fr * 0.62, True); a = ease(seg(t, 0.3, 1.0)); bw, bh = 768, 432; bx, by = W - 140 - bw, 150
    cr.set_source_rgba(*DARK, 0.88 * a); rrect(cr, bx - 14, by - 14, bw + 28, bh + 28, 8); cr.fill(); cr.set_source_rgba(*INK2, 0.8 * a); cr.set_line_width(3); cr.set_dash([14, 10]); rrect(cr, bx, by, bw, bh, 6); cr.stroke(); cr.set_dash([])
    cr.set_source_rgba(*DARK, 0.86 * a); rrect(cr, 110, 150, 760, 330, 8); cr.fill(); font(cr, SANS, 26, True); cr.set_source_rgba(*MARK, a); text(cr, 'WATCH NEXT', 158, 222, 3); font(cr, DISP, 62, True); cr.set_source_rgba(*INK, a); text(cr, 'Down to the wreck,', 156, 308); text(cr, 'and a hidden mountain', 156, 382); font(cr, SANS, 26); cr.set_source_rgba(*INK2, a); text(cr, 'Our film on the Edmund Fitzgerald', 158, 436)
    size = 390; qx, qy = 158, 560; cr.set_source_rgba(*DARK, 0.86 * a); rrect(cr, 110, 530, 850, 450, 8); cr.fill(); draw_qr(cr, qx, qy, size, a); x = qx + size + 46
    font(cr, SANS, 21, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE GREAT LAKES', x, qy + 76, 1.4); text(cr, 'SHIPWRECK ATLAS', x, qy + 106, 1.4); font(cr, DISP, 64, True); cr.set_source_rgba(*INK, a); text(cr, '50 wrecks', x - 2, qy + 190); cr.set_source_rgba(*MARK, a); cr.rectangle(x, qy + 218, 70, 6); cr.fill()
    font(cr, SANS, 25); cr.set_source_rgba(*INK2, a); text(cr, 'Scan the code, or use', x, qy + 276); text(cr, 'the link in the', x, qy + 310); text(cr, 'description', x, qy + 344)


SHOTS = {'page': page, 'desk': desk, 'pic': pic, 'ship': ship, 'hatch5': hatch5, 'loadline': loadline, 'hatchx': hatchx, 'count': count,
         'weigh': weigh, 'joints': joints, 'keel': keel, 'tanks': tanks, 'knocks': knocks, 'days': days, 'depth': depth, 'missing': missing,
         'saying': saying, 'rivet': rivet, 'gap': gap, 'end': end, 'touch': touch, 'prop': prop, 'lock': lock, 'rhythm': rhythm, 'zones': zones}


def render_spec(desc, key):
    kind, kv = spec(desc); kv['_key'] = key; kv['_kind'] = kind; fn = SHOTS[kind]

    def go(cr, t, d):
        fn(cr, t, d, kv); asks(cr, t, d, kv)
    return go


import re as _re


def sync(desc, shot, tl, al):
    """Replace every ~word_word(#n)(+x) by the moment that phrase is spoken, in seconds from the start of the shot."""
    if '~' not in desc: return desc
    words, st = al[str(shot['sec'])]['words'], al[str(shot['sec'])]['start']; k0 = shot.get('word', 0); sec = next((q for q in tl['sections'] if q['sec'] == shot['sec']), None) if tl else None

    def when(k):
        if not sec: return st[k] - shot.get('t', st[k0])
        b = [(at, e) for at, e, kk in sec['inserts'] if kk <= k]; x = st[k]
        if b: x = max(x, max(at for at, _ in b))
        return sec['start'] + x + sum(e for _, e in b) - shot['T']

    def f(m):
        p = m[1].split('_'); n = int(m[2] or 1); c = 0
        for k in range(k0, len(words) - len(p) + 1):
            if words[k:k + len(p)] == p:
                c += 1
                if c == n: return '%.2f' % max(0.05, when(k) + float(m[3] or 0))
        raise KeyError((shot.get('gid'), m[0]))
    return _re.sub(r"~([a-z']+(?:_[a-z']+)*)(?:#(\d))?([+-][\d.]+)?", f, desc)


_PREV = {}


def fx(g):
    """Quiet sounds for a shot: [(seconds, 'paper' | 'pencil' | 'knock' | 'tick')], from the same word-synced spec as the picture."""
    kind, kv = spec(_PREV[g['gid']][1]); before = _PREV[g['gid']][0]; ev = []; T = lambda x: float(x.partition('@')[2] or 0.6)
    if kind == 'page' and not (before[0] == 'page' and before[1].get('p') == kv['p']): ev.append((0.0, 'paper'))
    if kind == 'desk': ev += [(float(i.split(',')[-1]), 'paper') for i in kv['items'].split('|')]
    if kind in ('page', 'desk') and kv.get('hl'): ev += [(max(0, T(h)), 'pencil') for h in kv['hl'].split('|')]
    if kind == 'ship': ev += [(T(m), 'pencil') for m in kv.get('marks', '').split('|') if m and T(m) >= 0] + ([(T(kv['ring']), 'pencil')] if kv.get('ring') else [])
    if kind == 'knocks': ev += [(float(x), 'tick' if kv.get('quick') else 'knock') for x in kv['at'].split(',') if float(x) >= 0]
    if kv.get('hit') and not kv.get('keep') and kind in ('pic', 'page', 'touch', 'prop'): ev.append((float(kv['hit']), 'knock'))
    if kind == 'prop': ev += [(float(kv.get('hit', 0.5)) + 0.14 + 0.24 * i, 'tick') for i in range(4)]
    if kind == 'zones': ev += [(float(kv['t1']), 'pencil'), (float(kv['t2']), 'pencil')]
    if kind == 'rhythm': ev += [(float(x) + 0.3, 'pencil') for x in kv.get('r', '').split(',') if x and float(x) >= 0] + ([(float(kv['stop']), 'knock')] if kv.get('stop') else [])
    if kind == 'days': ev += [(0.15, 'paper')]
    if kind == 'missing': ev += [(float(x), 'pencil') for x in kv['at'].split(',')] + [(float(kv['n1']), 'knock'), (float(kv['n2']), 'knock')]
    if kind == 'gap': ev += [(0.0, 'paper'), (float(kv.get('at', 0.5)), 'knock')]
    if kind == 'hatch5': ev += [(float(kv.get('c0', 0.5)) + i * float(kv.get('cs', 0.16)), 'tick') for i in range(16)]
    if kind == 'hatchx' and kv.get('mode') == 'give': ev.append((float(kv.get('g', 2.4)), 'knock'))
    return [(t, k) for t, k in ev if t < g['dur_final'] - 0.1]


def _build():
    a = os.path.join(V17, 'voice', 'word-timings.json'); al = json.load(open(a)) if os.path.exists(a) else None
    p = os.path.join(os.environ.get('BUILD_DIR', os.path.join(V17, 'build')), 'timeline.json'); tl = json.load(open(p)) if os.path.exists(p) else None
    if tl and al:
        last = ('', {})
        for s in tl['shots']:
            if s.get('kind') == 'G': d = sync(s['desc'], s, tl, al); G[s['gid']] = render_spec(d, s['gid']); _PREV[s['gid']] = (last, d); last = spec(d)


_build()
