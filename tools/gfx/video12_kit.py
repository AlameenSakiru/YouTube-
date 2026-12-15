"""Drawing kit for video 12 (the City of Bangor, 1926-27, and the Senator, 1929). The graphics are in video12.py.

The look is THE MORGUE, new for the channel: a newspaper's clippings library. Cream newsprint and black ink, headlines in
a 1920s news serif (Liberation Serif Bold), quotes in a book serif (Bitstream Charter italic), source labels typed on
paper slips (Courier 10 Pitch), one accent: red pencil, used to underline the words that matter in the real clippings.
Maps are old charts: paper land, pale grey-blue water, ink shorelines. Drawings are ink line work on paper; night and fog
scenes are dark, but keep the same ink style. Every picture carries a typed source slip at the bottom left.
"""
import math, os, json, re
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
from style import W, H, ease_out, ease_in_out, ramp
import maps
from maps import View, _poly
from video11_kit import _font, _w, wrap, polyline, rrect, dot, line, kenburns, to_surface, shores, rivers

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
V12 = os.path.join(ROOT, 'video-12')
FOOT = os.path.join(V12, 'footage')

# ---------------------------------------------------------------- palette and type
PAPER = (0.925, 0.900, 0.835)
DESK = (0.20, 0.17, 0.14)
INK = (0.10, 0.09, 0.08)
GREY = (0.40, 0.38, 0.35)
RED = (0.74, 0.12, 0.09)
LAKE = (0.74, 0.79, 0.80)
LAKE_D = (0.46, 0.55, 0.58)
LAND = (0.93, 0.905, 0.84)
NIGHT = (0.07, 0.085, 0.10)
FOG = (0.72, 0.74, 0.74)
SNOW = (0.96, 0.96, 0.95)
HEAD, BODY, TYPE, SANS = 'Liberation Serif', 'Bitstream Charter', 'Courier 10 Pitch', 'Inter'

G = {}


def reg(gid):
    def deco(fn):
        def run(cr, t, d, fn=fn):
            k = max(1.0, 3.0 / max(d, 0.5))
            fn(cr, t * k, d * k)
        G[gid] = run; return fn
    return deco


def fade(t, start, dur=0.45):
    return ramp(t, start, dur) if t is not None else 1.0


def txt(cr, s, x, y, fam, size, col=INK, a=1.0, align='left', bold=False, italic=False, tr=0.0):
    if a <= 0: return 0
    _font(cr, fam, size, bold=bold, italic=italic)
    w = _w(cr, s, tr)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    cr.set_source_rgba(*col, a)
    if tr == 0:
        cr.move_to(x, y); cr.show_text(s)
    else:
        for ch in s:
            cr.move_to(x, y); cr.show_text(ch); x += cr.text_extents(ch).x_advance + tr
    return w


def headline(cr, s, x, y, size, col=INK, align='left', t=None, start=0.0, rise=10):
    a = fade(t, start)
    return txt(cr, s, x, y + (1 - a) * rise, HEAD, size, col, a, align, bold=True, tr=size * 0.01)


def typed(cr, s, x, y, size, col=INK, align='left', t=None, start=0.0, a_max=1.0, bold=True):
    a = fade(t, start) * a_max
    return txt(cr, s, x, y, TYPE, size, col, a, align, bold=bold, tr=size * 0.04)


# ---------------------------------------------------------------- paper
_TEX = {}


