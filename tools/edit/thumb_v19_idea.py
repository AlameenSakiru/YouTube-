"""Video 19, idea sketch for the thumbnail (25 Dec 2026): the two pieces that the Navy's camera found, and the outline of the
200 feet in between. Lengths from the reports: bow 276 ft upright, stern 253 ft upside down, ship 729 ft (heights are
exaggerated so that it reads on a phone). Usage: python3 tools/edit/thumb_v19_idea.py"""
import math, os
import cairo, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')) + '/'; W, H = 1920, 1080
BLACK, BOLD = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
rng = np.random.default_rng(729); s = 2.36; vx = 100; V = 4.35                                   # px per foot along and up
yy, xx = np.mgrid[0:H, 0:W]
t = np.clip(yy / H, 0, 1)[..., None]; bg = (1 - t) * np.array([30, 122, 138]) + t * np.array([5, 30, 42])
ray = np.zeros((H, W)); 
for k, (x0, w, a) in enumerate(((420, 90, .16), (760, 60, .11), (1130, 130, .15), (1500, 70, .10))):
    c = x0 + (yy * -.34); ray += a * np.exp(-((xx - c) / (w + yy * .16)) ** 2) * np.clip(1 - yy / 900, 0, 1)
bg = bg + ray[..., None] * np.array([120, 200, 200]); bg += rng.normal(0, 2.6, (H, W, 1)); im = Image.fromarray(np.clip(bg, 0, 255).astype('uint8')).convert('RGBA')
FLOOR = 842
sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(sf)


def poly(p, col, a=1, stroke=None, lw=3):
    cr.move_to(*p[0]); [cr.line_to(*q) for q in p[1:]]; cr.close_path(); cr.set_source_rgba(*[c / 255 for c in col], a)
    if stroke: cr.fill_preserve(); cr.set_source_rgba(*[c / 255 for c in stroke], 1); cr.set_line_width(lw); cr.stroke()
    else: cr.fill()


X = lambda f: vx + f * s
RED, DK, WH, RUST = (126, 44, 32), (24, 14, 12), (214, 220, 214), (92, 34, 26)
g = np.random.default_rng(5); jag = lambda x, y0, y1, n, a: [(x + float(g.uniform(-a, a)), y0 + (y1 - y0) * k / n) for k in range(n + 1)]
# lake bed
hump = [(0, FLOOR)] + [(x, FLOOR + 16 * math.sin(x / 210) + 7 * math.sin(x / 57)) for x in range(0, W + 1, 20)] + [(W, H), (0, H)]
poly(hump, (58, 74, 66)); poly([(x, y + 46) for x, y in hump[:-2]] + [(W, H), (0, H)], (40, 54, 50))
# bow piece, upright, 0 to 276 ft
top = FLOOR - 39 * V; e = X(276)
poly([(X(0) + 6, top - 9 * V), (X(44), top - 9 * V), (X(52), top)] + jag(e, top, FLOOR + 14, 9, 17) + [(X(12), FLOOR + 14), (X(3), FLOOR - 14 * V)], RED, 1, DK, 5)
poly([(X(0) + 6, top - 9 * V), (X(44), top - 9 * V), (X(52), top), (X(1.5), top)], WH, 1, DK, 5)
poly([(X(9), top - 9 * V), (X(42), top - 9 * V), (X(40), top - 17 * V), (X(11), top - 17 * V)], WH, 1, DK, 4)
poly([(X(13), top - 17 * V), (X(36), top - 17 * V), (X(37), top - 26 * V), (X(12), top - 26 * V)], WH, 1, DK, 4)
for k in range(6): poly([(X(14.2 + k * 3.6), top - 24 * V), (X(17 + k * 3.6), top - 24 * V), (X(17 + k * 3.6), top - 20 * V), (X(14.2 + k * 3.6), top - 20 * V)], (10, 20, 26))
cr.set_source_rgba(.09, .06, .05, 1); cr.set_line_width(6); cr.move_to(X(25), top - 26 * V); cr.line_to(X(25), top - 41 * V); cr.stroke()
for k in range(8): poly([(X(66 + k * 24), top - 1.8 * V), (X(82 + k * 24), top - 1.8 * V), (X(82 + k * 24), top + 1), (X(66 + k * 24), top + 1)], (60, 26, 22), 1, DK, 3)
# stern piece, upside down, 476 to 729 ft
b = X(476); ty = FLOOR - 40 * V
poly(jag(b, FLOOR + 12, ty, 9, 17) + [(X(690), ty), (X(712), ty + 7 * V), (X(727), ty + 22 * V), (X(729), FLOOR + 12)], RUST, 1, DK, 5)
poly([(X(700), ty + 2 * V), (X(716), ty + 1 * V), (X(716), ty - 17 * V), (X(702), ty - 17 * V)], (70, 26, 20), 1, DK, 4)          # rudder, pointing up
for a in (18, 108, 198, 288):
    cr.save(); cr.translate(X(694), ty - 6 * V); cr.rotate(math.radians(a)); cr.scale(1, .42); cr.arc(26, 0, 25, 0, 7); cr.restore(); cr.set_source_rgba(.79, .62, .27, 1); cr.fill_preserve(); cr.set_source_rgba(.09, .06, .05, 1); cr.set_line_width(4); cr.stroke()
