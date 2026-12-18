"""Channel-made charts for Last Sounding.

Map data: Natural Earth (public domain), 10m and 50m land and 10m bathymetry,
downloaded from raw.githubusercontent.com/nvkelso/natural-earth-vector.

usage: python3 make_maps.py NE_DIR OUT_DIR
Every chart is 3840x2160 on chart paper, Mercator, with a double-rule frame,
degree ticks and a small credit line. Positions that are not published are
drawn as illustrations and say so on the chart.
"""
import json
import math
import os
import sys

import numpy as np
import shapefile
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import (W, H, INK, OX, VERD, MUTED, LAND, PANEL, SERIF, ITALIC, COND, COND_M,
                      font, paper, frame, draw_text, text_width, cap_height, sounding_x, save)

SS = 2  # supersampling for vector layers


def merc(lat):
    return math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def inv_merc(y):
    return math.degrees(2 * math.atan(math.exp(y)) - math.pi / 2)


class Chart:
    def __init__(self, lon_c, lat_c, lon_span, w=W, h=H):
        self.w, self.h = w, h
        self.k = w / math.radians(lon_span)          # px per radian
        self.lon0 = lon_c - lon_span / 2
        self.lon1 = lon_c + lon_span / 2
        self.yc = merc(lat_c)
        self.lat0 = inv_merc(self.yc - (h / 2) / self.k)
        self.lat1 = inv_merc(self.yc + (h / 2) / self.k)

    def xy(self, lon, lat, s=1):
        x = (math.radians(lon - self.lon0)) * self.k
        y = self.h / 2 - (merc(lat) - self.yc) * self.k
        return x * s, y * s

    def xy_arr(self, pts, s=1):
        lon = np.radians(pts[:, 0] - self.lon0) * self.k
        lat = np.clip(pts[:, 1], -85, 85)
        y = self.h / 2 - (np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) - self.yc) * self.k
        return np.stack([lon * s, y * s], 1)

    def bbox(self, pad=1.0):
        return (self.lon0 - pad, self.lat0 - pad, self.lon1 + pad, self.lat1 + pad)


# ---------------------------------------------------------------- data

def _rings_from_geojson(path):
    g = json.load(open(path))
    out = []
    for f in g["features"]:
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            for i, ring in enumerate(poly):
                a = np.asarray(ring, np.float64)
                out.append((a, i > 0))
    return out


def _rings_from_shp(path):
    r = shapefile.Reader(path)
    out = []
    for shp in r.shapes():
        pts = np.asarray(shp.points, np.float64)
        parts = list(shp.parts) + [len(pts)]
        for i in range(len(parts) - 1):
            out.append((pts[parts[i]:parts[i + 1]], False))
    return out


class Data:
    def __init__(self, ne_dir):
        self.ne = ne_dir
        self._cache = {}

    def get(self, key):
        if key not in self._cache:
            p = os.path.join(self.ne, key)
            if key.endswith(".geojson"):
                rings = _rings_from_geojson(p)
            else:
                rings = _rings_from_shp(p)
            self._cache[key] = [(a, hole, (a[:, 0].min(), a[:, 1].min(), a[:, 0].max(), a[:, 1].max()))
                                for a, hole in rings]
        return self._cache[key]

    def rings(self, key, bb):
        x0, y0, x1, y1 = bb
        return [(a, hole) for a, hole, b in self.get(key)
                if not (b[2] < x0 or b[0] > x1 or b[3] < y0 or b[1] > y1)]


BATHY = ["ne_10m_bathymetry_K_200.shp", "ne_10m_bathymetry_J_1000.shp", "ne_10m_bathymetry_I_2000.shp",
         "ne_10m_bathymetry_H_3000.shp", "ne_10m_bathymetry_G_4000.shp"]


# ---------------------------------------------------------------- base chart

def _mask(chart, rings, s=SS, outline=0):
    m = Image.new("L", (chart.w * s, chart.h * s), 0)
    d = ImageDraw.Draw(m)
    for a, hole in rings:
        if len(a) < 3:
            continue
        p = [tuple(q) for q in chart.xy_arr(a, s)]
        if outline:
            jump = np.abs(np.diff(np.vstack([a, a[:1]]), axis=0)).max(1) > 1.5
            run = [p[0]]
            for k in range(len(p)):
                q = p[(k + 1) % len(p)]
                if jump[k]:
                    if len(run) > 1:
                        d.line(run, fill=255, width=outline)
                    run = [q]
                else:
                    run.append(q)
            if len(run) > 1:
                d.line(run, fill=255, width=outline)
        else:
            d.polygon(p, fill=0 if hole else 255)
    return m


def _down(m, w, h):
    return m.resize((w, h), Image.BOX)


