"""Drawing kit for video 11's graphics (the Arthur M. Anderson and the Michipicoten). The graphics are in video11.py.

The look is THE RECORD, new for the channel and set by edit sample 2: night navy, a ship's radar in green phosphor,
the Coast Guard report's own words typeset on paper in Courier, quotes in a book serif (Bitstream Charter italic),
heavy capital headlines (Inter Display ExtraBold), mono data (JetBrains Mono), and one accent, signal amber.
Every picture carries a small source tag at the bottom left: REAL PHOTO, U.S. COAST GUARD VIDEO, DRAWN MAP,
ILLUSTRATION or the like. Ships are drawn as simple line profiles from their real layout (pilothouse at the bow,
engine and funnel at the stern).
"""
import math, os, json, re, subprocess
import numpy as np
import cairo
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
from style import W, H, ease_out, ease_in_out, ramp
import maps
from maps import View, _poly

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
V11 = os.path.join(ROOT, 'video-11')
FOOT = os.path.join(V11, 'footage')

# ---------------------------------------------------------------- palette and type
NAVY = (0.030, 0.050, 0.075)
INK = (0.93, 0.91, 0.87)
MUTED = (0.64, 0.68, 0.71)
DIM = (0.40, 0.45, 0.50)
AMBER = (0.94, 0.64, 0.23)
PHOS = (0.45, 1.0, 0.62)
RED = (0.90, 0.38, 0.30)
STEEL = (0.55, 0.60, 0.64)
HULL = (0.56, 0.17, 0.16)        # the Anderson's dark red
PALEHULL = (0.80, 0.80, 0.77)    # the Michipicoten's pale grey
WATER = (0.10, 0.20, 0.27)
WATER2 = (0.14, 0.26, 0.33)
LANDC = (0.085, 0.105, 0.12)
PAPER_INK = (0.12, 0.11, 0.10)
BOLD, LIGHT, SEMI, MONO, SERIF, TYPE = ('Inter Display ExtraBold', 'Inter Display Light', 'Inter Display SemiBold',
                                       'JetBrains Mono', 'Bitstream Charter', 'Courier 10 Pitch')

G = {}
_KEEP = []          # numpy buffers behind cairo image surfaces must stay alive


def reg(gid):
    """Register a graphic. Short graphics play their animation faster, so every step lands before the cut."""
    def deco(fn):
        def run(cr, t, d, fn=fn):
            k = max(1.0, 3.0 / max(d, 0.5))
            fn(cr, t * k, d * k)
        G[gid] = run; return fn
    return deco


try:
    _TT = json.load(open(os.path.join(V11, 'gfx-times.json')))
except Exception:
    _TT = {}


def TT(gid, i, default):
    """When the i-th key phrase of a graphic is spoken (seconds after it starts), from gfx-times.json."""
    v = _TT.get(gid)
    return max(0.15, v[i]) if v and i < len(v) and v[i] is not None and v[i] > 0 else default