# the broken middle, scattered between the two pieces
for k in range(120):
    x = float(g.uniform(X(272), X(500))); y = FLOOR + float(g.uniform(-16, 34)); w = float(g.uniform(7, 42)); h_ = float(g.uniform(4, 13)); cr.save(); cr.translate(x, y); cr.rotate(float(g.uniform(-.7, .7))); cr.rectangle(-w / 2, -h_ / 2, w, h_); cr.restore(); c = RED if k % 3 else (54, 40, 36); cr.set_source_rgba(*[v / 255 * .8 for v in c], 1); cr.fill()
# the outline of what is not there
cr.set_dash([26, 17]); cr.set_line_width(8); cr.set_source_rgba(1, 1, 1, .95); cr.set_line_cap(cairo.LINE_CAP_BUTT); cr.move_to(X(282), top); cr.line_to(X(470), top); cr.stroke(); cr.move_to(X(282), FLOOR - 30); cr.line_to(X(470), FLOOR - 30); cr.stroke(); cr.set_dash([])
# the measure
yb = top - 62; Y = (1, .84, .08)
cr.set_source_rgba(*Y, 1); cr.set_line_width(10); cr.move_to(X(280), yb); cr.line_to(X(472), yb); cr.stroke()
for x, d in ((X(276), 1), (X(476), -1)): cr.move_to(x, yb); cr.line_to(x + d * 34, yb - 21); cr.line_to(x + d * 34, yb + 21); cr.close_path(); cr.fill(); cr.rectangle(x - 4, yb - 38, 8, 76); cr.fill()
a = np.ndarray((H, W, 4), np.uint8, sf.get_data()).copy(); lay = Image.fromarray(a[..., [2, 1, 0, 3]], 'RGBA')
sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste((0, 12, 18, 150), (0, 0), lay.getchannel('A').filter(ImageFilter.GaussianBlur(26))); im.alpha_composite(sh); im.alpha_composite(lay)
n = rng.normal(0, 7, (H, W, 1)); q = np.array(im.convert('RGB')).astype(float) + n * (np.array(lay.getchannel('A'))[..., None] > 0); im = Image.fromarray(np.clip(q, 0, 255).astype('uint8')).convert('RGBA')


def words(txt, x, base, k, col, anchor='ls', sw=14):
    f = ImageFont.truetype(BLACK, k); l2 = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(l2).text((x + 7, base + 10), txt, font=f, fill=(0, 0, 0, 235), stroke_width=sw, stroke_fill=(0, 0, 0, 235), anchor=anchor)
    im.alpha_composite(l2.filter(ImageFilter.GaussianBlur(9))); ImageDraw.Draw(im).text((x, base), txt, font=f, fill=col, stroke_width=sw, stroke_fill=(5, 10, 16), anchor=anchor); return ImageDraw.Draw(im).textlength(txt, font=f)


w1 = ImageDraw.Draw(im).textlength('200 FEET', font=ImageFont.truetype(BLACK, 190)); words('200 FEET', 56, 232, 190, (255, 214, 20)); words('MISSING', 56 + w1 + 54, 232, 190, (255, 255, 255))
words('?', (X(276) + X(476)) / 2, FLOOR - 40, 150, (255, 255, 255), 'ms', 11)
f = ImageFont.truetype(BOLD, 27); d = ImageDraw.Draw(im); tw = d.textlength('DRAWING', font=f); d.rounded_rectangle((34, H - 78, 34 + tw + 28, H - 32), 6, fill=(8, 12, 18, 230)); d.text((48, H - 72), 'DRAWING', font=f, fill='white')
o = R + 'video-19/thumbnails/idea-200-feet-missing.jpg'; os.makedirs(os.path.dirname(o), exist_ok=True); im.convert('RGB').save(o, quality=91, optimize=True); print(o, os.path.getsize(o) // 1024, 'KB', round(60 + w1 + 62 + ImageDraw.Draw(im).textlength('MISSING', font=ImageFont.truetype(BLACK, 190))))
