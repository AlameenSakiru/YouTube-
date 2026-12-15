"""Video 13 style test: the "weather office" look, about 26 seconds.

Shot A: the real U.S. Weather Bureau Daily Weather Map for 1:00 A.M. EST, 18 November 1958 (NOAA Central Library),
        slow push-in toward the Great Lakes.
Wipe:   the same hour rebuilt from ERA5 reanalysis replaces the scan.
Shot B: ERA5 hour by hour from 1:00 A.M. to 5:30 P.M. EST: isobars, wind streaks coloured by speed, the storm centre,
        a readout of the wind in the wreck area, and the approximate wreck area in signal red.
Card C: "What's real in this film".
Sound:  synthesised wind whose level follows the ERA5 wind in the wreck area.

Run: python3 tools/gfx/v13_styletest.py   ->  video-13/style-test/style-test.mp4
"""
import os, sys, math, subprocess
import numpy as np
import cairo
import contourpy
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V = os.path.join(ROOT, 'video-13')
OUT = os.path.join(V, 'style-test')
BUILD = os.path.join(V, 'build', 'style-test-dark' if os.environ.get('LOOK') == 'dark' else 'style-test')
os.makedirs(OUT, exist_ok=True); os.makedirs(BUILD, exist_ok=True)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'edit'))
import sound as SND  # noqa: E402

W, H, FPS = 1920, 1080, 30
DUR = 26.0
NF = int(DUR * FPS)


def hexc(h, a=None):
    h = h.lstrip('#'); c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else c + (a,)


BG = hexc('#E3E7EB'); WATER = hexc('#EDF0F3'); LAND = hexc('#D3D9DF'); COAST = hexc('#3A4148')
BORDER = hexc('#9EA8B2'); INK = hexc('#21262B'); INK2 = hexc('#59626B'); ISO = hexc('#3D444C'); RED = hexc('#E03A22')
WSTOPS = [(0, hexc('#BAC7D3')), (15, hexc('#86A0BA')), (30, hexc('#466A96')), (45, hexc('#20406C')), (60, hexc('#0F1D38'))]
SANS, MONO = 'Inter', 'JetBrains Mono'

# LOOK=dark: the same reconstruction at night. Neutral graphite (not the navy of videos 3 to 11), light lines,
# a wind scale that gets brighter as it gets stronger, and the same signal red for the ship.
DARK = os.environ.get('LOOK') == 'dark'
if DARK:
    BG = hexc('#121416'); WATER = hexc('#0B0E11'); LAND = hexc('#1B1F23'); COAST = hexc('#8E98A2')
    BORDER = hexc('#3B434B'); INK = hexc('#E9ECEE'); INK2 = hexc('#9BA4AD'); ISO = hexc('#B7BFC7'); RED = hexc('#FF4B33')
    WSTOPS = [(0, hexc('#28323D')), (15, hexc('#3F5A73')), (30, hexc('#6C98BC')), (45, hexc('#B3D4EC')), (60, hexc('#F4F8FB'))]


def wcol(mph):
    mph = float(np.clip(mph, 0, 60))
    for (a, ca), (b, cb) in zip(WSTOPS, WSTOPS[1:]):
        if mph <= b:
            f = (mph - a) / (b - a); return tuple(ca[i] + (cb[i] - ca[i]) * f for i in range(3))
    return WSTOPS[-1][1]


def ease(x):
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


# ---------- projection: Lambert conformal conic, like a weather chart ----------
R = 6371.0
_l1, _l2, _l0, _o0 = map(math.radians, (33, 45, 40, -90))
_n = math.log(math.cos(_l1) / math.cos(_l2)) / math.log(math.tan(math.pi / 4 + _l2 / 2) / math.tan(math.pi / 4 + _l1 / 2))
_F = math.cos(_l1) * math.tan(math.pi / 4 + _l1 / 2) ** _n / _n
_rho0 = R * _F / math.tan(math.pi / 4 + _l0 / 2) ** _n


def proj(lon, lat):
    lon = np.radians(np.asarray(lon, float)); lat = np.radians(np.asarray(lat, float))
    rho = R * _F / np.tan(np.pi / 4 + lat / 2) ** _n; th = _n * (lon - _o0)
    return rho * np.sin(th), _rho0 - rho * np.cos(th)


