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
    if sh > 0:
        q = np.array([[0, 0], [pw, 0], [pw, ph], [0, ph]], np.float64) @ M[:, :2].T + M[:, 2]
        off = 0.012 * wpx * sh + 5
        m = np.zeros((H // 4, W // 4), np.float32); cv2.fillPoly(m, [np.round((q + [off * 0.7, off]) / 4 * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4)
        m = cv2.GaussianBlur(m, (0, 0), max(1.5, 0.010 * wpx / 4 + 1.5)); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
        fr *= (1 - 0.62 * a * m)
    x = math.log2(max(1e-6, 2 / s)) if s < 2 else 0; x = min(3, max(0, x)); k = int(x); f = x - k
    k2 = min(3, k + 1); parts = [(k, 1 - f)] + ([(k2, f)] if f > 0.02 and k2 != k else [])
    if len(parts) == 1: parts = [(k, 1.0)]
    acc = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    for kk, wt in parts:
        L, A = lv[kk]; sc = 2 / 2 ** kk; T = np.array([[1 / sc, 0, -3 / sc], [0, 1 / sc, -3 / sc], [0, 0, 1]])
        MM = (np.vstack([M, [0, 0, 1]]) @ T)[:2]
        acc += wt * cv2.warpAffine(L, MM, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        al += wt * cv2.warpAffine(A, MM, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32) / 255
    al = (al * a)[:, :, None]; fr *= (1 - al); fr += acc * al
    return M


def table(dx=0.0, dy=0.0, z=1.0):
    T = table_tex(); th, tw_ = T.shape[:2]
    M = np.array([[z, 0, W / 2 - z * tw_ / 2 + dx], [0, z, H / 2 - z * th / 2 + dy]], np.float64)
    return cv2.warpAffine(T, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


def put(cr, fr, lit=True):
    if lit: fr = fr * (0.90 + 0.10 * light()) if lit == 'page' else fr * light()
    cr.set_source_surface(surf_from_rgb(np.clip(fr, 0, 255).astype(np.uint8)), 0, 0); cr.paint()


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


def wob(k): return 1.6 * math.sin(k * 2.1) + 1.1 * math.sin(k * 5.3 + 1)


def draw_hl(cr, M, pw, ph, items, t):
    """Our marks on a page, always orange. box | under | circle | arrow, page fractions, drawn from time T."""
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
    im = load(os.path.join(ROOT, kv['file'])); z0, z1 = [float(v) for v in kv.get('z', '1.02>1.10').split('>')]
    kenburns(cr, im, t, d, z0, z1, fl(kv, 'fx', 0.5), fl(kv, 'fy', 0.5), fl(kv, 'k', 1.0))
    if kv.get('read'): reading(cr, kv['read'], ease(seg(t, fl(kv, 'rat', 0.8), fl(kv, 'rat', 0.8) + 0.5)), kv.get('who', ''), int(kv.get('rs', 44)))
    over(cr, t, d, kv); tag(cr, kv.get('kind', 'ILLUSTRATION'), kv.get('line', ''), ease(seg(t, 0.2, 0.7)))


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
        cr.set_source_rgba(*DARK, 0.84 * a); rrect(cr, 56, 52, w + 60, 62, 6); cr.fill(); cr.set_source_rgba(*MARK, a); cr.rectangle(56, 52, 8, 62); cr.fill()
        cr.set_source_rgba(*INK, a); text(cr, kv['note'], 88, 93)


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


SHOTS = {'page': page, 'desk': desk, 'pic': pic, 'ship': ship, 'hatch5': hatch5}


def render_spec(desc, key):
    kind, kv = spec(desc); kv['_key'] = key; fn = SHOTS[kind]
    return lambda cr, t, d: fn(cr, t, d, kv)


def _build():
    p = os.path.join(V17, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V17, 'shots-untimed.json')
    if not os.path.exists(p): return
    for s in json.load(open(p)):
        if s.get('kind') == 'G': G[s['gid']] = render_spec(s['desc'], s['gid'])


_build()
