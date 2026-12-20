"""Video 15 graphics: "the ballot" (Niagara, 1969 to 1975), cinematic and picture-led.

Pictures fill the screen most of the time: the Library of Congress photographs (before 1929), the U.S. Army Corps of
Engineers' 1969 photographs (the owner downloads them), and Flow illustrations. All are toned a misty blue. The story
rides on overlays drawn over the pictures:
  quote   a quotation from the record, typed over the picture (lower left), with a red underline on one phrase
  ballot  a small paper ballot card that slides in on the right, with tick boxes and a red tick
  big     big words or numbers in the middle, over a darkened picture
  tline   a timeline along the bottom;  items / cost  a short paper list card;  news  a newspaper headline, retyped
  cover   a document title in the middle;  note  a small label;  subscribe / like  the asks, as a ticked box
Diagrams (section, river, split, model, pool, cable, stabilise, lean) are drawn dark, simplified and not to scale.
Every frame carries a source tag bottom left: ARCHIVE, DOCUMENT, DATA, DIAGRAM, RECORD or ILLUSTRATION.
Spec: "background; key=value; ..." where background is photo, flow, pair, dark or a diagram (see the shot plan).
"""
import os, json, math
import numpy as np
import cairo
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V15 = os.path.join(ROOT, 'video-15')
PICS = os.path.join(ROOT, 'research', 'video-15-niagara', 'pictures')
W, H = 1920, 1080
G = {}


def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


NIGHT = hexc('#0B1317'); NIGHT2 = hexc('#13212A'); MIST = hexc('#E4ECEE'); MIST2 = hexc('#A9BCC1'); MIST3 = hexc('#6F8389')
RED = hexc('#E0553B'); CARD = hexc('#F1EBDD'); CARD_D = hexc('#D9CFBB'); INK = hexc('#1C2428'); INK2 = hexc('#5A6461')
WATER = hexc('#4E8A93'); WATER_L = hexc('#7FB2B6'); DOLO = hexc('#B59F78'); SHALE = hexc('#4A5054'); LOWER = hexc('#6E675C')
TALUS = hexc('#8F8676')
SANS, MONO, SERIF, TYPE = 'Inter', 'JetBrains Mono', 'Bitstream Charter', 'Courier 10 Pitch'
NTS = 'DRAWN BY GREAT LAKES FILES FROM THE IJC REPORT (1975)  ·  SIMPLIFIED, NOT TO SCALE'
IJC = 'IJC REPORT TO GOVERNMENTS, 1975'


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


# ---------------------------------------------------------------- text
def font(cr, fam, size, bold=False, italic=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def tw(cr, s, ls=0):
    return sum(cr.text_extents(ch).x_advance for ch in s) + ls * max(0, len(s) - 1) if ls else cr.text_extents(s).x_advance


def text(cr, s, x, y, ls=0):
    if not ls:
        cr.move_to(x, y); cr.show_text(s); return
    for ch in s:
        cr.move_to(x, y); cr.show_text(ch); x += cr.text_extents(ch).x_advance + ls


def ctext(cr, s, cx, y, ls=0):
    text(cr, s, cx - tw(cr, s, ls) / 2, y, ls)


def rtext(cr, s, rx, y, ls=0):
    text(cr, s, rx - tw(cr, s, ls), y, ls)


def wrap(cr, s, width, ls=0):
    out, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if tw(cr, t, ls) > width and line:
            out.append(line); line = w
        else:
            line = t
    if line: out.append(line)
    return out


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); cr.close_path()


def shadow(cr, x, y, w, h, r=6, k=0.35, off=12):
    for i in range(6):
        cr.set_source_rgba(0, 0, 0, k / 6); rrect(cr, x + off - i, y + off - i + 4, w + 2 * i, h + 2 * i, r + i); cr.fill()


# ---------------------------------------------------------------- grounds, tags, fades
def dark(cr):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *NIGHT2); g.add_color_stop_rgb(1, *NIGHT)
    cr.set_source(g); cr.paint()
    g = cairo.RadialGradient(W * 0.3, H * 0.25, 50, W * 0.3, H * 0.25, W * 0.8)
    g.add_color_stop_rgba(0, *MIST2, 0.10); g.add_color_stop_rgba(1, *MIST2, 0)
    cr.set_source(g); cr.paint()


def tag(cr, kind, line, a=1.0):
    if a <= 0: return
    x, y = 56, H - 84
    font(cr, SANS, 15, True); kw = tw(cr, kind, 2.2)
    font(cr, SANS, 15); lw = tw(cr, line, 1.4) if line else -16
    cr.set_source_rgba(*NIGHT, 0.72 * a); rrect(cr, x - 8, y - 8, kw + lw + 62, 44, 6); cr.fill()
    cr.set_source_rgba(*MIST, a); rrect(cr, x, y, kw + 24, 28, 4); cr.fill()
    font(cr, SANS, 15, True); cr.set_source_rgba(*NIGHT, a); text(cr, kind, x + 12, y + 19.5, 2.2)
    if line:
        font(cr, SANS, 15); cr.set_source_rgba(*MIST2, a); text(cr, line, x + kw + 40, y + 19.5, 1.4)


def note(cr, s, a):
    if a <= 0: return
    font(cr, SANS, 19, True); w = tw(cr, s, 2)
    cr.set_source_rgba(*NIGHT, 0.8 * a); rrect(cr, 48, H - 146, w + 36, 46, 5); cr.fill()
    cr.set_source_rgba(*MIST, a); text(cr, s, 66, H - 115, 2)


def fadeio(cr, t, d, a=0.3):
    k = min(1, seg(t, 0, a)) * min(1, seg(d - t, 0, a))
    if k < 1:
        cr.set_source_rgba(*NIGHT, 1 - k); cr.paint()


def tagin(t):
    return ease(seg(t, 0.3, 0.9))


def pending(cr, label):
    dark(cr)
    font(cr, MONO, 30); cr.set_source_rgba(*MIST3, 0.9); ctext(cr, label, W / 2, H / 2)


def dim(cr, k):
    if k > 0: cr.set_source_rgba(*NIGHT, k); cr.paint()


# ---------------------------------------------------------------- pictures
_IMG = {}


def surf_from_pil(im):
    im = im.convert('RGB'); a = np.asarray(im)
    bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)])
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)


def tone(im, mode):
    """'bw': a cool, misty duotone; 'colour': softened, cooler colour."""
    if mode == 'bw':
        g = ImageOps.autocontrast(im.convert('L'), cutoff=0.6)
        return ImageOps.colorize(g, black=(9, 15, 19), white=(232, 239, 240), mid=(104, 122, 128))
    a = np.asarray(im.convert('RGB'), np.float32)
    lum = a.mean(axis=2, keepdims=True)
    a = lum + (a - lum) * 0.62
    a = a * np.array([0.94, 1.0, 1.05]) - 4
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def load(path, crop=None, mode=None):
    key = (path, crop, mode)
    if key not in _IMG:
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(path).convert('RGB')
        if crop:
            a, b, c, d = crop; im = im.crop((int(a * im.width), int(b * im.height), int(c * im.width), int(d * im.height)))
        if mode: im = tone(im, mode)
        _IMG[key] = im
    return _IMG[key]


def kenburns(cr, im, t, d, z0, z1, fx, fy):
    f = ease(t / d) * 0.6 + (t / d) * 0.4 if d > 0 else 0
    z = z0 + (z1 - z0) * f
    iw, ih = im.size
    s = max(W / iw, H / ih) * z
    cw, ch = W / s, H / s
    cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    crop = im.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC)
    cr.set_source_surface(surf_from_pil(crop), 0, 0); cr.paint()


def vignette(cr, k=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.38, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, *NIGHT, k)
    cr.set_source(g); cr.paint()
    g = cairo.LinearGradient(0, H - 260, 0, H); g.add_color_stop_rgba(0, *NIGHT, 0); g.add_color_stop_rgba(1, *NIGHT, 0.55)
    cr.set_source(g); cr.rectangle(0, H - 260, W, 260); cr.fill()