class View:
    def __init__(self, lon, lat, s):
        self.cx, self.cy = proj(lon, lat); self.s = s

    def px(self, x, y):
        return W / 2 + (x - self.cx) * self.s, H / 2 - (y - self.cy) * self.s


def lerp_view(v0, v1, f):
    v = View.__new__(View)
    v.cx = v0.cx + (v1.cx - v0.cx) * f; v.cy = v0.cy + (v1.cy - v0.cy) * f
    v.s = math.exp(math.log(v0.s) + (math.log(v1.s) - math.log(v0.s)) * f)
    return v


VA = View(-89.0, 45.3, 0.80)        # wide: the storm centre over Minnesota and the lakes
VB = View(-87.4, 45.2, 1.55)        # closer on Lake Michigan by 5:30 PM

# ---------- base map (GSHHS via basemap-data) ----------
D = '/usr/local/lib/python3.13/site-packages/mpl_toolkits/basemap_data'


def load(kind, res='i', box=(-118, -60, 28, 60)):
    meta = [l.split() for l in open(f'{D}/{kind}meta_{res}.dat')]
    raw = open(f'{D}/{kind}_{res}.dat', 'rb').read(); out = []
    for m in meta:
        off, cnt = int(m[5]), int(m[6])
        a = np.frombuffer(raw[off:off + cnt], dtype='<f4').reshape(-1, 2).astype(float)
        if len(a) and a[:, 0].max() > box[0] and a[:, 0].min() < box[1] and a[:, 1].max() > box[2] and a[:, 1].min() < box[3]:
            out.append((int(m[0]), np.column_stack(proj(a[:, 0], a[:, 1]))))
    return out


SH = load('gshhs')
LANDP = [a for lv, a in SH if lv == 1]
LAKEP = [a for lv, a in SH if lv == 2 and len(a) > 60]
ISLEP = [a for lv, a in SH if lv == 3]
STATES = [a for _, a in load('states')]
COUNTRIES = [a for _, a in load('countries')]


def poly(cr, v, a, close=True):
    x, y = v.px(a[:, 0], a[:, 1])
    cr.move_to(x[0], y[0])
    for i in range(1, len(x)):
        cr.line_to(x[i], y[i])
    if close:
        cr.close_path()


def basemap(cr, v):
    cr.set_source_rgb(*WATER); cr.paint()
    for a in LANDP:
        poly(cr, v, a)
    cr.set_source_rgb(*LAND); cr.fill()
    for a in LAKEP:
        poly(cr, v, a)
    cr.set_source_rgb(*WATER); cr.fill()
    for a in ISLEP:
        poly(cr, v, a)
    cr.set_source_rgb(*LAND); cr.fill()
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for a in STATES:
        poly(cr, v, a, close=False)
    cr.set_source_rgba(*BORDER, 0.9); cr.set_line_width(0.9); cr.set_dash([5, 4]); cr.stroke(); cr.set_dash([])
    for a in COUNTRIES:
        poly(cr, v, a, close=False)
    cr.set_source_rgba(*BORDER, 1); cr.set_line_width(1.4); cr.stroke()
    for group in (LANDP, LAKEP, ISLEP):
        for a in group:
            poly(cr, v, a)
    cr.set_source_rgba(*COAST, 0.85); cr.set_line_width(1.25); cr.stroke()


# ---------- ERA5 ----------
E = np.load(os.path.join(V, 'data', 'era5-1958-11-17T18-19T00.npz'))
LAT = E['lat'][::-1].astype(float); LON = E['lon'].astype(float)
MSL = E['msl'][:, ::-1, :] / 100.0; U = E['u10'][:, ::-1, :]; VV = E['v10'][:, ::-1, :]; GUST = E['gust'][:, ::-1, :]
H0 = 12          # index of 18 Nov 1958 06Z (1:00 AM EST) in the file (file starts 17 Nov 18Z)
LON2, LAT2 = np.meshgrid(LON, LAT)
PX, PY = proj(LON2, LAT2)