def paper_tex(col=PAPER, seed=3, dark=0.0):
    """A newsprint texture: mottling, fine grain and a few fibres. Cached per colour."""
    key = (col, seed, dark)
    if key in _TEX: return _TEX[key]
    rng = np.random.default_rng(seed)
    low = rng.normal(0, 1, (H // 24 + 2, W // 24 + 2)).astype(np.float32)
    low = np.asarray(Image.fromarray(((low * 30) + 128).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) - 128
    fine = rng.normal(0, 5, (H, W)).astype(np.float32)
    base = np.array(col, np.float32) * 255
    a = base[None, None, :] + (low * 0.18 + fine)[..., None]
    yy, xx = np.mgrid[0:H, 0:W]
    vig = 1 - (0.20 + dark) * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.4
    a = (a * vig[..., None]).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(a)
    _TEX[key] = im
    return im


def paper_bg(cr, col=PAPER, seed=3, dark=0.0):
    cr.set_source_surface(to_surface(np.asarray(paper_tex(col, seed, dark))), 0, 0); cr.paint()


def vignette(cr, a=0.45):
    g = cairo.RadialGradient(W / 2, H / 2, 320, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a); cr.set_source(g); cr.paint()


def rule(cr, x0, x1, y, col=INK, a=1.0, double=True):
    line(cr, x0, y, x1, y, col, a, 3)
    if double: line(cr, x0, y + 7, x1, y + 7, col, a, 1.2)


# ---------------------------------------------------------------- slips, pencil and stamps
def tag(cr, s, t=None, start=0.3, x=56, y=H - 84, align='left'):
    """The typed source slip every picture carries, bottom left."""
    a = fade(t, start, 0.5)
    if a <= 0 or not s: return
    _font(cr, TYPE, 22, bold=True)
    w = _w(cr, s, 0.8) + 30
    if align == 'right': x -= w
    cr.set_source_rgba(0, 0, 0, 0.35 * a); cr.rectangle(x + 4, y + 5, w, 40); cr.fill()
    cr.set_source_rgba(0.95, 0.93, 0.86, 0.96 * a); cr.rectangle(x, y, w, 40); cr.fill()
    txt(cr, s, x + 15, y + 27, TYPE, 22, INK, a, bold=True, tr=0.8)


def pencil_line(cr, x0, x1, y, prog, col=RED, a=0.9, width=5, seed=0):
    """A hand-drawn red pencil underline, drawn left to right as prog goes 0 to 1."""
    if prog <= 0: return
    rng = np.random.default_rng(seed)
    n = 14; pts = []
    for k in range(n + 1):
        f = k / n
        pts.append((x0 + (x1 - x0) * f, y + 2.5 * math.sin(f * 5 + seed) + rng.normal(0, 0.6)))
    polyline(cr, pts, col, a, width, None, prog)


def pencil_box(cr, x0, y0, x1, y1, prog, col=RED, a=0.85, width=5):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2 + 22, (y1 - y0) / 2 + 18
    pts = [(cx + rx * math.cos(th) * (1 + 0.03 * math.sin(th * 3)), cy + ry * math.sin(th)) for th in np.linspace(-2.6, -2.6 + 2 * math.pi + 0.35, 60)]
    polyline(cr, pts, col, a, width, None, prog)


def stamp(cr, s, x, y, t, start, size=64, col=RED, ang=-0.08):
    """A red rubber stamp that lands slightly large and settles."""
    a = ramp(t, start, 0.18)
    if a <= 0: return
    k = 1 + 0.25 * (1 - ease_out(ramp(t, start, 0.3)))
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(k, k)
    _font(cr, HEAD, size, bold=True); w = _w(cr, s, size * 0.05)
    cr.rectangle(-w / 2 - 28, -size * 0.98, w + 56, size * 1.38); cr.set_source_rgba(*col, a * 0.9); cr.set_line_width(6); cr.stroke()
    txt(cr, s, -w / 2, 0, HEAD, size, col, a * 0.9, bold=True, tr=size * 0.05)
    cr.restore()


# ---------------------------------------------------------------- photos
_IMG = {}


def find_file(name, folders=('photos', 'clippings', '')):
    for folder in folders:
        for ext in ('.jpg', '.jpeg', '.png', '.webp'):
            p = os.path.join(FOOT, folder, name + ext)
            if os.path.exists(p): return p
    return None


def trim_borders(im):
    """Trim the dark film edges of glass-plate scans (Library of Congress) and plain scan margins."""
    g = np.asarray(im.convert('L'), np.float32)
    def cut(prof, n):
        k = 0
        while k < n * 0.08 and (prof[k] < 60 or prof[k] > 246): k += 1
        return k
    cols, rows = g.mean(0), g.mean(1)
    l = cut(cols, len(cols)); r = cut(cols[::-1], len(cols)); t_ = cut(rows, len(rows)); b = cut(rows[::-1], len(rows))
    pad = 6
    return im.crop((l + pad if l else 0, t_ + pad if t_ else 0, im.width - (r + pad if r else 0), im.height - (b + pad if b else 0)))


def load(name, mode='RGB', folders=('photos', 'clippings', '')):
    key = (name, mode)
    if key in _IMG: return _IMG[key]
    p = find_file(name, folders)
    im = Image.open(p).convert(mode) if p else None
    if im is not None and 'photos' in folders and '/photos/' in p: im = trim_borders(im)
    _IMG[key] = im
    return im


def old_tone(rgb, t, grain=7):
    """Black-and-white prints and wire photos: warm paper tone, light grain, soft vignette."""
    a = np.asarray(rgb, np.float32)
    if a.ndim == 3: a = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    rng = np.random.default_rng(int(t * 24) + 11)
    a = a + rng.normal(0, grain, a.shape)
    tone = np.array((1.0, 0.965, 0.89), np.float32)
    lo = np.array((20, 18, 15), np.float32)
    out = lo + (a[..., None] / 255.0) * (255 * tone - lo)
    return out.clip(0, 255).astype(np.uint8)


def is_color(im):
    a = np.asarray(im.resize((64, 64)), np.float32)
    return float(np.abs(a[..., 0] - a[..., 2]).mean()) > 12


def photo(cr, t, d, name, tagline, fx=0.5, fy=0.5, z0=1.0, z1=1.12, label=None, stamp_=None, keep_color=None):
    f = t / max(d, 0.1)
    im = load(name)
    if im is None:
        paper_bg(cr); headline(cr, 'MISSING: ' + name, W / 2, H / 2, 40, RED, 'center'); return
    key = ('soft', name)
    if im.width < 2400 and not is_color(im):
        if key not in _IMG:
            g = im.convert('L').filter(ImageFilter.GaussianBlur(1.3))
            g = ImageEnhance.Contrast(g).enhance(0.86)
            _IMG[key] = g.resize((im.width * 2, im.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2)).convert('RGB')
        im = _IMG[key]
    fr = kenburns(im, f, fx, fy, z0, z1)
    colour = is_color(im) if keep_color is None else keep_color
    rgb = np.asarray(fr, np.uint8) if colour else old_tone(fr, t)
    cr.set_source_surface(to_surface(rgb), 0, 0); cr.paint()
    vignette(cr, 0.42)
    if label:
        a = fade(t, 0.5)
        g = cairo.LinearGradient(0, 0, 0, 260); g.add_color_stop_rgba(0, 0, 0, 0, 0.55 * a); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.set_source(g); cr.rectangle(0, 0, W, 260); cr.fill()
        headline(cr, label, 90, 150, 76, (0.97, 0.95, 0.90), t=t, start=0.5)
    if stamp_: stamp(cr, stamp_, W - 430, H / 2 + 60, t, 0.9, 80)
    tag(cr, tagline, t, 0.35)


# ---------------------------------------------------------------- clippings
_IDX = None


def clip_index():
    global _IDX
    if _IDX is None:
        _IDX = json.load(open(os.path.join(FOOT, 'clippings', 'index.json')))
    return _IDX


def _norm(s):
    return re.sub(r'[^a-z0-9$]', '', s.lower())


def find_phrase(name, phrase):
    """Boxes (one per text line) of `phrase` in clipping `name`, in clipping pixels, from the OCR word positions.
    Punctuation-only words are skipped and small OCR errors are tolerated."""
    import difflib
    lines = clip_index()[name]['words']
    words, line_of = [], []
    for li, ln in enumerate(lines):
        for w in ln:
            if _norm(w[0]): words.append(w); line_of.append(li)
    toks = [_norm(w[0]) for w in words]
    target = [_norm(x) for x in phrase.split() if _norm(x)]
    def same(a, b):
        return a == b or (len(b) > 3 and (b in a or a in b)) or difflib.SequenceMatcher(None, a, b).ratio() >= 0.72
    best, span = 0, None
    for i in range(len(toks)):
        if not same(toks[i], target[0]) and not (len(target) > 1 and same(toks[i], target[1])): continue
        j, k, hits, miss = i, 0, 0, 0
        while j < len(toks) and k < len(target) and miss <= 2:
            if same(toks[j], target[k]): hits += 1; j += 1; k += 1
            elif k + 1 < len(target) and same(toks[j], target[k + 1]): k += 1; miss += 1
            else: j += 1; k += 1; miss += 1
        if hits > best: best, span = hits, (i, j)
    if span is None or best < max(1, len(target) * 0.6): return []
    boxes = {}
    for i in range(*span):
        li = line_of[i]; w = words[i]
        x0, y0, x1, y1 = w[1], w[2], w[1] + w[3], w[2] + w[4]
        b = boxes.get(li)
        boxes[li] = (min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1)) if b else (x0, y0, x1, y1)
    return [boxes[k] for k in sorted(boxes)]


def newsprint(im_l):
    """A scanned clipping (greyscale) recoloured as newsprint: ink on cream."""
    a = np.asarray(ImageOps.autocontrast(im_l, cutoff=1), np.float32) / 255.0
    ink = np.array(INK) * 255; pap = np.array((0.94, 0.92, 0.85)) * 255
    rgb = ink[None, None, :] + a[..., None] * (pap - ink)[None, None, :]
    return Image.fromarray(rgb.clip(0, 255).astype(np.uint8))


def clipping(cr, t, d, name, find=None, focus=None, z0=1.0, z1=None, source=None, ang=-0.012):
    """A real newspaper clipping on the desk. The camera moves to the phrase and a red pencil underlines it."""
    idx = clip_index().get(name)
    im = load(name, 'L', ('clippings',))
    if im is None or idx is None:
        paper_bg(cr); headline(cr, 'MISSING: ' + name, W / 2, H / 2, 40, RED, 'center'); return
    paper_bg(cr, DESK, seed=7, dark=0.25)
    cw, ch = im.size
    fit = min((W - 260) / cw, (H - 220) / ch)
    boxes = find_phrase(name, find) if find else []
    if boxes:
        bx0 = min(b[0] for b in boxes); by0 = min(b[1] for b in boxes); bx1 = max(b[2] for b in boxes); by1 = max(b[3] for b in boxes)
        tx, ty = (bx0 + bx1) / 2, (by0 + by1) / 2
        need = min((W * 0.78) / max(60, bx1 - bx0), (H * 0.55) / max(30, by1 - by0))
        zf = min(max(fit * 1.05, need), fit * 3.2, 2.6)
    else:
        tx, ty = cw / 2, (ch * 0.15 if focus == 'top' else ch * 0.85 if focus == 'bottom' else ch / 2)
        zf = fit * (z1 or 1.08)
    if focus == 'top' and not boxes: ty = ch * 0.2
    f = ease_in_out(min(1, t / max(1.2, d * 0.45)))
    s0 = fit * z0; s = s0 + (zf - s0) * f
    cx = cw / 2 + (tx - cw / 2) * f; cy = ch / 2 + (ty - ch / 2) * f
    cx += t * 1.2; cy += t * 0.6                                     # a slow drift keeps it alive
    key = ('np', name)
    if key not in _IMG: _IMG[key] = newsprint(im)
    src = _IMG[key]
    cr.save(); cr.translate(W / 2, H / 2 - 10); cr.rotate(ang); cr.scale(s, s); cr.translate(-cx, -cy)
    cr.set_source_rgba(0, 0, 0, 0.45); cr.rectangle(10 / s, 14 / s, cw, ch); cr.fill()
    cr.set_source_surface(to_surface(np.asarray(src)), 0, 0); cr.paint()
    if boxes:
        p0 = d * 0.42; n = len(boxes)
        for k, (x0, y0, x1, y1) in enumerate(boxes):
            prog = ramp(t, p0 + k * 0.35, 0.55)
            pencil_line(cr, x0 - 4, x1 + 4, y1 + 5 / s * 2, prog, width=max(3, 6 / s), seed=k + 1)
    cr.restore()
    vignette(cr, 0.35)
    tag(cr, (source or idx['source']).upper() + ' · LIBRARY OF CONGRESS', t, 0.35)


# ---------------------------------------------------------------- cards, quotes, telegrams
def masthead(cr, t, s='THE CLIPPINGS FILE', y=120):
    a = fade(t, 0.05)
    rule(cr, 140, W - 140, y - 46, INK, a)
    typed(cr, s, W / 2, y, 26, GREY, 'center', a_max=a)
    rule(cr, 140, W - 140, y + 22, INK, a, double=False)


def card(cr, t, d, big=None, sub=None, note=None, rows=None, photo_name=None, dark=False):
    global INK, GREY, RED
    _save = (INK, GREY, RED)
    if dark:
        cr.set_source_rgba(0.02, 0.02, 0.02, 0.62); cr.paint()
        INK, GREY, RED = (0.97, 0.95, 0.90), (0.80, 0.78, 0.74), (0.98, 0.52, 0.45)
    else:
        paper_bg(cr)
    try:
        _card_body(cr, t, d, big, sub, note, rows, photo_name)
    finally:
        INK, GREY, RED = _save


def _card_body(cr, t, d, big, sub, note, rows, photo_name):
    if photo_name:
        im = load(photo_name)
        if im is not None:
            fr = kenburns(im, t / max(d, 0.1), 0.62, 0.62, 1.05, 1.15, (W // 2, H))
            rgb = old_tone(fr, t)
            cr.set_source_surface(to_surface(rgb), W // 2, 0); cr.paint()
            g = cairo.LinearGradient(W // 2, 0, W // 2 + 220, 0)
            g.add_color_stop_rgba(0, *PAPER, 1); g.add_color_stop_rgba(1, *PAPER, 0); cr.set_source(g); cr.rectangle(W // 2, 0, 220, H); cr.fill()
    x = 170 if (rows or photo_name) else W / 2
    al = 'left' if (rows or photo_name) else 'center'
    if big:
        size = 220 if len(big) <= 5 else 150 if len(big) <= 9 else 110
        y = H / 2 + size * 0.25 - (40 if sub else 0)
        headline(cr, big, x, y, size, INK, al, t, 0.15, 18)
        if sub: typed(cr, sub, x, y + 90, 40, INK, al, t, 0.45)
        if note:
            for k, ln in enumerate(wrap(cr, note, BODY, 34, 1300, italic=True)):
                txt(cr, ln, x, y + 160 + k * 46, BODY, 34, GREY, fade(t, 0.8), al, italic=True)
        a = fade(t, 0.3)
        if al == 'center': rule(cr, W / 2 - 260, W / 2 + 260, y + 34, RED, a * 0.9, double=False)
    if rows:
        pairs = [rows[i:i + 2] for i in range(0, len(rows), 2)]
        y = H / 2 - len(pairs) * 120 / 2 + 60
        for k, pr in enumerate(pairs):
            at = 0.2 + k * min(0.9, d * 0.6 / max(1, len(pairs)))
            typed(cr, pr[0], x, y + k * 125, 28, RED, t=t, start=at)
            if len(pr) > 1:
                headline(cr, pr[1], x, y + k * 125 + 58, 56 if len(pr[1]) < 30 else 46, INK, t=t, start=at + 0.15, rise=8)


def quote(cr, t, d, text_, who, hl=None, dark=False):
    if dark:
        cr.set_source_rgba(0, 0, 0, 0.55); cr.paint()
    else:
        paper_bg(cr)
    col = (0.96, 0.95, 0.91) if dark else INK
    size = 104 if len(text_) < 40 else 80 if len(text_) < 70 else 64 if len(text_) < 110 else 54
    max_w = 1380
    lines = wrap(cr, '“' + text_.strip() + '”', BODY, size, max_w, italic=True)
    lh = size * 1.3; y0 = H / 2 - len(lines) * lh / 2 + size * 0.35
    words = [w_ for ln in lines for w_ in ln.split()]
    t0, t1 = 0.25, max(0.9, d * 0.55)
    shown = int(len(words) * min(1, max(0, (t - t0) / (t1 - t0)))) + (1 if t >= t0 else 0)
    _font(cr, BODY, size, italic=True); sp = _w(cr, ' ')
    k = 0; x0 = (W - max_w) / 2
    for li, ln in enumerate(lines):
        lw = _w(cr, ln); xx = W / 2 - lw / 2; yy = y0 + li * lh
        for w_ in ln.split():
            ww = _w(cr, w_)
            if k < shown:
                al = 1.0 if k < shown - 1 else min(1, (t - t0) * 4)
                txt(cr, w_, xx, yy, BODY, size, col, al, italic=True)
                if hl and _norm(w_) in [_norm(h) for h in hl.split()]:
                    pencil_line(cr, xx, xx + ww, yy + 14, ramp(t, t1, 0.5), seed=k)
            xx += ww + sp; k += 1
    yb = y0 + len(lines) * lh + 24
    a = fade(t, t1 * 0.7)
    for k2, ln in enumerate(wrap(cr, who.upper(), TYPE, 26, 1300, bold=True)):
        typed(cr, ln, W / 2, yb + k2 * 34, 26, RED if not dark else (0.95, 0.55, 0.50), 'center', a_max=a)


def wire(cr, t, d, lines_):
    """A radio message typed out on a plain message form, letter by letter as it is read."""
    paper_bg(cr, DESK, seed=9, dark=0.25)
    fw, fh = 1320, 720; x0, y0 = (W - fw) / 2, (H - fh) / 2 + 10
    cr.save(); cr.translate(W / 2, H / 2); cr.rotate(0.012); cr.translate(-W / 2, -H / 2)
    cr.set_source_rgba(0, 0, 0, 0.4); cr.rectangle(x0 + 12, y0 + 16, fw, fh); cr.fill()
    cr.set_source_rgb(0.95, 0.91, 0.78); cr.rectangle(x0, y0, fw, fh); cr.fill()
    txt(cr, 'RADIO MESSAGE', x0 + 60, y0 + 80, HEAD, 52, INK, 1, bold=True, tr=6)
    txt(cr, 'LAKE MICHIGAN · 31 OCTOBER 1929', x0 + fw - 60, y0 + 78, TYPE, 24, GREY, 1, 'right', bold=True)
    rule(cr, x0 + 60, x0 + fw - 60, y0 + 110, INK, 1)
    total = sum(len(l) for l in lines_); cps = total / max(1.0, d * 0.75)
    n = int(max(0, t - 0.3) * cps); y = y0 + 190
    for ln in lines_:
        small = ln.startswith('  ')
        for part in wrap(cr, ln.strip(), TYPE, 30 if small else 40, fw - 180, bold=True):
            shown = part[:max(0, n)]; n -= len(part)
            txt(cr, shown, x0 + (110 if small else 70), y, TYPE, 30 if small else 40, GREY if small else INK, 1, bold=True, tr=2)
            y += 52 if small else 62
        y += 18
    cr.restore()
    vignette(cr, 0.3)
    tag(cr, 'MESSAGES AS PRINTED BY THE MILWAUKEE LEADER, 31 OCT 1929 · LIBRARY OF CONGRESS', t, 0.4)


# ---------------------------------------------------------------- charts
def chart(cr, v, res='h', borders=True, lake_labels=True, river=False):
    paper_bg(cr, LAND, seed=5)
    if borders:
        cr.set_line_width(1.3); cr.set_source_rgba(*GREY, 0.45); cr.set_dash([7, 6])
        for a in maps.STATES + maps.COUNTRIES:
            p = v.pts(a); cr.move_to(*p[0])
            for q in p[1:]: cr.line_to(*q)
            cr.stroke()
        cr.set_dash([])
    lakes, isl = shores(res)
    for a in lakes:
        p = v.pts(a)
        if p[:, 0].max() < -50 or p[:, 0].min() > W + 50 or p[:, 1].max() < -50 or p[:, 1].min() > H + 50: continue
        _poly(cr, p); cr.set_source_rgb(*LAKE); cr.fill_preserve()
        cr.set_source_rgba(*INK, 0.85); cr.set_line_width(2.0); cr.stroke()
        for k in (1, 2):                                          # engraved water lines along the shore
            _poly(cr, p); cr.set_source_rgba(*LAKE_D, 0.35 / k); cr.set_line_width(10 * k); cr.stroke()
    for a in isl:
        p = v.pts(a)
        if p[:, 0].max() < -50 or p[:, 0].min() > W + 50 or p[:, 1].max() < -50 or p[:, 1].min() > H + 50: continue
        _poly(cr, p); cr.set_source_rgb(*LAND); cr.fill_preserve()
        cr.set_source_rgba(*INK, 0.8); cr.set_line_width(1.6); cr.stroke()
    if river:
        cr.set_source_rgba(*LAKE_D, 1); cr.set_line_width(max(3, v.scale / 420))
        for a in rivers():
            p = v.pts(a)
            if p[:, 0].max() < 0 or p[:, 0].min() > W or p[:, 1].max() < 0 or p[:, 1].min() > H: continue
            cr.move_to(*p[0])
            for q in p[1:]: cr.line_to(*q)
            cr.stroke()
    if lake_labels:
        sz = max(20, min(40, v.scale / 8))
        for name, (la, lo) in maps.LAKE_LABELS.items():
            x, y = v.xy(la, lo)
            if -200 < x < W + 200 and -50 < y < H + 50: txt(cr, name, x, y, HEAD, sz, LAKE_D, 0.9, 'center', italic=True, tr=sz * 0.25)
    compass(cr, W - 150, 170)
    vignette(cr, 0.3)


def compass(cr, x, y, r=46):
    cr.new_path(); cr.set_source_rgba(*INK, 0.55); cr.set_line_width(1.5)
    cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    cr.move_to(x, y - r - 14); cr.line_to(x + 9, y); cr.line_to(x, y + r + 14); cr.line_to(x - 9, y); cr.close_path()
    cr.set_source_rgba(*INK, 0.6); cr.fill()
    txt(cr, 'N', x, y - r - 22, HEAD, 26, INK, 0.7, 'center', bold=True)


def place(cr, v, la, lo, name, t=None, start=0.0, col=INK, r=7, size=30, align='left', dx=16, dy=10):
    a = fade(t, start)
    if a <= 0: return
    x, y = v.xy(la, lo)
    dot(cr, x, y, r + 2, PAPER, a); dot(cr, x, y, r, col, a)
    off = dx if align == 'left' else -dx if align == 'right' else 0
    _font(cr, HEAD, size, bold=True); w = _w(cr, name)
    xx = x + off - (w if align == 'right' else w / 2 if align == 'center' else 0)
    cr.set_source_rgba(*LAND, 0.75 * a); cr.rectangle(xx - 6, y + dy - size * 0.8, w + 12, size * 1.05); cr.fill()
    txt(cr, name, xx, y + dy, HEAD, size, col, a, bold=True)


def cross(cr, x, y, r, col=RED, a=1.0, width=6):
    line(cr, x - r, y - r, x + r, y + r, col, a, width); line(cr, x - r, y + r, x + r, y - r, col, a, width)


def route(cr, v, pts, t, start, dur, col=RED, width=6, dash=None, a=0.9, head_=22):
    ps = [v.xy(la, lo) for la, lo in pts]
    return polyline(cr, ps, col, a, width, dash, ease_in_out(ramp(t, start, dur)), head_)


# ---------------------------------------------------------------- ships and cars, drawn in ink
def steamer(cr, x, y, L, col=INK, a=1.0, ang=0.0, fill=None, cutaway=False, draft=0.55, masts=True):
    """An 1890s steel freighter in side view, bow to the right: pilothouse forward, engine house and a tall funnel aft,
    two masts. (x, y) is the waterline at the stern; draft is how deep she sits (0 high, 1 deep)."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    hh = L * 0.075; below = hh * (0.2 + 1.2 * draft); above = hh * 1.7 - below
    cr.move_to(0, -above); cr.line_to(L * 0.97, -above - 6); cr.line_to(L, -above + 2); cr.line_to(L * 0.975, below)
    cr.line_to(L * 0.04, below); cr.line_to(0, below * 0.3); cr.close_path()
    cr.set_source_rgba(*(fill or PAPER), a); cr.fill_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(3.2); cr.stroke()
    def box(x0, x1, top, base=-above):
        cr.rectangle(x0, base - top, x1 - x0, top); cr.set_source_rgba(*(fill or PAPER), a); cr.fill_preserve()
        cr.set_source_rgba(*col, a); cr.set_line_width(2.4); cr.stroke()
    box(L * 0.86, L * 0.95, hh * 0.8)                         # forecastle cabin
    box(L * 0.875, L * 0.935, hh * 0.75, -above - hh * 0.8)   # pilothouse
    for k in range(3):                                         # pilothouse windows
        cr.rectangle(L * (0.88 + 0.018 * k), -above - hh * 1.4, L * 0.01, hh * 0.25); cr.set_source_rgba(*col, a); cr.fill()
    box(L * 0.03, L * 0.15, hh * 0.9)                         # engine house aft
    fx = L * 0.075
    cr.rectangle(fx, -above - hh * 3.1, L * 0.028, hh * 2.2); cr.set_source_rgba(*col, a); cr.fill()   # tall funnel
    if masts:
        for mx, mh in ((L * 0.80, hh * 4.2), (L * 0.20, hh * 3.6)):
            line(cr, mx, -above, mx, -above - mh, col, a, 3)
        line(cr, L * 0.80, -above - hh * 4.2, L * 0.99, -above, col, a * 0.6, 1.2)
        line(cr, L * 0.20, -above - hh * 3.6, L * 0.02, -above - hh * 0.9, col, a * 0.6, 1.2)
    for k in range(10):                                        # hatches
        hx = L * (0.22 + 0.06 * k)
        cr.rectangle(hx, -above - 5, L * 0.035, 5); cr.set_source_rgba(*col, a * 0.8); cr.fill()
    cr.restore()
    return above, below


def car(cr, x, y, s, col=INK, a=1.0, ang=0.0, fill=None):
    """A late-1920s closed car in side view, facing right; (x, y) is the ground under the rear wheel; s is its length."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    r = s * 0.11
    cr.move_to(-s * 0.08, -r * 1.2); cr.line_to(-s * 0.08, -s * 0.32); cr.line_to(s * 0.05, -s * 0.48); cr.line_to(s * 0.50, -s * 0.48)
    cr.line_to(s * 0.56, -s * 0.30); cr.line_to(s * 0.86, -s * 0.28); cr.line_to(s * 0.90, -r * 1.2); cr.close_path()
    cr.set_source_rgba(*(fill or INK), a); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(2); cr.stroke()
    for wx in (s * 0.08, s * 0.70):
        cr.arc(wx, -r, r, 0, 2 * math.pi); cr.set_source_rgba(*col, a); cr.fill()
        cr.arc(wx, -r, r * 0.45, 0, 2 * math.pi); cr.set_source_rgba(*PAPER, a * 0.8); cr.fill()
    cr.rectangle(s * 0.10, -s * 0.44, s * 0.16, s * 0.10); cr.rectangle(s * 0.30, -s * 0.44, s * 0.16, s * 0.10)
    cr.set_source_rgba(*PAPER, a * 0.7); cr.fill()
    cr.restore()


def snow(cr, t, n=180, a=0.6, seed=4, speed=1.0, col=SNOW, wind=40):
    rng = np.random.default_rng(seed); P = rng.random((n, 3))
    for (u, v_, z) in P:
        x = (u * W + math.sin(t * 0.7 + z * 9) * 30 + t * wind * speed * (0.5 + z)) % W
        y = (v_ * H + t * (70 + 90 * z) * speed) % H
        dot(cr, x, y, 1.2 + 2.6 * z, col, a * (0.3 + 0.7 * z))


def waves(cr, y, t, col=INK, a=0.5, amp=6, n=5, gap=26, speed=1.0, width=1.6):
    for k in range(n):
        yy = y + k * gap; cr.set_source_rgba(*col, a * (1 - k / (n + 1))); cr.set_line_width(width)
        cr.move_to(0, yy)
        for x in range(0, W + 30, 30): cr.line_to(x, yy + amp * math.sin(x * 0.018 + t * 1.3 * speed + k))
        cr.stroke()


def fog_layers(cr, t, a=0.8, col=FOG):
    for k in range(5):
        y = H * (0.2 + 0.16 * k) + 20 * math.sin(t * 0.3 + k)
        g = cairo.LinearGradient(0, y - 160, 0, y + 160)
        g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(0.5, *col, a * 0.35); g.add_color_stop_rgba(1, *col, 0)
        cr.set_source(g); cr.rectangle(0, y - 160, W, 320); cr.fill()


def rocks(cr, x, y, w, col=INK, a=1.0, fill=(0.16, 0.16, 0.15), seed=2, rise=220):
    """A rocky shore rising to the right, from (x, y) at the water to `rise` pixels higher at the right edge."""
    rng = np.random.default_rng(seed); pts = [(x, y)]
    for k in range(1, 19):
        f = k / 18; pts.append((x + w * f, y - rise * f ** 0.7 - rng.uniform(0, 28)))
    cr.move_to(*pts[0])
    for p_ in pts[1:]: cr.line_to(*p_)
    cr.line_to(x + w, H); cr.line_to(x - w * 0.45, H); cr.close_path(); cr.set_source_rgba(*fill, a); cr.fill()
    cr.move_to(*pts[0])
    for p_ in pts[1:]: cr.line_to(*p_)
    cr.set_source_rgba(*col, a * 0.8); cr.set_line_width(2.5); cr.stroke()
    xs = np.array([p_[0] for p_ in pts]); ys = np.array([p_[1] for p_ in pts])
    return lambda xx: float(np.interp(xx, xs, ys))


def trees(cr, x0, x1, y, n, h=120, col=INK, a=1.0, seed=3, snowy=False, ground=None):
    """Conifers between x0 and x1 standing on y (or on ground(x)): each a trunk and four jagged tiers, snow on the tiers."""
    rng = np.random.default_rng(seed)
    for k in range(n):
        x = x0 + (x1 - x0) * rng.random(); hh = h * rng.uniform(0.6, 1.2); ww = hh * 0.42
        if ground: y = ground(x) + 6
        cr.rectangle(x - ww * 0.04, y - hh * 0.12, ww * 0.08, hh * 0.14); cr.set_source_rgba(*col, a); cr.fill()
        for tier in range(4):
            tb = y - hh * (0.08 + 0.22 * tier); tt = tb - hh * 0.38; tw = ww * (1 - 0.2 * tier) * rng.uniform(0.9, 1.1)
            cr.move_to(x, tt); cr.line_to(x + tw / 2, tb); cr.line_to(x + tw * 0.18, tb - hh * 0.03)
            cr.line_to(x - tw * 0.18, tb - hh * 0.03); cr.line_to(x - tw / 2, tb); cr.close_path()
            cr.set_source_rgba(*col, a); cr.fill()
            if snowy:
                cr.move_to(x, tt + 2); cr.line_to(x + tw * 0.22, tt + hh * 0.17); cr.line_to(x - tw * 0.22, tt + hh * 0.17); cr.close_path()
                cr.set_source_rgba(*SNOW, a * 0.75); cr.fill()


# ---------------------------------------------------------------- textures that move (clouds, fog, foam)
_NZ = {}


def noise(w, h, seed=1, scales=(160, 64, 24, 9), weights=(0.5, 0.28, 0.15, 0.07)):
    """Smooth fractal noise in 0..1, cached by size and seed."""
    key = (w, h, seed, scales)
    if key in _NZ: return _NZ[key]
    rng = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32)
    for s, wt in zip(scales, weights):
        g = rng.random((h // s + 3, w // s + 3)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize(((w // s + 3) * s, (h // s + 3) * s), Image.BICUBIC)
        acc += np.asarray(im, np.float32)[:h, :w] / 255.0 * wt
    acc /= sum(weights)
    acc = (acc - acc.min()) / max(1e-6, acc.max() - acc.min())
    _NZ[key] = acc
    return acc


def scroll(tex, x0, y0, w, h):
    """A w x h window of a tiling texture, starting at (x0, y0), wrapping around."""
    th, tw = tex.shape
    xs = (np.arange(w) + int(x0)) % tw; ys = (np.arange(h) + int(y0)) % th
    return tex[np.ix_(ys, xs)]


def paint_rgba(cr, rgb, alpha, x=0, y=0):
    """Paint a float RGB image (0..255) with a per-pixel alpha (0..1)."""
    h, w = alpha.shape
    a = np.clip(alpha, 0, 1)
    pre = (np.asarray(rgb, np.float32) * a[..., None]).clip(0, 255).astype(np.uint8)
    bgra = np.dstack([pre[..., 2], pre[..., 1], pre[..., 0], (a * 255).astype(np.uint8)]).copy()
    s = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, w, h)
    from video11_kit import _KEEP
    _KEEP.append(bgra)
    if len(_KEEP) > 12: del _KEEP[:-12]
    cr.set_source_surface(s, x, y); cr.paint()


def clouds(cr, t, top, bottom, dark=(0.05, 0.06, 0.07), light=(0.32, 0.34, 0.37), speed=30, seed=11, height=None, contrast=1.6):
    """A sky of moving clouds from y=0 to `height` (default the whole frame)."""
    hh = height or H
    tex = noise(W * 2, H, seed)
    n = scroll(tex, t * speed, 0, W, hh)
    n = np.clip((n - 0.5) * contrast + 0.5, 0, 1)
    g = np.linspace(0, 1, hh, dtype=np.float32)[:, None]
    base = np.array(top, np.float32) * (1 - g[..., None]) + np.array(bottom, np.float32) * g[..., None]
    rgb = (base * (1 - n[..., None] * 0.6) + np.array(light, np.float32) * n[..., None] * 0.6) * 255
    rgb = rgb * (1 - 0.35 * (1 - n[..., None])) + np.array(dark, np.float32) * 255 * 0.35 * (1 - n[..., None])
    cr.set_source_surface(to_surface(np.repeat(rgb[None], 1, 0)[0].clip(0, 255).astype(np.uint8)), 0, 0); cr.paint()


def fog_drift(cr, t, a=0.75, col=(0.86, 0.87, 0.87), speed=40, seed=21, y0=0, h=H, contrast=1.8):
    """Banks of fog drifting across, denser low down."""
    tex = noise(W * 2, H, seed, (220, 90, 30, 10))
    n = scroll(tex, t * speed, 0, W, h)
    n = np.clip((n - 0.5) * contrast + 0.55, 0, 1)
    r_ = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    ramp_ = np.clip(r_ / 0.35, 0, 1) ** 2 * (3 - 2 * np.clip(r_ / 0.35, 0, 1)) * (0.55 + 0.45 * r_)
    paint_rgba(cr, np.full((h, W, 3), np.array(col) * 255, np.float32), n * a * ramp_, 0, y0)


def sea(cr, t, y0, col_top, col_bot, foam=(0.85, 0.88, 0.9), foam_a=0.5, speed=1.0, rough=1.0):
    """Moving water from y0 to the bottom: rows of waves that get bigger nearer the camera, with foam on the crests."""
    g = cairo.LinearGradient(0, y0, 0, H); g.add_color_stop_rgb(0, *col_top); g.add_color_stop_rgb(1, *col_bot)
    cr.set_source(g); cr.rectangle(0, y0, W, H - y0); cr.fill()
    rows = 16
    for k in range(rows):
        f = k / rows; y = y0 + (H - y0) * (f ** 1.6)
        amp = (3 + 26 * f) * rough; wl = 60 + 420 * f; ph = t * (1.0 + 1.6 * f) * speed + k * 1.7
        cr.move_to(0, y)
        pts = [(x, y + amp * math.sin(x / wl * 6.283 + ph) + amp * 0.4 * math.sin(x / (wl * 0.37) * 6.283 - ph * 1.3)) for x in range(0, W + 24, 24)]
        for p_ in pts: cr.line_to(*p_)
        cr.set_source_rgba(*foam, foam_a * (0.25 + 0.75 * f)); cr.set_line_width(1 + 3.2 * f); cr.stroke()
        if rough > 0.8 and f > 0.3:
            rng = np.random.default_rng(k)
            for x, yy in pts[::3]:
                if rng.random() < 0.25 and math.sin(x / wl * 6.283 + ph) > 0.7:
                    dot(cr, x, yy - 2, 2 + 6 * f, foam, foam_a * 0.8)


def godrays(cr, t, a=0.12):
    for k in range(6):
        x = W * (0.1 + 0.16 * k) + 60 * math.sin(t * 0.2 + k)
        g = cairo.LinearGradient(x, 0, x + 300, H * 0.8)
        g.add_color_stop_rgba(0, 0.8, 0.95, 1.0, a); g.add_color_stop_rgba(1, 0.8, 0.95, 1.0, 0)
        cr.move_to(x - 40, 0); cr.line_to(x + 80, 0); cr.line_to(x + 420, H * 0.85); cr.line_to(x + 180, H * 0.85); cr.close_path()
        cr.set_source(g); cr.fill()


def particles(cr, t, n=220, col=(0.85, 0.92, 0.95), a=0.5, seed=8, drift=6):
    rng = np.random.default_rng(seed); P = rng.random((n, 3))
    for (u, v_, z) in P:
        x = (u * W + math.sin(t * 0.4 + z * 7) * 20 + t * drift * (0.3 + z)) % W
        y = (v_ * H + t * (4 + 10 * z)) % H
        dot(cr, x, y, 0.8 + 2.2 * z, col, a * (0.2 + 0.8 * z))


def ship_lights(cr, x, y, L, ang, t, a=1.0):
    """Warm lights in the pilothouse and aft cabins of a steamer drawn with steamer() at night."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    hh = L * 0.075; above = hh * 1.6
    flick = 0.85 + 0.15 * math.sin(t * 7.0)
    for lx, ly, r in ((L * 0.905, -above - hh * 1.28, 22), (L * 0.09, -above - hh * 0.45, 14)):
        g = cairo.RadialGradient(lx, ly, 1, lx, ly, r * 2.4)
        g.add_color_stop_rgba(0, 1.0, 0.82, 0.45, 0.55 * a * flick); g.add_color_stop_rgba(1, 1.0, 0.82, 0.45, 0)
        cr.set_source(g); cr.arc(lx, ly, r * 2.4, 0, 2 * math.pi); cr.fill()
    for k in range(3):
        cr.rectangle(L * (0.88 + 0.018 * k), -above - hh * 1.4, L * 0.01, hh * 0.25)
        cr.set_source_rgba(1.0, 0.85, 0.55, a * flick); cr.fill()
    cr.restore()


def smoke(cr, x, y, t, wind=1.0, col=(0.5, 0.52, 0.55), a=0.3, n=9):
    for k in range(n):
        ph = (t * 0.6 + k / n) % 1.0
        dot(cr, x + ph * 380 * wind, y - ph * 80 + 20 * math.sin(ph * 6 + k), 14 + ph * 46, col, a * (1 - ph))