# ---------------------------------------------------------------- text
def _font(cr, fam, size, bold=False, italic=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def _w(cr, s, tr=0):
    if tr == 0: return cr.text_extents(s).x_advance
    return sum(cr.text_extents(ch).x_advance for ch in s) + tr * max(len(s) - 1, 0)


def _draw(cr, s, x, y, col, a, align='left', tr=0, shadow=True):
    w = _w(cr, s, tr)
    if align == 'center': x -= w / 2
    elif align == 'right': x -= w
    for c, al, off in ([((0, 0, 0), a * 0.5, 2)] if shadow else []) + [(col, a, 0)]:
        cr.set_source_rgba(*c, al); xx = x
        if tr == 0:
            cr.move_to(xx + off, y + off); cr.show_text(s)
        else:
            for ch in s:
                cr.move_to(xx + off, y + off); cr.show_text(ch); xx += cr.text_extents(ch).x_advance + tr
    return w


def fade(t, start, dur=0.45):
    return ramp(t, start, dur) if t is not None else 1.0


def head(cr, s, x, y, size, col=INK, align='left', t=None, start=0.0, fam=BOLD, rise=14, tr=None, a_max=1.0):
    a = fade(t, start) * a_max
    if a <= 0: return 0
    _font(cr, fam, size)
    return _draw(cr, s, x, y + (1 - a) * rise, col, a, align, tr=size * 0.02 if tr is None else tr)


def mono(cr, s, x, y, size, col=MUTED, align='left', t=None, start=0.0, bold=True, tr=None, a_max=1.0):
    a = fade(t, start) * a_max
    if a <= 0: return 0
    _font(cr, MONO, size, bold=bold)
    return _draw(cr, s, x, y, col, a, align, tr=size * 0.08 if tr is None else tr)


def serif(cr, s, x, y, size, col=INK, align='left', t=None, start=0.0, italic=True, rise=10, a_max=1.0):
    a = fade(t, start) * a_max
    if a <= 0: return 0
    _font(cr, SERIF, size, italic=italic)
    return _draw(cr, s, x, y + (1 - a) * rise, col, a, align)


def wrap(cr, s, fam, size, max_w, bold=False, italic=False):
    _font(cr, fam, size, bold=bold, italic=italic)
    out, cur = [], ''
    for w_ in s.split():
        tr = (cur + ' ' + w_).strip()
        if _w(cr, tr) <= max_w or not cur: cur = tr
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out


# ---------------------------------------------------------------- shapes
def line(cr, x0, y0, x1, y1, col, a=1.0, width=3, dash=None):
    cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_dash(dash or [])
    cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke(); cr.set_dash([])


def grow(cr, x0, y0, x1, y1, t, start, dur, col, a=1.0, width=3, dash=None):
    k = ease_out(ramp(t, start, dur))
    if k > 0: line(cr, x0, y0, x0 + (x1 - x0) * k, y0 + (y1 - y0) * k, col, a, width, dash)


def dot(cr, x, y, r, col, a=1.0, fill=True, width=2):
    cr.new_sub_path(); cr.arc(x, y, r, 0, 2 * math.pi); cr.set_source_rgba(*col, a)
    if fill: cr.fill()
    else: cr.set_line_width(width); cr.stroke()


def ping(cr, x, y, t, col=AMBER, r0=8, a=1.0):
    for off in (0.0, 0.9):
        ph = ((t + off) % 1.8) / 1.8
        dot(cr, x, y, r0 + 46 * ph, col, a * (1 - ph) * 0.8, fill=False, width=2.5)
    dot(cr, x, y, r0, col, a)


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def polyline(cr, pts, col, a=1.0, width=4, dash=None, progress=1.0, head_=0):
    """A polyline drawn to `progress` of its length, with an optional arrowhead."""
    if progress <= 0 or a <= 0 or len(pts) < 2: return None
    seg = [math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    L = sum(seg) * min(1, progress); acc = 0; out = [pts[0]]
    for i, s in enumerate(seg):
        if acc + s >= L:
            f = (L - acc) / s if s else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)); break
        out.append(pts[i + 1]); acc += s
    cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_dash(dash or [])
    cr.move_to(*out[0])
    for p in out[1:]: cr.line_to(*p)
    cr.stroke(); cr.set_dash([])
    if head_ and len(out) >= 2:
        (x0, y0), (x1, y1) = out[-2], out[-1]
        ang = math.atan2(y1 - y0, x1 - x0)
        cr.move_to(x1 + math.cos(ang) * head_ * 0.4, y1 + math.sin(ang) * head_ * 0.4)
        cr.line_to(x1 - math.cos(ang - 0.45) * head_, y1 - math.sin(ang - 0.45) * head_)
        cr.line_to(x1 - math.cos(ang + 0.45) * head_, y1 - math.sin(ang + 0.45) * head_)
        cr.close_path(); cr.fill()
    cr.set_line_cap(cairo.LINE_CAP_BUTT)
    return out[-1]


# ---------------------------------------------------------------- backgrounds, tags, clocks
def bg(cr, col=NAVY, glow=0.05):
    cr.set_source_rgb(*col); cr.paint()
    g = cairo.RadialGradient(W * 0.5, H * 0.42, 80, W * 0.5, H * 0.5, W * 0.75)
    g.add_color_stop_rgba(0, 1, 1, 1, glow); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    cr.set_source(g); cr.paint()


def vignette(cr, a=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, 300, W / 2, H / 2, W * 0.72)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, a); cr.set_source(g); cr.paint()


def tag(cr, s, t=None, start=0.3, col=INK, x=60, y=H - 80, align='left'):
    """The source tag every picture carries, bottom left."""
    a = fade(t, start, 0.5)
    if a <= 0: return
    _font(cr, 'Inter', 22, bold=True)
    w = _w(cr, s, 1.5) + 28
    if align == 'right': x -= w
    rrect(cr, x, y, w, 40, 6); cr.set_source_rgba(0, 0, 0, 0.62 * a); cr.fill()
    _draw(cr, s, x + 14, y + 28, col, a, tr=1.5, shadow=False)