def blur(a, k=2):
    for _ in range(k):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def at_time(arr, h):
    k = int(math.floor(h)); f = h - k; k = min(k, len(arr) - 2)
    return arr[k] * (1 - f) + arr[k + 1] * f


def bilinear(field, lon, lat):
    fi = (lat - LAT[0]) / (LAT[1] - LAT[0]); fj = (lon - LON[0]) / (LON[1] - LON[0])
    i0 = np.clip(np.floor(fi).astype(int), 0, len(LAT) - 2); j0 = np.clip(np.floor(fj).astype(int), 0, len(LON) - 2)
    di = np.clip(fi - i0, 0, 1); dj = np.clip(fj - j0, 0, 1)
    return (field[i0, j0] * (1 - di) * (1 - dj) + field[i0 + 1, j0] * di * (1 - dj) +
            field[i0, j0 + 1] * (1 - di) * dj + field[i0 + 1, j0 + 1] * di * dj)


WRECK = (-86.1, 45.5)    # approximate area only (the Atlas grave-site rule: never a pinpoint)


def wreck_wind(h):
    u = bilinear(at_time(U, h), np.array([WRECK[0]]), np.array([WRECK[1]]))[0]
    v = bilinear(at_time(VV, h), np.array([WRECK[0]]), np.array([WRECK[1]]))[0]
    g = bilinear(at_time(GUST, h), np.array([WRECK[0]]), np.array([WRECK[1]]))[0]
    return math.hypot(u, v) * 2.23694, g * 2.23694


# ---------- text helpers ----------
def font(cr, fam, size, bold=False):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def text_w(cr, s, ls=0):
    return sum(cr.text_extents(ch).x_advance for ch in s) + ls * max(0, len(s) - 1)


def text(cr, s, x, y, ls=0):
    if not ls:
        cr.move_to(x, y); cr.show_text(s); return
    for ch in s:
        cr.move_to(x, y); cr.show_text(ch); x += cr.text_extents(ch).x_advance + ls


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path(); cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); cr.close_path()


def tag(cr, kind, line, alpha=1.0, x=56, y=52):
    """The permanent source tag: a graphite pill with the kind, then the source line."""
    font(cr, SANS, 15, True); kw = text_w(cr, kind, 2.2)
    font(cr, SANS, 15); lw = text_w(cr, line, 1.6)
    cr.set_source_rgba(*BG, 0.86 * alpha); rrect(cr, x - 8, y - 8, kw + lw + 60, 44, 8); cr.fill()
    cr.set_source_rgba(*INK, alpha); rrect(cr, x, y, kw + 24, 28, 5); cr.fill()
    font(cr, SANS, 15, True); cr.set_source_rgba(*BG, alpha); text(cr, kind, x + 12, y + 19.5, 2.2)
    font(cr, SANS, 15); cr.set_source_rgba(*INK2, alpha); text(cr, line, x + kw + 40, y + 19.5, 1.6)


def slip(cr, alpha=1.0):
    font(cr, SANS, 14, True); s = 'GREAT LAKES FILES'; w = text_w(cr, s, 2.4)
    cr.set_source_rgba(*INK2, 0.75 * alpha); text(cr, s, W - 56 - w, H - 46, 2.4)