LOC = 'DETROIT PUBLISHING CO.  ·  LIBRARY OF CONGRESS'
PHOTOS = {
    'winter1900': ('loc-det-4a03933-american-falls-from-goat-island-winter-c1900.jpg', (0.04, 0.05, 0.96, 0.86), 'bw', 'THE AMERICAN FALLS IN WINTER, FROM GOAT ISLAND, ABOUT 1900  ·  ' + LOC),
    'horseshoe1880': ('loc-det-4a03936-horseshoe-from-canadian-shore-c1880.jpg', (0.03, 0.06, 0.97, 0.85), 'bw', 'THE HORSESHOE FALLS, ABOUT 1880  ·  ' + LOC),
    'frontal1905': ('loc-det-4a12396-american-falls-c1905.jpg', (0.03, 0.05, 0.97, 0.87), 'bw', 'THE AMERICAN FALLS, ABOUT 1905  ·  ' + LOC),
    'prospect1910': ('loc-det-4a18796-falls-from-prospect-point-1905-1920.jpg', (0.04, 0.04, 0.96, 0.95), 'bw', 'FROM PROSPECT POINT, 1905 TO 1920  ·  ' + LOC),
    'canadian1910': ('loc-det-4a18800-american-falls-from-canadian-shore-1905-1920.jpg', (0.03, 0.2, 0.97, 0.93), 'bw', 'THE AMERICAN FALLS, 1905 TO 1920  ·  ' + LOC),
    'brink': ('loc-det-4a19727-brink-of-american-falls-1900-1910.jpg', (0.04, 0.07, 0.96, 0.88), 'bw', 'THE BRINK OF THE AMERICAN FALLS, 1900 TO 1910  ·  ' + LOC),
    'bridge1890': ('loc-det-4a27421-bridge-to-goat-island-c1890.jpg', (0.03, 0.04, 0.97, 0.84), 'bw', 'A BRIDGE TO GOAT ISLAND, ABOUT 1890  ·  ' + LOC),
    'prospect1908': ('loc-det-4a28379-falls-from-prospect-point-c1908.jpg', (0.03, 0.06, 0.97, 0.95), 'bw', 'FROM PROSPECT POINT, ABOUT 1908  ·  ' + LOC),
    'canadian1908': ('loc-det-4a28381-american-falls-from-canadian-shore-c1908.jpg', (0.03, 0.06, 0.97, 0.95), 'bw', 'THE AMERICAN FALLS, ABOUT 1908  ·  ' + LOC),
    'colour1898': ('loc-det-4a31781-american-falls-from-canadian-shore-c1898-colour.jpg', (0.03, 0.05, 0.97, 0.93), 'colour', 'THE AMERICAN FALLS, ABOUT 1898 (COLOURED PRINT)  ·  ' + LOC),
    'goat1898': ('loc-det-4a31786-american-fall-from-goat-island-1898.jpg', (0.03, 0.05, 0.97, 0.93), 'colour', 'THE AMERICAN FALLS FROM GOAT ISLAND, 1898 (COLOURED PRINT)  ·  ' + LOC),
    'belowcolour': ('loc-ppmsca-17830-american-falls-photochrom-c1900.jpg', (0.02, 0.04, 0.98, 0.90), 'colour', 'THE AMERICAN FALLS AND THE FALLEN ROCK, ABOUT 1900 (PHOTOCHROM)  ·  LIBRARY OF CONGRESS'),
    'prospect1901': ('loc-ppmsca-17831-prospect-point-photochrom-c1901.jpg', (0.02, 0.04, 0.98, 0.88), 'colour', 'PROSPECT POINT, ABOUT 1901 (PHOTOCHROM)  ·  LIBRARY OF CONGRESS'),
    'frostwork1890': ('loc-stereo-1s52158-frostwork-under-horseshoe-1890.jpg', (0.075, 0.09, 0.49, 0.80), 'bw', 'ICE UNDER THE HORSESHOE FALLS, 1890 (STEREOGRAPH, ONE HALF)  ·  LIBRARY OF CONGRESS'),
    'gorge1905': ('loc-stereo-1s52283-american-falls-bridge-gorge-1905.jpg', (0.085, 0.08, 0.49, 0.80), 'bw', 'THE AMERICAN FALLS AND THE GORGE FROM GOAT ISLAND, 1905 (STEREOGRAPH, ONE HALF)  ·  LIBRARY OF CONGRESS'),
    'icebridge1903': ('loc-stereo-1s52496-frozen-gorge-ice-bridge-1903.jpg', (0.04, 0.08, 0.49, 0.82), 'bw', 'THE FROZEN GORGE FROM GOAT ISLAND, 1903 (STEREOGRAPH, ONE HALF)  ·  LIBRARY OF CONGRESS'),
    # Real photos of May 1973 (U.S. EPA, DOCUMERICA; National Archives, use unrestricted), added 20 Dec 2026
    'crowd1973': ('nara-412-DA-7052-luna-island-visitors-1973.jpg', (0.02, 0.025, 0.98, 0.975), 'colour', 'VISITORS ON LUNA ISLAND, MAY 1973  ·  EPA DOCUMERICA  ·  NATIONAL ARCHIVES (412-DA-7052)'),
    'goat1973': ('nara-412-DA-7064-american-falls-from-goat-island-1973.jpg', (0.02, 0.025, 0.98, 0.975), 'colour', 'THE AMERICAN FALLS FROM GOAT ISLAND, MAY 1973  ·  EPA DOCUMERICA  ·  NATIONAL ARCHIVES (412-DA-7064)'),
    'aerial1973': ('nara-412-DA-7069-american-falls-from-the-air-1973.jpg', (0.02, 0.025, 0.98, 0.975), 'colour', 'THE AMERICAN FALLS AND THE FALLEN ROCK FROM THE AIR, MAY 1973  ·  EPA DOCUMERICA  ·  NATIONAL ARCHIVES (412-DA-7069)'),
}
USACE_DIR = os.path.join(V15, 'photos', 'usace')
# 1969 photographs (U.S. Army Corps of Engineers): until the owner adds them, a Flow image is used, labelled ILLUSTRATION.
USACE = {'dry1': (4, 'THE DRY AMERICAN FALLS, 1969'), 'dry2': (1, 'THE DRY AMERICAN FALLS, 1969'), 'dry3': (7, 'THE DRY AMERICAN FALLS, 1969')}
USACE_LINE = '  ·  U.S. ARMY CORPS OF ENGINEERS, BUFFALO DISTRICT  ·  PUBLIC DOMAIN'


def picture(key):
    """key: a PHOTOS or USACE name, or 'flow:N'. Returns (image, tag kind, tag line) or None."""
    if key.startswith('flow:'):
        p = os.path.join(V15, 'images', '%03d.jpg' % int(key[5:]))
        if not os.path.exists(p): return None
        return load(p, None, 'colour'), 'ILLUSTRATION', 'NOT A PHOTOGRAPH  ·  MADE WITH AI (GOOGLE FLOW)'
    if key in PHOTOS:
        f, crop, mode, line = PHOTOS[key]
        return load(os.path.join(PICS, f), crop, mode), 'ARCHIVE', line
    if key in USACE:
        p = os.path.join(USACE_DIR, key + '.jpg')
        if os.path.exists(p): return load(p, None, 'bw'), 'ARCHIVE', USACE[key][1] + USACE_LINE
        fp = os.path.join(V15, 'images', '%03d.jpg' % USACE[key][0])
        if os.path.exists(fp):
            return load(fp, None, 'colour'), 'ILLUSTRATION', 'AN ILLUSTRATION OF THE DRY FALLS, 1969 (NOT A PHOTOGRAPH)  ·  MADE WITH AI (GOOGLE FLOW)'
    return None


# ---------------------------------------------------------------- overlays
def underline_phrase(cr, lines, phrase, x, y0, lh, p, a):
    if not phrase or p <= 0: return
    full = ' '.join(lines); i = full.lower().find(phrase.lower())
    if i < 0: return
    j = i + len(phrase); pos = 0; spans = []
    for li, ln in enumerate(lines):
        a0, a1 = pos, pos + len(ln); s0, s1 = max(i, a0), min(j, a1)
        if s0 < s1: spans.append((li, x + tw(cr, ln[:s0 - a0]), x + tw(cr, ln[:s1 - a0])))
        pos = a1 + 1
    left = sum(b - a_ for _, a_, b in spans) * p
    cr.set_source_rgba(*RED, a); cr.set_line_width(4)
    for li, xa, xb in spans:
        if left <= 0: break
        L = min(xb - xa, left); left -= L
        cr.move_to(xa, y0 + li * lh + 12); cr.line_to(xa + L, y0 + li * lh + 12); cr.stroke()


def ov_quote(cr, t, d, kv):
    """A quotation typed over the picture, lower left, on a dark fade."""
    body = kv['quote']; mode = kv.get('qmode', '')
    g = cairo.LinearGradient(0, 0, 1450, 0); g.add_color_stop_rgba(0, *NIGHT, 0.88); g.add_color_stop_rgba(0.6, *NIGHT, 0.6); g.add_color_stop_rgba(1, *NIGHT, 0)
    cr.set_source(g); cr.rectangle(0, 0, 1450, H); cr.fill()
    g = cairo.LinearGradient(0, H - 620, 0, H); g.add_color_stop_rgba(0, *NIGHT, 0); g.add_color_stop_rgba(0.55, *NIGHT, 0.55); g.add_color_stop_rgba(1, *NIGHT, 0.8)
    cr.set_source(g); cr.rectangle(0, H - 620, W, 620); cr.fill()
    parts = body.split('|')
    size = 50 if len(body) < 120 else 44 if len(body) < 200 else 38
    font(cr, SERIF, size, False, mode != 'letter'); lh = size * 1.34
    lines = []
    for k, p in enumerate(parts):
        if k: lines.append('')
        q = p if mode in ('letter', 'note') or k else '\u201c' + p + ('\u201d' if k == len(parts) - 1 else '')
        if mode != 'letter' and mode != 'note' and len(parts) > 1: q = '\u201c' + p + '\u201d'
        lines += wrap(cr, q, 1060)
    n = sum(len(l) for l in lines); dur = min(2.4, 0.6 + n / 80)
    shown = int(n * seg(t, 0.4, 0.4 + dur))
    top = H - 190 - len(lines) * lh
    a = ease(seg(t, 0.2, 0.6))
    if mode == 'note':
        font(cr, MONO, 18, True); cr.set_source_rgba(*RED, a); text(cr, 'PARAPHRASE, NOT A QUOTATION', 120, top - 30, 2.5)
        font(cr, SERIF, size, False, True)
    elif mode == 'two':
        pass
    underline_phrase(cr, lines, kv.get('hl'), 120, top + lh * 0.8, lh, ease(seg(t, 0.5 + dur, 1.1 + dur)), a)
    cr.set_source_rgba(*MIST, a); left = shown
    for i, ln in enumerate(lines):
        if left <= 0: break
        text(cr, ln[:left], 120, top + lh * 0.8 + i * lh); left -= len(ln)
    font(cr, SANS, 17, True); cr.set_source_rgba(*MIST2, a * ease(seg(t, 0.6, 1.2)))
    text(cr, kv.get('src', IJC), 122, H - 150, 2)


