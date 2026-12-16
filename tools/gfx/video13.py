"""Video 13 graphics: "the reconstruction" (the Carl D. Bradley, 18 November 1958), dark graphite look.

Every shot in video-13/shot-plan.txt is a spec "type; key=value; ..." drawn here (see the header of the shot plan).
Look: graphite ground (not the navy of videos 3 to 11), light grey lines, one blue-to-white scale for wind only,
signal red only for the Bradley. Inter for words, JetBrains Mono for numbers, Charter italic for quotations.
Every frame carries a source tag top left: ARCHIVE, DOCUMENT, DATA, DIAGRAM or ILLUSTRATION.
"""
import os, sys, math, json, subprocess
import numpy as np
import cairo
import contourpy
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V13 = os.path.join(ROOT, 'video-13')
W, H = 1920, 1080
G = {}


def hexc(h, a=None):
    h = h.lstrip('#'); c = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return c if a is None else c + (a,)


BG = hexc('#121416'); WATER = hexc('#0B0E11'); LAND = hexc('#1B1F23'); COAST = hexc('#8E98A2')
BORDER = hexc('#3B434B'); INK = hexc('#E9ECEE'); INK2 = hexc('#9BA4AD'); ISO = hexc('#B7BFC7'); RED = hexc('#FF4B33')
DIM = hexc('#2A3036'); PAPER = hexc('#D9D4C7')
WSTOPS = [(0, hexc('#28323D')), (15, hexc('#3F5A73')), (30, hexc('#6C98BC')), (45, hexc('#B3D4EC')), (60, hexc('#F4F8FB'))]
SANS, MONO, SERIF = 'Inter', 'JetBrains Mono', 'Bitstream Charter'


def wcol(mph):
    mph = float(np.clip(mph, 0, 60))
    for (a, ca), (b, cb) in zip(WSTOPS, WSTOPS[1:]):
        if mph <= b:
            f = (mph - a) / (b - a); return tuple(ca[i] + (cb[i] - ca[i]) * f for i in range(3))
    return WSTOPS[-1][1]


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


def tag(cr, kind, line, alpha=1.0, x=56, y=52):
    """The source tag: a light pill with the kind, then the source line."""
    if alpha <= 0: return
    font(cr, SANS, 15, True); kw = tw(cr, kind, 2.2)
    font(cr, SANS, 15); lw = tw(cr, line, 1.5) if line else -16
    cr.set_source_rgba(*BG, 0.78 * alpha); rrect(cr, x - 8, y - 8, kw + lw + 60, 44, 8); cr.fill()
    cr.set_source_rgba(*INK, alpha); rrect(cr, x, y, kw + 24, 28, 5); cr.fill()
    font(cr, SANS, 15, True); cr.set_source_rgba(*BG, alpha); text(cr, kind, x + 12, y + 19.5, 2.2)
    if line:
        font(cr, SANS, 15); cr.set_source_rgba(*INK2, alpha); text(cr, line, x + kw + 40, y + 19.5, 1.5)


def ground(cr):
    cr.set_source_rgb(*BG); cr.paint()


def gridlines(cr, a=0.05, step=48):
    cr.set_line_width(1)
    for gx in range(0, W, step):
        cr.move_to(gx + 0.5, 0); cr.line_to(gx + 0.5, H)
    for gy in range(0, H, step):
        cr.move_to(0, gy + 0.5); cr.line_to(W, gy + 0.5)
    cr.set_source_rgba(*INK2, a); cr.stroke()


def fadeio(cr, t, d, a=0.35):
    """Soft fade at the start and end of a graphic shot (the editor dissolves between shots as well)."""
    k = min(1, seg(t, 0, a)) * min(1, seg(d - t, 0, a))
    if k < 1:
        cr.set_source_rgba(*BG, 1 - k); cr.paint()


# ---------------------------------------------------------------- images
_IMG = {}


def surf_from_pil(im):
    im = im.convert('RGB'); a = np.asarray(im)
    bgra = np.dstack([a[:, :, 2], a[:, :, 1], a[:, :, 0], np.full(a.shape[:2], 255, np.uint8)])
    return cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height, im.width * 4)


def trim(im, thr=200, frac=0.85):
    a = np.asarray(im.convert('L'), np.float32)
    rows = np.nonzero((a < thr).mean(1) > 1 - frac)[0]; cols = np.nonzero((a < thr).mean(0) > 1 - frac)[0]
    if len(rows) < 10 or len(cols) < 10: return im
    m = 6
    return im.crop((cols[0] + m, rows[0] + m, cols[-1] - m, rows[-1] - m))


def pil(path):
    if path not in _IMG:
        Image.MAX_IMAGE_PIXELS = None
        im = Image.open(path).convert('RGB')
        if os.path.basename(path).startswith('bradley-1927') and 'cover' not in path: im = trim(im)
        _IMG[path] = im
    return _IMG[path]


def kenburns(cr, im, t, d, z0, z1, fx, fy, box=(0, 0, W, H), dim=0.0):
    """Draw a PIL image filling box, slow zoom from z0 to z1 around (fx, fy)."""
    bx, by, bw, bh = box
    f = ease(t / d) * 0.6 + (t / d) * 0.4 if d > 0 else 0
    z = z0 + (z1 - z0) * f
    iw, ih = im.size
    s = max(bw / iw, bh / ih) * z
    cw, ch = bw / s, bh / s
    cx = min(max(fx * iw, cw / 2), iw - cw / 2); cy = min(max(fy * ih, ch / 2), ih - ch / 2)
    crop = im.transform((int(bw), int(bh)), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC, fillcolor=(18, 20, 22))
    cr.save(); cr.rectangle(bx, by, bw, bh); cr.clip()
    cr.set_source_surface(surf_from_pil(crop), bx, by); cr.paint()
    if dim: cr.set_source_rgba(*BG, dim); cr.paint()
    cr.restore()
    return (cx - cw / 2, cy - ch / 2, s)


def vignette(cr, k=0.55):
    g = cairo.RadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, H * 1.05)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, k)
    cr.set_source(g); cr.paint()
    g = cairo.LinearGradient(0, 0, 0, 170); g.add_color_stop_rgba(0, *BG, 0.6); g.add_color_stop_rgba(1, *BG, 0)
    cr.set_source(g); cr.rectangle(0, 0, W, 170); cr.fill()


CRED = {x['file'].rsplit('.', 1)[0]: x for x in json.load(open(os.path.join(V13, 'footage', 'photos', 'credits.json')))}
PHOTO_TAG = {
    'bradley-1927-marine-review-cover': ('ARCHIVE', 'MARINE REVIEW, MAY 1927  ·  PUBLIC DOMAIN'),
    'bradley-1927-04-on-the-ways-lorain': ('ARCHIVE', 'BEFORE LAUNCHING, LORAIN, OHIO, 9 APRIL 1927  ·  MARINE REVIEW'),
    'bradley-1927-04-09-launch-lorain': ('ARCHIVE', 'LAUNCHED AT LORAIN, OHIO, 9 APRIL 1927  ·  MARINE REVIEW'),
    'bradley-1927-07-unloading-buffington-marine-review': ('ARCHIVE', 'UNLOADING AT BUFFINGTON, INDIANA, SUMMER 1927  ·  MARINE REVIEW'),
    'bradley-1927-07-unloading-buffington-pit-and-quarry': ('ARCHIVE', 'BUFFINGTON HARBOR, JULY 1927  ·  PIT AND QUARRY'),
    'calcite-quarry-rogers-city-from-iss-2006-ccby-rawpixel': ('ARCHIVE', 'THE CALCITE QUARRY FROM SPACE, 2006  ·  NASA / RAWPIXEL, CC BY 2.0'),
    'rogers-city-steamer-fraser-shipyard-1978-cc0': ('ARCHIVE', 'A BRADLEY FLEET SELF-UNLOADER, THE ROGERS CITY, 1978  ·  GARY LEE TODD, CC0'),
    'carl-d-bradley-and-wf-white-calcite-1919-ccby': ('ARCHIVE', 'CARL D. BRADLEY (LEFT) AT CALCITE, 1919  ·  DOUG CALDWELL / FLICKR, CC BY 2.0'),
    'sundew-haer-2000-01-bow-quarter-duluth': ('ARCHIVE', 'THE CUTTER SUNDEW, PHOTOGRAPHED IN 2000  ·  HISTORIC AMERICAN ENGINEERING RECORD'),
    'sundew-haer-2000-04-port-bow-general': ('ARCHIVE', 'THE SUNDEW, 2000  ·  HISTORIC AMERICAN ENGINEERING RECORD'),
    'sundew-haer-2000-40-port-bow-colour': ('ARCHIVE', 'THE SUNDEW, 2000  ·  HISTORIC AMERICAN ENGINEERING RECORD'),
    'bradley-ap-wirephoto-evening-star-1958-11-19-p1': ('DOCUMENT', 'THE EVENING STAR, 19 NOVEMBER 1958  ·  ASSOCIATED PRESS WIREPHOTO  ·  LIBRARY OF CONGRESS'),
}


def photo_shot(cr, t, d, kv):
    ground(cr)
    name = kv['file']; im = pil(os.path.join(V13, 'footage', 'photos', name + '.jpg'))
    z0, z1 = (float(x) for x in kv.get('z', '1.0>1.1').split('>'))
    kenburns(cr, im, t, d, z0, z1, float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)))
    vignette(cr, 0.5)
    k, line = PHOTO_TAG.get(name, ('ARCHIVE', ''))
    tag(cr, k, line, ease(seg(t, 0.3, 0.9)))
    if kv.get('caption'):
        caption(cr, kv['caption'], ease(seg(t, 0.8, 1.4)))
    fadeio(cr, t, d)


def caption(cr, s, a):
    font(cr, SANS, 20, True); w = tw(cr, s, 1.8)
    x, y = 56, H - 120
    cr.set_source_rgba(*BG, 0.82 * a); rrect(cr, x - 14, y - 32, w + 28, 48, 6); cr.fill()
    cr.set_source_rgba(*INK, a); text(cr, s, x, y, 1.8)


# ---------------------------------------------------------------- Flow illustrations and clips
_CLIP = {}


def clip_frames(n):
    if n not in _CLIP:
        p = os.path.join(V13, 'images', 'clip-%d.mp4' % n)
        if not os.path.exists(p):
            _CLIP[n] = None
        else:
            raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', 'scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d' % (W, H, W, H),
                                  '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, stdin=subprocess.DEVNULL).stdout
            _CLIP[n] = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    return _CLIP[n]


def pending(cr, label):
    ground(cr); gridlines(cr, 0.04)
    font(cr, MONO, 34); cr.set_source_rgba(*INK2, 0.8); ctext(cr, label, W / 2, H / 2)