rng = np.random.default_rng(11)
GRAIN = []
for _ in range(4):
    g = (rng.normal(0, 1, (H // 2, W // 2)) * 22 + 128).clip(0, 255).astype(np.uint8)
    img = np.dstack([g, g, g, np.full_like(g, 255)])
    surf = cairo.ImageSurface.create_for_data(bytearray(img.tobytes()), cairo.FORMAT_ARGB32, W // 2, H // 2, W // 2 * 4)
    GRAIN.append(surf)


def grain(cr, k, amt=0.045):
    cr.save(); cr.scale(2, 2); cr.set_source_surface(GRAIN[k % 4], 0, 0)
    cr.get_source().set_filter(cairo.FILTER_FAST); cr.paint_with_alpha(amt); cr.restore()


# ---------- shot A: the real 1958 map ----------
DOC = Image.open(os.path.join(V, 'footage', 'documents', 'daily-weather-map-1958-11-18-main.jpg')).convert('RGB')
DA = (1875, 1380, 3750)     # centre x, centre y, crop width (pixels of the 300 dpi scan)
DB = (2120, 1010, 2000)


def doc_surface(f):
    cx = DA[0] + (DB[0] - DA[0]) * f; cy = DA[1] + (DB[1] - DA[1]) * f
    cw = math.exp(math.log(DA[2]) + (math.log(DB[2]) - math.log(DA[2])) * f); ch = cw * H / W
    im = DOC.resize((W, H), Image.BICUBIC, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    a = np.asarray(im)
    if DARK:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
        a = (a * (0.92 - 0.38 * np.clip(r - 0.55, 0, 1))[..., None]).astype(np.uint8)
    bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)])
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, W, H, W * 4)


# ---------- shot B: the data map ----------
N = 5200; TR = 9
LBOX = (-112, -66, 33, 57)
pos = np.column_stack([rng.uniform(LBOX[0], LBOX[1], N), rng.uniform(LBOX[2], LBOX[3], N)])
life = rng.integers(40, 95, N); age = rng.integers(0, 95, N)
hist = np.repeat(pos[None], TR, axis=0)
KSTEP = 0.0042


def step_particles(h):
    global pos, hist, age
    u = bilinear(at_time(U, h), pos[:, 0], pos[:, 1]); v = bilinear(at_time(VV, h), pos[:, 0], pos[:, 1])
    pos = pos + np.column_stack([u * KSTEP / np.cos(np.radians(pos[:, 1])), v * KSTEP])
    age += 1
    dead = (age > life) | (pos[:, 0] < LBOX[0]) | (pos[:, 0] > LBOX[1]) | (pos[:, 1] < LBOX[2]) | (pos[:, 1] > LBOX[3])
    nd = int(dead.sum())
    if nd:
        pos[dead] = np.column_stack([rng.uniform(LBOX[0], LBOX[1], nd), rng.uniform(LBOX[2], LBOX[3], nd)])
        age[dead] = 0; hist[:, dead] = pos[dead]
    hist = np.concatenate([hist[1:], pos[None]], axis=0)
    return np.hypot(u, v) * 2.23694


def draw_particles(cr, v, spd, alpha):
    x, y = v.px(*proj(hist[..., 0], hist[..., 1]))
    fade = np.minimum(1, age / 12)
    bins = np.digitize(spd, [8, 16, 24, 32, 40, 48])
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(1.9)
    for b in range(7):
        idx = np.nonzero((bins == b) & (fade > 0.05))[0]
        if not len(idx):
            continue
        col = wcol([4, 12, 20, 28, 36, 44, 54][b])
        for s in range(TR - 1):
            for i in idx:
                cr.move_to(x[s, i], y[s, i]); cr.line_to(x[s + 1, i], y[s + 1, i])
            cr.set_source_rgba(*col, alpha * (0.15 + 0.8 * (s + 1) / (TR - 1)) * 0.85); cr.stroke()


LABEL_X = 0.80 * W


def draw_isobars(cr, v, h, alpha):
    p = blur(at_time(MSL, h), 2)
    gen = contourpy.contour_generator(PX, PY, p)
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    labels = []
    for lev in range(960, 1044, 4):
        for ln in gen.lines(lev):
            if len(ln) < 4:
                continue
            x, y = v.px(ln[:, 0], ln[:, 1])
            cr.move_to(x[0], y[0])
            for i in range(1, len(x)):
                cr.line_to(x[i], y[i])
            # one label where the line crosses the label column
            c = np.nonzero(np.diff(np.sign(x - LABEL_X)))[0]
            for i in c:
                f = (LABEL_X - x[i]) / (x[i + 1] - x[i] + 1e-9); yy = y[i] + (y[i + 1] - y[i]) * f
                if 150 < yy < H - 240:
                    labels.append((yy, lev)); break
    cr.set_source_rgba(*ISO, 0.78 * alpha); cr.set_line_width(1.5); cr.stroke()
    font(cr, MONO, 15)
    for yy, lev in labels:
        s = str(lev); w = text_w(cr, s)
        cr.set_source_rgba(*WATER, 0.92 * alpha); rrect(cr, LABEL_X - w / 2 - 6, yy - 11, w + 12, 22, 4); cr.fill()
        cr.set_source_rgba(*ISO, alpha); text(cr, s, LABEL_X - w / 2, yy + 5.5)
    # the storm centre
    k = np.unravel_index(np.argmin(p), p.shape)
    lx, ly = v.px(PX[k], PY[k])
    if 60 < lx < W - 60 and 120 < ly < H - 60:
        font(cr, SANS, 46, True); cr.set_source_rgba(*INK, alpha); text(cr, 'L', lx - 14, ly + 16)
        font(cr, MONO, 17); s = '%d' % round(p[k]); text(cr, s, lx - text_w(cr, s) / 2, ly + 42)


def draw_wreck(cr, v, a, t):
    if a <= 0:
        return
    x, y = v.px(*proj(WRECK[0], WRECK[1])); r = 26 * v.s / 1.55
    pul = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.8)
    cr.set_source_rgba(*RED, 0.16 * a); cr.arc(x, y, r * (1.6 + 0.5 * pul), 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*RED, 0.9 * a); cr.set_line_width(2.4); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    font(cr, SANS, 16, True); s = 'CARL D. BRADLEY'; cr.set_source_rgba(*INK, a); text(cr, s, x + r + 16, y - 4, 1.8)
    font(cr, SANS, 14); cr.set_source_rgba(*INK2, a); text(cr, 'APPROXIMATE AREA', x + r + 16, y + 17, 1.6)