def card(cr, x, y, w, h, a, rot=-0.012):
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.rotate(rot); cr.translate(-w / 2, -h / 2)
    shadow(cr, 0, 0, w, h, 4, 0.45 * a, 14)
    cr.set_source_rgba(*CARD, a); rrect(cr, 0, 0, w, h, 4); cr.fill()
    cr.set_source_rgba(*INK2, 0.45 * a); cr.set_line_width(1.2); cr.set_dash([9, 7]); cr.move_to(44, 14); cr.line_to(44, h - 14); cr.stroke(); cr.set_dash([])
    return cr  # caller restores


def tickmark(cr, x, y, s, p, w=6):
    if p <= 0: return
    pts = [(x + s * 0.18, y + s * 0.55), (x + s * 0.42, y + s * 0.82), (x + s * 0.95, y - s * 0.12)]
    l1 = math.dist(pts[0], pts[1]); l2 = math.dist(pts[1], pts[2]); L = (l1 + l2) * p
    cr.set_source_rgba(*RED, 1); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(*pts[0])
    if L <= l1:
        f = L / l1; cr.line_to(pts[0][0] + (pts[1][0] - pts[0][0]) * f, pts[0][1] + (pts[1][1] - pts[0][1]) * f)
    else:
        cr.line_to(*pts[1]); f = (L - l1) / l2
        cr.line_to(pts[1][0] + (pts[2][0] - pts[1][0]) * f, pts[1][1] + (pts[2][1] - pts[1][1]) * f)
    cr.stroke()


def bwrap(cr, s, width):
    """Wrap into as many lines as wrap() needs, but with the lines evened out."""
    n = len(wrap(cr, s, width))
    if n < 2: return [s]
    words = s.split(); best = None
    for lw in range(int(width * 0.5), int(width) + 1, 8):
        ls = wrap(cr, s, lw)
        if len(ls) == n:
            best = ls; break
    return best or wrap(cr, s, width)


def ov_ballot(cr, t, d, kv):
    """The ballot card: paper, on the right, sliding in."""
    opts = [o for o in kv.get('bo', '').split('|') if o]
    q = kv.get('bq', ''); head = kv.get('bh', 'OUR BALLOT'); mode = kv.get('bm', '')
    w = 740; font(cr, SERIF, 42, True); ql = wrap(cr, q, w - 150)
    font(cr, SANS, 33); ol = [bwrap(cr, o, w - 200) for o in opts]   # long answers wrap inside the card
    rh = [76 + (len(l) - 1) * 42 for l in ol]
    h = 136 + len(ql) * 50 + (sum(rh) if opts else 40) + 50
    s = ease(seg(t, 0.25, 0.85)); a = s
    x = W - 110 - w + (1 - s) * 260; y = max(110, (H - 140 - h) / 2 - 20)
    card(cr, x, y, w, h, a)
    font(cr, MONO, 17, True); cr.set_source_rgba(*RED, a); text(cr, head, 80, 62, 2.5)
    if mode == 'pen':
        font(cr, MONO, 15, True); cr.set_source_rgba(*RED, a * ease(seg(t, 1.2, 1.8))); rtext(cr, 'MAKE YOUR PICK', w - 36, 62, 2)
    font(cr, SERIF, 42, True); cr.set_source_rgba(*INK, a)
    for i, ln in enumerate(ql): text(cr, ln, 80, 122 + i * 50)
    oy = 122 + len(ql) * 50 + 52
    tick = int(kv.get('bt', 0)); tt = float(kv.get('btt', 0.9))
    if not opts and kv.get('bx'):
        font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a * ease(seg(t, 0.9, 1.4))); text(cr, kv['bx'], 80, oy - 6, 1.5)
    for i, o in enumerate(opts):
        b = ease(seg(t, 0.6 + i * 0.2, 1.0 + i * 0.2)) * a; yy = oy + sum(rh[:i]); bs = 44
        cr.set_source_rgba(*INK, b); cr.set_line_width(3); cr.rectangle(80, yy - 32, bs, bs); cr.stroke()
        if mode == 'pen' and t > 1.2:
            cr.set_source_rgba(*RED, 0.2 * b * (0.55 + 0.45 * math.sin((t - 1.2) * 4 + i))); cr.rectangle(82, yy - 30, bs - 4, bs - 4); cr.fill()
        if mode == 'list':
            font(cr, MONO, 20, True); cr.set_source_rgba(*INK2, b); ctext(cr, str(i + 1), 80 + bs / 2, yy - 5)
        font(cr, SANS, 33); cr.set_source_rgba(*INK, b)
        for j, ln in enumerate(ol[i]): text(cr, ln, 150, yy + j * 42)
        if tick == i + 1: tickmark(cr, 80, yy - 32, bs, ease(seg(t, tt, tt + 0.5)))
    cr.restore()


def ov_list(cr, t, d, kv, rows, head, prices=None, hi=0):
    w = 880 if prices else 760; h = 120 + len(rows) * (110 if prices else 74) + 30
    s = ease(seg(t, 0.25, 0.85)); x = W - 110 - w + (1 - s) * 260; y = (H - 140 - h) / 2 - 10
    card(cr, x, y, w, h, s)
    font(cr, MONO, 17, True); cr.set_source_rgba(*RED, s); text(cr, head, 80, 62, 2.5)
    for i, r in enumerate(rows):
        on = not hi or hi == i + 1
        b = ease(seg(t, 0.6 + i * 0.35, 1.0 + i * 0.35)) * s * (1 if on else 0.35); yy = 140 + i * (110 if prices else 74)
        if prices is None:
            cr.set_source_rgba(*INK, b); cr.set_line_width(3); cr.rectangle(80, yy - 30, 36, 36); cr.stroke()
            tickmark(cr, 80, yy - 30, 36, ease(seg(t, 0.9 + i * 0.35, 1.3 + i * 0.35)) if b > 0 else 0, 5)
            font(cr, SANS, 27, True); cr.set_source_rgba(*INK, b); text(cr, r, 138, yy, 1.2)
        else:
            font(cr, MONO, 28, True); cr.set_source_rgba(*INK2, b); text(cr, str(i + 1), 80, yy)
            font(cr, SANS, 27, True); cr.set_source_rgba(*INK, b); text(cr, r, 124, yy, 1)
            if on and (hi or t > 2.0):
                font(cr, SANS, 27, True); cr.set_source_rgba(*RED, b * ease(seg(t, 0.9 if hi else 2.0, 1.4 if hi else 2.5))); text(cr, prices[i], 124, yy + 40, 1)
    cr.restore()


def ov_big(cr, t, d, kv):
    a = ease(seg(t, 0.25, 0.8))
    if kv.get('bigmode') == 'two':
        bigs = kv['big'].split('|'); subs = kv.get('sub', '|').split('|')
        for k in range(2):
            cx = W / 2 + (-440 if k == 0 else 440); b = ease(seg(t, 0.3 + k * 1.0, 0.9 + k * 1.0))
            font(cr, SANS, 84, True); cr.set_source_rgba(*(MIST if k == 0 else RED), b); ctext(cr, bigs[k], cx, 520)
            font(cr, SANS, 26, True); cr.set_source_rgba(*MIST2, b); ctext(cr, subs[k], cx, 586, 2)
        font(cr, SANS, 76, True); cr.set_source_rgba(*MIST3, ease(seg(t, 1.0, 1.5))); ctext(cr, '\u2192', W / 2, 515)
        return
    font(cr, SANS, 140, True); cr.set_source_rgba(*MIST, a); ctext(cr, kv['big'], W / 2, 540)
    cr.set_source_rgba(*RED, a); cr.rectangle(W / 2 - 60, 588, 120, 5); cr.fill()
    font(cr, SANS, 32, True); cr.set_source_rgba(*MIST2, a * ease(seg(t, 0.5, 1.1)))
    for i, ln in enumerate(wrap(cr, kv.get('sub', ''), 1400, 2)): ctext(cr, ln, W / 2, 664 + i * 46, 2)


def ov_cover(cr, t, d, kv):
    a = ease(seg(t, 0.25, 0.9)); parts = kv['cover'].split('|')
    cr.set_source_rgba(*MIST, 0.6 * a); cr.set_line_width(2); cr.rectangle(460, 300, 1000, 400); cr.stroke()
    font(cr, SERIF, 70, True); cr.set_source_rgba(*MIST, a); ctext(cr, parts[0], W / 2, 500)
    if len(parts) > 1:
        font(cr, SERIF, 42, False, True); cr.set_source_rgba(*MIST2, a * ease(seg(t, 0.7, 1.3))); ctext(cr, parts[1], W / 2, 572)
    cr.set_source_rgba(*RED, a); cr.rectangle(W / 2 - 50, 610, 100, 4); cr.fill()