def flow_shot(cr, t, d, kv):
    if kv.get('clip'):
        n = int(kv['clip']); fr = clip_frames(n)
        if fr is None and kv.get('still') and os.path.exists(os.path.join(V13, 'images', '%03d.jpg' % int(kv['still']))):
            im = pil(os.path.join(V13, 'images', '%03d.jpg' % int(kv['still'])))
            kenburns(cr, im, t, d, 1.0, 1.10, 0.5, 0.5)
            cr.set_source_rgba(*hexc('#14202b'), 0.16); cr.set_operator(cairo.OPERATOR_SOFT_LIGHT); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
            vignette(cr, 0.5)
        elif fr is None:
            pending(cr, 'FLOW CLIP %d  ·  PENDING' % n)
        else:
            k = min(len(fr) - 1, int((t / max(d, 0.01)) * (len(fr) - 1)))
            a = fr[k]
            im = Image.fromarray(a)
            cr.set_source_surface(surf_from_pil(im), 0, 0); cr.paint()
            vignette(cr, 0.45)
    else:
        n = int(kv['n']); p = os.path.join(V13, 'images', '%03d.jpg' % n)
        if not os.path.exists(p):
            pending(cr, 'FLOW IMAGE %03d  ·  PENDING' % n)
        else:
            z0, z1 = (float(x) for x in kv.get('z', '1.0>1.08').split('>'))
            im = pil(p)
            kenburns(cr, im, t, d, z0, z1, float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)))
            # cool the colour toward the film's grade
            cr.set_source_rgba(*hexc('#14202b'), 0.16); cr.set_operator(cairo.OPERATOR_SOFT_LIGHT); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
            vignette(cr, 0.5)
    tag(cr, 'ILLUSTRATION', 'A SCENE NO CAMERA RECORDED  ·  MADE WITH AI (GOOGLE FLOW)', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- documents
DOCS = {
    'dwm': os.path.join(V13, 'footage', 'documents', 'daily-weather-map-1958-11-18-main.jpg'),
    'mr1927': os.path.join(V13, 'footage', 'documents', 'mr1927-page.jpg'),
    'pq1927': os.path.join(V13, 'footage', 'documents', 'pq1927-page.jpg'),
    'star1958': os.path.join(V13, 'footage', 'photos', 'evening-star-1958-11-19-front-page.jpg'),
}
DOC_TAG = {
    'dwm': 'U.S. WEATHER BUREAU  ·  DAILY WEATHER MAP, 1:00 A.M. E.S.T., 18 NOVEMBER 1958  ·  NOAA CENTRAL LIBRARY',
    'mr1927': 'MARINE REVIEW, MAY 1927, P. 22  ·  PUBLIC DOMAIN',
    'pq1927': 'PIT AND QUARRY, 17 AUGUST 1927, P. 103  ·  PUBLIC DOMAIN',
    'star1958': 'THE EVENING STAR, WASHINGTON, 19 NOVEMBER 1958 (ASSOCIATED PRESS)  ·  LIBRARY OF CONGRESS',
}
UL = json.load(open(os.path.join(V13, 'footage', 'documents', 'underlines.json')))
# views: (centre x, centre y, width) in source pixels
DOC_VIEW = {
    'dwm': {'full': (1875, 1500, 3750), 'lakes': (2150, 1020, 2000), 'low': (1985, 1010, 1150), 'front': (2370, 1120, 1150)},
    'star1958': {'explode': (560, 2660, 1000)},
    'mr1927': {'para': (930, 2610, 1250)},
}


def doc_view(name, v):
    if name in DOC_VIEW and v in DOC_VIEW[name]: return DOC_VIEW[name][v]
    if name in UL and UL[name].get('boxes'):
        b = np.array(UL[name]['boxes']); cx = (b[:, 0].min() + b[:, 2].max()) / 2; cy = (b[:, 1].min() + b[:, 3].max()) / 2
        return (cx, cy, 1500)
    im = pil(DOCS[name]); return (im.width / 2, im.height / 2, im.width)


def draw_doc(cr, name, cx, cy, cw, box=(0, 0, W, H)):
    im = pil(DOCS[name]); bx, by, bw, bh = box
    ch = cw * bh / bw
    crop = im.transform((int(bw), int(bh)), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC, fillcolor=(18, 20, 22))
    cr.save(); cr.rectangle(bx, by, bw, bh); cr.clip()
    cr.set_source_surface(surf_from_pil(crop), bx, by); cr.paint(); cr.restore()
    s = bw / cw
    return lambda x, y: (bx + (x - (cx - cw / 2)) * s, by + (y - (cy - ch / 2)) * s)


def doc_shot(cr, t, d, kv):
    ground(cr)
    name = kv['file']; views = kv.get('view', 'full').split('>')
    v0 = doc_view(name, views[0]); v1 = doc_view(name, views[-1])
    f = ease(seg(t, 0, d)) if len(views) > 1 else seg(t, 0, d) * 0.08
    cx = v0[0] + (v1[0] - v0[0]) * f; cy = v0[1] + (v1[1] - v0[1]) * f
    cw = math.exp(math.log(v0[2]) + (math.log(v1[2]) - math.log(v0[2])) * f) * (1 - (0.06 * seg(t, 0, d) if len(views) == 1 else 0))
    if kv.get('split'):
        P = draw_doc(cr, name, cx, cy, cw * 0.55, (0, 0, W / 2, H))
        wx_draw(cr, VIEWS['wide'], 12.0, {'iso', 'low'}, t, box=(W / 2, 0, W / 2, H))
        cr.set_source_rgba(*INK, 0.9); cr.set_line_width(2); cr.move_to(W / 2, 0); cr.line_to(W / 2, H); cr.stroke()
        font(cr, SANS, 15, True); cr.set_source_rgba(*INK, 0.9)
        text(cr, 'DRAWN BY HAND, 1958', 56, H - 60, 1.8); text(cr, 'REBUILT FROM THE RECORDS, TODAY', W / 2 + 40, H - 60, 1.8)
        tag(cr, 'DOCUMENT  +  DATA', 'THE WEATHER BUREAU MAP, AND ERA5 REANALYSIS (COPERNICUS / ECMWF)', ease(seg(t, 0.3, 0.9)))
        fadeio(cr, t, d); return
    P = draw_doc(cr, name, cx, cy, cw)
    g = cairo.LinearGradient(0, 0, 0, 170); g.add_color_stop_rgba(0, *BG, 0.75); g.add_color_stop_rgba(1, *BG, 0)
    cr.set_source(g); cr.rectangle(0, 0, W, 170); cr.fill()
    vg = cairo.RadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.1)
    vg.add_color_stop_rgba(0, 0, 0, 0, 0); vg.add_color_stop_rgba(1, 0, 0, 0, 0.45); cr.set_source(vg); cr.paint()
    if kv.get('ul') or (name == 'star1958' and views[-1] == 'explode'):
        if name in UL and UL[name].get('boxes'):
            a = seg(t, 1.0, 2.2)
            boxes = UL[name]['boxes']; n = len(boxes); done = a * n
            cr.set_source_rgba(*RED, 0.95); cr.set_line_width(4)
            for k, (x0, y0, x1, y1) in enumerate(boxes):
                part = min(1, max(0, done - k))
                if part <= 0: break
                p0 = P(x0, y1 + 4); p1 = P(x0 + (x1 - x0) * part, y1 + 4)
                cr.move_to(*p0); cr.line_to(*p1); cr.stroke()
    if kv.get('ring'):
        a = ease(seg(t, 0.9, 1.6)); x, y = P(1990, 1032)
        cr.set_source_rgba(*RED, 0.95 * a); cr.set_line_width(4); cr.arc(x, y, 62, -1.6, -1.6 + 2 * math.pi * a); cr.stroke()
    if views[-1] == 'front' and name == 'dwm':
        a = ease(seg(t, 1.0, 1.8))
        for (x, y) in ((2365, 1010), (2435, 1150), (2475, 1260)):
            px, py = P(x, y)
            cr.set_source_rgba(*RED, 0.9 * a); cr.set_line_width(3); cr.arc(px, py, 26, 0, 2 * math.pi); cr.stroke()
        font(cr, SANS, 20, True); cr.set_source_rgba(*BG, 0.85 * a)
        lab = 'THE COLD FRONT, DRAWN BY HAND'; lw_ = tw(cr, lab, 1.8)
        rrect(cr, W - 120 - lw_, H - 150, lw_ + 28, 46, 6); cr.fill()
        cr.set_source_rgba(*INK, a); text(cr, lab, W - 106 - lw_, H - 119, 1.8)
    tag(cr, 'DOCUMENT', DOC_TAG.get(name, ''), ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- projection and base map
R_E = 6371.0
_l1, _l2, _l0, _o0 = map(math.radians, (33, 45, 40, -90))
_n = math.log(math.cos(_l1) / math.cos(_l2)) / math.log(math.tan(math.pi / 4 + _l2 / 2) / math.tan(math.pi / 4 + _l1 / 2))
_F = math.cos(_l1) * math.tan(math.pi / 4 + _l1 / 2) ** _n / _n
_rho0 = R_E * _F / math.tan(math.pi / 4 + _l0 / 2) ** _n


def proj(lon, lat):
    lon = np.radians(np.asarray(lon, float)); lat = np.radians(np.asarray(lat, float))
    rho = R_E * _F / np.tan(np.pi / 4 + lat / 2) ** _n; th = _n * (lon - _o0)
    return rho * np.sin(th), _rho0 - rho * np.cos(th)


class View:
    def __init__(self, lon, lat, s, box=(0, 0, W, H)):
        self.cx, self.cy = proj(lon, lat); self.s = s; self.box = box

    def px(self, x, y):
        bx, by, bw, bh = self.box
        return bx + bw / 2 + (x - self.cx) * self.s, by + bh / 2 - (y - self.cy) * self.s

    def ll(self, lon, lat):
        return self.px(*proj(lon, lat))


def lerp_view(v0, v1, f, box=None):
    v = View.__new__(View)
    v.cx = v0.cx + (v1.cx - v0.cx) * f; v.cy = v0.cy + (v1.cy - v0.cy) * f
    v.s = math.exp(math.log(v0.s) + (math.log(v1.s) - math.log(v0.s)) * f); v.box = box or v0.box
    return v


VIEWS = {
    'continent': View(-91.0, 45.5, 0.52), 'wide': View(-89.0, 45.3, 0.80), 'lakes': View(-85.5, 45.0, 1.05),
    'michigan': View(-86.9, 44.2, 1.75), 'north': View(-86.3, 45.45, 2.6), 'gull': View(-85.75, 45.55, 7.5),
    'south': View(-87.4, 42.0, 3.2), 'rogers': View(-84.2, 45.35, 4.2),
}

BD = '/usr/local/lib/python3.13/site-packages/mpl_toolkits/basemap_data'


def _load(kind, res='i', box=(-118, -60, 28, 60)):
    meta = [l.split() for l in open(f'{BD}/{kind}meta_{res}.dat')]
    raw = open(f'{BD}/{kind}_{res}.dat', 'rb').read(); out = []
    for m in meta:
        off, cnt = int(m[5]), int(m[6])
        a = np.frombuffer(raw[off:off + cnt], dtype='<f4').reshape(-1, 2).astype(float)
        if len(a) and a[:, 0].max() > box[0] and a[:, 0].min() < box[1] and a[:, 1].max() > box[2] and a[:, 1].min() < box[3]:
            out.append((int(m[0]), np.column_stack(proj(a[:, 0], a[:, 1]))))
    return out


_BASE = {}


def base():
    if not _BASE:
        sh = _load('gshhs')
        _BASE['land'] = [a for lv, a in sh if lv == 1]
        _BASE['lake'] = [a for lv, a in sh if lv == 2 and len(a) > 40]
        _BASE['isle'] = [a for lv, a in sh if lv == 3]
        _BASE['states'] = [a for _, a in _load('states')]
        _BASE['countries'] = [a for _, a in _load('countries')]
    return _BASE


def poly(cr, v, a, close=True):
    x, y = v.px(a[:, 0], a[:, 1])
    bx, by, bw, bh = v.box
    if (x.max() < bx - 50 or x.min() > bx + bw + 50 or y.max() < by - 50 or y.min() > by + bh + 50): return
    cr.move_to(x[0], y[0])
    for i in range(1, len(x)):
        cr.line_to(x[i], y[i])
    if close: cr.close_path()


def basemap(cr, v, coast_a=0.85):
    B = base()
    cr.save(); cr.rectangle(*v.box); cr.clip()
    cr.set_source_rgb(*WATER); cr.paint()
    for a in B['land']: poly(cr, v, a)
    cr.set_source_rgb(*LAND); cr.fill()
    for a in B['lake']: poly(cr, v, a)
    cr.set_source_rgb(*WATER); cr.fill()
    for a in B['isle']: poly(cr, v, a)
    cr.set_source_rgb(*LAND); cr.fill()
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for a in B['states']: poly(cr, v, a, close=False)
    cr.set_source_rgba(*BORDER, 0.9); cr.set_line_width(0.9); cr.set_dash([5, 4]); cr.stroke(); cr.set_dash([])
    for a in B['countries']: poly(cr, v, a, close=False)
    cr.set_source_rgba(*BORDER, 1); cr.set_line_width(1.4); cr.stroke()
    for grp in ('land', 'lake', 'isle'):
        for a in B[grp]: poly(cr, v, a)
    cr.set_source_rgba(*COAST, coast_a); cr.set_line_width(1.25 if v.s < 3 else 1.8); cr.stroke()
    cr.restore()


PLACE = {
    'ROGERS CITY': (-83.818, 45.421), 'CALCITE': (-83.775, 45.393), 'GARY': (-87.346, 41.593), 'BUFFINGTON': (-87.42, 41.645),
    'CHARLEVOIX': (-85.258, 45.318), 'GULL ISLAND': (-85.845, 45.706), 'HIGH ISLAND': (-85.665, 45.73), 'BEAVER ISLAND': (-85.55, 45.66),
    'TRAVERSE CITY': (-85.621, 44.763), 'LORAIN': (-82.182, 41.452), 'CHICAGO': (-87.63, 41.88), 'MILWAUKEE': (-87.91, 43.04),
    'DULUTH': (-92.10, 46.78), 'STRAITS OF MACKINAC': (-84.73, 45.81), 'CANA ISLAND': (-87.047, 45.088), 'LANSING SHOAL': (-85.562, 45.903),
    'DETROIT': (-83.05, 42.33), 'CLEVELAND': (-81.69, 41.50), 'SOO': (-84.35, 46.50),
}
LBL = {'STRAITS OF MACKINAC': 'STRAITS OF MACKINAC (SAID "MACKINAW")', 'CHARLEVOIX': 'CHARLEVOIX'}
WRECK = (-86.02, 45.58)       # an approximate area only (about 12 miles southwest of Gull Island)
RAFT = (-85.72, 45.74)        # "off High Island" / "5 1/2 miles east northeast of Gull Island": an area


def place(cr, v, name, a=1.0, size=17, dx=12, dy=-10, dot=True, col=None):
    x, y = v.ll(*PLACE[name])
    if dot:
        cr.set_source_rgba(*(col or INK), a); cr.arc(x, y, 5, 0, 2 * math.pi); cr.fill()
    font(cr, SANS, size, True); s = LBL.get(name, name)
    cr.set_source_rgba(*BG, 0.65 * a); w = tw(cr, s, 1.6); rrect(cr, x + dx - 6, y + dy - size, w + 12, size + 10, 4); cr.fill()
    cr.set_source_rgba(*(col or INK), a); text(cr, s, x + dx, y + dy, 1.6)


def wreck_ring(cr, v, a, t, label=True):
    if a <= 0: return
    x, y = v.ll(*WRECK); r = max(14, 14 * v.s / 1.55)
    pul = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.7)
    cr.set_source_rgba(*RED, 0.16 * a); cr.arc(x, y, r * (1.6 + 0.4 * pul), 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(*RED, 0.95 * a); cr.set_line_width(2.6); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    if label:
        font(cr, SANS, 17, True); cr.set_source_rgba(*INK, a); text(cr, 'CARL D. BRADLEY', x + r + 16, y - 4, 1.8)
        font(cr, SANS, 14); cr.set_source_rgba(*INK2, a); text(cr, 'APPROXIMATE AREA', x + r + 16, y + 17, 1.6)


# ---------------------------------------------------------------- ERA5 (the storm rebuilt)
E = np.load(os.path.join(V13, 'data', 'era5-1958-11-17T18-19T00.npz'))
LAT = E['lat'][::-1].astype(float); LON = E['lon'].astype(float)
MSL = E['msl'][:, ::-1, :] / 100.0; U = E['u10'][:, ::-1, :]; VV = E['v10'][:, ::-1, :]; GUST = E['gust'][:, ::-1, :]
LON2, LAT2 = np.meshgrid(LON, LAT); PX, PY = proj(LON2, LAT2)


def blur(a, k=2):
    for _ in range(k):
        a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    return a


def at_time(arr, h):
    k = int(math.floor(h)); f = h - k; k = max(0, min(k, len(arr) - 2))
    return arr[k] * (1 - f) + arr[k + 1] * f


def bilinear(field, lon, lat):
    fi = (lat - LAT[0]) / (LAT[1] - LAT[0]); fj = (lon - LON[0]) / (LON[1] - LON[0])
    i0 = np.clip(np.floor(fi).astype(int), 0, len(LAT) - 2); j0 = np.clip(np.floor(fj).astype(int), 0, len(LON) - 2)
    di = np.clip(fi - i0, 0, 1); dj = np.clip(fj - j0, 0, 1)
    return (field[i0, j0] * (1 - di) * (1 - dj) + field[i0 + 1, j0] * di * (1 - dj) + field[i0, j0 + 1] * (1 - di) * dj + field[i0 + 1, j0 + 1] * di * dj)


def wreck_wind(h):
    p = (np.array([WRECK[0]]), np.array([WRECK[1]]))
    u = bilinear(at_time(U, h), *p)[0]; v = bilinear(at_time(VV, h), *p)[0]; g = bilinear(at_time(GUST, h), *p)[0]
    return math.hypot(u, v) * 2.23694, g * 2.23694


def est(h):
    m = int(round(h * 60)) + 13 * 60           # the file starts 17 Nov 18Z = 1:00 P.M. E.S.T.
    day = 17 + m // (24 * 60); m %= 24 * 60
    hh, mm = divmod(m, 60); ap = 'A.M.' if hh < 12 else 'P.M.'; h12 = hh % 12 or 12
    return day, '%d:%02d %s' % (h12, mm, ap)


class Particles:
    def __init__(self, seed, box=(-112, -66, 33, 57), n=5200):
        self.rng = np.random.default_rng(seed); self.box = box; self.n = n
        self.reset()

    def reset(self):
        b = self.box; r = self.rng
        self.pos = np.column_stack([r.uniform(b[0], b[1], self.n), r.uniform(b[2], b[3], self.n)])
        self.life = r.integers(40, 95, self.n); self.age = r.integers(0, 95, self.n)
        self.hist = np.repeat(self.pos[None], 9, axis=0); self.t = None; self.spd = np.zeros(self.n)

    def step(self, h, k=0.0042):
        b = self.box; r = self.rng
        u = bilinear(at_time(U, h), self.pos[:, 0], self.pos[:, 1]); v = bilinear(at_time(VV, h), self.pos[:, 0], self.pos[:, 1])
        self.pos = self.pos + np.column_stack([u * k / np.cos(np.radians(self.pos[:, 1])), v * k])
        self.age += 1
        dead = (self.age > self.life) | (self.pos[:, 0] < b[0]) | (self.pos[:, 0] > b[1]) | (self.pos[:, 1] < b[2]) | (self.pos[:, 1] > b[3])
        nd = int(dead.sum())
        if nd:
            self.pos[dead] = np.column_stack([r.uniform(b[0], b[1], nd), r.uniform(b[2], b[3], nd)])
            self.age[dead] = 0; self.hist[:, dead] = self.pos[dead]
        self.hist = np.concatenate([self.hist[1:], self.pos[None]], axis=0)
        self.spd = np.hypot(u, v) * 2.23694

    def draw(self, cr, v, alpha):
        x, y = v.px(*proj(self.hist[..., 0], self.hist[..., 1]))
        fade = np.minimum(1, self.age / 12)
        bins = np.digitize(self.spd, [8, 16, 24, 32, 40, 48])
        bx, by, bw, bh = v.box
        on = (x[-1] > bx - 20) & (x[-1] < bx + bw + 20) & (y[-1] > by - 20) & (y[-1] < by + bh + 20)
        cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_width(1.9 if v.s < 2 else 2.4)
        for b in range(7):
            idx = np.nonzero((bins == b) & (fade > 0.05) & on)[0]
            if not len(idx): continue
            col = wcol([4, 12, 20, 28, 36, 44, 54][b])
            for s in range(8):
                for i in idx:
                    cr.move_to(x[s, i], y[s, i]); cr.line_to(x[s + 1, i], y[s + 1, i])
                cr.set_source_rgba(*col, alpha * (0.15 + 0.8 * (s + 1) / 8) * 0.85); cr.stroke()


_PS = {}


def particles_for(key, h, t, view_box=None, density=1.0):
    p = _PS.get(key)
    if p is None or p.t is None or t < p.t - 1e-6 or t - p.t > 1.0:
        p = Particles(abs(hash(key)) % (2 ** 31), n=int(5200 * density)); _PS[key] = p
        for _ in range(60): p.step(h)
        p.t = t
    while p.t < t - 1e-6:
        p.step(h); p.t += 1 / 30
    return p


def isobars(cr, v, h, alpha, label_x=0.80, spacing=False):
    p = blur(at_time(MSL, h), 2)
    gen = contourpy.contour_generator(PX, PY, p)
    bx, by, bw, bh = v.box
    LX = bx + bw * label_x
    cr.save(); cr.rectangle(*v.box); cr.clip()
    cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
    labels = []
    for lev in range(960, 1044, 4):
        for ln in gen.lines(lev):
            if len(ln) < 4: continue
            x, y = v.px(ln[:, 0], ln[:, 1])
            cr.move_to(x[0], y[0])
            for i in range(1, len(x)): cr.line_to(x[i], y[i])
            c = np.nonzero(np.diff(np.sign(x - LX)))[0]
            for i in c:
                f = (LX - x[i]) / (x[i + 1] - x[i] + 1e-9); yy = y[i] + (y[i + 1] - y[i]) * f
                if by + 150 < yy < by + bh - 240:
                    labels.append((yy, lev)); break
    cr.set_source_rgba(*ISO, 0.62 * alpha); cr.set_line_width(1.5); cr.stroke()
    font(cr, MONO, 15)
    for yy, lev in labels:
        s = str(lev); w = tw(cr, s)
        cr.set_source_rgba(*WATER, 0.92 * alpha); rrect(cr, LX - w / 2 - 6, yy - 11, w + 12, 22, 4); cr.fill()
        cr.set_source_rgba(*ISO, alpha); text(cr, s, LX - w / 2, yy + 5.5)
    cr.restore()
    k = np.unravel_index(np.argmin(p), p.shape)
    return v.px(PX[k], PY[k]), float(p[k])


def low_marker(cr, pos, val, a, box, label=None):
    lx, ly = pos; bx, by, bw, bh = box
    if not (bx + 60 < lx < bx + bw - 60 and by + 120 < ly < by + bh - 60) or a <= 0: return
    font(cr, SANS, 50, True); cr.set_source_rgba(*INK, a); text(cr, 'L', lx - 15, ly + 17)
    font(cr, MONO, 18); s = '%d' % round(val); cr.set_source_rgba(*INK, a); ctext(cr, s, lx, ly + 44)
    if label:
        font(cr, SANS, 15, True); cr.set_source_rgba(*INK2, a); ctext(cr, label, lx, ly + 70, 1.6)


def readout(cr, h, a):
    if a <= 0: return
    x, y, w, hh = 56, H - 246, 500, 190
    cr.set_source_rgba(*BG, 0.88 * a); rrect(cr, x - 14, y - 14, w, hh, 10); cr.fill()
    day, tm = est(h)
    font(cr, SANS, 15, True); cr.set_source_rgba(*INK2, a); text(cr, '%s %d NOVEMBER 1958' % ('MONDAY' if day == 17 else 'TUESDAY', day), x, y + 12, 2.0)
    font(cr, MONO, 54); cr.set_source_rgba(*INK, a); text(cr, tm.replace('.M.', 'M') + ' EST', x - 2, y + 72)
    sp, g = wreck_wind(h)
    font(cr, SANS, 14, True); cr.set_source_rgba(*INK2, a); text(cr, 'WIND IN THE WRECK AREA (REBUILT)', x, y + 108, 1.8)
    font(cr, MONO, 30); cr.set_source_rgba(*INK, a); text(cr, '%2d MPH' % round(sp), x, y + 150)
    font(cr, MONO, 20); cr.set_source_rgba(*INK2, a); text(cr, 'GUSTS %d' % round(g), x + 170, y + 150)


def legend(cr, a):
    lx, ly, lw = W - 56 - 330, H - 118, 330
    cr.set_source_rgba(*BG, 0.88 * a); rrect(cr, lx - 14, ly - 34, lw + 28, 78, 8); cr.fill()
    font(cr, SANS, 13, True); cr.set_source_rgba(*INK2, a); text(cr, 'WIND SPEED, MPH', lx, ly - 12, 1.6)
    for i in range(lw):
        cr.set_source_rgba(*wcol(60 * i / lw), a); cr.rectangle(lx + i, ly, 1.2, 10); cr.fill()
    font(cr, MONO, 13); cr.set_source_rgba(*INK2, a)
    for m in (0, 20, 40, 60):
        s = str(m); text(cr, s, lx + lw * m / 60 - tw(cr, s) / 2, ly + 30)


def view_of(spec_, f):
    names = spec_.split('>')
    if len(names) == 1: return VIEWS[names[0]]
    return lerp_view(VIEWS[names[0]], VIEWS[names[1]], ease(f))


def wx_draw(cr, v, h, layers, t, key=None, box=None, alpha=1.0, extra=None):
    if box:
        v = lerp_view(v, v, 0, box=box); v.s *= box[2] / W
    basemap(cr, v)
    if 'wind' in layers:
        p = particles_for(key or ('wx', id(v)), h, t)
        p.draw(cr, v, alpha)
    pos, val = isobars(cr, v, h, alpha, spacing='spacing' in layers)
    if 'low' in layers:
        low_marker(cr, pos, val, alpha, v.box, label=('REBUILT: %d' % round(val)) if extra and extra.get('lowlabel') else None)
    return v, pos, val


def wx_shot(cr, t, d, kv, gid):
    ground(cr)
    h0 = float(kv.get('h0', 12)); h1 = float(kv.get('h1', h0))
    f = seg(t, 0, d)
    h = h0 + (h1 - h0) * (1 - (1 - f) ** 1.5 if h1 - h0 > 3 else f)
    layers = set(kv.get('layers', 'iso').split(','))
    v = view_of(kv.get('view', 'wide'), f)
    v, pos, val = wx_draw(cr, v, h, layers, t, key=gid, extra=kv)
    if 'track' in layers:
        pts = []
        for hh in np.arange(h0, h + 0.01, 1.0):
            p = blur(at_time(MSL, hh), 2); k = np.unravel_index(np.argmin(p), p.shape); pts.append(v.px(PX[k], PY[k]))
        cr.set_source_rgba(*INK, 0.7); cr.set_line_width(2); cr.set_dash([6, 6])
        for i, (x, y) in enumerate(pts):
            (cr.move_to if i == 0 else cr.line_to)(x, y)
        cr.stroke(); cr.set_dash([])
        for x, y in pts[::3]:
            cr.set_source_rgba(*INK, 0.8); cr.arc(x, y, 4, 0, 2 * math.pi); cr.fill()
        font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, 0.9); text(cr, 'THE STORM CENTRE, HOUR BY HOUR', 56, H - 72, 1.8)
    if 'axis' in layers:
        a = ease(seg(t, 0.6, 1.6))
        x0, y0 = v.ll(-87.3, 41.9); x1, y1 = v.ll(-85.9, 45.5)
        cr.set_source_rgba(*INK, 0.9 * a); cr.set_line_width(5)
        xm, ym = x0 + (x1 - x0) * a, y0 + (y1 - y0) * a
        cr.move_to(x0, y0); cr.line_to(xm, ym); cr.stroke()
        ang = math.atan2(y1 - y0, x1 - x0)
        cr.move_to(xm, ym); cr.line_to(xm - 26 * math.cos(ang - 0.45), ym - 26 * math.sin(ang - 0.45))
        cr.move_to(xm, ym); cr.line_to(xm - 26 * math.cos(ang + 0.45), ym - 26 * math.sin(ang + 0.45)); cr.stroke()
        lab = 'A SOUTHWEST WIND RUNS UP THE LENGTH OF THE LAKE'
        font(cr, SANS, 18, True); w = tw(cr, lab, 1.8)
        cr.set_source_rgba(*BG, 0.85 * a); rrect(cr, W - 96 - w, 120, w + 40, 48, 6); cr.fill()
        cr.set_source_rgba(*INK, a); text(cr, lab, W - 76 - w, 152, 1.8)
    if kv.get('spacing'):
        a = ease(seg(t, 0.5, 1.2))
        lab = 'THE CLOSER THE LINES, THE STRONGER THE WIND'
        font(cr, SANS, 18, True); w = tw(cr, lab, 1.8)
        cr.set_source_rgba(*BG, 0.85 * a); rrect(cr, W / 2 - w / 2 - 20, H - 150, w + 40, 48, 6); cr.fill()
        cr.set_source_rgba(*INK, a); text(cr, lab, W / 2 - w / 2, H - 118, 1.8)
    if kv.get('lowlabel'):
        a = ease(seg(t, 0.4, 1.0)); lx, ly = pos
        font(cr, SANS, 17, True); cr.set_source_rgba(*INK2, a)
        text(cr, 'THE 1958 MAP: 976', lx + 60, ly - 30, 1.6); cr.set_source_rgba(*INK, a); text(cr, 'REBUILT: %d' % round(val), lx + 60, ly - 4, 1.6)
    if 'wreck' in layers:
        wreck_ring(cr, v, ease(seg(h, 27.0, 28.0)) if h1 > h0 + 2 else 1.0, t)
    if 'readout' in layers:
        readout(cr, h, ease(seg(t, 0.2, 0.8)))
    if 'wind' in layers: legend(cr, ease(seg(t, 0.2, 0.8)))
    if kv.get('wipe') == 'dwm':
        p = ease(seg(t, 0.3, 2.0)); xw = p * W
        if xw < W:
            vv = DOC_VIEW['dwm']['lakes']
            cr.save(); cr.rectangle(xw, 0, W - xw, H); cr.clip(); draw_doc(cr, 'dwm', *vv); cr.restore()
            cr.set_source_rgba(*INK, 0.9); cr.set_line_width(2); cr.move_to(xw, 0); cr.line_to(xw, H); cr.stroke()
            if 220 < xw < W - 220:
                font(cr, SANS, 14, True); cr.set_source_rgba(*INK, 0.95); text(cr, 'REBUILT FROM THE RECORDS', xw - 18 - tw(cr, 'REBUILT FROM THE RECORDS', 1.8), H / 2, 1.8)
                cr.set_source_rgba(*hexc('#21262B'), 0.95); text(cr, 'THE 1958 MAP', xw + 18, H / 2, 1.8)
    tag(cr, 'DATA', 'ERA5 REANALYSIS, HOURLY  ·  COPERNICUS / ECMWF  ·  REDRAWN BY GREAT LAKES FILES', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- maps and the route
def arrow(cr, x0, y0, x1, y1, w=3, head=18, col=INK, a=1.0):
    cr.set_source_rgba(*col, a); cr.set_line_width(w); cr.move_to(x0, y0); cr.line_to(x1, y1); cr.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    cr.move_to(x1, y1); cr.line_to(x1 - head * math.cos(ang - 0.42), y1 - head * math.sin(ang - 0.42))
    cr.line_to(x1 - head * math.cos(ang + 0.42), y1 - head * math.sin(ang + 0.42)); cr.close_path(); cr.fill()


def path(cr, v, pts, f, col=INK, w=3.5, dash=None, a=1.0):
    xy = [v.ll(*p) for p in pts]
    L = [0]
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]): L.append(L[-1] + math.hypot(x1 - x0, y1 - y0))
    tot = L[-1] * f
    cr.set_source_rgba(*col, a); cr.set_line_width(w); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    if dash: cr.set_dash(dash)
    cr.move_to(*xy[0]); end = xy[0]
    for i in range(1, len(xy)):
        if L[i] <= tot: cr.line_to(*xy[i]); end = xy[i]
        else:
            g = (tot - L[i - 1]) / max(L[i] - L[i - 1], 1e-6); end = (xy[i - 1][0] + (xy[i][0] - xy[i - 1][0]) * g, xy[i - 1][1] + (xy[i][1] - xy[i - 1][1]) * g)
            cr.line_to(*end); break
    cr.stroke(); cr.set_dash([])
    return end