def est(h):
    m = int(round((h - H0) * 60)) + 60          # minutes after midnight EST (06Z = 1:00 AM EST)
    hh, mm = divmod(m, 60); ap = 'AM' if hh < 12 else 'PM'; h12 = hh % 12 or 12
    return '%d:%02d %s EST' % (h12, mm, ap)


def readout(cr, h, a):
    if a <= 0:
        return
    x, y, w, hh = 56, H - 236, 470, 180
    cr.set_source_rgba(*BG, 0.9 * a); rrect(cr, x - 14, y - 14, w, hh, 10); cr.fill()
    font(cr, SANS, 15, True); cr.set_source_rgba(*INK2, a); text(cr, 'TUESDAY 18 NOVEMBER 1958', x, y + 12, 2.0)
    font(cr, MONO, 54); cr.set_source_rgba(*INK, a); text(cr, est(h), x - 2, y + 70)
    sp, g = wreck_wind(h)
    font(cr, SANS, 14, True); cr.set_source_rgba(*INK2, a); text(cr, 'WIND IN THE WRECK AREA', x, y + 106, 1.8)
    font(cr, MONO, 30); cr.set_source_rgba(*INK, a); s = '%2d MPH' % round(sp); text(cr, s, x, y + 146)
    font(cr, MONO, 20); cr.set_source_rgba(*INK2, a); text(cr, 'GUSTS %d' % round(g), x + 170, y + 146)
    # wind legend, right
    lx, ly, lw = W - 56 - 330, H - 118, 330
    cr.set_source_rgba(*BG, 0.9 * a); rrect(cr, lx - 14, ly - 34, lw + 28, 78, 8); cr.fill()
    font(cr, SANS, 13, True); cr.set_source_rgba(*INK2, a); text(cr, 'WIND SPEED, MPH', lx, ly - 12, 1.6)
    for i in range(lw):
        cr.set_source_rgba(*wcol(60 * i / lw), a); cr.rectangle(lx + i, ly, 1.2, 10); cr.fill()
    font(cr, MONO, 13); cr.set_source_rgba(*INK2, a)
    for m in (0, 20, 40, 60):
        s = str(m); text(cr, s, lx + lw * m / 60 - text_w(cr, s) / 2, ly + 30)


# ---------- card C ----------
ROWS = [('ARCHIVE', 'Real photographs and film, with the source on screen.'),
        ('DOCUMENT', 'Real papers and maps from 1958: Weather Bureau charts, Coast Guard records.'),
        ('DATA', 'Real weather and lake-bed records, redrawn by us. Nothing in them is invented.'),
        ('ILLUSTRATION', 'Scenes no camera recorded, made with AI and labelled every time.')]