def ov_tline(cr, t, d, kv):
    items = [it.split(':', 1) for it in kv['items'].split('|')]
    g = cairo.LinearGradient(0, H - 470, 0, H); g.add_color_stop_rgba(0, *NIGHT, 0); g.add_color_stop_rgba(0.35, *NIGHT, 0.82); g.add_color_stop_rgba(1, *NIGHT, 0.9)
    cr.set_source(g); cr.rectangle(0, H - 470, W, 470); cr.fill()
    a = ease(seg(t, 0.2, 0.7)); y = H - 250; x0, x1 = 260, W - 260
    font(cr, MONO, 20, True); cr.set_source_rgba(*RED, a); ctext(cr, kv.get('head', ''), W / 2, y - 140, 3.5)
    cr.set_source_rgba(*MIST2, a); cr.set_line_width(3); cr.move_to(x0, y); cr.line_to(x0 + (x1 - x0) * ease(seg(t, 0.3, 1.1)), y); cr.stroke()
    n = len(items); step = (x1 - x0) / max(1, n - 1)
    for i, (yr, lab) in enumerate(items):
        cx = x0 + i * step if n > 1 else W / 2; b = ease(seg(t, 0.6 + i * 0.6, 1.1 + i * 0.6))
        cr.set_source_rgba(*RED, b); cr.arc(cx, y, 11, 0, 2 * math.pi); cr.fill()
        font(cr, SANS, 54 if len(yr) <= 5 else 38, True); cr.set_source_rgba(*MIST, b); ctext(cr, yr, cx, y - 34)
        font(cr, SANS, 22, True); cr.set_source_rgba(*MIST2, b)
        for k, ln in enumerate(wrap(cr, lab, 420, 1.5)): ctext(cr, ln, cx, y + 52 + k * 30, 1.5)


def ov_news(cr, t, d, kv):
    s = ease(seg(t, 0.2, 0.8)); w, h = 1100, 560; x, y = (W - w) / 2, 170 + (1 - s) * 40
    cr.save(); cr.translate(x + w / 2, y + h / 2); cr.rotate(0.012); cr.translate(-w / 2, -h / 2)
    shadow(cr, 0, 0, w, h, 2, 0.5 * s, 16)
    cr.set_source_rgba(*hexc('#E6DFCB'), s); cr.rectangle(0, 0, w, h); cr.fill()
    font(cr, SERIF, 30, True); cr.set_source_rgba(*INK, s); ctext(cr, kv.get('paper', ''), w / 2, 70, 4)
    cr.set_line_width(2); cr.move_to(60, 92); cr.line_to(w - 60, 92); cr.stroke()
    font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, s); ctext(cr, kv.get('date', ''), w / 2, 120, 2.5)
    cr.move_to(60, 136); cr.line_to(w - 60, 136); cr.stroke()
    font(cr, 'Liberation Serif', 76, True); b = ease(seg(t, 0.6, 1.2)) * s; cr.set_source_rgba(*INK, b)
    for i, ln in enumerate(wrap(cr, kv['news'], w - 140)): ctext(cr, ln, w / 2, 250 + i * 86)
    font(cr, MONO, 15, True); cr.set_source_rgba(*RED, s); ctext(cr, 'THE HEADLINE, RETYPED FROM THE PAGE (NOT A SCAN)', w / 2, h - 36, 2.5)
    cr.restore()


def ov_ask(cr, t, d, kv):
    word = 'SUBSCRIBE' if kv.get('subscribe') else 'LIKE'
    line = kv.get('askline', '')
    a = ease(seg(t, 0.3, 0.9))
    font(cr, SANS, 28, True); cr.set_source_rgba(*MIST, a); ctext(cr, line, W / 2, 430, 2.5)
    bw = 440; bx = W / 2 - bw / 2; by = 480
    shadow(cr, bx, by, bw, 116, 6, 0.4 * a)
    cr.set_source_rgba(*CARD, a); rrect(cr, bx, by, bw, 116, 6); cr.fill()
    cr.set_source_rgba(*INK, a); cr.set_line_width(4); cr.rectangle(bx + 40, by + 28, 60, 60); cr.stroke()
    tickmark(cr, bx + 40, by + 28, 60, ease(seg(t, 1.0, 1.5)), 7)
    font(cr, SANS, 46, True); cr.set_source_rgba(*INK, a); text(cr, word, bx + 136, by + 76, 3)


def overlays(cr, t, d, kv):
    if kv.get('big'): ov_big(cr, t, d, kv)
    if kv.get('cover'): ov_cover(cr, t, d, kv)
    if kv.get('news'): ov_news(cr, t, d, kv)
    if kv.get('items'): ov_tline(cr, t, d, kv)
    if kv.get('quote'): ov_quote(cr, t, d, kv)
    if kv.get('bq') or kv.get('bo'):
        cr.save(); ov_ballot(cr, t, d, kv); cr.restore()
    if kv.get('rows'):
        cr.save(); ov_list(cr, t, d, kv, kv['rows'].split('|'), kv.get('rhead', '')); cr.restore()
    if kv.get('cost') is not None and 'cost' in kv:
        cr.save(); ov_list(cr, t, d, kv, [c[0] for c in COSTS], 'THE 1973 BOOKLET: THREE POSSIBLE CHANGES', [c[1] for c in COSTS], int(kv['cost'])); cr.restore()
    if kv.get('subscribe') or kv.get('like'): ov_ask(cr, t, d, kv)
    if kv.get('note'): note(cr, kv['note'], ease(seg(t, 0.8, 1.4)))


def dim_for(kv):
    if 'dim' in kv: return float(kv['dim'])
    if kv.get('big') or kv.get('cover') or kv.get('subscribe') or kv.get('like'): return 0.55
    if kv.get('news'): return 0.45
    if kv.get('quote') or kv.get('items'): return 0.15
    if kv.get('bq') or kv.get('bo') or kv.get('rows') or 'cost' in kv: return 0.25
    return 0.0


def tag_for(kv, kind, line):
    """The tag follows the overlay when the overlay carries the fact (a quote, a number), else the picture."""
    if kv.get('tag'):
        k, _, l = kv['tag'].partition(':'); return k, l
    if kv.get('quote'): return ('RECORD' if kv.get('qmode') == 'note' else 'DOCUMENT'), kv.get('src', IJC) + '  ·  PICTURE: ' + line.split('  ·  ')[0]
    if kv.get('big') or kv.get('items'): return kv.get('kind', 'DATA'), kv.get('src', '') + '  ·  PICTURE: ' + line.split('  ·  ')[0]
    if kv.get('news'): return 'DOCUMENT', 'THE ASSOCIATED PRESS, EVENING STAR (WASHINGTON), 19 JANUARY 1931, PAGE 1  ·  LIBRARY OF CONGRESS, CHRONICLING AMERICA'
    if 'cost' in kv: return 'DOCUMENT', 'THE 1973 BOOKLET (IJC): PRELIMINARY COSTS, 1973 DOLLARS  ·  PICTURE: ' + line.split('  ·  ')[0]
    if kv.get('bm') != 'real' and (kv.get('bq') or kv.get('bo')) and 'BOOKLET' not in kv.get('bh', '') and 'VERDICT' not in kv.get('bh', ''):
        return kind, line
    return kind, line


def pic_shot(cr, t, d, kv, key):
    src = picture(key)
    if src is None:
        pending(cr, ('FLOW IMAGE %03d' % int(key[5:])) if key.startswith('flow:') else ('1969 PHOTOGRAPH ' + key.upper()))
        kind, line = ('ILLUSTRATION', 'NOT A PHOTOGRAPH  ·  MADE WITH AI (GOOGLE FLOW)  ·  PENDING') if key.startswith('flow:') else ('ARCHIVE', 'PENDING')
    else:
        im, kind, line = src
        z0, z1 = (float(x) for x in kv.get('z', '1.0>1.08').split('>'))
        kenburns(cr, im, t, d, z0, z1, float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)))
        vignette(cr, 0.5)
    dim(cr, dim_for(kv))
    overlays(cr, t, d, kv)
    k, l = tag_for(kv, kind, line); tag(cr, k, l, tagin(t))
    if kv.get('qr') == 'corner': qr_corner(cr, t)
    fadeio(cr, t, d)


def photo_shot(cr, t, d, kv): pic_shot(cr, t, d, kv, kv['file'])
REROLL = {9}   # wrong landscape (mountains): never shown (005 and 008 were re-rolled on 19 Dec)


def flow_shot(cr, t, d, kv):
    n = int(kv['n'])
    if n in REROLL and kv.get('alt'): n = int(kv['alt'])
    pic_shot(cr, t, d, kv, 'flow:%d' % n)


def dark_shot(cr, t, d, kv):
    dark(cr); overlays(cr, t, d, kv)
    k, l = (kv.get('tag', 'RECORD:' + kv.get('src', '')).partition(':')[::2])
    tag(cr, k, l, tagin(t)); fadeio(cr, t, d)