ROUTES = {
    'home': [(-87.33, 41.70), (-87.62, 42.6), (-87.55, 43.6), (-87.25, 44.6), (-86.6, 45.35), (-85.6, 45.85), (-84.72, 45.83), (-84.2, 45.62), (-83.82, 45.45)],
    'stone': [(-83.80, 45.42), (-84.2, 45.62), (-84.72, 45.83), (-85.6, 45.85), (-86.6, 45.35), (-87.25, 44.6), (-87.55, 43.6), (-87.62, 42.6), (-87.40, 41.70)],
    'stone_erie': [(-83.80, 45.42), (-83.2, 44.6), (-82.45, 43.6), (-82.45, 42.9), (-83.1, 42.25), (-82.6, 41.75), (-81.69, 41.55)],
    'maiden': [(-83.80, 45.42), (-84.2, 45.62), (-84.72, 45.83), (-85.6, 45.85), (-86.6, 45.35), (-87.25, 44.6), (-87.55, 43.6), (-87.62, 42.6), (-87.42, 41.68)],
}
VOYAGE = [(-87.33, 41.70), (-87.65, 42.4), (-87.70, 42.95), (-87.60, 43.70), (-87.48, 44.15), (-87.30, 44.55), (-87.10, 44.85), (-86.90, 45.12)]
CROSSING = [(-86.90, 45.12), WRECK]
ONWARD = [WRECK, (-85.562, 45.903)]