def _tint(img, mask, color, alpha):
    a = np.asarray(mask, np.float32)[..., None] / 255 * alpha
    base = np.asarray(img, np.float32)
    out = base * (1 - a) + np.array(color, np.float32) * a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def base_chart(chart, data, land_key, title=None, credit=True, grid=1.0, seed=3, bathy=True,
               waterlines=True):
    w, h = chart.w, chart.h
    img = paper(w, h, seed=seed)
    bb = chart.bbox(pad=2)

    if bathy:
        for i, key in enumerate(BATHY):
            rings = data.rings(key, bb)
            if not rings:
                continue
            m = _down(_mask(chart, rings), w, h)
            img = _tint(img, m, VERD, 0.032)
            ol = _down(_mask(chart, rings, outline=int(2.2 * SS)), w, h)
            img = _tint(img, ol, VERD, 0.20)

    land_rings = data.rings(land_key, bb)
    if land_key == "ne_10m_land.geojson":
        land_rings += data.rings("ne_10m_minor_islands.geojson", bb)
    land2 = _mask(chart, land_rings)
    land = _down(land2, w, h)

    if waterlines:
        lm = np.asarray(land) > 127
        dist = ndimage.distance_transform_edt(~lm)
        for r, a in ((14, 0.55), (30, 0.36), (50, 0.22), (76, 0.12)):
            ring = np.clip(1.6 - np.abs(dist - r), 0, 1)
            img = _tint(img, Image.fromarray((ring * 255).astype(np.uint8)), VERD, a)

    img = _tint(img, land, LAND, 1.0)
    # faint ink stipple on land so it reads as land in greyscale too
    rng = np.random.default_rng(seed + 11)
    st = (rng.random((h, w)) > 0.9975).astype(np.uint8) * 255
    st = Image.fromarray(st).filter(__import__("PIL.ImageFilter", fromlist=["x"]).MaxFilter(3))
    st = Image.fromarray((np.asarray(st, np.float32) * (np.asarray(land, np.float32) / 255)).astype(np.uint8))
    img = _tint(img, st, MUTED, 0.22)
    coast = _down(_mask(chart, land_rings, outline=int(3.2 * SS)), w, h)
    img = _tint(img, coast, INK, 0.92)

    # graticule
    d = ImageDraw.Draw(img, "RGBA")
    g = grid
    f = font(COND_M, 34)
    lon = math.ceil(chart.lon0 / g) * g
    while lon <= chart.lon1:
        x, _ = chart.xy(lon, chart.lat0)
        d.line([(x, 74), (x, h - 74)], fill=INK + (38,), width=2)
        d.line([(x, 56), (x, 92)], fill=INK + (255,), width=3)
        d.line([(x, h - 92), (x, h - 56)], fill=INK + (255,), width=3)
        ln = (lon + 180) % 360 - 180 if lon > 180 else lon  # charts that cross 180°
        lab = f"{abs(ln):g}°{'W' if ln < 0 else ('E' if ln > 0 else '')}"
        if 160 < x < w - 160:
            draw_text(d, x + 10, 128, lab, f, INK + (200,), tracking=2)
        lon += g
    lat = math.ceil(chart.lat0 / g) * g
    while lat <= chart.lat1:
        _, y = chart.xy(chart.lon0, lat)
        d.line([(74, y), (w - 74, y)], fill=INK + (38,), width=2)
        d.line([(56, y), (92, y)], fill=INK + (255,), width=3)
        d.line([(w - 92, y), (w - 56, y)], fill=INK + (255,), width=3)
        lab = f"{abs(lat):g}°{'N' if lat > 0 else 'S'}"
        if 190 < y < h - 130:
            draw_text(d, 104, y - 10, lab, f, INK + (200,), tracking=2)
        lat += g

    margin = Image.new("L", (w, h), 255)
    ImageDraw.Draw(margin).rectangle([56, 56, w - 56, h - 56], fill=0)
    img.paste(paper(w, h, seed=seed), (0, 0), margin)
    d = ImageDraw.Draw(img, "RGBA")
    frame(img)
    if credit:
        fc = font(COND_M, 30)
        draw_text(d, w - 110, h - 104, "CHART: LAST SOUNDING · DATA: NATURAL EARTH", fc,
                  MUTED + (220,), tracking=3, align="r")
    if title:
        title_block(img, *title)
    return img


def title_block(img, head, sub=None):
    d = ImageDraw.Draw(img, "RGBA")
    fh = font(SERIF, 84)
    fs = font(COND, 38)
    x, y = 150, 140
    tw = max(text_width(fh, head), text_width(fs, sub or "", 5))
    d.rectangle([x - 34, y - 26, x + tw + 34, y + 120 + (58 if sub else 0)], fill=PANEL + (235,),
                outline=INK + (255,), width=3)
    draw_text(d, x, y + 84, head, fh, INK)
    if sub:
        draw_text(d, x, y + 150, sub, fs, OX, tracking=5)


# ---------------------------------------------------------------- annotation layer (supersampled)