def pair_shot(cr, t, d, kv):
    dark(cr)
    L = picture(kv['left']); R = picture(kv['right'])
    for k, src in enumerate((L, R)):
        x0 = 0 if k == 0 else W / 2 + 3
        a = ease(seg(t, 0.15 + k * 0.8, 0.7 + k * 0.8))
        if src:
            im = src[0]; iw, ih = im.size; bw, bh = W / 2 - 3, H
            s = max(bw / iw, bh / ih) * (1.0 + 0.04 * ease(t / d)); cw, ch = bw / s, bh / s
            cut = im.transform((int(bw), int(bh)), Image.EXTENT, ((iw - cw) / 2, (ih - ch) / 2, (iw + cw) / 2, (ih + ch) / 2), Image.BICUBIC)
            cr.save(); cr.rectangle(x0, 0, bw, bh); cr.clip(); cr.set_source_surface(surf_from_pil(cut), x0, 0); cr.paint_with_alpha(a); cr.restore()
        lab = kv.get('llab' if k == 0 else 'rlab', ''); font(cr, SANS, 30, True); lw = tw(cr, lab, 4)
        cr.set_source_rgba(*NIGHT, 0.7 * a); rrect(cr, x0 + W / 4 - lw / 2 - 24, 78, lw + 48, 60, 6); cr.fill()
        cr.set_source_rgba(*MIST, a); ctext(cr, lab, x0 + W / 4, 120, 4)
    vignette(cr, 0.4)
    font(cr, SERIF, 54, True); cr.set_source_rgba(*MIST, ease(seg(t, 1.8, 2.4))); ctext(cr, 'The same waterfall.', W / 2, H - 170)
    kinds = {s[1] for s in (L, R) if s}
    tag(cr, ' AND '.join(sorted(kinds)) or 'ARCHIVE', 'LEFT: ' + (L[2].split('  ·  ')[0] if L else 'PENDING') + '  ·  RIGHT: ' + (R[2].split('  ·  ')[0] if R else 'PENDING'), tagin(t))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- diagrams (dark)
FT = 3.4; CX, CREST = 980, 250


def label(cr, s, x, y, a, col=MIST, size=26, right=False):
    font(cr, SANS, size, True); cr.set_source_rgba(*col, a); (rtext if right else text)(cr, s, x, y, 1.5)


def bracket(cr, x, y0, y1, lab, a, side=1, col=MIST):
    cr.set_source_rgba(*col, a); cr.set_line_width(3)
    cr.move_to(x, y0); cr.line_to(x + 18 * side, y0); cr.line_to(x + 18 * side, y1); cr.line_to(x, y1); cr.stroke()
    lines = lab.split('\n'); font(cr, SANS, 26, True)
    for i, ln in enumerate(lines):
        yy = (y0 + y1) / 2 + 9 + (i - (len(lines) - 1) / 2) * 34
        (text if side > 0 else rtext)(cr, ln, x + 34 * side, yy, 1.5)


def section_base(cr, a, water=True, t=0.0, notch=0.0, pile=1.0, pool_up=0.0):
    pool_y = CREST + 167 * FT
    cr.set_source_rgba(*WATER, a); cr.rectangle(0, CREST - 16, CX, 16); cr.fill()
    cr.set_source_rgba(*WATER, 0.8 * a); cr.rectangle(CX, pool_y - pool_up * FT, W - CX, H); cr.fill()
    for top, bot, col in [(0, 80, DOLO), (80, 140, SHALE), (140, 180, LOWER)]:
        y0 = CREST + top * FT; y1 = CREST + bot * FT; cr.set_source_rgba(*col, a)
        if top == 80 and notch > 0:
            cr.move_to(0, y0); cr.line_to(CX - notch * FT, y0); cr.line_to(CX - notch * FT * 0.6, y1); cr.line_to(0, y1); cr.close_path(); cr.fill()
        else:
            cr.rectangle(0, y0, CX, y1 - y0); cr.fill()
    cr.set_source_rgba(*LOWER, a); cr.rectangle(0, CREST + 180 * FT, W, H); cr.fill()
    if pile > 0:
        top_y = CREST + (167 - 67 * pile) * FT
        cr.set_source_rgba(*TALUS, a)
        cr.move_to(CX, top_y); cr.line_to(CX + 50, top_y - 6); cr.line_to(CX + 330 * pile, pool_y + 20); cr.line_to(CX, pool_y + 20); cr.close_path(); cr.fill()
        rng = np.random.default_rng(3); cr.set_source_rgba(*NIGHT, 0.4 * a); cr.set_line_width(1.5)
        for _ in range(40):
            bx = CX + rng.uniform(5, 300 * pile); by = rng.uniform(top_y + 10, pool_y)
            if by < top_y + (bx - CX) * ((pool_y - top_y) / (330 * pile)) - 6: continue
            r = rng.uniform(8, 20); cr.rectangle(bx, by, r * 1.5, r); cr.stroke()
    if water:
        land = CREST + (167 - 67 * pile) * FT if pile > 0 else pool_y
        for k in range(8):
            ph = (t * 0.8 + k * 0.13) % 1
            cr.set_source_rgba(*WATER_L, 0.75 * a); cr.set_line_width(3)
            cr.move_to(CX + 2 + k * 5, CREST - 6); cr.curve_to(CX + 24 + k * 6, CREST + 10, CX + 34 + k * 6, CREST + 60, CX + 40 + k * 6, land); cr.stroke()
            cr.set_source_rgba(*MIST, 0.6 * a); cr.arc(CX + 30 + k * 6, CREST + (land - CREST) * ph, 3, 0, 2 * math.pi); cr.fill()


def section_shot(cr, t, d, kv):
    dark(cr); mode = kv.get('mode', 'drop'); a = ease(seg(t, 0.1, 0.6)); b = ease(seg(t, 0.7, 1.3)); pool_y = CREST + 167 * FT
    if mode == 'undercut':
        notch = 26 * ease(seg(t, 0.8, 3.2)); section_base(cr, a, True, t, notch)
        fall = ease(seg(t, 3.4, 4.6))
        if fall > 0:
            cr.save(); cr.translate(CX - 18 * FT, CREST + fall * 120); cr.rotate(fall * 0.5)
            cr.set_source_rgba(*DOLO, a); cr.rectangle(0, 0, 18 * FT, 36 * FT); cr.fill(); cr.restore()
        label(cr, 'THE SOFT LAYER WEARS AWAY', 140, CREST + 112 * FT, a * ease(seg(t, 1.0, 1.6)))
        label(cr, 'THE HARD CAP IS LEFT HANGING', 140, CREST + 40 * FT, a * ease(seg(t, 2.0, 2.6)), NIGHT)
        label(cr, '...UNTIL IT BREAKS OFF', CX + 140, CREST + 30 * FT, a * ease(seg(t, 3.6, 4.2)), RED)
    else:
        section_base(cr, a, mode not in ('layers', 'shale'), t)
    if mode == 'drop':
        bracket(cr, CX + 380, CREST, pool_y, 'ABOUT\n170 FEET', b)
        label(cr, 'THE RIVER', 140, CREST - 40, a); label(cr, 'THE POOL BELOW', CX + 440, pool_y + 70, a)
        label(cr, 'THE WATER LANDS ON BROKEN ROCK', CX + 140, CREST + 120 * FT, b * ease(seg(t, 1.6, 2.2)), RED)
    elif mode == 'plunge':
        bracket(cr, CX + 380, CREST, CREST + 100 * FT, 'ABOUT 100 FEET\nOF FREE FALL', b, col=RED)
        bracket(cr, CX + 380, CREST + 100 * FT, pool_y, 'THE ROCK\nPILE', b * ease(seg(t, 1.2, 1.8)))
        label(cr, 'BY THE 1970s (IJC REPORT, 1975)', 140, CREST - 40, a, MIST2)
    elif mode in ('layers', 'shale'):
        bracket(cr, CX - 40, CREST, CREST + 80 * FT, 'LOCKPORT DOLOMITE\nHARD, ABOUT 80 FT', b, side=-1, col=NIGHT)
        bracket(cr, CX - 40, CREST + 80 * FT, CREST + 140 * FT, 'ROCHESTER SHALE\nSOFTER, ABOUT 60 FT', b * ease(seg(t, 1.2, 1.8)), side=-1)
        if mode == 'shale':
            cr.set_source_rgba(*RED, a); cr.set_line_width(5); cr.rectangle(CX - 2, CREST + 80 * FT, 26, 60 * FT); cr.stroke()
            label(cr, 'THE LAYER THEY CAME TO STUDY', CX + 70, CREST + 105 * FT, b, RED)
            label(cr, 'NOW OUT OF THE WATER', CX + 70, CREST + 105 * FT + 36, b, MIST2)
            cr.set_source_rgba(*MIST2, a); cr.set_line_width(8); cr.move_to(CX - 120, CREST - 8); cr.line_to(CX + 8, CREST - 8); cr.stroke()
            for k in range(7):
                f = ((t * 0.9 + k / 7) % 1)
                cr.set_source_rgba(*WATER_L, (1 - f) * a); cr.arc(CX + 16 + f * 40, CREST + 10 + f * 250, 4, 0, 2 * math.pi); cr.fill()
            label(cr, 'SPRINKLERS KEPT IT WET', CX + 70, CREST + 30, a * ease(seg(t, 1.6, 2.2)))
    elif mode == 'instruments':
        cr.set_source_rgba(*MIST, a); cr.set_line_width(3)
        for k, xx in enumerate([CX - 520, CX - 380, CX - 240, CX - 110]):
            dd = ease(seg(t, 0.5 + k * 0.3, 1.2 + k * 0.3)) * 130 * FT; cr.move_to(xx, CREST); cr.line_to(xx, CREST + dd); cr.stroke()
        label(cr, 'BOREHOLES', CX - 560, CREST - 30, b)
        cr.set_source_rgba(*RED, a); cr.set_line_width(2.5)
        for k in range(5):
            x0 = CX - 60 - k * 70; cr.move_to(x0, CREST + 10 + k * 22); cr.line_to(x0 + 40, CREST + 60 + k * 30); cr.line_to(x0 + 20, CREST + 110 + k * 30); cr.stroke()
        label(cr, 'CRACKS AND JOINTS MAPPED', CX + 140, CREST + 40, b * ease(seg(t, 1.4, 2.0)), RED)
        for k in range(4):
            cr.set_source_rgba(*MIST, a); cr.rectangle(CX - 14, CREST + 40 + k * 110, 14, 14); cr.fill()
        label(cr, 'INSTRUMENTS: MOVEMENT AND WATER PRESSURE', CX + 140, CREST + 100 * FT, b * ease(seg(t, 2.0, 2.6)))
    elif mode == 'talus':
        top_y = CREST + 100 * FT
        bracket(cr, CX + 420, top_y, pool_y, 'THE PILE:\n25 TO 50 FEET DEEP', b)
        cr.set_source_rgba(*MIST2, a); cr.set_line_width(5); cr.set_dash([14, 10])
        cr.move_to(CX, pool_y - 65 * FT); cr.line_to(CX + 170, pool_y - 65 * FT); cr.line_to(CX + 170, pool_y - 30 * FT); cr.line_to(CX + 290, pool_y - 30 * FT); cr.stroke(); cr.set_dash([])
        label(cr, 'SHELVES OF BEDROCK UNDERNEATH,', CX + 140, CREST + 34 * FT, b * ease(seg(t, 1.4, 2.0)), RED)
        label(cr, 'UP TO 65 FEET ABOVE THE POOL', CX + 140, CREST + 34 * FT + 36, b * ease(seg(t, 1.4, 2.0)), RED)
    elif mode == 'protect':
        cr.set_source_rgba(*RED, a); cr.set_line_width(6)
        for k in range(3):
            yy = CREST + (110 + k * 18) * FT
            cr.move_to(CX + 270, yy); cr.line_to(CX + 130, yy); cr.stroke()
            cr.move_to(CX + 130, yy); cr.line_to(CX + 150, yy - 12); cr.move_to(CX + 130, yy); cr.line_to(CX + 150, yy + 12); cr.stroke()
        label(cr, 'THE PILE SHIELDS THE FOOT OF THE CLIFF', CX + 300, CREST + 104 * FT, b, RED)
        label(cr, 'REMOVE IT, AND EROSION SPEEDS UP', CX + 300, CREST + 104 * FT + 38, b * ease(seg(t, 1.4, 2.0)))
        label(cr, '(IJC REPORT, 1975)', CX + 300, CREST + 104 * FT + 76, b * ease(seg(t, 1.4, 2.0)), MIST2)
    tag(cr, 'DIAGRAM', NTS, tagin(t)); fadeio(cr, t, d)


