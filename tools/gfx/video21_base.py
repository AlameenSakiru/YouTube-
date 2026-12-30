"""Small helpers shared by the graphics of video 21 (time curves, text, shapes, pictures, finding the moment a word is spoken).
Taken over unchanged from tools/gfx/video20_base.py, so that this film does not depend on the kit of another one."""
import os, json, math, functools, re
import numpy as np
import cairo
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H, FPS = 1920, 1080, 30
_IMG, _HALF = {}, {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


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


def font(cr, fam, size):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)
    o = cairo.FontOptions(); o.set_hint_style(cairo.HINT_STYLE_NONE); o.set_hint_metrics(cairo.HINT_METRICS_OFF); o.set_antialias(cairo.ANTIALIAS_GRAY); cr.set_font_options(o)


def tw(cr, s, ls=0): return sum(cr.text_extents(c).x_advance for c in s) + ls * max(0, len(s) - 1) if ls else cr.text_extents(s).x_advance


def text(cr, s, x, y, ls=0):
    if not ls: cr.move_to(x, y); cr.show_text(s); return
    for c in s: cr.move_to(x, y); cr.show_text(c); x += cr.text_extents(c).x_advance + ls


def wrap(cr, s, width):
    o, l = [], ''
    for w in s.split():
        if l and tw(cr, l + ' ' + w) > width: o.append(l); l = w
        else: l = (l + ' ' + w).strip()
    return o + [l] if l else o


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()


def poly(cr, P, close=True):
    cr.new_sub_path(); cr.move_to(*P[0]); [cr.line_to(*q) for q in P[1:]]; close and cr.close_path()


def pixels(cr):
    s = cr.get_target(); s.flush(); return np.ndarray((s.get_height(), s.get_width(), 4), np.uint8, s.get_data()), s


def blit(cr, rgb, x=0, y=0):
    b = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGRA); cr.set_source_surface(cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0], b.shape[1] * 4), x, y); cr.paint()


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