class Layer:
    def __init__(self, chart):
        self.c = chart
        self.img = Image.new("RGBA", (chart.w * SS, chart.h * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def p(self, lon, lat):
        return self.c.xy(lon, lat, SS)

    def path(self, pts, color=OX, width=9, dash=None, upto=1.0):
        P = [self.p(*q) for q in pts]
        segs = list(zip(P[:-1], P[1:]))
        lens = [math.dist(a, b) for a, b in segs]
        total = sum(lens) * upto
        ww = int(width * SS)
        done = 0
        for (a, b), L in zip(segs, lens):
            if done >= total:
                break
            t = min(1, (total - done) / L) if L else 1
            e = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            if dash:
                on, off = dash[0] * SS, dash[1] * SS
                n = max(1, int(L * t / (on + off)))
                for i in range(n + 1):
                    s0 = i * (on + off) / (L or 1)
                    s1 = min(t, (i * (on + off) + on) / (L or 1))
                    if s0 >= t:
                        break
                    self.d.line([(a[0] + (b[0] - a[0]) * s0, a[1] + (b[1] - a[1]) * s0),
                                 (a[0] + (b[0] - a[0]) * s1, a[1] + (b[1] - a[1]) * s1)], fill=color, width=ww)
            else:
                self.d.line([a, e], fill=color, width=ww)
                r = ww / 2
                self.d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=color)
            done += L
        return P

    def arrow_head(self, pts, color=OX, size=34):
        a, b = self.p(*pts[-2]), self.p(*pts[-1])
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        s = size * SS
        q = [b, (b[0] - s * math.cos(ang - 0.42), b[1] - s * math.sin(ang - 0.42)),
             (b[0] - s * math.cos(ang + 0.42), b[1] - s * math.sin(ang + 0.42))]
        self.d.polygon(q, fill=color)

    def ticks(self, pts, every_px=210, color=OX, size=16):
        P = [self.p(*q) for q in pts]
        acc = 0
        for a, b in zip(P[:-1], P[1:]):
            L = math.dist(a, b)
            ang = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
            s = every_px * SS - acc
            while s < L:
                x, y = a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L
                dx, dy = math.cos(ang) * size * SS, math.sin(ang) * size * SS
                self.d.line([(x - dx, y - dy), (x + dx, y + dy)], fill=color, width=int(5 * SS))
                s += every_px * SS
            acc = (acc + L) % (every_px * SS)

    def dot(self, lon, lat, r=12, color=INK, ring=None, ring_w=4):
        x, y = self.p(lon, lat)
        r *= SS
        if ring:
            self.d.ellipse([x - r, y - r, x + r, y + r], outline=ring, width=int(ring_w * SS))
        else:
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=color)

    def x_mark(self, lon, lat, r=30, color=OX):
        x, y = self.p(lon, lat)
        sounding_x(self.d, x, y, r * SS, color, width=int(r * 0.32 * SS))

    def diamond(self, lon, lat, r=16, color=INK):
        x, y = self.p(lon, lat)
        r *= SS
        self.d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=color)

    def wreck(self, lon, lat, r=22, color=INK, alpha=255):
        x, y = self.p(lon, lat)
        r *= SS
        c = color + (alpha,)
        self.d.line([(x - r, y), (x + r, y)], fill=c, width=int(4 * SS))
        for k in (-0.55, 0, 0.55):
            self.d.line([(x + k * r, y - r * 0.45), (x + k * r, y + r * 0.45)], fill=c, width=int(3.4 * SS))

    def ring(self, lon, lat, r=40, color=OX, w=6):
        self.dot(lon, lat, r=r, ring=color, ring_w=w)

    def composite(self, base):
        lay = self.img.resize((self.c.w, self.c.h), Image.LANCZOS)
        clip = Image.new("L", lay.size, 0)
        ImageDraw.Draw(clip).rectangle([76, 76, self.c.w - 76, self.c.h - 76], fill=255)
        a = np.minimum(np.asarray(lay.getchannel("A")), np.asarray(clip))
        lay.putalpha(Image.fromarray(a))
        out = base.convert("RGBA")
        out.alpha_composite(lay)
        return out.convert("RGB")


# ---------------------------------------------------------------- labels (drawn at 1x after composite)

def label(img, chart, lon, lat, text, kind="port", dx=26, dy=12, align="l", color=None):
    d = ImageDraw.Draw(img, "RGBA")
    x, y = chart.xy(lon, lat)
    if kind == "port":
        f = font(COND, 52)
        col = color or INK
        tw = text_width(f, text, 4)
        xx = x + dx if align == "l" else (x - dx - tw if align == "r" else x - tw / 2)
        # paper halo so labels read over waterlines
        d.rectangle([xx - 10, y + dy - 50, xx + tw + 10, y + dy + 12], fill=PANEL + (170,))
        draw_text(d, xx, y + dy, text, f, col, tracking=4)
    elif kind == "land":
        f = font(COND_M, 64)
        draw_text(d, x, y, text, f, color or (MUTED + (230,)), tracking=18, align="c")
    elif kind == "sea":
        f = font(ITALIC, 66)
        draw_text(d, x, y, text, f, color or (VERD + (255,)), tracking=6, align="c")
    elif kind == "small":
        f = font(COND_M, 40)
        tw = text_width(f, text, 3)
        xx = x + dx - (tw if align == "r" else tw / 2 if align == "c" else 0)
        d.rectangle([xx - 8, y + dy - 36, xx + tw + 8, y + dy + 10], fill=PANEL + (150,))
        draw_text(d, xx, y + dy, text, f, color or INK, tracking=3)
    return img