def card(cr, t0, t):
    cr.set_source_rgb(*BG); cr.paint()
    cr.set_line_width(1)
    for gx in range(0, W, 48):
        cr.move_to(gx + 0.5, 0); cr.line_to(gx + 0.5, H)
    for gy in range(0, H, 48):
        cr.move_to(0, gy + 0.5); cr.line_to(W, gy + 0.5)
    cr.set_source_rgba(*INK2, 0.07); cr.stroke()
    a = ease(seg(t, t0, t0 + 0.8))
    font(cr, SANS, 40, True); cr.set_source_rgba(*INK, a); text(cr, "WHAT'S REAL IN THIS FILM", 200, 270, 4)
    cr.set_source_rgba(*RED, a); cr.rectangle(200, 300, 64 * a, 4); cr.fill()
    for i, (k, s) in enumerate(ROWS):
        b = ease(seg(t, t0 + 0.9 + i * 0.8, t0 + 1.5 + i * 0.8)); y = 400 + i * 120
        if b <= 0:
            continue
        dx = (1 - b) * 24
        font(cr, SANS, 18, True); kw = text_w(cr, k, 2.6)
        cr.set_source_rgba(*INK, b); rrect(cr, 200 + dx, y - 26, kw + 30, 40, 6); cr.fill()
        cr.set_source_rgba(*BG, b); text(cr, k, 215 + dx, y + 1, 2.6)
        font(cr, SANS, 30); cr.set_source_rgba(*INK, b); text(cr, s, 520 + dx, y + 4)
    slip(cr, a)


# ---------- timeline ----------
TA_END, WIPE0, WIPE1 = 7.6, 7.0, 9.0
B_END, HOLD_END, C0 = 16.8, 18.0, 18.0


def hour_at(t):
    if t < WIPE1:
        return float(H0)
    f = seg(t, WIPE1, B_END); f = 1 - (1 - f) ** 1.6
    return H0 + 16.5 * f            # 06:00Z -> 22:30Z (1:00 AM -> 5:30 PM EST)


def view_at(t):
    return lerp_view(VA, VB, ease(seg(t, WIPE1 - 0.5, B_END + 0.6)))


def render_data(t, spd):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    v = view_at(t); h = hour_at(t)
    basemap(cr, v)
    pa = ease(seg(t, WIPE0, WIPE0 + 1.2))
    draw_particles(cr, v, spd, pa)
    draw_isobars(cr, v, h, 1.0)
    draw_wreck(cr, v, ease(seg(t, B_END - 0.9, B_END)), t)
    readout(cr, h, ease(seg(t, WIPE1, WIPE1 + 0.6)))
    tag(cr, 'DATA', 'ERA5 REANALYSIS, HOURLY  ·  COPERNICUS / ECMWF  ·  REDRAWN BY GREAT LAKES FILES')
    slip(cr)
    return s


def frame(fi, spd):
    t = fi / FPS
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(s)
    if t < WIPE1:
        d = doc_surface(ease(seg(t, 0, TA_END)))
        cr.set_source_surface(d); cr.paint()
        # soft vignette so the tag reads on the scan
        g = cairo.LinearGradient(0, 0, 0, 160); g.add_color_stop_rgba(0, *BG, 0.55); g.add_color_stop_rgba(1, *BG, 0)
        cr.set_source(g); cr.rectangle(0, 0, W, 160); cr.fill()
        tag(cr, 'DOCUMENT', 'U.S. WEATHER BUREAU  ·  DAILY WEATHER MAP, 1:00 A.M. EST, 18 NOVEMBER 1958  ·  NOAA CENTRAL LIBRARY',
            ease(seg(t, 0.6, 1.4)))
        slip(cr, ease(seg(t, 0.6, 1.4)))
        if t >= WIPE0:
            p = ease(seg(t, WIPE0, WIPE1)); xw = p * W
            dsurf = render_data(t, spd)
            cr.save(); cr.rectangle(0, 0, xw, H); cr.clip(); cr.set_source_surface(dsurf); cr.paint(); cr.restore()
            cr.set_source_rgba(*INK, 0.9); cr.set_line_width(2); cr.move_to(xw, 0); cr.line_to(xw, H); cr.stroke()
            font(cr, SANS, 13, True)
            if 220 < xw < W - 220:
                cr.set_source_rgba(*INK, 0.9); text(cr, 'REBUILT FROM DATA', xw - 16 - text_w(cr, 'REBUILT FROM DATA', 1.8), H / 2, 1.8)
                cr.set_source_rgba(*hexc('#21262B'), 0.9); text(cr, 'THE 1958 MAP', xw + 16, H / 2, 1.8)
        a_in = 1 - ease(seg(t, 0, 0.8))
        if a_in > 0:
            cr.set_source_rgba(*BG, a_in); cr.paint()
    elif t < C0 + 0.8:
        cr.set_source_surface(render_data(t, spd)); cr.paint()
        if t > C0:
            card_s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); card(cairo.Context(card_s), C0 + 0.4, t)
            cr.set_source_surface(card_s); cr.paint_with_alpha(ease(seg(t, C0, C0 + 0.8)))
    else:
        card(cr, C0 + 0.4, t)
        out = ease(seg(t, DUR - 0.7, DUR))
        if out > 0:
            cr.set_source_rgba(*BG, out); cr.paint()
    grain(cr, fi)
    return s


