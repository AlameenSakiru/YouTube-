import sys, math, random
sys.path.insert(0, '/home/user/YouTube-/tools/gfx')
import numpy as np, cairo, cv2
from PIL import Image, ImageFilter
from maps import View, LAKES, ISLANDS, STATES, COUNTRIES, _poly
from video10_kit import steamer, schooner
W, H = 1920, 1080
INK = (0.12, 0.14, 0.18); NAVY = (0.10, 0.20, 0.33); RUST = (0.72, 0.27, 0.16); PAPER = (0.93, 0.905, 0.85)
OUT = sys.argv[1]
v = View(44.85, -82.6, 300)

def surface():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)

# 1. paper
rng = np.random.default_rng(4)
base = np.ones((H, W, 3), np.float32) * np.array(PAPER, np.float32)
noise = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) * 0.018
blot = cv2.GaussianBlur(rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32), (0, 0), 6); blot = cv2.resize(blot, (W, H)) * 0.05
yy, xx = np.mgrid[0:H, 0:W]; vig = 1 - 0.18 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3
paper = np.clip((base + (noise + blot)[..., None]) * vig[..., None], 0, 1)

# 2. water mask and engraved shore lines
s, cr = surface()
for a in LAKES: _poly(cr, v.pts(a))
cr.set_source_rgb(1, 1, 1); cr.fill()
for a in ISLANDS: _poly(cr, v.pts(a))
cr.set_source_rgb(0, 0, 0); cr.fill()
s.flush(); m = (np.ndarray((H, W, 4), np.uint8, s.get_data())[..., 0] > 127).astype(np.uint8)
dist = cv2.distanceTransform(m, cv2.DIST_L2, 5)
lines = np.zeros((H, W), np.float32)
for k, d0 in enumerate(np.arange(6, 80, 10)):
    band = np.exp(-((dist - d0) ** 2) / (2 * 0.8 ** 2)) * (m > 0)
    lines = np.maximum(lines, band * max(0.08, 0.6 - k * 0.07))
water_tint = (m > 0)[..., None] * np.array([-0.02, -0.005, 0.01], np.float32)
img = np.clip(paper + water_tint - lines[..., None] * 0.55 * np.array([0.8, 0.75, 0.6], np.float32), 0, 1)

# 3. vector layer: coast, borders, labels, props, card, letters, handwriting
s, cr = surface()
cr.set_source_rgba(*INK, 0.85); cr.set_line_width(2.2)
for a in LAKES: _poly(cr, v.pts(a)); cr.stroke()
cr.set_line_width(1.4)
for a in ISLANDS: _poly(cr, v.pts(a)); cr.stroke()
cr.set_dash([10, 7]); cr.set_line_width(1.6); cr.set_source_rgba(*INK, 0.45)
for a in COUNTRIES:
    p = v.pts(a); cr.move_to(*p[0]); [cr.line_to(*q) for q in p[1:]]; cr.stroke()
cr.set_dash([])
def spaced(txt, x, y, size, fam='Old Standard TT', slant=0, col=INK, a=0.8, tr=0.35):
    cr.select_font_face(fam, slant, 0); cr.set_font_size(size); cr.set_source_rgba(*col, a)
    w = sum(cr.text_extents(c).x_advance for c in txt) + tr * size * (len(txt) - 1); xx = x - w / 2
    for c in txt: cr.move_to(xx, y); cr.show_text(c); xx += cr.text_extents(c).x_advance + tr * size
spaced('LAKE HURON', *v.xy(44.35, -82.75), 40, slant=1)
spaced('MICHIGAN', *v.xy(43.9, -84.55), 34)
def tag(txt, x, y, size=20):
    cr.select_font_face('Special Elite', 0, 0); cr.set_font_size(size)
    w = cr.text_extents(txt).x_advance
    cr.set_source_rgba(*RUST, 0.92); cr.rectangle(x - 6, y - size * 0.95, w + 12, size * 1.35); cr.fill()
    cr.set_source_rgba(*PAPER, 1); cr.move_to(x, y); cr.show_text(txt)
px, py = v.xy(45.357, -83.493)
cr.set_source_rgba(*INK, 0.9); cr.arc(px, py, 6, 0, 2 * math.pi); cr.fill()
tag('PRESQUE ISLE', px - 190, py + 8)
# the route north, dashed
pts = [v.xy(43.2, -82.35), v.xy(44.2, -82.4), v.xy(45.0, -82.95), v.xy(45.35, -83.30), v.xy(45.75, -83.6)]
cr.set_source_rgba(*NAVY, 0.85); cr.set_line_width(3); cr.set_dash([12, 9]); cr.move_to(*pts[0]); [cr.line_to(*q) for q in pts[1:]]; cr.stroke(); cr.set_dash([])
# paper cut-out of the tow, with a shadow
def cutout(fn, x, y, w, h):
    sh = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c2 = cairo.Context(sh); fn(c2)
    cr.save(); cr.set_source_rgba(0, 0, 0, 0.28); cr.mask_surface(sh, x + 7, y + 9); cr.restore()
    cr.set_source_surface(sh, x, y); cr.paint()