def card(img, kicker, head, sub=None, where="bl", y=None):
    """A paper panel with a short kicker (oxblood), a headline and an optional note."""
    d = ImageDraw.Draw(img, "RGBA")
    fk, fh, fs = font(COND, 46), font(SERIF, 96), font(COND_M, 42)
    pad = 54
    lines_w = [text_width(fk, kicker or "", 7), text_width(fh, head), text_width(fs, sub or "", 4)]
    bw = max(lines_w) + pad * 2
    bh = pad * 2 + (66 if kicker else 0) + 100 + (66 if sub else 0)
    x = 150 if where[1] == "l" else W - 150 - bw
    if y is None:
        y = H - 170 - bh if where[0] == "b" else 160
    d.rectangle([x, y, x + bw, y + bh], fill=PANEL + (242,), outline=INK + (255,), width=4)
    d.rectangle([x, y, x + 14, y + bh], fill=OX)
    cy = y + pad
    if kicker:
        draw_text(d, x + pad, cy + cap_height(fk), kicker, fk, OX, tracking=7)
        cy += 66
    draw_text(d, x + pad, cy + cap_height(fh), head, fh, INK)
    cy += 100
    if sub:
        draw_text(d, x + pad, cy + 20 + cap_height(fs), sub, fs, MUTED, tracking=4)
    return img


def veil(img, alpha=0.55, color=(237, 230, 214)):
    a = np.asarray(img, np.float32)
    return Image.fromarray(np.clip(a * (1 - alpha) + np.array(color) * alpha, 0, 255).astype(np.uint8))


def dusk(img, amount=0.45):
    a = np.asarray(img, np.float32)
    tint = np.array((44, 52, 60), np.float32)
    yy = np.linspace(0.6, 1.0, a.shape[0])[:, None, None]
    out = a * (1 - amount * yy) + tint * amount * yy
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------- places (decimal degrees)

P = {
    "Newquay": (-5.0737, 50.4155), "Porthcawl": (-3.7036, 51.4790), "Milford Haven": (-5.0405, 51.7142),
    "Swansea": (-3.9436, 51.6214), "Cardiff": (-3.1791, 51.4816), "Newport": (-2.9977, 51.5842),
    "Briton Ferry": (-3.8190, 51.6330), "Chepstow": (-2.6740, 51.6418), "Lamphey": (-4.8730, 51.6680),
    "Gibraltar": (-5.3536, 36.1408), "Halifax": (-63.5752, 44.6488), "Key West": (-81.7800, 24.5551),
    "New York": (-74.0, 40.6), "Liverpool": (-3.0, 53.4), "Harwich": (1.2840, 51.9450),
    "Hamburg": (9.9937, 53.5511), "Queenstown": (-8.29, 51.85),
}
# The wreck position is not published. The Coast Guard says "approximately 50 miles off
# Newquay". This point is ~50 statute miles NNW of Newquay and is drawn as an illustration.
WRECK_ILLUS = (-5.55, 51.10)
UB91_LOG_TAMPA = (-6.3167, 50.6667)      # uboat.net: 50°40'N 6°19'W
HEBBURN = (-7.2167, 51.6667)             # uboat.net: 51°40'N 7°13'W, 25 Sep 1918
BALDERSBY = (-5.55, 53.06)               # uboat.net: 9 miles E½S of Codling Bank LV (approx.)
HIRANO_MARU = (-8.3, 48.6)               # uboat.net: "200 miles S of Ireland" (approx.)

# Illustrative convoy route Gibraltar -> Western Approaches (not a logged track)
HG_ROUTE = [(-5.35, 36.02), (-7.6, 36.2), (-11.2, 39.5), (-13.4, 44.0), (-12.2, 48.0), (-9.4, 49.9),
            (-7.0, 50.75)]
CORNWALL = (-4.55, 51.0, 6.6)   # lon centre, lat centre, lon span
GIB = (-6, 45.4, 50)
FINALE_ROUTE_START = (-8.2, 50.35)
HG_ONWARD = [(-7.0, 50.75), (-6.35, 51.6), (-5.9, 52.45)]
PEEL = [(-7.0, 50.75), (-6.3, 50.95), (-5.75, 51.06), WRECK_ILLUS]
PEEL_TO_MILFORD = PEEL + [(-5.25, 51.45), (-5.12, 51.66)]