def clock(cr, s, sub, t=None, start=0.0, x=90, y=140):
    a = fade(t, start)
    mono(cr, s, x, y, 54, INK, a_max=a, tr=2)
    _font(cr, 'Inter', 26); _draw(cr, sub, x + 2, y + 42, MUTED, a, tr=3)


def stamp(cr, s, x, y, t, start, size=56, col=AMBER, ang=-0.06):
    """A box stamped onto the screen: it lands slightly large and settles."""
    a = ramp(t, start, 0.18)
    if a <= 0: return
    k = 1 + 0.25 * (1 - ease_out(ramp(t, start, 0.3)))
    cr.save(); cr.translate(x, y); cr.rotate(ang); cr.scale(k, k)
    _font(cr, BOLD, size); w = _w(cr, s, size * 0.04)
    rrect(cr, -w / 2 - 26, -size * 0.95, w + 52, size * 1.35, 8)
    cr.set_source_rgba(*col, a); cr.set_line_width(5); cr.stroke()
    _draw(cr, s, -w / 2, 0, col, a, tr=size * 0.04, shadow=False)
    cr.restore()


def placeholder(cr, t, what, why):
    """Shown until a file the user is sending arrives, so a render never fails and the gap is obvious."""
    bg(cr, (0.06, 0.05, 0.05))
    cr.set_source_rgba(*AMBER, 0.6); cr.set_line_width(4); cr.set_dash([18, 12])
    rrect(cr, 200, 200, W - 400, H - 400, 20); cr.stroke(); cr.set_dash([])
    head(cr, 'FILE TO COME', W / 2, H / 2 - 40, 70, AMBER, 'center')
    for k, s in enumerate(wrap(cr, what, 'Inter', 34, W - 600)):
        _font(cr, 'Inter', 34); _draw(cr, s, W / 2, H / 2 + 40 + k * 46, INK, 0.9, 'center')
    _font(cr, 'Inter', 26); _draw(cr, why, W / 2, H - 260, MUTED, 0.8, 'center')


# ---------------------------------------------------------------- pictures
def to_surface(rgb):
    """numpy RGB uint8 (H, W, 3) -> cairo surface (kept alive in _KEEP)."""
    h, w = rgb.shape[:2]
    bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], np.full((h, w), 255, np.uint8)]).copy()
    s = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, w, h)
    _KEEP.append(bgra)
    if len(_KEEP) > 12: del _KEEP[:-12]
    return s


_IMG = {}


def find_photo(name):
    for folder in ('photos', ''):
        for ext in ('.jpg', '.jpeg', '.png', '.webp'):
            p = os.path.join(FOOT, folder, name + ext)
            if os.path.exists(p): return p
    return None


def load_photo(name, mode='RGB', autocontrast=False):
    key = (name, mode, autocontrast)
    if key in _IMG: return _IMG[key]
    p = find_photo(name)
    if not p: _IMG[key] = None; return None
    im = Image.open(p).convert(mode)
    if autocontrast: im = ImageOps.autocontrast(im, cutoff=1)
    _IMG[key] = im
    return im


def kenburns(im, f, fx=0.5, fy=0.5, z0=1.0, z1=1.1, out=(W, H)):
    """Crop of `im` filling `out`, zooming from z0 to z1 about (fx, fy) as f goes 0 to 1."""
    ow, oh = out; iw, ih = im.size
    base = max(ow / iw, oh / ih)
    z = z0 + (z1 - z0) * ease_in_out(min(1, max(0, f)))
    cw, ch = ow / (base * z), oh / (base * z)
    cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    return im.transform((ow, oh), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BILINEAR)