def split_shot(cr, t, d, kv):
    src = picture('horseshoe1880')
    if src: kenburns(cr, src[0], t, d, 1.0, 1.06, 0.5, 0.5); vignette(cr); dim(cr, 0.62)
    else: dark(cr)
    a = ease(seg(t, 0.1, 0.6))
    font(cr, MONO, 22, True); cr.set_source_rgba(*RED, a); ctext(cr, 'WHERE THE WATER GOES OVER', W / 2, 280, 4)
    x0, wmax, bh = 420, 1080, 80
    for k, (lab, f, col) in enumerate([('THE HORSESHOE FALLS', 0.9, WATER_L), ('THE AMERICAN FALLS', 0.1, MIST)]):
        y = 420 + k * 200; p = ease(seg(t, 0.5 + k * 0.6, 1.5 + k * 0.6))
        cr.set_source_rgba(*MIST3, 0.35 * a); cr.rectangle(x0, y, wmax, bh); cr.fill()
        cr.set_source_rgba(*col, a); cr.rectangle(x0, y, wmax * f * p, bh); cr.fill()
        font(cr, SANS, 28, True); cr.set_source_rgba(*MIST, a); text(cr, lab, x0, y - 20, 2)
        font(cr, SANS, 56, True); cr.set_source_rgba(*MIST, p); text(cr, 'ABOUT %d%%' % round(f * 100), x0 + wmax * f * p + 30, y + 62)
    tag(cr, 'DATA', 'THE 1973 BOOKLET (IJC): OF ABOUT 100,000 CUBIC FEET A SECOND, 90% OVER THE HORSESHOE, 10% OVER THE AMERICAN FALLS', tagin(t))
    fadeio(cr, t, d)


def river_shot(cr, t, d, kv):
    """A plan of the falls, north at the top: the gorge above, the river below (from Lake Erie), Goat Island between
    the curved Horseshoe Falls (left) and the straight American Falls (right). Simplified, not to scale."""
    dark(cr); mode = kv.get('mode', 'normal'); a = ease(seg(t, 0.1, 0.6)); b = ease(seg(t, 0.8, 1.4))
    dry = mode in ('dry', 'power'); BR = 430; L, R = 360, 1560; GI0, GI1 = 930, 1150
    # the gorge (deep, dark water) north of the brink
    cr.set_source_rgba(*hexc('#0F2D33'), a); cr.rectangle(L, 160, R - L, BR - 160); cr.fill(); cr.rectangle(1180, 0, 220, 170); cr.fill()
    label(cr, 'THE GORGE', L + 30, 220, a, MIST3, 22); label(cr, 'TO LAKE ONTARIO', 1420, 60, a, MIST3, 22)
    # the upper river south of the brink
    cr.set_source_rgba(*WATER, a); cr.rectangle(L, BR, R - L, H - BR); cr.fill()
    for k in range(9):
        yy = BR + 80 + ((t * 60 + k * 70) % (H - BR - 80))
        cr.set_source_rgba(*MIST, 0.18 * a); cr.set_line_width(2)
        for xx in (L + 120, L + 340, GI1 + 120, GI1 + 300):
            if dry and xx > GI1 and yy < BR + 200: continue
            cr.move_to(xx, yy); cr.line_to(xx, yy - 30); cr.stroke()
    if dry:
        cr.set_source_rgba(*hexc('#33403F'), a); cr.rectangle(GI1, BR, R - GI1, 200); cr.fill()
    # Goat Island
    cr.set_source_rgba(*hexc('#4E5D4A'), a); rrect(cr, GI0, BR - 10, GI1 - GI0, 330, 60); cr.fill()
    label(cr, 'GOAT', GI0 + 70, BR + 140, a, MIST, 24); label(cr, 'ISLAND', GI0 + 60, BR + 172, a, MIST, 24)
    # the two falls
    cr.set_line_width(12); cr.set_source_rgba(*MIST, a)
    cr.move_to(L, BR); cr.curve_to(L + 120, BR + 170, GI0 - 120, BR + 170, GI0, BR); cr.stroke()
    cr.set_source_rgba(*(MIST3 if dry else MIST), a); cr.move_to(GI1, BR); cr.line_to(R, BR); cr.stroke()
    label(cr, 'HORSESHOE FALLS', L + 160, BR - 30, a, MIST, 26)
    label(cr, 'AMERICAN FALLS' + ('  (DRY)' if dry else ''), GI1 + 60, BR - 30, a, RED if dry else MIST, 26)
    label(cr, 'CANADA', 80, 700, a, MIST3, 22); label(cr, 'UNITED STATES', W - 80, 700, a, MIST3, 22, True)
    label(cr, 'FROM LAKE ERIE', R - 250, H - 110, a, MIST, 22)
    if dry:
        cr.set_source_rgba(*RED, a * b); cr.set_line_width(14); cr.move_to(GI1, BR + 200); cr.line_to(R, BR + 200); cr.stroke()
        label(cr, 'THE COFFERDAM', R + 30, BR + 190, a * b, RED, 22); label(cr, '(POSITION APPROXIMATE)', R + 30, BR + 220, a * b, MIST2, 18)
    if mode == 'power':
        p = ease(seg(t, 1.2, 2.2)); cr.set_source_rgba(*RED, a * p); cr.set_line_width(6)
        for x0, x1 in ((R - 60, W - 40), (L + 60, 40)):
            cr.move_to(x0, 900); cr.line_to(x0 + (x1 - x0) * p, 900); cr.stroke()
        label(cr, 'TO POWER STATIONS', R + 20, 950, a * p, RED, 22); label(cr, 'IN NEW YORK', R + 20, 980, a * p, RED, 22)
        label(cr, 'AND IN ONTARIO', 40, 950, a * p, RED, 22)
    if mode == 'future':
        p = ease(seg(t, 1.0, 3.5)); cr.set_source_rgba(*RED, a); cr.set_line_width(6); cr.set_dash([14, 10])
        yy = BR + p * 420
        cr.move_to(L, yy); cr.curve_to(L + 120, yy + 170, GI0 - 120 + p * 400, yy + 170, GI0 + p * 520, yy); cr.stroke(); cr.set_dash([])
        label(cr, 'THE HORSESHOE CUTTING UPSTREAM', 60, yy + 200, a * b, RED, 22)
        label(cr, 'IN ABOUT 2,000 YEARS IT REACHES THE AMERICAN CHANNEL ABOVE GOAT ISLAND (IJC ESTIMATE, 1975)', 60, H - 150, a * ease(seg(t, 2.5, 3.1)), MIST, 22)
    tag(cr, 'DIAGRAM', 'SIMPLIFIED PLAN OF THE FALLS, NORTH AT THE TOP  ·  NOT TO SCALE  ·  DRAWN BY GREAT LAKES FILES', tagin(t))
    fadeio(cr, t, d)


ARR = [('Leave every rock', [1.0] * 9),
       ('As before the 1931 fall', [0.7, 0.8, 0.6, 0.55, 0.6, 0.6, 0.55, 0.7, 0.75]),
       ('Landing on the highest shelf', [0.35] * 9),
       ('Clear the middle, piles on both sides', [1.0, 0.95, 0.1, 0.05, 0.05, 0.05, 0.1, 0.95, 1.0]),
       ('Take it all away', [0.0] * 9)]