def map_shot(cr, t, d, kv):
    ground(cr)
    vs = kv.get('view', 'lakes'); f = seg(t, 0, d)
    v = view_of(vs, f) if '>' in vs else VIEWS[vs]
    basemap(cr, v)
    a = ease(seg(t, 0.4, 1.2))
    r = kv.get('route')
    if r == 'home':
        path(cr, v, ROUTES['home'], ease(seg(t, 0.5, d - 0.8)), RED, 4)
        place(cr, v, 'GARY', a); place(cr, v, 'ROGERS CITY', ease(seg(t, d - 1.2, d - 0.4)))
    elif r == 'stone':
        path(cr, v, ROUTES['stone'], ease(seg(t, 0.4, d * 0.7)), INK, 3.5, a=0.9)
        path(cr, v, ROUTES['stone_erie'], ease(seg(t, 0.8, d * 0.8)), INK, 3.5, a=0.9)
        place(cr, v, 'CALCITE', a); place(cr, v, 'STRAITS OF MACKINAC', a, 15, dy=-14)
        place(cr, v, 'GARY', ease(seg(t, d * 0.6, d * 0.7))); place(cr, v, 'CLEVELAND', ease(seg(t, d * 0.7, d * 0.8)))
    elif r == 'maiden':
        path(cr, v, ROUTES['maiden'], ease(seg(t, 0.4, d - 0.8)), RED, 4)
        place(cr, v, 'CALCITE', a); place(cr, v, 'BUFFINGTON', ease(seg(t, d - 1.2, d - 0.5)))
        lab = 'MAIDEN TRIP  ·  JULY 1927'; font(cr, SANS, 20, True); w = tw(cr, lab, 2)
        cr.set_source_rgba(*BG, 0.85 * a); rrect(cr, 56, H - 150, w + 36, 50, 6); cr.fill(); cr.set_source_rgba(*INK, a); text(cr, lab, 74, H - 117, 2)
    for nm in (kv.get('marks') or '').split(','):
        nm = nm.strip()
        if nm in PLACE:
            off = {'CALCITE': (12, 30), 'BUFFINGTON': (-170, -10), 'CHARLEVOIX': (12, 28)}.get(nm, (12, -10))
            place(cr, v, nm, a, 19 if v.s > 3 else 17, dx=off[0], dy=off[1])
    if kv.get('ring'):
        wreck_ring(cr, v, a, t)
        for nm in ('GULL ISLAND', 'HIGH ISLAND', 'BEAVER ISLAND'):
            place(cr, v, nm, ease(seg(t, 0.8, 1.6)) * 0.9, 15, dot=False, dx=-30, dy=-24)
    if kv.get('sartori'):
        sx, sy = v.ll(-86.25, 45.60)
        b = ease(seg(t, 0.8, 2.2))
        cr.set_source_rgba(*INK, b); cr.arc(sx, sy, 7, 0, 2 * math.pi); cr.fill()
        wx_, wy_ = v.ll(*WRECK); arrow(cr, sx, sy, sx + (wx_ - sx) * 0.75 * b + 1, sy + (wy_ - sy) * 0.75 * b, 3, 16, INK, b)
        font(cr, SANS, 16, True); cr.set_source_rgba(*INK, b); text(cr, 'CHRISTIAN SARTORI (APPROXIMATE)', sx - 150, sy + 40, 1.6)
    if kv.get('charlevoix'):
        place(cr, v, 'CHARLEVOIX', a); wreck_ring(cr, v, a, t, label=False)
        cx_, cy_ = v.ll(*PLACE['CHARLEVOIX']); wx_, wy_ = v.ll(*WRECK)
        cr.set_source_rgba(*INK2, 0.8 * a); cr.set_dash([8, 8]); cr.set_line_width(2); cr.move_to(cx_, cy_); cr.line_to(wx_, wy_); cr.stroke(); cr.set_dash([])
    if kv.get('note'):
        font(cr, SANS, 20, True); s = kv['note']; w = tw(cr, s, 2)
        cr.set_source_rgba(*BG, 0.85 * a); rrect(cr, 56, H - 150, w + 36, 50, 6); cr.fill(); cr.set_source_rgba(*INK, a); text(cr, s, 74, H - 117, 2)
    if kv.get('glow'):
        x, y = v.ll(*PLACE['ROGERS CITY']); g = cairo.RadialGradient(x, y, 0, x, y, 160)
        g.add_color_stop_rgba(0, *INK, 0.18 * a); g.add_color_stop_rgba(1, *INK, 0); cr.set_source(g); cr.paint()
    tag(cr, 'DATA', 'COASTLINE: GSHHS  ·  DRAWN BY GREAT LAKES FILES', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def route_shot(cr, t, d, kv):
    ground(cr)
    up = int(kv.get('upto', 2))
    v = VIEWS['michigan'] if up < 3 else lerp_view(VIEWS['michigan'], VIEWS['north'], ease(seg(t, 0, d)) if up == 3 else 1.0)
    basemap(cr, v)
    a = ease(seg(t, 0.3, 1.0))
    place(cr, v, 'GARY', a)
    if up == 0:
        x, y = v.ll(*VOYAGE[0]); pul = 0.5 + 0.5 * math.sin(t * 4)
        cr.set_source_rgba(*RED, 0.9); cr.arc(x, y, 8 + 4 * pul, 0, 2 * math.pi); cr.fill()
        path(cr, v, VOYAGE[:3], ease(seg(t, 0.8, d)) * 0.5, RED, 4)
        lab = '17 NOVEMBER, ABOUT 10 P.M.  ·  SAILS NORTH, IN BALLAST'
    else:
        f1 = 1.0 if up > 2 else ease(seg(t, 0.4, d - 0.6))
        path(cr, v, VOYAGE, f1, RED, 4)
        lab = 'UP THE WISCONSIN SHORE, 5 TO 12 MILES OFF'
        if up >= 3:
            place(cr, v, 'CANA ISLAND', a, 15, dx=-170, dy=10)
            f2 = ease(seg(t, 0.6, d - 0.6)) if up == 3 else 1.0
            path(cr, v, CROSSING, f2, RED, 4)
            path(cr, v, ONWARD, f2, RED, 2, dash=[6, 8], a=0.6)
            place(cr, v, 'LANSING SHOAL', ease(seg(t, 1.0, 1.8)) * 0.8, 15, dot=False, dx=10, dy=-10)
            lab = 'EARLY AFTERNOON: A NEW COURSE, 046 DEGREES, TOWARD LANSING SHOAL'
        if up >= 4 or kv.get('wind'):
            lab = 'THE WIND AND THE SEA FROM BEHIND HER'
            b = ease(seg(t, 0.4, 1.2))
            for (lo, la) in [(-87.0, 44.9), (-86.6, 45.1), (-86.3, 45.3), (-86.9, 45.4), (-86.5, 44.7)]:
                x0, y0 = v.ll(lo, la); dx, dy = 70, -70
                arrow(cr, x0, y0, x0 + dx * b, y0 + dy * b, 3, 16, wcol(45), 0.9 * b)
            wreck_ring(cr, v, 0.6, t, label=False)
    font(cr, SANS, 20, True); w = tw(cr, lab, 2)
    cr.set_source_rgba(*BG, 0.85 * a); rrect(cr, 56, H - 150, w + 36, 50, 6); cr.fill(); cr.set_source_rgba(*INK, a); text(cr, lab, 74, H - 117, 2)
    tag(cr, 'DATA', 'HER ROUTE AS GIVEN IN THE COAST GUARD RECORD (1959)  ·  APPROXIMATE', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def search_shot(cr, t, d, kv):
    ground(cr)
    st = int(kv.get('stage', 1)); v = VIEWS['gull']
    v = View(-85.55, 45.45, 5.2)
    basemap(cr, v)
    a = ease(seg(t, 0.3, 1.0))
    place(cr, v, 'CHARLEVOIX', a); place(cr, v, 'GULL ISLAND', a * 0.9, 15, dot=False, dx=-40, dy=-20)
    place(cr, v, 'HIGH ISLAND', a * 0.9, 15, dot=False, dx=-20, dy=-24); place(cr, v, 'BEAVER ISLAND', a * 0.9, 15, dot=False, dx=-10, dy=34)
    wreck_ring(cr, v, a, t, label=False)
    sundew = [PLACE['CHARLEVOIX'], (-85.55, 45.42), (-85.85, 45.52), WRECK]
    f = ease(seg(t, 0.5, d - 0.5)) if st == 1 else 1.0
    end = path(cr, v, sundew, f, INK, 3.5)
    cr.set_source_rgba(*INK, 1); cr.arc(end[0], end[1], 7, 0, 2 * math.pi); cr.fill()
    font(cr, SANS, 16, True); cr.set_source_rgba(*INK, a); text(cr, 'SUNDEW', end[0] + 14, end[1] + 26, 1.8)
    # the plane's flares (Coast Guard, from Traverse City)
    rng = np.random.default_rng(7)
    for k in range(14):
        lo, la = WRECK[0] + rng.uniform(-0.22, 0.25), WRECK[1] + rng.uniform(-0.14, 0.16)
        x, y = v.ll(lo, la); ph = (t * 0.7 + k * 0.37) % 1.0
        cr.set_source_rgba(1, 0.97, 0.85, 0.35 * a * (1 - ph)); cr.arc(x, y, 10 + 30 * ph, 0, 2 * math.pi); cr.fill()
    if st >= 2:
        b = ease(seg(t, 0.3, 1.2))
        cr.set_source_rgba(*INK2, 0.7 * b); cr.set_line_width(1.5); cr.set_dash([4, 6])
        x0, y0 = v.ll(WRECK[0] - 0.20, WRECK[1] - 0.10)
        for k in range(6):
            yy = y0 - k * 22 * v.s / 5.2
            cr.move_to(x0, yy); cr.line_to(x0 + 260 * v.s / 5.2, yy)
        cr.stroke(); cr.set_dash([])
        sx, sy = v.ll(-86.18, 45.62); cr.set_source_rgba(*INK, b); cr.arc(sx, sy, 6, 0, 2 * math.pi); cr.fill()
        font(cr, SANS, 15, True); text(cr, 'CHRISTIAN SARTORI', sx - 170, sy - 14, 1.6)
    if st >= 3:
        b = ease(seg(t, 0.6, 1.6)); x, y = v.ll(*RAFT)
        cr.set_source_rgba(1, 0.62, 0.2, b); cr.arc(x, y, 9, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgba(1, 0.62, 0.2, 0.3 * b); cr.arc(x, y, 26, 0, 2 * math.pi); cr.fill()
        font(cr, SANS, 17, True); cr.set_source_rgba(*INK, b); text(cr, 'THE RAFT, FOUND 8:25 A.M.', x + 20, y - 16, 1.8)
        font(cr, SANS, 14); cr.set_source_rgba(*INK2, b); text(cr, 'OFF HIGH ISLAND  ·  APPROXIMATE', x + 20, y + 6, 1.6)
    lab = {1: 'THE NIGHT SEARCH  ·  CUTTER SUNDEW, AND A PLANE DROPPING FLARES',
           2: 'SEARCHING THROUGH THE NIGHT', 3: '19 NOVEMBER, 8:37 A.M.  ·  TWO MEN TAKEN ABOARD'}[st]
    font(cr, SANS, 20, True); w = tw(cr, lab, 2)
    cr.set_source_rgba(*BG, 0.85 * a); rrect(cr, 56, H - 150, w + 36, 50, 6); cr.fill(); cr.set_source_rgba(*INK, a); text(cr, lab, 74, H - 117, 2)
    tag(cr, 'DATA', 'POSITIONS AND TIMES FROM THE COAST GUARD RECORD  ·  ALL APPROXIMATE', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- the ship, drawn from her register
L_FT, B_FT = 638.0, 65.0


def hull_path(cr, x0, y0, L, D, bend=0.0, cut=None, part='all'):
    """Profile of a laker: x0,y0 = stern at the deck line; L = length in px; D = hull depth in px.
    bend: vertical bend of the hull (px at mid, + = middle up = hogging)."""
    pts_top, pts_bot = [], []
    N = 60
    for k in range(N + 1):
        u = k / N; x = x0 + L * u
        dy = -bend * math.sin(math.pi * u)
        top = y0 + dy; bot = y0 + D + dy
        if u > 0.97: bot -= (u - 0.97) / 0.03 * D * 0.55        # the raked bow
        if u < 0.02: bot -= (0.02 - u) / 0.02 * D * 0.25        # the counter stern
        pts_top.append((x, top)); pts_bot.append((x, bot))
    if part == 'stern': rng = range(0, N // 2 + 1)
    elif part == 'bow': rng = range(N // 2, N + 1)
    else: rng = range(0, N + 1)
    idx = list(rng)
    cr.move_to(*pts_top[idx[0]])
    for k in idx[1:]: cr.line_to(*pts_top[k])
    for k in reversed(idx): cr.line_to(*pts_bot[k])
    cr.close_path()
    return pts_top, pts_bot


def ship_profile(cr, x0, y0, L, alpha=1.0, bend=0.0, boom=True, part='all', fill=LAND):
    D = L * 33 / L_FT * 1.0
    pts_top, _ = hull_path(cr, x0, y0, L, D, bend, part=part)
    cr.set_source_rgba(*fill, alpha); cr.fill_preserve(); cr.set_source_rgba(*INK, 0.9 * alpha); cr.set_line_width(2); cr.stroke()
    def deck(u):
        k = int(u * 60); return pts_top[min(60, max(0, k))]
    if part in ('all', 'bow'):
        bx, by = deck(0.93); yy = by
        for i, (w, hh) in enumerate([(0.075, 0.022), (0.062, 0.020), (0.04, 0.018)]):
            ww = L * w; hpx = L * hh
            cr.rectangle(bx - ww * 0.55, yy - hpx, ww, hpx); yy -= hpx
        cr.set_source_rgba(*INK, 0.9 * alpha); cr.fill()
        cr.set_source_rgba(*BG, 0.9 * alpha)
        for k in range(5):
            cr.rectangle(bx - L * 0.02 + k * L * 0.009, yy + L * 0.004, L * 0.005, L * 0.007)
        cr.fill()
    if part in ('all', 'stern'):
        sx, sy = deck(0.06)
        cr.rectangle(sx - L * 0.04, sy - L * 0.03, L * 0.08, L * 0.03); cr.set_source_rgba(*INK, 0.9 * alpha); cr.fill()
        cr.rectangle(sx - L * 0.008, sy - L * 0.03 - L * 0.035, L * 0.018, L * 0.035); cr.set_source_rgba(*INK2, alpha); cr.fill()
    cr.set_source_rgba(*INK2, 0.7 * alpha); cr.set_line_width(1.2)
    lo, hi = (0.13, 0.86) if part == 'all' else ((0.13, 0.5) if part == 'stern' else (0.5, 0.86))
    for k in range(18):
        u = 0.13 + k * (0.86 - 0.13) / 17
        if lo <= u <= hi:
            x, y = deck(u); cr.move_to(x - L * 0.012, y); cr.line_to(x + L * 0.012, y); cr.stroke()
    if boom and part == 'all':
        x1, y1 = deck(0.88); x2, y2 = deck(0.25)
        cr.set_source_rgba(*INK, 0.85 * alpha); cr.set_line_width(3); cr.move_to(x1, y1 - 6); cr.line_to(x2, y2 - 6); cr.stroke()


def dims(cr, x0, y, L, a):
    cr.set_source_rgba(*INK2, a); cr.set_line_width(1.5)
    cr.move_to(x0, y); cr.line_to(x0 + L, y); cr.stroke()
    for x in (x0, x0 + L): cr.move_to(x, y - 10); cr.line_to(x, y + 10); cr.stroke()


def hull_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.035)
    mode = kv.get('mode', 'profile')
    L = 1480; x0 = (W - L) / 2; y0 = 520
    a = ease(seg(t, 0.2, 0.9))
    tagline = 'DRAWN BY GREAT LAKES FILES FROM HER REGISTERED DIMENSIONS AND 1927 PHOTOGRAPHS  ·  NOT TO EXACT SCALE'
    if mode == 'profile':
        ship_profile(cr, x0, y0, L, a)
        dims(cr, x0, y0 + 110, L, ease(seg(t, 0.8, 1.4)))
        font(cr, MONO, 34); cr.set_source_rgba(*INK, ease(seg(t, 0.9, 1.5))); ctext(cr, 'ABOUT 640 FEET', W / 2, y0 + 170)
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, ease(seg(t, 1.3, 1.9)))
        ctext(cr, '638 FT OVERALL (MARINE REVIEW, 1927)  ·  623 FT REGISTERED (COAST GUARD FILE)  ·  65 FT WIDE', W / 2, y0 + 215, 1.6)
    elif mode in ('unloader', 'unloader2'):
        if mode == 'unloader':
            cx, cy = W / 2, H / 2 + 40
            cr.save(); cr.translate(cx, cy)
            Lp, Bp = 1300, 1300 * B_FT / L_FT
            cr.rectangle(-Lp / 2, -Bp / 2, Lp, Bp); cr.set_source_rgba(*LAND, 1); cr.fill_preserve(); cr.set_source_rgba(*INK, 0.9); cr.set_line_width(2); cr.stroke()
            cr.move_to(Lp / 2, -Bp / 2); cr.line_to(Lp / 2 + 70, 0); cr.line_to(Lp / 2, Bp / 2); cr.close_path(); cr.set_source_rgba(*LAND, 1); cr.fill_preserve(); cr.set_source_rgba(*INK, 0.9); cr.stroke()
            ang = -math.radians(70) * ease(seg(t, 0.8, 2.6))
            px_, py_ = Lp / 2 - 140, 0
            cr.save(); cr.translate(px_, py_); cr.rotate(math.pi + ang)
            cr.rectangle(0, -9, 560, 18); cr.set_source_rgba(*INK, 0.95); cr.fill(); cr.restore()
            cr.rectangle(-W, Bp / 2 + 330, 2 * W, 400); cr.set_source_rgba(*DIM, 1); cr.fill()
            cr.restore()
            font(cr, SANS, 20, True); cr.set_source_rgba(*INK, a); ctext(cr, 'SEEN FROM ABOVE: THE BOOM SWINGS OUT OVER THE DOCK', W / 2, 190, 2)
        else:
            ship_profile(cr, x0, y0, L, a, boom=True)
            b = ease(seg(t, 0.6, 1.4))
            cr.set_source_rgba(*wcol(30), 0.9 * b); cr.set_line_width(4)
            yb = y0 + 66
            ph = (t * 120) % 60
            for k in range(-1, 24):
                xx = x0 + L * 0.12 + k * 60 + ph
                if x0 + L * 0.12 < xx < x0 + L * 0.85:
                    cr.move_to(xx, yb); cr.line_to(xx + 30, yb); cr.stroke()
            font(cr, SANS, 18, True); cr.set_source_rgba(*INK, b)
            ctext(cr, 'BELTS UNDER THE HOLDS CARRY THE STONE TO THE BOOM, WHICH POURS IT ASHORE', W / 2, y0 + 190, 1.6)
    elif mode in ('marks1', 'marks2'):
        ship_profile(cr, x0, y0, L, a)
        D = L * 33 / L_FT
        b = ease(seg(t, 0.6, 1.4))
        cr.set_source_rgba(*RED, b); cr.set_line_width(2)
        for k in range(9):
            xx = x0 + L * (0.44 + k * 0.014); cr.move_to(xx, y0 + D - 2); cr.line_to(xx + 6, y0 + D - 16 - (k % 3) * 6); cr.stroke()
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK, b)
        ctext(cr, 'HAIRLINE CRACKS IN HER BOTTOM, NEAR THE MIDDLE  ·  DRYDOCK, CHICAGO, MAY 1957', W / 2, y0 + D + 70, 1.6)
        if mode == 'marks2':
            c = ease(seg(t, 1.2, 2.0))
            font(cr, SANS, 18, True); cr.set_source_rgba(*INK, c)
            ctext(cr, 'TWO GROUNDINGS IN 1958: ONE IN THE SPRING, ONE IN NOVEMBER', W / 2, y0 + D + 115, 1.6)
        tagline = 'THE COAST GUARD RECORD (COMMANDANT\'S ACTION, 7 JULY 1959)  ·  DRAWING NOT TO SCALE'
    elif mode in ('ballast', 'ballast2'):
        wl = y0 + 60
        D = L * 33 / L_FT
        f = ease(seg(t, 0.8, d - 0.8)) if mode == 'ballast' else 1.0
        sink = D * (0.18 + 0.32 * f)
        ship_profile(cr, x0, wl - D + sink, L, a, boom=True)
        for k in range(4):
            u0 = 0.14 + k * 0.18; tx = x0 + L * u0; tw_ = L * 0.16; ty = wl - D + sink + D * 0.62
            fill = (0.2 + 0.8 * f) * D * 0.36
            cr.rectangle(tx, ty + D * 0.36 - fill, tw_, fill); cr.set_source_rgba(*wcol(30), 0.55 * a); cr.fill()
        cr.set_source_rgba(*wcol(25), 0.7); cr.set_line_width(2); cr.move_to(0, wl); cr.line_to(W, wl); cr.stroke()
        cr.rectangle(0, wl, W, H - wl); cr.set_source_rgba(*WATER, 0.55); cr.fill()
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK, a)
        msg = 'EMPTY, SHE RIDES HIGH; LAKE WATER IN HER BALLAST TANKS SETTLES HER' if mode == 'ballast' else \
              'THE MORNING OF 18 NOVEMBER: BALLAST TANKS FILLED "TO THE MAXIMUM PRACTICAL CONDITION" (COAST GUARD RECORD)'
        ctext(cr, msg, W / 2, 230, 1.6)
    elif mode in ('hog', 'sag'):
        wl = y0 + 30
        sgn = 1 if mode == 'hog' else -1
        f = ease(seg(t, 0.6, 1.8)); bend = sgn * 70 * f
        xs = np.linspace(0, W, 200)
        wave = wl + 60 * np.cos(2 * math.pi * (xs - W / 2) / (L * 1.0)) * (-sgn)
        cr.move_to(0, H)
        for x, y in zip(xs, wave): cr.line_to(x, y)
        cr.line_to(W, H); cr.close_path(); cr.set_source_rgba(*WATER, 0.9); cr.fill()
        for x, y in zip(xs, wave): (cr.move_to if x == 0 else cr.line_to)(x, y)
        cr.set_source_rgba(*wcol(30), 0.9); cr.set_line_width(2.5); cr.stroke()
        ship_profile(cr, x0, y0 - 120, L, a, bend=bend, boom=False)
        font(cr, SANS, 60, True); cr.set_source_rgba(*INK, a); ctext(cr, 'HOGGING' if mode == 'hog' else 'SAGGING', W / 2, 180, 6)
        font(cr, SANS, 20, True); cr.set_source_rgba(*INK2, a)
        ctext(cr, 'A CREST UNDER HER MIDDLE, HER ENDS OVER THE TROUGHS: THE MIDDLE IS PUSHED UP' if mode == 'hog'
              else 'CRESTS UNDER HER ENDS, HER MIDDLE UNSUPPORTED: THE MIDDLE HANGS', W / 2, 235, 1.6)
        tagline = 'DIAGRAM  ·  THE BEND IS EXAGGERATED SO IT CAN BE SEEN'
    elif mode in ('break', 'sink'):
        wl = y0 + 40
        cr.rectangle(0, wl, W, H - wl); cr.set_source_rgba(*WATER, 0.9); cr.fill()
        cr.set_source_rgba(*wcol(25), 0.7); cr.set_line_width(2); cr.move_to(0, wl); cr.line_to(W, wl); cr.stroke()
        f = ease(seg(t, 0.8, d * 0.55)) if mode == 'break' else 1.0
        g = ease(seg(t, 0.6, d - 0.6)) if mode == 'sink' else 0.0
        gap = 90 * f
        cr.save(); cr.translate(-gap / 2, 40 * g); cr.rotate(-0.06 * f)
        ship_profile(cr, x0, y0 - 40, L, a * (1 - 0.6 * g), bend=20 * f, boom=False, part='stern'); cr.restore()
        cr.save(); cr.translate(gap / 2, 90 * g); cr.rotate(0.06 * f + 0.25 * g)
        ship_profile(cr, x0, y0 - 40, L, a * (1 - 0.7 * g), bend=20 * f, boom=False, part='bow'); cr.restore()
        font(cr, SANS, 20, True); cr.set_source_rgba(*INK, a)
        if mode == 'break':
            ctext(cr, 'NEAR HATCH NO. 10, AMIDSHIPS, SHE HEAVED UP AND BROKE IN TWO', W / 2, 200, 1.6)
            font(cr, MONO, 24); cr.set_source_rgba(*INK2, ease(seg(t, d * 0.55, d * 0.7)))
            ctext(cr, 'TWO HALVES, EACH ABOUT 300 FEET', W / 2, H - 200)
        else:
            ctext(cr, 'THE BOW ROLLED OVER AND SANK; THE STERN WENT DOWN AFTER IT', W / 2, 200, 1.6)
        tagline = 'DIAGRAM FROM THE COAST GUARD RECORD AND THE SURVIVORS\' ACCOUNT  ·  NOT TO SCALE'
    tag(cr, 'DIAGRAM', tagline, ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def wreck_shot(cr, t, d, kv):
    ground(cr); mode = kv.get('mode', 'two')
    bed = 760
    cr.rectangle(0, bed, W, H - bed); cr.set_source_rgba(*DIM, 1); cr.fill()
    cr.set_source_rgba(*INK2, 0.5); cr.set_line_width(1.5); cr.move_to(0, bed); cr.line_to(W, bed); cr.stroke()
    a = ease(seg(t, 0.3, 1.0)); L = 1300; x0 = (W - L) / 2
    if mode == 'question':
        for k, (lab, gap) in enumerate((('ONE PIECE?', 0), ('TWO PIECES?', 80))):
            yy = 330 + k * 300
            cr.save(); cr.translate(0, yy - 520)
            if gap == 0: ship_profile(cr, x0 + 80, 470, L * 0.75, a, boom=False)
            else:
                cr.save(); cr.translate(-gap / 2, 0); ship_profile(cr, x0 + 80, 470, L * 0.75, a, boom=False, part='stern'); cr.restore()
                cr.save(); cr.translate(gap / 2, 0); ship_profile(cr, x0 + 80, 470, L * 0.75, a, boom=False, part='bow'); cr.restore()
            cr.restore()
            font(cr, SANS, 30, True); cr.set_source_rgba(*INK, ease(seg(t, 0.8 + k * 0.6, 1.4 + k * 0.6))); text(cr, lab, 90, yy - 60, 3)
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, ease(seg(t, 1.8, 2.4)))
        text(cr, 'THE OWNERS, 1959: ONE PIECE.   THE TWO SURVIVORS: TWO.', 90, H - 90, 1.6)
        tag(cr, 'DIAGRAM', 'THE QUESTION THIS FILM ANSWERS FROM THE RECORD', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if mode == 'depth':
        cr.set_source_rgba(*wcol(25), 0.8); cr.set_line_width(2); cr.move_to(0, 150); cr.line_to(W, 150); cr.stroke()
        f = ease(seg(t, 0.5, 2.0))
        for k in range(6):
            r = (t * 220 + k * 120) % 700
            cr.set_source_rgba(*INK, 0.25 * a * (1 - r / 700)); cr.set_line_width(2); cr.arc(W / 2, 150, r, 0.2 * math.pi, 0.8 * math.pi); cr.stroke()
        ship_profile(cr, x0 + 150, bed - 70, L * 0.75, a * f, boom=False)
        dims_x = 200; cr.set_source_rgba(*INK2, a); cr.set_line_width(2); cr.move_to(dims_x, 150); cr.line_to(dims_x, bed); cr.stroke()
        font(cr, MONO, 40); cr.set_source_rgba(*INK, a); text(cr, 'ABOUT 360 FEET', dims_x + 30, (150 + bed) / 2)
        font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, a); text(cr, 'ALSO GIVEN AS 330 OR 375 FT', dims_x + 30, (150 + bed) / 2 + 36, 1.6)
        tag(cr, 'DIAGRAM', 'DEPTH: NOAA MARINERS WEATHER LOG (2004); 1959 SONAR AS REPORTED BY SCHUMACHER (2008)', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if mode == 'why':
        rows = ['TWO PIECES ON THE BOTTOM', 'A HULL THAT FAILED IN SEAS SHE SHOULD HAVE HANDLED', 'POINTS BACK AT THE SHIP HERSELF']
        for k, s in enumerate(rows):
            b = ease(seg(t, 0.5 + k * 0.9, 1.1 + k * 0.9)); y = 330 + k * 150
            font(cr, SANS, 36, True); cr.set_source_rgba(*(RED if k == 2 else INK), b); ctext(cr, s, W / 2, y, 3)
            if k < 2:
                cr.set_source_rgba(*INK2, b); cr.set_line_width(2); cr.move_to(W / 2, y + 30); cr.line_to(W / 2, y + 90); cr.stroke()
        tag(cr, 'DIAGRAM', 'WHY "ONE PIECE OR TWO" MATTERED', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    gap = 110
    y_ = bed - 72
    cr.save(); cr.translate(-gap / 2, 0); ship_profile(cr, x0, y_, L, a, boom=False, part='stern'); cr.restore()
    cr.save(); cr.translate(gap / 2, 0); ship_profile(cr, x0, y_, L, a, boom=False, part='bow'); cr.restore()
    cr.rectangle(0, bed + 8, W, H - bed); cr.set_source_rgba(*DIM, 1); cr.fill()
    b = ease(seg(t, 1.0, 1.8))
    mx = x0 + L / 2
    cr.set_source_rgba(*INK, b); cr.set_line_width(2)
    cr.move_to(mx - gap / 2, y_ - 60); cr.line_to(mx + gap / 2, y_ - 60); cr.stroke()
    font(cr, MONO, 24); ctext(cr, 'ABOUT 100 FT', mx, y_ - 80)
    font(cr, SANS, 15, True); cr.set_source_rgba(*INK2, b); ctext(cr, '90 FT (SCHUMACHER) OR 120 FT (MAYS)', mx, y_ - 118, 1.4)
    font(cr, SANS, 20, True); cr.set_source_rgba(*INK, a)
    text(cr, 'STERN', x0 + 40, bed + 60, 3); text(cr, 'BOW', x0 + L - 120, bed + 60, 3)
    if mode == 'joined':
        c = ease(seg(t, 0.6, 1.6))
        cr.set_source_rgba(*RED, 0.8 * c); cr.set_line_width(3); cr.set_dash([8, 8])
        cr.move_to(mx - gap / 2 - 10, bed + 30); cr.curve_to(mx - 20, bed + 70, mx + 20, bed + 70, mx + gap / 2 + 10, bed + 30); cr.stroke(); cr.set_dash([])
        font(cr, SANS, 20, True); cr.set_source_rgba(*INK, c); ctext(cr, 'STILL JOINED, UNDER THE MUD?  ·  A MINORITY VIEW (SCHUMACHER, 2008)', W / 2, bed + 120, 1.6)
    tag(cr, 'DIAGRAM', 'FROM THE 1997 SURVEY AS DESCRIBED BY SCHUMACHER (2008) AND MAYS (2003)  ·  NOT TO SCALE', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


# ---------------------------------------------------------------- cards, quotes, counts
def card_text(cr, kv, t, top=None):
    a = ease(seg(t, 0.2, 0.9))
    big, sub, src = kv.get('big'), kv.get('sub'), kv.get('src')
    y = top or (H / 2 - 40 if sub else H / 2 + 20)
    if big:
        size = 84 if len(big) < 18 else 60 if len(big) < 34 else 46
        font(cr, SANS, size, True); lines = wrap(cr, big, W - 360, 2)
        y -= (len(lines) - 1) * size * 0.6
        for ln in lines:
            cr.set_source_rgba(*INK, a); ctext(cr, ln, W / 2, y, 2); y += size * 1.18
    if sub:
        b = ease(seg(t, 0.6, 1.3)); font(cr, SANS, 24, True); y += 20
        for ln in wrap(cr, sub, W - 400, 1.8):
            cr.set_source_rgba(*INK2, b); ctext(cr, ln, W / 2, y, 1.8); y += 38
    if src:
        c = ease(seg(t, 0.9, 1.6)); font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, 0.85 * c); ctext(cr, src, W / 2, H - 110, 1.6)
        cr.set_source_rgba(*RED, c); cr.rectangle(W / 2 - 32, H - 150, 64, 3); cr.fill()


_LUM = {}


def bg_layer(cr, t, d, spec_, dim=0.64):
    """A darkened picture behind a card or quote. Returns its label (kind, line) for the small top-right tag."""
    kind, _, name = spec_.partition(':')
    if kind == 'flow':
        path_ = os.path.join(V13, 'images', '%03d.jpg' % int(name)); lab = ('ILLUSTRATION', 'BACKGROUND: MADE WITH AI')
    elif kind == 'doc':
        path_ = DOCS[name]; lab = ('DOCUMENT', 'BACKGROUND: THE 1958 WEATHER MAP')
    else:
        path_ = os.path.join(V13, 'footage', 'photos', name + '.jpg'); lab = ('ARCHIVE', 'BACKGROUND: REAL PHOTO')
    if not os.path.exists(path_):
        ground(cr); return None
    im = pil(path_)
    lum = _LUM.setdefault(path_, float(np.asarray(im.convert('L').resize((64, 36))).mean()))
    if lum > 95: dim = min(0.86, dim + 0.10)
    kenburns(cr, im, t, d, 1.02, 1.08, 0.5, 0.5)
    cr.set_source_rgba(*BG, dim); cr.paint()
    vignette(cr, 0.6)
    return lab


def bg_tag(cr, lab, t):
    if not lab: return
    a = ease(seg(t, 0.3, 0.9)) * 0.9
    font(cr, SANS, 13, True); kw = tw(cr, lab[0], 2.0)
    font(cr, SANS, 13); lw = tw(cr, lab[1], 1.4)
    x = W - 56 - (kw + lw + 44); y = 52
    cr.set_source_rgba(*BG, 0.7 * a); rrect(cr, x - 8, y - 6, kw + lw + 56, 38, 7); cr.fill()
    cr.set_source_rgba(*INK2, a); rrect(cr, x, y, kw + 20, 26, 5); cr.fill()
    font(cr, SANS, 13, True); cr.set_source_rgba(*BG, a); text(cr, lab[0], x + 10, y + 18, 2.0)
    font(cr, SANS, 13); cr.set_source_rgba(*INK2, a); text(cr, lab[1], x + kw + 32, y + 18, 1.4)


ROWS_REAL = [('ARCHIVE', 'Real photographs, with the source on screen.'),
             ('DOCUMENT', 'Real papers and maps: the Weather Bureau, a 1927 magazine, the Coast Guard record.'),
             ('DATA', 'Real weather and lake records, redrawn by us. Nothing in them is invented.'),
             ('ILLUSTRATION', 'Scenes no camera recorded, made with AI, and labelled every time.')]


def card_shot(cr, t, d, kv):
    lab = None
    if kv.get('bg'):
        table = any(kv.get(k) for k in ('verdict', 'conflicts', 'rows', 'compare', 'bell'))
        lab = bg_layer(cr, t, d, kv['bg'], dim=0.78 if table else 0.64)
    else: ground(cr); gridlines(cr, 0.035)
    _card(cr, t, d, kv)
    bg_tag(cr, lab, t)
    if kv.get('qr') == 'corner': qr_corner(cr, t)


def qr_matrix():
    import segno
    if 'm' not in _QR:
        q = segno.make('https://greatlakesfiles.gumroad.com/l/shipwreck-atlas', error='m')
        _QR['m'] = [[bool(c) for c in row] for row in q.matrix]
    return _QR['m']


def draw_qr(cr, x0, y0, size, a):
    """Plain black on white, with a 4-module white border, so phones read it."""
    m = qr_matrix(); quiet = 4; cell = size / (len(m) + 2 * quiet)
    cr.set_source_rgba(1, 1, 1, a); cr.rectangle(x0, y0, size, size); cr.fill()
    cr.set_source_rgba(0, 0, 0, a)
    for r, row in enumerate(m):
        for c, on in enumerate(row):
            if on: cr.rectangle(x0 + (c + quiet) * cell, y0 + (r + quiet) * cell, cell + 0.4, cell + 0.4)
    cr.fill()


QR_CORNER = (1.0, 12.2)   # seconds into the shot: in, out (about 10 s fully on screen)


def qr_corner(cr, t):
    """The early Atlas code: top right, silent, over the 'what's real' card at 2:33. Words sit to its left."""
    a = ease(seg(t, QR_CORNER[0], QR_CORNER[0] + 0.6)) * (1 - ease(seg(t, QR_CORNER[1] - 0.6, QR_CORNER[1])))
    if a <= 0: return
    size = 360; x0 = W - 60 - size; y0 = 44
    draw_qr(cr, x0, y0, size, a)
    xr = x0 - 32

    def rtext(s_, y, ls):
        text(cr, s_, xr - tw(cr, s_, ls), y, ls)
    font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, a); rtext('THE SHIPWRECK ATLAS', y0 + 120, 2.2)
    font(cr, SANS, 40, True); cr.set_source_rgba(*INK, a); rtext('NO. 25', y0 + 172, 3)
    cr.set_source_rgba(*RED, a); cr.rectangle(xr - 64, y0 + 196, 64, 4); cr.fill()
    font(cr, SANS, 14, True); cr.set_source_rgba(*INK2, a)
    rtext('SCAN THE CODE,', y0 + 238, 1.8); rtext('OR SEE THE DESCRIPTION', y0 + 262, 1.8)


def _card(cr, t, d, kv):
    kind_tag = ('DOCUMENT' if 'COAST GUARD' in (kv.get('src') or '') else 'RECORD') if kv.get('src') else ''
    if kv.get('tags'):
        a = ease(seg(t, 0.2, 0.9))
        font(cr, SANS, 40, True); cr.set_source_rgba(*INK, a); text(cr, "WHAT'S REAL IN THIS FILM", 200, 270, 4)
        cr.set_source_rgba(*RED, a); cr.rectangle(200, 300, 64, 4); cr.fill()
        for i, (k, s) in enumerate(ROWS_REAL):
            st_ = [0.4, 0.4 + 0.12 * d, 0.40 * d, 0.62 * d][i] if d > 12 else 0.8 + i * 0.7
            b = ease(seg(t, st_, st_ + 0.6)); y = 400 + i * 120; dx = (1 - b) * 24
            font(cr, SANS, 18, True); kw = tw(cr, k, 2.6)
            cr.set_source_rgba(*INK, b); rrect(cr, 200 + dx, y - 26, kw + 30, 40, 6); cr.fill()
            cr.set_source_rgba(*BG, b); text(cr, k, 215 + dx, y + 1, 2.6)
            font(cr, SANS, 30); cr.set_source_rgba(*INK, b); text(cr, s, 520 + dx, y + 4)
        fadeio(cr, t, d); return
    if kv.get('explain'):
        a = ease(seg(t, 0.2, 0.9)); items = ['LAND STATIONS', 'SHIPS AT SEA', 'WEATHER BALLOONS']
        for k, s in enumerate(items):
            b = ease(seg(t, 0.4 + k * 0.4, 1.0 + k * 0.4)); y = 330 + k * 150
            font(cr, SANS, 26, True); cr.set_source_rgba(*INK, b); text(cr, s, 220, y, 2.4)
            arrow(cr, 620, y - 9, 820, 470 + (k - 1) * 40, 2, 14, INK2, b)
        c = ease(seg(t, 1.8, 2.5))
        cr.set_source_rgba(*INK, c); rrect(cr, 840, 410, 380, 120, 10); cr.set_line_width(2); cr.stroke()
        font(cr, SANS, 26, True); ctext(cr, 'A MODERN', 1030, 462, 2.4); ctext(cr, 'WEATHER MODEL', 1030, 500, 2.4)
        arrow(cr, 1240, 470, 1420, 470, 2, 14, INK2, c)
        e = ease(seg(t, 2.6, 3.3))
        font(cr, SANS, 34, True); cr.set_source_rgba(*INK, e); text(cr, 'REANALYSIS', 1440, 482, 3)
        font(cr, SANS, 20, True); cr.set_source_rgba(*RED, e); text(cr, 'NOT A RECORDING', 1440, 530, 2.4)
        font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, e); ctext(cr, 'ERA5, COPERNICUS / ECMWF: THE CLOSEST REBUILD OF THAT DAY THE RECORDS ALLOW', W / 2, H - 110, 1.6)
        tag(cr, 'DIAGRAM', 'HOW A REANALYSIS IS MADE', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('fetch'):
        a = ease(seg(t, 0.2, 0.9))
        for k, (lab, L, hgt) in enumerate((('A SHORT RUN OVER OPEN WATER', 420, 10), ('A LONG RUN OVER OPEN WATER', 1300, 46))):
            b = ease(seg(t, 0.4 + k * 1.0, 1.2 + k * 1.0)); y = 400 + k * 320
            font(cr, SANS, 22, True); cr.set_source_rgba(*INK, b); text(cr, lab, 200, y - 120, 2)
            arrow(cr, 200, y - 70, 200 + L * b, y - 70, 3, 16, wcol(45), b)
            xs = np.linspace(200, 200 + L * b, 160)
            for i, x in enumerate(xs):
                yy = y - hgt * (i / 160) * math.sin((x - 200) / 22 + t * 3)
                (cr.move_to if i == 0 else cr.line_to)(x, yy)
            cr.set_source_rgba(*wcol(30), b); cr.set_line_width(3); cr.stroke()
        tag(cr, 'DIAGRAM', 'THE LONGER THE WIND BLOWS OVER OPEN WATER, THE BIGGER THE WAVES', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('compare'):
        a = ease(seg(t, 0.2, 0.9))
        cols = [('REPORTED IN 1958', ['WIND 60-65 MPH', 'WAVES ABOUT 20 FT'], 'COAST GUARD REPORT; ASSOCIATED PRESS'),
                ('REBUILT (ERA5)', ['WIND ABOUT 42 MPH', 'GUSTS NEAR 60 MPH'], 'THE MODEL SMOOTHS THE PEAKS')]
        for k, (h_, rows, s) in enumerate(cols):
            b = ease(seg(t, 0.3 + k * 0.9, 1.0 + k * 0.9)); x = 280 + k * 760
            font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, b); text(cr, h_, x, 330, 2.4)
            font(cr, MONO, 46); cr.set_source_rgba(*INK, b)
            for i, r in enumerate(rows): text(cr, r, x, 430 + i * 80)
            font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, b); text(cr, s, x, 640, 1.6)
        c = ease(seg(t, 2.2, 2.9)); font(cr, SANS, 26, True); cr.set_source_rgba(*INK, c)
        ctext(cr, 'BOTH: A GALE THAT BUILT ALL DAY, STRONGEST BY EVENING', W / 2, H - 170, 2)
        tag(cr, 'DATA', 'THE 1958 REPORTS SIDE BY SIDE WITH THE REANALYSIS', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('subscribe'):
        wx_draw(cr, VIEWS['north'], 22.0 + t * 0.2, {'iso', 'wind'}, t, key='subscribe-bg', alpha=0.5)
        cr.set_source_rgba(*BG, 0.55); cr.paint()
        a = ease(seg(t, 0.4, 1.1)); font(cr, SANS, 30, True); cr.set_source_rgba(*INK, a)
        ctext(cr, 'REBUILT FROM THE REAL RECORDS', W / 2, H / 2 - 20, 3)
        font(cr, SANS, 22, True); w = tw(cr, 'SUBSCRIBE', 3)
        cr.set_source_rgba(*INK, a); rrect(cr, W / 2 - w / 2 - 30, H / 2 + 30, w + 60, 56, 28); cr.fill()
        cr.set_source_rgba(*BG, a); ctext(cr, 'SUBSCRIBE', W / 2, H / 2 + 67, 3)
        fadeio(cr, t, d); return
    if kv.get('waves'):
        a = ease(seg(t, 0.2, 0.9)); L = 1480; x0 = (W - L) / 2; wl = 600
        crest = L * 62.5 / L_FT; amp = L * 20 / L_FT * 1.0
        xs = np.linspace(0, W, 400)
        wave = wl - amp / 2 * np.cos(2 * math.pi * (xs - t * 40) / crest)
        cr.move_to(0, H)
        for x, y in zip(xs, wave): cr.line_to(x, y)
        cr.line_to(W, H); cr.close_path(); cr.set_source_rgba(*WATER, 1); cr.fill()
        for i, (x, y) in enumerate(zip(xs, wave)): (cr.move_to if i == 0 else cr.line_to)(x, y)
        cr.set_source_rgba(*wcol(35), 0.9); cr.set_line_width(2.5); cr.stroke()
        ship_profile(cr, x0, wl - L * 33 / L_FT * 0.6, L, a, boom=False)
        font(cr, MONO, 30); cr.set_source_rgba(*INK, a); ctext(cr, 'WAVES ABOUT 20 FT  ·  50-75 FT FROM CREST TO CREST', W / 2, 250)
        font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, a); ctext(cr, 'AGAINST A HULL ABOUT 640 FT LONG, DRAWN TO THE SAME SCALE', W / 2, 295, 1.6)
        tag(cr, 'DIAGRAM', 'SEA STATE FROM THE COAST GUARD MARINE BOARD REPORT', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('mayday'):
        a = ease(seg(t, 0.2, 0.9))
        for k in range(5):
            r = (t * 160 + k * 110) % 550
            cr.set_source_rgba(*RED, 0.5 * (1 - r / 550)); cr.set_line_width(3); cr.arc(W / 2, H / 2, r + 20, 0, 2 * math.pi); cr.stroke()
        font(cr, SANS, 72, True); cr.set_source_rgba(*INK, a); ctext(cr, 'MAYDAY', W / 2, H / 2 - 30, 10)
        font(cr, SANS, 26, True); cr.set_source_rgba(*INK2, ease(seg(t, 0.7, 1.4))); ctext(cr, 'POSITION: ABOUT 12 MILES SOUTHWEST OF GULL ISLAND', W / 2, H / 2 + 40, 2)
        font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, 0.8 * a); ctext(cr, 'SENT FROM THE PILOTHOUSE  ·  THE EXACT WORDS DIFFER BETWEEN SOURCES', W / 2, H - 110, 1.6)
        tag(cr, 'RECORD', 'COAST GUARD MARINE BOARD REPORT; ASSOCIATED PRESS, 19 NOVEMBER 1958', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('quiet'):
        a = ease(seg(t, 0.4, 1.4)) * (1 - ease(seg(t, d - 1.2, d)))
        cr.set_source_rgba(*INK2, 0.6 * a); cr.rectangle(W / 2 - 60, H / 2, 120, 2); cr.fill()
        return
    if kv.get('verdict'):
        rows = [('BROKE IN HOGGING', 'AGREED: "IN ALL PROBABILITY"', INK), ('AN UNUSUAL WAVE', 'REJECTED', RED), ('"POOR JUDGMENT" BY THE CAPTAIN', 'DISAPPROVED', RED)]
        for k, (l, r, c) in enumerate(rows):
            st_ = [0.4, 0.38 * d, 0.62 * d][k] if d > 9 else 0.4 + k * 0.9
            b = ease(seg(t, st_, st_ + 0.6)); y = 380 + k * 140
            font(cr, SANS, 30, True); cr.set_source_rgba(*INK, b); text(cr, l, 240, y, 2)
            font(cr, SANS, 30, True); cr.set_source_rgba(*c, b); text(cr, r, 1100, y, 2)
            cr.set_source_rgba(*INK2, 0.3 * b); cr.rectangle(240, y + 34, W - 480, 1.5); cr.fill()
        tag(cr, 'RECORD', "THE COMMANDANT'S ACTION, 7 JULY 1959 (COAST GUARD RECORD, AS REPRINTED IN 1978)", ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('conflicts'):
        rows = [('HER LENGTH', '638 FT  ·  623 FT', '1927 TRADE PRESS, NOAA  ·  COAST GUARD FILE'),
                ('THE WAVES', '20 FT  ·  35-40 FT', 'COAST GUARD, AP  ·  LATER LOCAL ACCOUNTS'),
                ('THE DEPTH', '330  ·  360  ·  375 FT', 'AP 1958  ·  NOAA 2004  ·  ALPENA NEWS'),
                ('THE GAP ON THE BOTTOM', '90 FT  ·  120 FT', 'SCHUMACHER  ·  MAYS')]
        font(cr, SANS, 34, True); cr.set_source_rgba(*INK, ease(seg(t, 0.2, 0.8))); text(cr, 'EVEN THE NUMBERS ARGUE', 200, 240, 3)
        for k, (a1, b1, c1) in enumerate(rows):
            st_ = [0.6, 0.30 * d, 0.55 * d, 0.75 * d][k] if d > 12 else 0.6 + k * 0.6
            b = ease(seg(t, st_, st_ + 0.6)); y = 360 + k * 130
            font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, b); text(cr, a1, 200, y, 2)
            font(cr, MONO, 34); cr.set_source_rgba(*INK, b); text(cr, b1, 640, y)
            font(cr, SANS, 15, True); cr.set_source_rgba(*INK2, 0.85 * b); text(cr, c1, 640, y + 38, 1.4)
        tag(cr, 'RECORD', 'WHERE THE SOURCES DISAGREE', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('bell'):
        n = 33; rung = int(kv['bell']) == 33
        cols = 11; a = ease(seg(t, 0.2, 0.8))
        for k in range(n):
            x = W / 2 + (k % cols - (cols - 1) / 2) * 110; y = 380 + (k // cols) * 130
            lit = seg(t, 0.8 + k * (d - 2.0) / n, 0.9 + k * (d - 2.0) / n)
            cr.set_source_rgba(*INK2, 0.35 * a); cr.arc(x, y, 18, 0, 2 * math.pi); cr.set_line_width(2); cr.stroke()
            if lit > 0:
                cr.set_source_rgba(*INK, lit); cr.arc(x, y, 9, 0, 2 * math.pi); cr.fill()
                r = 18 + 24 * min(1, (t - (0.8 + k * (d - 2.0) / n)) * 1.5)
                cr.set_source_rgba(*INK, 0.25 * max(0, 1 - (r - 18) / 24)); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
        font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a)
        ctext(cr, 'THE BELL, RUNG 33 TIMES, ONCE FOR EACH MAN  ·  ROGERS CITY, 5 AUGUST 2026' if rung else
              'EVERY NOVEMBER: THE 33 NAMES ARE READ, AND THE BELL IS RUNG FOR EACH', W / 2, H - 150, 1.8)
        tag(cr, 'RECORD', 'WCMU, 10 AUGUST AND 18 NOVEMBER 2026', ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    if kv.get('rows'):
        rows = kv['rows'].split('|'); a = ease(seg(t, 0.2, 0.9))
        if kv.get('big'):
            font(cr, SANS, 44, True); cr.set_source_rgba(*INK, a); ctext(cr, kv['big'], W / 2, 280, 3)
        y0 = 450 if kv.get('big') else H / 2 - (len(rows) - 1) * 70
        for k, r in enumerate(rows):
            b = ease(seg(t, 0.5 + k * 0.7, 1.1 + k * 0.7)); y = y0 + k * 140
            font(cr, MONO, 46 if len(r) < 34 else 36); cr.set_source_rgba(*INK, b); ctext(cr, r.replace('>', '  →  '), W / 2, y)
        if kv.get('src'):
            c = ease(seg(t, 0.9, 1.6)); font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, 0.85 * c); ctext(cr, kv['src'], W / 2, H - 110, 1.6)
        tag(cr, 'RECORD', kv.get('src', ''), ease(seg(t, 0.3, 0.9))); fadeio(cr, t, d); return
    card_text(cr, kv, t)
    if kv.get('src'): tag(cr, 'RECORD', kv['src'], ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def quote_shot(cr, t, d, kv):
    lab = None
    if kv.get('bg'): lab = bg_layer(cr, t, d, kv['bg'])
    else: ground(cr)
    _quote(cr, t, d, kv)
    bg_tag(cr, lab, t)


def _quote(cr, t, d, kv):
    a = ease(seg(t, 0.2, 1.0)) * (0.6 if kv.get('dim') else 1.0)
    if kv.get('beside'):
        items = [(kv['text'], kv.get('who', '')), ('...an undetected structural weakness or defect.', 'VICE ADMIRAL A. C. RICHMOND, 7 JULY 1959')]
        for k, (q, w_) in enumerate(items):
            b = ease(seg(t, 0.3 + k * 1.0, 1.1 + k * 1.0)); x = 140 + k * 860
            font(cr, SERIF, 44, italic=True); y = 420
            for ln in wrap(cr, '"' + q + '"', 700):
                cr.set_source_rgba(*INK, b); text(cr, ln, x, y); y += 60
            font(cr, SANS, 16, True); cr.set_source_rgba(*INK2, b); text(cr, w_, x, y + 30, 1.6)
        cr.set_source_rgba(*INK2, 0.4); cr.rectangle(W / 2 - 1, 330, 2, 420); cr.fill()
        tag(cr, 'RECORD', 'AS QUOTED: DETROIT FREE PRESS, 1959; COAST GUARD RECORD, AS REPRINTED IN 1978', ease(seg(t, 0.3, 0.9)))
        fadeio(cr, t, d); return
    q = kv['text']; size = 64 if len(q) < 40 else 50 if len(q) < 110 else 42
    font(cr, SERIF, size, italic=True)
    lines = wrap(cr, '“' + q + '”', W - 420)
    y = H / 2 - (len(lines) - 1) * size * 0.62 - 20
    for k, ln in enumerate(lines):
        b = a * ease(seg(t, 0.2 + k * 0.25, 0.9 + k * 0.25))
        cr.set_source_rgba(*INK, b); ctext(cr, ln, W / 2, y); y += size * 1.3
    font(cr, SANS, 18, True); cr.set_source_rgba(*INK2, a * ease(seg(t, 0.9, 1.6)))
    for ln in wrap(cr, kv.get('who', ''), W - 400, 1.6):
        ctext(cr, ln, W / 2, y + 40, 1.6); y += 30
    cr.set_source_rgba(*RED, a); cr.rectangle(W / 2 - 32, y + 70, 64, 3); cr.fill()
    tag(cr, 'DOCUMENT' if kv.get('doc') else 'RECORD', 'QUOTED WORD FOR WORD', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


def count_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.03)
    n = int(kv.get('n', 35)); keep = int(kv.get('keep', 0)); town = int(kv.get('town', 0))
    cols = 12 if n > 33 else 11; a = ease(seg(t, 0.2, 0.8))
    rng = np.random.default_rng(3); order = rng.permutation(n)
    for k in range(n):
        x = W / 2 + (k % cols - (cols - 1) / 2) * 100; y = 330 + (k // cols) * 120
        if keep:
            stay = k in (6, 19)
            al = a if stay else a * (1 - 0.8 * ease(seg(t, 1.6 + 0.03 * order[k], 2.4 + 0.03 * order[k])))
            col = INK
        else:
            hot = order[k] < town
            al = a * (1.0 if hot or t < 1.2 else 0.35)
            col = INK if (hot or t < 1.2) else INK2
        cr.set_source_rgba(*col, al); cr.rectangle(x - 6, y - 30, 12, 60); cr.fill()
    font(cr, SANS, 30, True)
    if keep:
        cr.set_source_rgba(*INK, a); ctext(cr, '35 MEN ABOARD', W / 2, 220, 3)
        b = ease(seg(t, 2.4, 3.0)); cr.set_source_rgba(*INK, b); ctext(cr, 'TWO CAME HOME', W / 2, H - 140, 3)
    else:
        cr.set_source_rgba(*INK, a); ctext(cr, '33 MEN LOST', W / 2, 220, 3)
        b = ease(seg(t, 1.3, 1.9)); cr.set_source_rgba(*INK, b); ctext(cr, '23 FROM ROGERS CITY', W / 2, H - 140, 3)
    tag(cr, 'RECORD', 'COAST GUARD RECORD; NATIONAL WEATHER SERVICE; WCMU 2026', ease(seg(t, 0.3, 0.9)))
    fadeio(cr, t, d)


_QR = {}


def qr_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.03)
    size = 580; x0, y0 = W - 160 - size, H / 2 - size / 2
    a = ease(seg(t, 0.3, 0.9))
    draw_qr(cr, x0, y0, size, a)
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE GREAT LAKES SHIPWRECK ATLAS', 200, 380, 2.4)
    font(cr, SANS, 76, True); cr.set_source_rgba(*INK, a); text(cr, 'NO. 25', 200, 480, 4)
    font(cr, SANS, 30, True); cr.set_source_rgba(*INK, a); text(cr, 'THE CARL D. BRADLEY', 200, 540, 3)
    font(cr, SANS, 20, True); cr.set_source_rgba(*INK2, a * ease(seg(t, 0.8, 1.4)))
    text(cr, 'SCAN THE CODE, OR FIND THE LINK IN THE DESCRIPTION', 200, 640, 1.8)
    cr.set_source_rgba(*RED, a); cr.rectangle(200, 580, 64, 4); cr.fill()
    fadeio(cr, t, d)


def end_shot(cr, t, d, kv):
    ground(cr); gridlines(cr, 0.03)
    a = ease(seg(t, 0.4, 1.2))
    bw, bh = 760, 428; bx, by = W - 160 - bw, H / 2 - bh / 2 + 20
    cr.set_source_rgba(*INK2, 0.5 * a); cr.set_line_width(2); rrect(cr, bx, by, bw, bh, 8); cr.stroke()
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a); text(cr, 'MAY 1965', 160, 400, 2.4)
    font(cr, SANS, 54, True); cr.set_source_rgba(*INK, a); text(cr, 'ANOTHER', 160, 480, 3); text(cr, 'ROGERS CITY', 160, 548, 3); text(cr, 'SHIP', 160, 616, 3)
    font(cr, SANS, 22, True); cr.set_source_rgba(*INK2, a); text(cr, 'THE CEDARVILLE, IN FOG, NEAR THE MACKINAC BRIDGE', 160, 680, 1.8)
    cr.set_source_rgba(*RED, a); cr.rectangle(160, 710, 64, 4); cr.fill()


# ---------------------------------------------------------------- registry
def _register(gid, kind, kv):
    def fn(cr, t, d, kind=kind, kv=kv, gid=gid):
        if kind == 'doc': doc_shot(cr, t, d, kv)
        elif kind == 'photo': photo_shot(cr, t, d, kv)
        elif kind == 'flow': flow_shot(cr, t, d, kv)
        elif kind == 'wx': wx_shot(cr, t, d, kv, gid)
        elif kind == 'map': map_shot(cr, t, d, kv)
        elif kind == 'route': route_shot(cr, t, d, kv)
        elif kind == 'search': search_shot(cr, t, d, kv)
        elif kind == 'hull': hull_shot(cr, t, d, kv)
        elif kind == 'wreck': wreck_shot(cr, t, d, kv)
        elif kind == 'card': card_shot(cr, t, d, kv)
        elif kind == 'quote': quote_shot(cr, t, d, kv)
        elif kind == 'count': count_shot(cr, t, d, kv)
        elif kind == 'qr': qr_shot(cr, t, d, kv)
        elif kind == 'end': end_shot(cr, t, d, kv)
        else: pending(cr, kind.upper())
    G[gid] = fn


def load_plan():
    p = os.path.join(V13, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(V13, 'shots-untimed.json')
    if not os.path.exists(p): return
    for s in json.load(open(p)):
        if s.get('kind') == 'G':
            kind, kv = spec(s['desc'])
            _register(s['gid'], kind, kv)


load_plan()