def film_grade(rgb_or_l, t, sepia=True, grain=9, dust=True):
    """Old-film look for the 1975 prints: gentle flicker, grain, vignette, a warm tone, the odd fleck of dust."""
    a = np.asarray(rgb_or_l, np.float32)
    if a.ndim == 3: a = a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11
    rng = np.random.default_rng(int(t * 30) + 7)
    a = a * (0.96 + 0.04 * math.sin(t * 31)) + rng.normal(0, grain, a.shape)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    vig = 1 - 0.55 * (((xx - a.shape[1] / 2) / a.shape[1]) ** 2 + ((yy - a.shape[0] / 2) / a.shape[0]) ** 2) * 2.2
    a = (a * vig).clip(0, 255)
    tone = (1.0, 0.97, 0.90) if sepia else (1, 1, 1)
    rgb = np.stack([a * tone[0], a * tone[1], a * tone[2]], -1).clip(0, 255).astype(np.uint8)
    if dust:
        for _ in range(int(rng.integers(0, 3))):
            x, y = rng.integers(0, a.shape[1]), rng.integers(0, a.shape[0]); rgb[max(0, y - 2):y + 2, max(0, x - 2):x + 2] = 230
    return rgb


def photo(cr, t, d, name, tagline, fx=0.5, fy=0.5, z0=1.0, z1=1.12, film=False, bw=False, dim=0.0, portrait_rise=(60, 140)):
    """A real photograph, moving slowly, with its source tag. Portrait prints sit over a blurred copy of themselves."""
    f = t / max(d, 0.1)
    if film:
        im = load_photo(name, 'L', autocontrast=True)
        if im is None: return placeholder(cr, t, name, 'Photo not found in video-11/footage/photos')
        if im.height > im.width:
            s = 1.0 + 0.10 * ease_out(min(1, f)); ph = int(H * 1.18 * s); pw = int(im.width * ph / im.height)
            fg = im.resize((pw, ph), Image.BILINEAR)
            canvas = Image.new('L', (W, H), 18)
            bgi = im.resize((W, int(im.height * W / im.width))).crop((0, 400, W, 400 + H)).filter(ImageFilter.GaussianBlur(28))
            canvas.paste(ImageEnhance.Brightness(bgi).enhance(0.35), (0, 0))
            weave = (math.sin(t * 13.1) * 1.5, math.sin(t * 9.7) * 1.2)
            r0, r1 = portrait_rise
            canvas.paste(fg, (int(W / 2 - pw / 2 + weave[0]), int(H / 2 - ph / 2 - (r0 + (r1 - r0) * f) + weave[1])))
            frame = canvas
        else:
            frame = kenburns(im, f, fx, fy, z0, z1)
        rgb = film_grade(frame, t)
    else:
        im = load_photo(name)
        if im is None: return placeholder(cr, t, name, 'Photo not found in video-11/footage/photos')
        fr = kenburns(im, f, fx, fy, z0, z1)
        if bw: fr = ImageOps.grayscale(fr).convert('RGB')
        rgb = np.asarray(fr, np.uint8)
    cr.set_source_surface(to_surface(rgb), 0, 0); cr.paint()
    if dim: cr.set_source_rgba(0, 0, 0, dim); cr.paint()
    vignette(cr, 0.35)
    tag(cr, tagline, t, 0.4)


def reuse_image(video, n, f, fx=0.5, fy=0.5, z0=1.04, z1=1.12):
    """An image from an earlier video (our own illustrations), as a numpy frame."""
    p = os.path.join(ROOT, video, 'images', '%03d.jpg' % n)
    key = ('reuse', p)
    if key not in _IMG: _IMG[key] = Image.open(p).convert('RGB') if os.path.exists(p) else None
    im = _IMG[key]
    if im is None: return None
    return np.asarray(kenburns(im, f, fx, fy, z0, z1), np.uint8)


# ---------------------------------------------------------------- video clips (the Coast Guard's footage)
class Clip:
    """Reads frames of a video file in order through one ffmpeg pipe; seeks again if asked to jump."""
    def __init__(self, path, start):
        self.path, self.start, self.p, self.next_t, self.last = path, start, None, None, None

    def _open(self, t):
        if self.p: self.p.kill()
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.3f' % (self.start + t), '-i', self.path,
                                   '-vf', 'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,fps=30' % (W, H, W, H),
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        self.next_t = t

    def frame(self, t):
        if self.p is None or self.next_t is None or abs(t - self.next_t) > 0.02:
            if self.last is not None and self.next_t is not None and abs(t - (self.next_t - 1 / 30)) < 0.02:
                return self.last          # the same frame asked for twice (dissolves)
            self._open(t)
        b = self.p.stdout.read(W * H * 3)
        self.next_t = t + 1 / 30
        if len(b) < W * H * 3: return self.last
        self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        return self.last


_CLIPS = {}