def falls_front(cr, x, y, w, h, prof, a, t=0.0, shelf=False):
    cr.set_source_rgba(*DOLO, a); cr.rectangle(x, y, w, h * 0.42); cr.fill()
    cr.set_source_rgba(*SHALE, a); cr.rectangle(x, y + h * 0.42, w, h * 0.33); cr.fill()
    cr.set_source_rgba(*LOWER, a); cr.rectangle(x, y + h * 0.75, w, h * 0.25); cr.fill()
    if shelf: cr.set_source_rgba(*MIST2, a); cr.rectangle(x, y + h * 0.62, w, 8); cr.fill()
    for k in range(int(w / 10)):
        ph = (t * 0.7 + k * 0.17) % 1
        cr.set_source_rgba(*WATER_L, 0.55 * a); cr.rectangle(x + k * 10 + 3, y, 5, h * 0.9); cr.fill()
        cr.set_source_rgba(*MIST, 0.5 * a); cr.rectangle(x + k * 10 + 3, y + h * 0.9 * ph, 5, 10); cr.fill()
    n = len(prof); cw = w / n
    for i, p in enumerate(prof):
        if p <= 0: continue
        ph_ = h * 0.55 * p
        cr.set_source_rgba(*TALUS, a); cr.move_to(x + i * cw - 6, y + h); cr.line_to(x + i * cw + cw / 2, y + h - ph_); cr.line_to(x + (i + 1) * cw + 6, y + h); cr.close_path(); cr.fill()
    cr.set_source_rgba(*WATER, a); cr.rectangle(x, y + h, w, 18); cr.fill()


def model_shot(cr, t, d, kv):
    dark(cr); n = int(kv.get('n', 0)); a = ease(seg(t, 0.1, 0.6))
    if n == 0:
        font(cr, MONO, 22, True); cr.set_source_rgba(*RED, a); ctext(cr, 'FIVE ARRANGEMENTS ON THE MODEL', W / 2, 190, 4)
        for i, (lab, prof) in enumerate(ARR):
            b = ease(seg(t, 0.3 + i * 0.2, 0.8 + i * 0.2)) * a; x = 130 + i * 340; y = 300
            cr.set_source_rgba(*NIGHT2, b); rrect(cr, x - 20, y - 40, 320, 520, 8); cr.fill()
            cr.set_source_rgba(*MIST3, 0.5 * b); cr.set_line_width(1.5); rrect(cr, x - 20, y - 40, 320, 520, 8); cr.stroke()
            falls_front(cr, x + 20, y + 10, 260, 210, prof, b, t, i == 2)
            font(cr, MONO, 40, True); cr.set_source_rgba(*MIST, b); text(cr, str(i + 1), x + 20, y + 300)
            cr.set_source_rgba(*MIST, b); cr.set_line_width(3); cr.rectangle(x + 210, y + 258, 50, 50); cr.stroke()
            if kv.get('mode') == 'pen' and t > 1.2:
                cr.set_source_rgba(*RED, 0.3 * b * (0.55 + 0.45 * math.sin(t * 4 + i))); cr.rectangle(x + 212, y + 260, 46, 46); cr.fill()
            font(cr, SANS, 22, True); cr.set_source_rgba(*MIST2, b)
            for k, ln in enumerate(wrap(cr, lab.upper(), 270, 1.2)): text(cr, ln, x + 20, y + 360 + k * 30, 1.2)
        if kv.get('mode') == 'pen':
            font(cr, MONO, 24, True); cr.set_source_rgba(*RED, a * ease(seg(t, 1.2, 1.8))); ctext(cr, 'WHICH BOX WOULD YOU TICK?', W / 2, 920, 4)
    else:
        lab, prof = ARR[n - 1]
        font(cr, MONO, 22, True); cr.set_source_rgba(*RED, a); text(cr, 'ARRANGEMENT %d OF 5' % n, 200, 200, 4)
        font(cr, SERIF, 64, True); cr.set_source_rgba(*MIST, a); text(cr, lab, 200, 285)
        falls_front(cr, 360, 370, 1200, 440, prof, ease(seg(t, 0.3, 0.9)), t, n == 3)
        msg = {3: 'THE WATER FALLS ALL THE WAY TO THE FIRST SHELF OF BEDROCK',
               4: 'THE 1973 BOOKLET SHOWED A VIEW LIKE THIS AND CALLED IT "THE TEMPLE OF OSIRIS"'}.get(n)
        if msg:
            font(cr, SANS, 26, True); cr.set_source_rgba(*(RED if n == 4 else MIST2), ease(seg(t, 1.2, 1.8))); ctext(cr, msg, W / 2, 900, 1.5)
    tag(cr, 'DIAGRAM', 'OUR SKETCH OF THE ARRANGEMENTS DESCRIBED IN THE IJC REPORT (1975)  ·  NOT THE MODEL ITSELF  ·  NOT TO SCALE', tagin(t))
    fadeio(cr, t, d)


COSTS = [('REMOVE SOME OR MOST OF THE FALLEN ROCK', '$1M TO $10M'), ('SEND MORE WATER OVER THE FALLS', 'ABOUT $6M'),
         ('RAISE THE POOL TO ITS OLD LEVEL', 'ABOUT $8.7M')]


def cable_shot(cr, t, d, kv):
    dark(cr); a = ease(seg(t, 0.1, 0.6))
    cr.set_source_rgba(*LOWER, a); cr.rectangle(0, 300, 420, H); cr.fill(); cr.rectangle(1500, 300, W - 1500, H); cr.fill()
    cr.set_source_rgba(*WATER, a); cr.rectangle(420, 880, 1080, H); cr.fill()
    cr.set_source_rgba(*TALUS, a); cr.move_to(420, 600); cr.line_to(780, 880); cr.line_to(420, 880); cr.close_path(); cr.fill()
    cr.set_source_rgba(*MIST, a); cr.set_line_width(4); cr.move_to(380, 250); cr.curve_to(800, 330, 1200, 330, 1540, 250); cr.stroke()
    cr.rectangle(360, 200, 30, 100); cr.rectangle(1530, 200, 30, 100); cr.fill()
    p = ease(seg(t, 0.8, 3.5)); bx = 560 + p * 820; cy = 300 + math.sin(p * math.pi) * 30; by = cy + (1 - min(1, p * 4)) * 420 + 20
    cr.set_line_width(2); cr.move_to(bx, cy); cr.line_to(bx, by); cr.stroke()
    cr.set_source_rgba(*TALUS, a); cr.rectangle(bx - 30, by, 60, 44); cr.fill()
    label(cr, 'CANADA', 80, 280, a, MIST2, 24); label(cr, 'UNITED STATES', W - 80, 280, a, MIST2, 24, True)
    font(cr, SANS, 30, True); cr.set_source_rgba(*MIST, a); ctext(cr, 'A CABLEWAY ACROSS THE GORGE, THE ROCK DUMPED ON LAND', W / 2, 150, 2)
    tag(cr, 'DIAGRAM', 'THE MOST PRACTICAL METHOD, SAYS THE IJC REPORT (1975)  ·  OUR SKETCH, NOT TO SCALE', tagin(t)); fadeio(cr, t, d)


def pool_shot(cr, t, d, kv):
    dark(cr); a = ease(seg(t, 0.1, 0.6)); p = ease(seg(t, 0.8, 2.6))
    section_base(cr, a, True, t, pool_up=20 * p); pool_y = CREST + 167 * FT
    bracket(cr, CX + 400, pool_y - 20 * FT, pool_y, 'ABOUT\n20 FEET', a * p, col=RED)
    label(cr, 'ALMOST A THIRD OF THE ROCK SLOPE UNDER WATER', CX + 40, CREST + 40, a * ease(seg(t, 2.0, 2.6)), RED)
    label(cr, "THE WATER'S EDGE 100 FEET CLOSER TO THE FALLS", CX + 40, CREST + 80, a * ease(seg(t, 2.6, 3.2)))
    label(cr, 'ABOUT $8.7 MILLION (1973 BOOKLET)', CX + 40, CREST + 120, a * ease(seg(t, 3.2, 3.8)), MIST2)
    tag(cr, 'DIAGRAM', 'RAISING THE POOL, FROM THE 1973 BOOKLET (IJC)  ·  OUR SKETCH, NOT TO SCALE', tagin(t)); fadeio(cr, t, d)


def stabilise_shot(cr, t, d, kv):
    dark(cr); a = ease(seg(t, 0.1, 0.6)); b = ease(seg(t, 0.8, 1.6))
    section_base(cr, a, True, t)
    cr.set_source_rgba(*MIST, a * b); cr.set_line_width(4)
    for k in range(6):
        yy = CREST + 20 + k * 80; cr.move_to(CX, yy); cr.line_to(CX - 300, yy + 40); cr.stroke(); cr.rectangle(CX - 4, yy - 8, 12, 16); cr.fill()
    c = ease(seg(t, 1.6, 2.4))
    cr.set_source_rgba(*NIGHT, a * c); rrect(cr, CX - 560, CREST + 60 * FT, 220, 70, 30); cr.fill()
    label(cr, 'DRAINAGE TUNNEL', CX - 560, CREST + 60 * FT - 16, a * c, MIST, 22)
    label(cr, 'CABLES HOLDING THE ROCK IN PLACE', CX + 140, CREST + 30, a * b)
    label(cr, 'ABOUT $26 MILLION, AT DECEMBER 1973 PRICES', CX + 140, CREST + 75, a * ease(seg(t, 2.4, 3.0)), RED)
    tag(cr, 'DIAGRAM', 'STABILISING THE FALLS, AS STUDIED BY THE BOARD (IJC REPORT, 1975)  ·  OUR SKETCH, NOT TO SCALE', tagin(t)); fadeio(cr, t, d)