def main():
    vid = os.path.join(BUILD, 'video.mp4')
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', vid], stdin=subprocess.PIPE)
    # pre-roll the particles so the streaks are already flowing when the data first appears
    for _ in range(60):
        step_particles(float(H0))
    for fi in range(NF):
        t = fi / FPS
        spd = step_particles(hour_at(t))
        s = frame(fi, spd); s.flush()
        ff.stdin.write(bytes(s.get_data()))
        if fi % 60 == 0:
            print('frame', fi, '/', NF, flush=True)
            if fi in (90, 240, 420, 510, 690):
                s.write_to_png(os.path.join(BUILD, f'still-{fi:04d}.png'))
    ff.stdin.close(); ff.wait()

    # sound: wind that follows the ERA5 wind in the wreck area
    SR, CR = SND.SR, SND.CR
    n = int(DUR * SR); nc = int(DUR * CR)
    tt = np.arange(nc) / CR
    mph = np.array([wreck_wind(hour_at(t))[0] for t in tt]); gst = np.array([wreck_wind(hour_at(t))[1] for t in tt])
    lvl = np.clip((mph - 12) / 32, 0, 1) * (1 - np.array([ease(seg(t, C0, C0 + 2.5)) for t in tt]) * 0.85)
    lvl *= np.array([0.35 + 0.65 * ease(seg(t, 0, 2.0)) for t in tt])
    gratio = np.clip(gst / np.maximum(mph, 1) - 1, 0, 1)
    gust = np.clip(0.6 + 0.4 * np.sin(tt * 2 * np.pi * 0.11) * np.sin(tt * 2 * np.pi * 0.037 + 1.3) * (0.5 + gratio), 0.15, 1.2)
    dur = '%.2f' % DUR
    wind = SND.noise('pink', dur, 'highpass=f=260,lowpass=f=2200,bandpass=f=760:width_type=o:w=2', 21)[:n]
    howl = SND.noise('pink', dur, 'bandpass=f=420:width_type=q:w=8', 22)[:n]
    rumble = SND.noise('brown', dur, 'lowpass=f=160,highpass=f=28', 23)[:n]
    fit = lambda x: np.pad(x, (0, max(0, n - len(x))))[:n]
    wind, howl, rumble = fit(wind), fit(howl), fit(rumble)
    L = SND.up(lvl.astype(np.float32), n); G = SND.up(gust.astype(np.float32), n)
    bed = wind * L * G * 0.06 + howl * (L ** 2) * G * 0.035 + rumble * (0.25 + 0.75 * L) * 0.07 + SND.drone(n) * 0.02
    wav = os.path.join(BUILD, 'bed.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
                    'aresample=48000,loudnorm=I=-20:TP=-2,pan=stereo|c0=c0|c1=c0', wav], input=bed.astype(np.float32).tobytes(), check=True)
    final = os.path.join(OUT, 'style-test-dark.mp4' if DARK else 'style-test.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', final], check=True)
    print('wrote', final)


if __name__ == '__main__':
    main()