def find_video(name):
    for ext in ('.mp4', '.mov', '.m4v', '.webm'):
        for folder in ('video', ''):
            p = os.path.join(FOOT, folder, name + ext)
            if os.path.exists(p): return p
    return None


def video(cr, t, d, gid, name, start, tagline, credit=None):
    """A stretch of a real video file. Until the file arrives, a placeholder says what goes here."""
    p = find_video(name)
    if not p: return placeholder(cr, t, 'U.S. Coast Guard video of the tow (DVIDS): ' + name, 'Save it as video-11/footage/video/%s.mp4' % name)
    c = _CLIPS.get(gid)
    if c is None: c = _CLIPS[gid] = Clip(p, start)
    fr = c.frame(t)
    if fr is None: return placeholder(cr, t, name, 'Could not read the video at %.1f s' % (start + t))
    cr.set_source_surface(to_surface(np.ascontiguousarray(fr)), 0, 0); cr.paint()
    vignette(cr, 0.3)
    tag(cr, tagline, t, 0.3)
    if credit: tag(cr, credit, t, 0.8, MUTED, W - 60, H - 80, 'right')


# ---------------------------------------------------------------- cards and quotes
def card(cr, t, d, rows, x=160, y=None, tagline=None, glow=0.05):
    """A typed card. rows: (kind, text, at). Kinds: eyebrow, title, big, line, note, mono, rule, stamp, gap."""
    bg(cr, glow=glow)
    size = {'eyebrow': 30, 'title': 86, 'big': 120, 'line': 54, 'note': 32, 'mono': 40, 'rule': 0, 'gap': 0, 'stamp': 0}
    pre = {'eyebrow': 30, 'title': 74, 'big': 104, 'line': 50, 'note': 34, 'mono': 40, 'rule': 20, 'gap': 30, 'stamp': 0}
    post = {'eyebrow': 26, 'title': 22, 'big': 26, 'line': 18, 'note': 14, 'mono': 18, 'rule': 10, 'gap': 0, 'stamp': 0}
    total = sum(pre[k] + post[k] for k, _, _ in rows)
    yy = y if y is not None else H / 2 - total / 2
    for kind, s, at in rows:
        yy += pre[kind]
        if kind == 'eyebrow': mono(cr, s, x, yy, 30, AMBER, t=t, start=at, tr=4)
        elif kind in ('title', 'big'): head(cr, s, x, yy, size[kind], INK, t=t, start=at)
        elif kind == 'line': head(cr, s, x, yy, 54, INK, t=t, start=at, fam=SEMI)
        elif kind == 'note': head(cr, s, x, yy, 32, MUTED, t=t, start=at, fam='Inter', rise=6, tr=0)
        elif kind == 'mono': mono(cr, s, x, yy, 40, INK, t=t, start=at)
        elif kind == 'rule': grow(cr, x, yy - 20, x + 520, yy - 20, t, at, 0.6, AMBER, 1, 3)
        elif kind == 'stamp': stamp(cr, s, W - 420, H / 2 + 40, t, at)
        yy += post[kind]
    if tagline: tag(cr, tagline, t, 0.3)


def quote(cr, t, d, text_, who, src=None, t0=0.3, t1=None, hl=None, size=64, max_w=1420, x=None, y=None, eyebrow=None):
    """A spoken quote in the book serif, revealed word by word as it is said; `hl` words underlined in amber."""
    bg(cr, glow=0.04)
    t1 = t1 if t1 is not None else max(t0 + 1.0, d * 0.8)
    lines = wrap(cr, text_, SERIF, size, max_w, italic=True)
    lh = size * 1.32
    x = x if x is not None else (W - max_w) / 2
    y = y if y is not None else H / 2 - len(lines) * lh / 2 + size * 0.4
    if eyebrow: mono(cr, eyebrow, x, y - size * 1.3, 28, AMBER, t=t, start=0.1, tr=4)
    words = [w_ for ln in lines for w_ in ln.split()]
    n = len(words); shown = int(n * min(1, max(0, (t - t0) / max(0.1, t1 - t0)))) + (1 if t >= t0 else 0)
    hl_set = set()
    if hl:
        flat = ' '.join(words).lower()
        for h in ([hl] if isinstance(hl, str) else hl):
            i = flat.find(h.lower())
            if i >= 0:
                a = len(flat[:i].split()); b = a + len(h.split()); hl_set.update(range(a, b))
    _font(cr, SERIF, size, italic=True); sp = _w(cr, ' ')
    k = 0
    for li, ln in enumerate(lines):
        xx = x; yy = y + li * lh
        for w_ in ln.split():
            ww = _w(cr, w_)
            if k < shown:
                al = 1.0 if k < shown - 1 else min(1, (t - t0) * 4)
                col = AMBER if k in hl_set else INK
                _draw(cr, w_, xx, yy, col, al)
                if k in hl_set:
                    cr.set_source_rgba(*AMBER, 0.8 * al); cr.rectangle(xx, yy + 12, ww + sp * 0.6, 3); cr.fill()
            xx += ww + sp; k += 1
    yb = y + len(lines) * lh + 30
    head(cr, who, x, yb, 30, INK, t=t, start=t1 * 0.6, fam=SEMI, tr=1.5)
    if src: tag(cr, src, t, 0.5)