def build(ne, out):
    data = Data(ne)
    made = []

    def put(img, name):
        made.append(save(img, os.path.join(out, name)))
        print("wrote", name)

    # ---- 1. North Cornwall and the Bristol Channel (sections 01, 05, 06, 07, 10)
    c = Chart(*CORNWALL)
    base = base_chart(c, data, "ne_10m_land.geojson", grid=0.5)

    def cornwall_labels(img, ports=()):
        label(img, c, -4.75, 50.62, "CORNWALL", "land")
        label(img, c, -3.85, 51.86, "WALES", "land")
        label(img, c, -3.55, 50.98, "DEVON", "land")
        label(img, c, -4.55, 51.27, "Bristol Channel", "sea")
        label(img, c, -6.6, 50.55, "Celtic Sea", "sea")
        for n in ports:
            lon, lat = P[n]
            lay = Layer(c)
            lay.dot(lon, lat, r=11)
            img2 = lay.composite(img)
            img.paste(img2)
            al = "r" if n in ("Lamphey", "Milford Haven", "Newquay") else "l"
            label(img, c, lon, lat, n.upper(), "port", align=al)
        return img

    img = cornwall_labels(base.copy(), ["Newquay"])
    put(img, "maps/m01_north-cornwall_chart.png")

    img = cornwall_labels(base.copy(), ["Newquay", "Porthcawl"])
    card(img, "14 APRIL 1924", "Rest Bay, Porthcawl", "WHERE THE BRASS PLATE WASHED UP")
    put(img, "maps/m02_rest-bay-porthcawl.png")

    img = cornwall_labels(base.copy(), ["Newquay"])
    lay = Layer(c)
    lay.ring(*P["Milford Haven"], r=44, color=OX, w=7)
    img = lay.composite(img)
    label(img, c, *P["Milford Haven"], "MILFORD HAVEN", "port", dx=60, align="r", color=OX)
    card(img, "27 SEPTEMBER 1918", "Tampa does not arrive", where="bl")
    put(img, "maps/m03_milford-haven_empty-harbour.png")

    img = cornwall_labels(base.copy(), ["Newport", "Cardiff", "Swansea"])
    put(img, "maps/m04_bristol-channel_ports.png")

    img = cornwall_labels(base.copy(), ["Briton Ferry", "Chepstow"])
    put(img, "maps/m05_briton-ferry_chepstow.png")

    img = cornwall_labels(base.copy(), ["Lamphey"])
    put(img, "maps/m06_lamphey.png")

    # finale: route arrives, peels off, X appears
    def finale(upto=1.0, with_x=True, depth=True, memorial=False):
        im = cornwall_labels(base.copy(), ["Newquay", "Milford Haven"])
        lay = Layer(c)
        route = [FINALE_ROUTE_START] + PEEL
        lay.path(route, OX, width=10, upto=upto)
        if with_x:
            lay.x_mark(*WRECK_ILLUS, r=34)
        im = lay.composite(im)
        if with_x:
            label(im, c, *WRECK_ILLUS, "ABOUT 50 MILES OFF NEWQUAY", "small", dx=54, dy=-14, color=OX)
            label(im, c, *WRECK_ILLUS, "POSITION ILLUSTRATIVE · NOT PUBLISHED", "small", dx=54, dy=34,
                  color=MUTED)
        if depth:
            card(im, "LAST SOUNDING", "300+ ft", where="tr")
        if memorial:
            im = veil(im, 0.35)
            card(im, "26 SEPTEMBER 1918", "In memory of the 131 aboard USCGC Tampa", where="bl")
        return im

    put(finale(upto=0.0001, with_x=False, depth=False), "maps/m07_finale_0_empty.png")
    put(finale(with_x=False, depth=False), "maps/m07_finale_a_route.png")
    put(finale(depth=False), "maps/m07_finale_b_x.png")
    put(finale(), "maps/m07_finale_c_depth.png")
    put(finale(depth=False, memorial=True), "maps/m07_finale_d_memorial.png")
    base_cornwall = base

    # ---- 2. North Atlantic: lanes and the ice region (section 02)
    c2 = Chart(-38, 47, 86)
    b2 = base_chart(c2, data, "ne_50m_land.geojson", grid=10, waterlines=False)
    img = b2.copy()
    lay = Layer(c2)
    # illustrative lanes (great-circle-ish curves), drawn faint
    for a, b, bend in (((-73.8, 40.4), (-6.5, 51.2), 8.5), ((-63.0, 44.3), (-9.5, 52.0), 6.5)):
        pts = []
        for i in range(41):
            t = i / 40
            lon = a[0] + (b[0] - a[0]) * t
            lat = a[1] + (b[1] - a[1]) * t + bend * math.sin(math.pi * t)
            pts.append((lon, lat))
        lay.path(pts, INK + (150,), width=5, dash=(26, 18))
    # ice region: hatched oval off the Grand Banks
    cx, cy = c2.xy(-49.5, 44.0, SS)
    rx, ry = 150 * SS, 250 * SS
    ice = Image.new("L", lay.img.size, 0)
    ImageDraw.Draw(ice).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    hatch = Image.new("L", lay.img.size, 0)
    hd = ImageDraw.Draw(hatch)
    for k in range(-4000, 4000, 34 * SS):
        hd.line([(cx + k - 800, cy - 800), (cx + k + 800, cy + 800)], fill=255, width=4 * SS)
    hatch = Image.fromarray(np.minimum(np.asarray(hatch), np.asarray(ice)))
    lay.img.paste(Image.new("RGBA", lay.img.size, OX + (200,)), (0, 0), hatch)
    lay.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=OX, width=5 * SS)
    img = lay.composite(img)
    label(img, c2, -44.2, 44.2, "ICE REGION · GRAND BANKS", "small", dx=0, color=OX, align="l")
    label(img, c2, -45, 38.2, "North Atlantic Ocean", "sea")
    label(img, c2, -33, 58.6, "SHIPPING LANES · ILLUSTRATIVE", "small", dx=0, color=MUTED, align="c")
    label(img, c2, -66, 53.5, "NORTH AMERICA", "land")
    label(img, c2, -2.0, 47.0, "EUROPE", "land")
    put(img, "maps/m08_north-atlantic_ice-region.png")

    # ---- 3. Halifax to Key West, August 1914 (section 02)
    c3 = Chart(-70, 35.5, 52)
    b3 = base_chart(c3, data, "ne_50m_land.geojson", grid=5, waterlines=True)
    route = [P["Halifax"], (-64.5, 43.2), (-69.0, 41.0), (-74.4, 37.0), (-75.0, 35.2), (-78.8, 31.5),
             (-79.7, 27.0), (-80.0, 24.9), P["Key West"]]

    def halifax(upto):
        im = b3.copy()
        lay = Layer(c3)
        lay.path(route, OX, width=8, dash=(30, 16), upto=upto)
        lay.dot(*P["Halifax"], r=12)
        lay.dot(*P["Key West"], r=12)
        if upto >= 1:
            lay.arrow_head(route[-2:], OX)
        im = lay.composite(im)
        label(im, c3, *P["Halifax"], "HALIFAX", "port")
        label(im, c3, *P["Key West"], "KEY WEST", "port", align="r", dx=30)
        label(im, c3, -60, 31, "Atlantic Ocean", "sea")
        label(im, c3, -89, 26.2, "Gulf of Mexico", "sea")
        return im

    img = halifax(1.0)
    card(img, "AUGUST 1914", "War in Europe: Miami sent south", where="br")
    put(img, "maps/m09_halifax-to-key-west.png")

    # ---- 4. Gibraltar to Britain (sections 03, 04, 05)
    c4 = Chart(*GIB)
    b4 = base_chart(c4, data, "ne_50m_land.geojson", grid=5, waterlines=True)

    def gib_labels(im):
        label(im, c4, -3.5, 40.3, "SPAIN", "land")
        label(im, c4, -8.1, 39.6, "PORTUGAL", "land")
        label(im, c4, 2.5, 47.0, "FRANCE", "land")
        label(im, c4, -1.4, 52.4, "BRITAIN", "land")
        label(im, c4, -8.1, 53.0, "IRELAND", "land")
        label(im, c4, -5.0, 45.6, "Bay of Biscay", "sea")
        label(im, c4, -15.5, 49.6, "Western Approaches", "sea")
        label(im, c4, -22, 42, "Atlantic Ocean", "sea")
        return im

    def gib(route_upto=0.0, peel=False, ticks=False):
        im = b4.copy()
        lay = Layer(c4)
        lay.dot(*P["Gibraltar"], r=12)
        lay.dot(*P["Milford Haven"], r=10)
        if route_upto:
            pts = HG_ROUTE + HG_ONWARD[1:]
            lay.path(pts, OX, width=9, upto=route_upto)
            if route_upto >= 1:
                lay.arrow_head(pts[-2:], OX, size=30)
                if ticks:
                    lay.ticks(HG_ROUTE, every_px=150)
        if peel:
            lay.path(PEEL_TO_MILFORD, OX, width=6, dash=(14, 10))
        im = lay.composite(im)
        gib_labels(im)
        label(im, c4, *P["Gibraltar"], "GIBRALTAR", "port", align="l", dx=30, dy=-14)
        label(im, c4, *P["Milford Haven"], "MILFORD HAVEN", "port", dx=24, dy=-6)
        return im

    put(gib(), "maps/m10_gibraltar-to-britain_base.png")
    img = gib(1.0, ticks=True)
    label(img, c4, -15.5, 45.8, "ROUTE ILLUSTRATIVE", "small", color=MUTED, align="c", dx=0)
    card(img, "THE CONVOY RUN", "Gibraltar to Britain", "OPEN OCEAN · ROUTE ILLUSTRATIVE", where="br")
    put(img, "maps/m11_gibraltar-to-britain_route.png")
    img = gib(1.0)
    card(img, "CONVOY HG 107", "Homeward from Gibraltar", "SEPTEMBER 1918 · ROUTE ILLUSTRATIVE", where="br")
    put(img, "maps/m12_convoy-hg107.png")
    # numbers build (section 05)
    ships_note = "SHIPS: THE ADMIRALTY'S 1918 COUNT · A COAST GUARD HISTORY GIVES 402"
    for i, (k, hd, sub) in enumerate([("TAMPA'S CONVOY RECORD", "18 convoys", None),
                                      ("TAMPA'S CONVOY RECORD", "18 convoys · about 350 ships", ships_note),
                                      ("TAMPA'S CONVOY RECORD", "18 convoys · about 350 ships · 2 lost", ships_note)]):
        img = veil(gib(1.0), 0.25)
        card(img, k, hd, sub, where="br", y=1180)  # over the Mediterranean: clear of the port labels
        put(img, f"maps/m13_convoy-record_{chr(97 + i)}.png")

    # ---- 5. The peel-off, dusk, the track stops (section 04) — Celtic Sea
    c5 = Chart(-7.0, 50.9, 12.5)
    b5 = base_chart(c5, data, "ne_10m_land.geojson", grid=1, waterlines=True)

    def celtic_labels(im, ports=("Milford Haven",)):
        label(im, c5, -8.0, 52.6, "IRELAND", "land")
        label(im, c5, -3.6, 52.3, "WALES", "land")
        label(im, c5, -4.4, 50.45, "CORNWALL", "land")
        label(im, c5, -9.7, 50.0, "Celtic Sea", "sea")
        label(im, c5, -5.0, 51.27, "Bristol Channel", "sea", color=VERD + (200,))
        for n in ports:
            label(im, c5, *P[n], n.upper(), "port", dx=24)
        return im

    def celtic(convoy=1.0, peel=0.0, uboat=False, stop=False, onward=True):
        im = b5.copy()
        lay = Layer(c5)
        lay.dot(*P["Milford Haven"], r=11)
        lay.path([(-11.6, 48.3), (-9.4, 49.9), (-7.0, 50.75)], OX, width=9, upto=convoy)
        if onward and convoy >= 1:
            lay.path(HG_ONWARD, OX + (120,), width=9)
        if peel:
            lay.path(PEEL, OX, width=6, dash=(12, 10), upto=peel)
        if uboat:
            lay.diamond(-6.05, 50.78, r=15)
        if stop:
            lay.ring(*WRECK_ILLUS, r=20, color=OX, w=5)
        im = lay.composite(im)
        celtic_labels(im)
        return im

    img = celtic()
    label(img, c5, -9.2, 49.45, "CONVOY HG 107 · ILLUSTRATIVE", "small", color=MUTED, dx=0)
    put(img, "maps/m14_celtic-sea_convoy.png")
    img = dusk(celtic(peel=1.0), 0.26)
    celtic_labels(img)
    label(img, c5, -7.2, 51.35, "TAMPA DETACHED, ALONE", "small", color=OX, dx=0, align="r")
    put(img, "maps/m15_tampa-detached_dusk.png")

    # close-up: dotted track, small U-boat marker
    c6 = Chart(-5.75, 51.22, 3.0)
    b6 = base_chart(c6, data, "ne_10m_land.geojson", grid=0.5)

    def closeup(track=1.0, stop=False, torpedo_card=False):
        im = dusk(b6.copy(), 0.26)
        lay = Layer(c6)
        lay.path(PEEL_TO_MILFORD if not stop else PEEL, OX, width=7, dash=(10, 12), upto=track)
        lay.diamond(-5.95, 50.97, r=18)
        if stop:
            lay.ring(*WRECK_ILLUS, r=22, color=OX, w=6)
        im = lay.composite(im)
        label(im, c6, -5.95, 50.97, "U-BOAT", "small", dx=-30, dy=60, align="r", color=INK)
        label(im, c6, *P["Milford Haven"], "MILFORD HAVEN", "port", dx=24)
        label(im, c6, -7.1, 50.8, "TRACK AND POSITIONS ILLUSTRATIVE", "small", color=MUTED, dx=0)
        if torpedo_card:
            card(im, "20:15", "One torpedo · stern tube", "AS RECORDED IN THE U-BOAT'S WAR DIARY", where="br")
        return im

    put(closeup(), "maps/m16_closeup_track.png")
    put(closeup(torpedo_card=True), "maps/m17_closeup_2015-torpedo.png")
    put(closeup(stop=True), "maps/m18_closeup_track-stops.png")

    # ---- 6. UB-91's four ships (section 06)
    c7 = Chart(-7.0, 50.85, 16)
    b7 = base_chart(c7, data, "ne_10m_land.geojson", grid=1)
    hits = [("HEBBURN", "25 SEP", HEBBURN, "r"), ("TAMPA", "26 SEP · POSITION AS LOGGED BY UB-91", UB91_LOG_TAMPA, "l"),
            ("BALDERSBY", "28 SEP · APPROX.", BALDERSBY, "r"), ("HIRANO MARU", "4 OCT · ABOUT 200 MILES S OF IRELAND · APPROX.", HIRANO_MARU, "l")]
    for n in range(1, 5):
        im = b7.copy()
        lay = Layer(c7)
        for name, when, pos, al in hits[:n]:
            lay.dot(*pos, r=14, color=OX)
        im = lay.composite(im)
        label(im, c7, -8.4, 52.7, "IRELAND", "land")
        label(im, c7, -3.6, 52.35, "WALES", "land")
        label(im, c7, -1.7, 51.0, "ENGLAND", "land")
        label(im, c7, -11.5, 49.9, "Celtic Sea", "sea")
        for name, when, pos, al in hits[:n]:
            label(im, c7, *pos, name, "port", align=al, dx=30, color=OX)
            label(im, c7, *pos, when, "small", align=al, dx=30, dy=56, color=MUTED)
        card(im, "UB-91", "Four ships in ten days", "25 SEPTEMBER – 4 OCTOBER 1918 · SOURCE: UBOAT.NET", where="br")
        put(im, f"maps/m19_ub91-four-ships_{n}.png")

    # ---- 7. North Sea: Hamburg (built) and Harwich (surrender) (sections 04, 06)
    c8 = Chart(3.6, 53.4, 19)
    b8 = base_chart(c8, data, "ne_10m_land.geojson", grid=2)
    for key, place, kick, head, sub, al in (
            ("hamburg", "Hamburg", "UB-91", "Built in Hamburg", "COMMISSIONED 11 APRIL 1918", "l"),
            ("harwich", "Harwich", "21 NOVEMBER 1918", "Harwich", "UB-91 SURRENDERS", "r")):
        im = b8.copy()
        lay = Layer(c8)
        lay.dot(*P[place], r=14, color=OX)
        im = lay.composite(im)
        label(im, c8, -1.8, 52.6, "ENGLAND", "land")
        label(im, c8, 10.0, 52.4, "GERMANY", "land")
        label(im, c8, 5.6, 52.3, "NETHERLANDS", "land")
        label(im, c8, 3.4, 55.2, "North Sea", "sea")
        label(im, c8, *P[place], place.upper(), "port", align=al, dx=30, color=OX)
        card(im, kick, head, sub, where="tr" if key == "harwich" else "tl")
        put(im, f"maps/m20_north-sea_{key}.png")

    # ---- 8. The search (section 08) — every position illustrative except the U-boat's logged one
    c9 = Chart(-5.75, 51.08, 4.6)
    b9 = base_chart(c9, data, "ne_10m_land.geojson", grid=0.5)
    start, end = (-6.85, 50.36), P["Milford Haven"]
    rng = np.random.default_rng(2026)
    wrecks = []
    while len(wrecks) < 52:
        t = rng.random() * 0.80
        lon = start[0] + (end[0] - start[0]) * t + rng.normal(0, 0.34)
        lat = start[1] + (end[1] - start[1]) * t + rng.normal(0, 0.14)
        if any(abs(lon - q[0]) < 0.07 and abs(lat - q[1]) < 0.035 for q in wrecks):
            continue
        # keep to open water inside the frame
        if lat > 51.55 or lon > -4.9 and lat < 50.75 or lon < c9.lon0 + 0.25:
            continue
        wrecks.append((lon, lat))
    # ten "targets": nearest to the line, ordered outward from the U-boat's logged position
    def dist_line(p):
        ax, ay = start
        bx, by = end
        t = ((p[0] - ax) * (bx - ax) + (p[1] - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)
        return math.hypot(p[0] - (ax + t * (bx - ax)), (p[1] - (ay + t * (by - ay))) * 1.6)
    cand = []
    for q in sorted(wrecks, key=dist_line):
        if all(math.hypot(q[0] - r[0], (q[1] - r[1]) * 1.6) > 0.16 for r in cand + [WRECK_ILLUS]):
            cand.append(q)
        if len(cand) == 9:
            break
    targets = sorted(cand, key=lambda p: math.hypot(p[0] - UB91_LOG_TAMPA[0], p[1] - UB91_LOG_TAMPA[1]))
    targets.append(WRECK_ILLUS)

    def search(stage):
        im = b9.copy()
        lay = Layer(c9)
        lay.path([start, end], OX, width=6, dash=(22, 14), upto=1.0 if stage >= 1 else 0.0001)
        lay.dot(*start, r=12, color=OX)
        lay.diamond(*UB91_LOG_TAMPA, r=16)
        if stage == 2:
            for w_ in wrecks:
                lay.wreck(*w_)
        if stage >= 3:
            for w_ in wrecks:
                if w_ not in targets:
                    lay.wreck(*w_, alpha=45)
            for i, t in enumerate(targets):
                lay.wreck(*t, r=26)
        if stage >= 4:
            for t in targets[:9]:
                lay.x_mark(*t, r=26, color=OX)
        if stage >= 5:
            lay.ring(*targets[9], r=46, color=OX, w=7)
        im = lay.composite(im)
        label(im, c9, -5.0, 50.62, "CORNWALL", "land")
        label(im, c9, -4.2, 51.62, "WALES", "land")
        label(im, c9, *P["Newquay"], "NEWQUAY", "port", align="r", dx=26)
        label(im, c9, *P["Milford Haven"], "MILFORD HAVEN", "port", align="r", dx=26, dy=-12)
        label(im, c9, *UB91_LOG_TAMPA, "U-BOAT'S LOGGED POSITION", "small", dx=-28, dy=-26, align="r")
        label(im, c9, *UB91_LOG_TAMPA, "50°40'N 6°19'W", "small", dx=-28, dy=22, align="r", color=MUTED)
        if stage >= 3:
            fnum = font(COND, 46)
            d = ImageDraw.Draw(im)
            for i, t in enumerate(targets):
                x, y = c9.xy(*t)
                draw_text(d, x + 34, y - 26, str(i + 1), fnum, OX if (stage >= 5 and i == 9) else INK)
        if stage == 1:
            card(im, "WHERE THE SEARCH STARTED", "The U-boat's logged position", "ILLUSTRATION · NOT THE REAL WRECK POSITIONS", where="tl", y=230)
        else:
            label(im, c9, -7.55, 50.45, "ILLUSTRATION · NOT THE REAL WRECK POSITIONS", "small", color=MUTED)
        return im

    for s_, nm in ((1, "a_heading"), (2, "b_charted-wrecks"), (3, "c_ten-targets"), (4, "d_nine-misses"),
                   (5, "e_target-ten")):
        put(search(s_), f"maps/m21_search_{nm}.png")

    return made, dict(cornwall=(c, base_cornwall), gib=(c4, b4), c5=(c5, b5))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