def tow(c2):
    c2.set_source_rgb(*PAPER); c2.rectangle(0, 0, 640, 170); c2.fill()
    c2.set_source_rgba(*INK, 0.25); c2.set_line_width(1); c2.rectangle(0.5, 0.5, 639, 169); c2.stroke()
    st = steamer(c2, 420, 120, 200, 1, INK, lw=1.6, fill=0.08)
    mo = schooner(c2, 215, 120, 170, 1, INK, lw=1.4, fill=0.08)
    ir = schooner(c2, 18, 120, 170, 1, RUST, lw=1.6, fill=0.12)
    c2.set_source_rgba(*NAVY, 0.9); c2.set_line_width(1.6)
    c2.move_to(*st['tow_stern']); c2.curve_to(st['tow_stern'][0] - 20, 135, mo['bow'][0] + 20, 135, mo['bow'][0] - 2, mo['bow'][1] + 4); c2.stroke()
    c2.move_to(mo['stern'][0] + 2, mo['stern'][1] + 4); c2.curve_to(mo['stern'][0] - 15, 135, ir['bow'][0] + 15, 135, ir['bow'][0] - 2, ir['bow'][1] + 4); c2.stroke()
cutout(tow, 1180, 820, 640, 170)
cr.select_font_face('Special Elite', 0, 0); cr.set_font_size(18); cr.set_source_rgba(*INK, 0.8)
for x, s_ in ((1248, 'IRONTON'), (1445, 'MOONLIGHT'), (1660, 'KERSHAW')): cr.move_to(x, 975); cr.show_text(s_)
# torn paper card, top left
def torn(x, y, w, h, seed):
    r = random.Random(seed); cr.move_to(x, y)
    for i in range(0, int(w), 14): cr.line_to(x + i, y + r.uniform(-3, 3))
    for i in range(0, int(h), 14): cr.line_to(x + w + r.uniform(-3, 3), y + i)
    for i in range(int(w), 0, -14): cr.line_to(x + i, y + h + r.uniform(-3, 3))
    cr.close_path()
torn(70, 60, 470, 190, 1); cr.set_source_rgba(0, 0, 0, 0.25); cr.save(); cr.translate(6, 8); torn(70, 60, 470, 190, 1); cr.fill(); cr.restore()
torn(70, 60, 470, 190, 1); cr.set_source_rgb(0.97, 0.955, 0.92); cr.fill()
cr.select_font_face('Special Elite', 0, 0); cr.set_font_size(18); cr.set_source_rgba(*RUST, 1); cr.move_to(96, 98); cr.show_text('CHART 01')
cr.select_font_face('Old Standard TT', 0, 0); cr.set_font_size(52); cr.set_source_rgba(*INK, 1)
cr.move_to(94, 160); cr.show_text('Lake Huron,'); cr.move_to(94, 222); cr.show_text('September.')
# cut-out letters: 1894
def letters(txt, x, y, size, seed=3):
    r = random.Random(seed); xx = x
    styles = [(INK, PAPER, 'Old Standard TT', 1), (RUST, PAPER, 'Inter Display Black', 0), (PAPER, INK, 'Special Elite', 0), (NAVY, PAPER, 'Inter Display Black', 0)]
    for i, ch in enumerate(txt):
        bg, fg, fam, wt = styles[r.randrange(len(styles))]
        sz = size * r.uniform(0.85, 1.1)
        cr.select_font_face(fam, 0, wt); cr.set_font_size(sz); e = cr.text_extents(ch)
        bw, bh = e.x_advance + sz * 0.3, sz * 1.15; ang = r.uniform(-0.08, 0.08)
        cr.save(); cr.translate(xx + bw / 2, y); cr.rotate(ang)
        cr.set_source_rgba(0, 0, 0, 0.3); cr.rectangle(-bw / 2 + 5, -bh / 2 + 7, bw, bh); cr.fill()
        cr.set_source_rgb(*bg); cr.rectangle(-bw / 2, -bh / 2, bw, bh); cr.fill()
        cr.set_source_rgb(*fg); cr.move_to(-e.x_advance / 2, bh * 0.3); cr.show_text(ch); cr.restore()
        xx += bw + 6
letters('1894', 1240, 300, 110)
# handwriting
cr.select_font_face('Permanent Marker', 0, 0); cr.set_font_size(40); cr.set_source_rgba(*NAVY, 0.95)
cr.move_to(1290, 720); cr.rotate(-0.04); cr.show_text('three ships, two ropes.'); cr.rotate(0.04)
cr.set_line_width(3.5); cr.move_to(1560, 735); cr.curve_to(1580, 770, 1565, 790, 1545, 805); cr.stroke()
cr.move_to(1535, 793); cr.line_to(1545, 807); cr.line_to(1559, 797); cr.stroke()
s.flush()
ov = np.ndarray((H, W, 4), np.uint8, s.get_data()).astype(np.float32) / 255
rgb = ov[..., 2::-1]; al = ov[..., 3:4]
out = img * (1 - al) + rgb
Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(OUT, quality=92)