# ---------------------------------------------------------------- the report, its words typeset on a page
PW, PH = 1500, 1900
_PAPER = None
_PAPER_BUF = []


def paper():
    global _PAPER
    if _PAPER is None:
        rng = np.random.default_rng(3)
        n = rng.normal(0, 1, (PH // 2, PW // 2)).astype(np.float32)
        im = Image.fromarray(np.clip(128 + n * 9, 0, 255).astype(np.uint8)).resize((PW, PH), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))
        a = np.asarray(im, np.float32) / 255.0
        yy, xx = np.mgrid[0:PH, 0:PW]; vig = 1 - 0.10 * (((xx - PW / 2) / PW) ** 2 + ((yy - PH / 2) / PH) ** 2) * 4
        base = np.stack([0.93, 0.90, 0.83]) * 255
        rgb = (base[None, None, :] * (0.94 + 0.12 * (a[..., None] - 0.5)) * vig[..., None]).clip(0, 255).astype(np.uint8)
        bgra = np.dstack([rgb[..., 2], rgb[..., 1], rgb[..., 0], np.full((PH, PW), 255, np.uint8)]).copy()
        _PAPER = cairo.ImageSurface.create_for_data(bgra, cairo.FORMAT_ARGB32, PW, PH)
        _PAPER_BUF.append(bgra)
    return _PAPER


_LAYOUT = {}


def layout(body):
    if body in _LAYOUT: return _LAYOUT[body]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10); c2 = cairo.Context(surf)
    c2.select_font_face(TYPE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c2.set_font_size(44)
    space = c2.text_extents('x').x_advance
    x0, y, maxw, lh = 150, 330, PW - 300, 70
    words = []; x = x0; pos = 0
    for para in body.split(' ¶ '):
        for wd in para.split(' '):
            w = c2.text_extents(wd).x_advance
            if x + w > x0 + maxw: x = x0; y += lh
            words.append((x, y, w, wd, pos)); x += w + space; pos += len(wd) + 1
        x = x0; y += lh * 1.7
    _LAYOUT[body] = (words, space)
    return _LAYOUT[body]


def page(cr, body, quotes, prog, folio):
    cr.set_source_surface(paper(), 0, 0); cr.paint()
    words, space = layout(body); flat = body.replace(' ¶ ', ' ')
    for i, q in enumerate(quotes):
        p = prog[i] if i < len(prog) else 0
        if p <= 0: continue
        a = flat.find(q); b = a + len(q)
        sel = [w for w in words if a <= w[4] < b]
        for (x, y, w, wd, pos) in sel[:max(1, int(math.ceil(p * len(sel))))]:
            cr.rectangle(x - 6, y - 40, w + space + 2, 56); cr.set_source_rgba(0.98, 0.78, 0.25, 0.55); cr.fill()
    cr.select_font_face(TYPE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(44)
    for (x, y, w, wd, pos) in words:
        cr.move_to(x, y); cr.set_source_rgba(*PAPER_INK, 0.92); cr.show_text(wd)
    if folio:
        cr.set_font_size(36); cr.move_to(PW / 2 - 20, PH - 120); cr.set_source_rgba(*PAPER_INK, 0.7); cr.show_text(folio)


LABEL_DOC = 'U.S. COAST GUARD MARINE BOARD REPORT, 1977 · ITS WORDS, RESET FOR THE SCREEN'
_CAM = {}


def doc(cr, t, d, gid, body, quotes, starts, durs=None, folio=None, label=LABEL_DOC):
    """The report's own words on a page; quote i is highlighted word by word from starts[i] for durs[i] seconds."""
    cr.set_source_rgb(0.10, 0.09, 0.08); cr.paint()
    durs = durs or [2.0] * len(quotes)
    prog = [min(1, max(0, (t - s) / max(0.4, u))) for s, u in zip(starts, durs)]
    focus = 0
    for i, s in enumerate(starts):
        if t >= s - 0.4: focus = i
    words, _ = layout(body); flat = body.replace(' ¶ ', ' ')
    a = flat.find(quotes[focus]); b = a + len(quotes[focus])
    sel = [w for w in words if a <= w[4] < b] or words[:1]
    fy = sum(w[1] for w in sel) / len(sel)
    base = 0.62 if len(body) > 420 else 0.92
    s = base + 0.14 * ease_in_out(t / max(d, 0.1))
    oy = H / 2 - fy * s + 40
    cam = _CAM.get(gid)
    if cam is None or t < 0.05: cam = oy
    cam += (oy - cam) * 0.06; _CAM[gid] = cam
    cr.save(); cr.translate(W / 2 - PW / 2 * s, cam); cr.scale(s, s)
    cr.rectangle(14, 18, PW, PH); cr.set_source_rgba(0, 0, 0, 0.45); cr.fill()
    page(cr, body, quotes, prog, folio); cr.restore()
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgba(0, 0.05, 0.04, 0.04, 0.85); g.add_color_stop_rgba(0.18, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.82, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.05, 0.04, 0.04, 0.9); cr.set_source(g); cr.paint()
    tag(cr, label, t, 0.3)


# ---------------------------------------------------------------- maps
_SH = {}


def shores(res):
    if res not in _SH:
        sh = maps._load('gshhs', res)
        _SH[res] = ([a for lvl, a in sh if lvl == 2 and len(a) > 20], [a for lvl, a in sh if lvl == 3])
    return _SH[res]


_RIV = {}


def rivers(res='f'):
    if res not in _RIV: _RIV[res] = [a for _, a in maps._load('rivers', res)]
    return _RIV[res]


def basemap(cr, v, res='h', borders=True, river=False, lake_labels=True):
    cr.set_source_rgb(*LANDC); cr.paint()
    if borders:
        cr.set_line_width(1.2); cr.set_source_rgba(0.25, 0.30, 0.34, 1)
        for a in maps.STATES:
            p = v.pts(a); cr.move_to(*p[0])
            for q in p[1:]: cr.line_to(*q)
            cr.stroke()
        cr.set_dash([8, 6]); cr.set_line_width(1.6); cr.set_source_rgba(*MUTED, 0.35)
        for a in maps.COUNTRIES:
            p = v.pts(a); cr.move_to(*p[0])
            for q in p[1:]: cr.line_to(*q)
            cr.stroke()
        cr.set_dash([])
    lakes, isl = shores(res)
    for a in lakes:
        p = v.pts(a)
        if p[:, 0].max() < -50 or p[:, 0].min() > W + 50 or p[:, 1].max() < -50 or p[:, 1].min() > H + 50: continue
        _poly(cr, p); cr.set_source_rgb(*WATER); cr.fill_preserve()
        cr.set_source_rgba(0.36, 0.48, 0.55, 0.9); cr.set_line_width(1.6); cr.stroke()
    for a in isl:
        p = v.pts(a)
        if p[:, 0].max() < -50 or p[:, 0].min() > W + 50 or p[:, 1].max() < -50 or p[:, 1].min() > H + 50: continue
        _poly(cr, p); cr.set_source_rgb(*LANDC); cr.fill_preserve()
        cr.set_source_rgba(0.36, 0.48, 0.55, 0.7); cr.set_line_width(1.2); cr.stroke()
    if river:
        cr.set_source_rgba(*WATER, 1); cr.set_line_width(max(3, v.scale / 420))
        for a in rivers():
            p = v.pts(a)
            if p[:, 0].max() < 0 or p[:, 0].min() > W or p[:, 1].max() < 0 or p[:, 1].min() > H: continue
            cr.move_to(*p[0])
            for q in p[1:]: cr.line_to(*q)
            cr.stroke()
    if lake_labels:
        _font(cr, 'Inter', max(16, min(30, v.scale / 9)), italic=True)
        for name, (la, lo) in maps.LAKE_LABELS.items():
            x, y = v.xy(la, lo)
            if -200 < x < W + 200 and -50 < y < H + 50: _draw(cr, name, x, y, MUTED, 0.75, 'center', tr=4)
    vignette(cr, 0.5)


def place(cr, v, la, lo, name, t=None, start=0.0, col=INK, r=8, dx=18, dy=9, size=28, align='left', bold=True, pin=False):
    a = fade(t, start)
    if a <= 0: return
    x, y = v.xy(la, lo)
    if pin: ping(cr, x, y, t or 0, col, r, a)
    else: dot(cr, x, y, r, col, a)
    _font(cr, 'Inter', size, bold=bold)
    _draw(cr, name, x + (dx if align == 'left' else -dx if align == 'right' else 0), y + dy, col, a, align, tr=1)


def route(cr, v, pts, t, start, dur, col=AMBER, width=5, dash=None, a=1.0, head_=0):
    ps = [v.xy(la, lo) for la, lo in pts]
    return polyline(cr, ps, col, a, width, dash, ease_in_out(ramp(t, start, dur)), head_)


def snow(cr, t, n=160, a=0.5, seed=4, speed=1.0):
    rng = np.random.default_rng(seed); P = rng.random((n, 3))
    for (u, v_, z) in P:
        x = (u * W + math.sin(t * 0.7 + z * 9) * 30 + t * 25 * speed) % W
        y = (v_ * H + t * (60 + 80 * z) * speed) % H
        dot(cr, x, y, 1.2 + 2.2 * z, (1, 1, 1), a * (0.3 + 0.7 * z))


# ---------------------------------------------------------------- ships, drawn as profiles
def laker(cr, x, y, L, col=STEEL, a=1.0, boom=False, hull=None, ang=0.0, fill=0.0, stern_cabins=False):
    """A laker in side view, bow to the right: pilothouse and cabins at the bow, engine house and funnel at the stern.
    (x, y) is the waterline at the stern; L its length in pixels."""
    cr.save(); cr.translate(x, y); cr.rotate(ang)
    h = L * 0.055
    cr.move_to(0, -h); cr.line_to(L * 0.985, -h); cr.line_to(L, -h * 0.8); cr.line_to(L * 0.97, h * 0.55)
    cr.line_to(L * 0.03, h * 0.55); cr.line_to(0, h * 0.1); cr.close_path()
    if hull: cr.set_source_rgba(*hull, a); cr.fill_preserve()
    elif fill: cr.set_source_rgba(*col, a * fill); cr.fill_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(3); cr.stroke()
    def box(x0, x1, top):
        cr.rectangle(x0, -h - top, x1 - x0, top); cr.set_source_rgba(*col, a * 0.25); cr.fill_preserve()
        cr.set_source_rgba(*col, a); cr.set_line_width(2.5); cr.stroke()
    if stern_cabins:
        box(L * 0.02, L * 0.12, h * 2.4); box(L * 0.035, L * 0.10, h * 3.4)
    else:
        box(L * 0.86, L * 0.965, h * 1.6); box(L * 0.88, L * 0.95, h * 2.6)     # bow cabins and pilothouse
        box(L * 0.02, L * 0.11, h * 1.7)                                         # stern cabins
    ctop = -h - h * (3.4 if stern_cabins else 1.7)
    cr.rectangle(L * 0.05, ctop - h * 1.4, L * 0.026, h * 1.4); cr.set_source_rgba(0.08, 0.08, 0.09, a); cr.fill_preserve()
    cr.set_source_rgba(*col, a); cr.set_line_width(2); cr.stroke()                  # funnel
    cr.rectangle(L * 0.05, ctop - h * 1.0, L * 0.026, h * 0.25); cr.set_source_rgba(*col, a * 0.8); cr.fill()
    for k in range(14):                                                           # hatch covers
        hx = L * (0.15 + 0.05 * k)
        cr.rectangle(hx, -h - 5, L * 0.03, 5); cr.set_source_rgba(*col, a * 0.7); cr.fill()
    if boom:
        cr.move_to(L * 0.14, -h - 10); cr.line_to(L * 0.84, -h - 22)
        cr.set_source_rgba(*col, a); cr.set_line_width(4); cr.stroke()
    cr.restore()


def water(cr, y, col=WATER2, a=0.9, t=0.0, amp=3):
    cr.move_to(0, y)
    for x in range(0, W + 40, 40): cr.line_to(x, y + amp * math.sin(x * 0.02 + t * 1.5))
    cr.line_to(W, H); cr.line_to(0, H); cr.close_path(); cr.set_source_rgba(*col, a); cr.fill()