def lean_shot(cr, t, d, kv):
    src = picture('flow:13') or picture('frontal1905')
    if src: kenburns(cr, src[0], t, d, 1.04, 1.1, 0.5, 0.5); vignette(cr); dim(cr, 0.7)
    else: dark(cr)
    a = ease(seg(t, 0.1, 0.6)); mode = kv.get('mode', '')
    if mode == 'numbers':
        for k, (head, big, sub) in enumerate([("THE COMMISSION'S REPORT (1975)", '70,000 / 5,000', 'REPLIES / PREPAID POSTCARDS'),
                                               ("A HISTORIAN'S STUDY (2018)", 'ABOUT 40,000', 'PEOPLE WHO ANSWERED')]):
            cx = W / 2 + (-440 if k == 0 else 440); b = ease(seg(t, 0.3 + k * 0.9, 0.9 + k * 0.9)) * a
            font(cr, MONO, 22, True); cr.set_source_rgba(*RED, b); ctext(cr, head, cx, 400, 2.5)
            font(cr, SANS, 80, True); cr.set_source_rgba(*MIST, b); ctext(cr, big, cx, 520)
            font(cr, SANS, 26, True); cr.set_source_rgba(*MIST2, b); ctext(cr, sub, cx, 584, 2)
        font(cr, SERIF, 46, True, True); cr.set_source_rgba(*MIST, a * ease(seg(t, 2.0, 2.6))); ctext(cr, "The numbers don't line up. We couldn't settle why.", W / 2, 800)
        tag(cr, 'RECORD', 'IJC REPORT TO GOVERNMENTS (1975)  ·  ENVIRONMENT AND HISTORY 24 (2018)', tagin(t)); fadeio(cr, t, d); return
    tilt = (0.12 * ease(seg(t, 1.0, 2.2))) if mode == 'verdict' else 0.03 * math.sin(t * 1.6); cx, cy = W / 2, 520
    cr.set_source_rgba(*MIST, a); cr.set_line_width(6); cr.move_to(cx, cy); cr.line_to(cx, 860); cr.stroke(); cr.rectangle(cx - 120, 860, 240, 14); cr.fill()
    cr.save(); cr.translate(cx, cy); cr.rotate(tilt); cr.set_line_width(8); cr.move_to(-560, 0); cr.line_to(560, 0); cr.stroke()
    for side, head, lines, col in ((-1, 'THE POSTCARDS', ['ABOUT 3 IN 4', 'WANTED CHANGE', "(A HISTORIAN'S COUNT)"], RED),
                                   (1, 'THE EXPERTS AND THE 1975 HEARING', ['LEAVE IT', 'AS IT IS', ''], INK)):
        x = side * 520
        cr.set_source_rgba(*MIST, a); cr.set_line_width(3); cr.move_to(x, 0); cr.line_to(x, 120); cr.stroke()
        cr.save(); cr.translate(x, 120); cr.rotate(-tilt)
        shadow(cr, -230, 0, 460, 230, 4, 0.4 * a); cr.set_source_rgba(*CARD, a); rrect(cr, -230, 0, 460, 230, 4); cr.fill()
        font(cr, MONO, 18, True); cr.set_source_rgba(*col if col != INK else INK2, a)
        for k, ln in enumerate(wrap(cr, head, 400, 2)): ctext(cr, ln, 0, 46 + k * 26, 2)
        font(cr, SANS, 32, True); cr.set_source_rgba(*INK, a)
        for k, ln in enumerate(lines): ctext(cr, ln, 0, 128 + k * 40)
        cr.restore()
    cr.restore()
    msg = 'The Commission: leave it alone.' if mode == 'verdict' else 'And the Commission had to decide.'
    font(cr, SERIF, 54, True); cr.set_source_rgba(*(RED if mode == 'verdict' else MIST), a * ease(seg(t, 1.6, 2.2))); ctext(cr, msg, W / 2, 210)
    tag(cr, 'RECORD', "IJC REPORT TO GOVERNMENTS (1975)  ·  A HISTORIAN'S STUDY, ENVIRONMENT AND HISTORY 24 (2018)", tagin(t)); fadeio(cr, t, d)


# ---------------------------------------------------------------- the Atlas QR code and the end card
_QR = {}


def qr_matrix():
    import segno
    if 'm' not in _QR:
        q = segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m')
        _QR['m'] = [[bool(c) for c in row] for row in q.matrix]
    return _QR['m']


def draw_qr(cr, x0, y0, size, a):
    m = qr_matrix(); quiet = 4; cell = size / (len(m) + 2 * quiet)
    cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill()
    cr.set_source_rgba(0, 0, 0, a)
    for r, row in enumerate(m):
        for c, on in enumerate(row):
            if on: cr.rectangle(x0 + (c + quiet) * cell, y0 + (r + quiet) * cell, cell + 0.4, cell + 0.4)
    cr.fill()


QR_CORNER = (1.0, 11.0)


def qr_corner(cr, t):
    a = ease(seg(t, QR_CORNER[0], QR_CORNER[0] + 0.6)) * (1 - ease(seg(t, QR_CORNER[1] - 0.6, QR_CORNER[1])))
    if a <= 0: return
    size = 360; x0 = W - 60 - size; y0 = 44   # 360 px so it still scans when the video plays at 360p
    cr.set_source_rgba(*NIGHT, 0.78 * a); rrect(cr, x0 - 330, y0, 340, size, 6); cr.fill()
    draw_qr(cr, x0, y0, size, a)
    xr = x0 - 30
    font(cr, SANS, 16, True); cr.set_source_rgba(*MIST2, a); rtext(cr, 'THE SHIPWRECK ATLAS', xr, y0 + 110, 2.2)
    font(cr, SANS, 36, True); cr.set_source_rgba(*MIST, a); rtext(cr, '50 WRECKS', xr, y0 + 160, 3)
    cr.set_source_rgba(*RED, a); cr.rectangle(xr - 64, y0 + 184, 64, 4); cr.fill()
    font(cr, SANS, 14, True); cr.set_source_rgba(*MIST2, a)
    rtext(cr, 'SCAN THE CODE,', xr, y0 + 226, 1.8); rtext(cr, 'OR SEE THE DESCRIPTION', xr, y0 + 250, 1.8)   # text block kept at the top of the plate


def end_shot(cr, t, d, kv):
    src = picture('frontal1905')
    if src: kenburns(cr, src[0], t, d, 1.0, 1.05, 0.5, 0.5); vignette(cr); dim(cr, 0.72)
    else: dark(cr)
    a = ease(seg(t, 0.4, 1.2))
    bw, bh = 760, 428; bx, by = W - 160 - bw, 170
    cr.set_source_rgba(*MIST2, 0.7 * a); cr.set_line_width(2); cr.set_dash([12, 9]); rrect(cr, bx, by, bw, bh, 6); cr.stroke(); cr.set_dash([])
    font(cr, MONO, 22, True); cr.set_source_rgba(*RED, a); text(cr, 'WATCH NEXT', 160, 260, 3)
    font(cr, SERIF, 60, True); cr.set_source_rgba(*MIST, a); text(cr, 'What lies under', 160, 340); text(cr, 'the Mackinac Bridge', 160, 410)
    font(cr, SANS, 22, True); cr.set_source_rgba(*MIST2, a); text(cr, 'THE BOTTOM OF THE STRAITS OF MACKINAC', 160, 460, 1.8)
    size = 380; qx, qy = 160, 540   # 380 px so it still scans when the video plays at 360p
    draw_qr(cr, qx, qy, size, a)
    font(cr, SANS, 16, True); cr.set_source_rgba(*MIST2, a); text(cr, 'THE GREAT LAKES SHIPWRECK ATLAS', qx + size + 40, qy + 110, 2.2)
    font(cr, SANS, 40, True); cr.set_source_rgba(*MIST, a); text(cr, '50 WRECKS', qx + size + 40, qy + 165, 3)
    cr.set_source_rgba(*RED, a); cr.rectangle(qx + size + 40, qy + 190, 64, 4); cr.fill()
    font(cr, SANS, 15, True); cr.set_source_rgba(*MIST2, a); text(cr, 'SCAN THE CODE, OR FIND THE LINK IN THE DESCRIPTION', qx + size + 40, qy + 236, 1.8)


# ---------------------------------------------------------------- registry
SHOTS = {'photo': photo_shot, 'flow': flow_shot, 'dark': dark_shot, 'pair': pair_shot, 'section': section_shot,
         'split': split_shot, 'river': river_shot, 'model': model_shot, 'cable': cable_shot, 'pool': pool_shot,
         'stabilise': stabilise_shot, 'lean': lean_shot, 'end': end_shot}


def _register(gid, kind, kv):
    def fn(cr, t, d, kind=kind, kv=kv):
        f = SHOTS.get(kind)
        if f is None: pending(cr, kind.upper())
        else: f(cr, t, d, kv)
    G[gid] = fn


def load_plan():
    p = os.path.join(V15, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V15, 'shots-untimed.json')
    if not os.path.exists(p): return
    for s in json.load(open(p)):
        if s.get('kind') == 'G':
            kind, kv = spec(s['desc'])
            _register(s['gid'], kind, kv)


load_plan()
