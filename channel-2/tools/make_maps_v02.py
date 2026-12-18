"""Channel-made charts for Last Sounding video 02 (USS Houston).

usage: python3 make_maps_v02.py NE_DIR OUT_DIR
Same chart style and data as make_maps.py (Natural Earth, public domain).
Every chart is an illustration: tracks, arrows and markers show what the
script says, not logged positions. The wreck's position is never shown:
Banten Bay charts have no graticule and use a soft circle.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import (W, H, INK, OX, VERD, MUTED, PANEL, SERIF, ITALIC, COND, COND_M,
                      font, draw_text, text_width, cap_height, sounding_x, save)
from make_maps import Chart, Data, Layer, base_chart, label, card, veil

P = {
    "Newport News": (-76.43, 36.98), "New York": (-74.0, 40.6), "Canal Zone": (-79.9, 9.2),
    "Hawaii": (-157.95, 21.35), "Manila": (120.97, 14.59),
    "Darwin": (130.84, -12.46), "Koepang": (123.58, -10.17), "Tjilatjap": (109.0, -7.73),
    "Surabaya": (112.75, -7.25), "Tandjong Priok": (106.88, -6.10), "Batavia": (106.83, -6.18),
    "Bali": (115.1, -8.4),
}
TOPPERS = (105.83, -5.95)     # Toppers Island light: approximate, drawn as an illustration
WRECK_AREA = (106.14, -5.875)  # soft circle only; never a published position
PERTH_AREA = (106.05, -5.855)


class WrapData(Data):
    """Natural Earth with a copy of the western hemisphere shifted +360°, for Pacific charts."""
    def get(self, key):
        if key not in self._cache:
            rings = super().get(key)
            extra = []
            for a, hole, b in rings:
                if b[0] < 0:
                    a2 = a + np.array([360.0, 0.0])
                    extra.append((a2, hole, (b[0] + 360, b[1], b[2] + 360, b[3])))
            self._cache[key] = rings + extra
        return self._cache[key]


def pt(name, wrap=False):
    lon, lat = P[name]
    return (lon + 360 if wrap and lon < 0 else lon, lat)


def mark(img, c, lon, lat, text, align="l", color=INK, r=11, dx=26, dy=12):
    lay = Layer(c)
    lay.dot(lon, lat, r=r, color=color)
    img = lay.composite(img)
    label(img, c, lon, lat, text, "port", align=align, color=color, dx=dx, dy=dy)
    return img


def illus(img, text="ILLUSTRATION"):
    d = ImageDraw.Draw(img, "RGBA")
    f = font(COND, 40)
    tw = text_width(f, text, 6)
    x, y = W - 150 - tw - 60, 150
    d.rectangle([x, y, x + tw + 60, y + 76], fill=PANEL + (235,), outline=INK + (255,), width=3)
    draw_text(d, x + 30, y + 54, text, f, OX, tracking=6)
    return img


def panel(img, title, rows, shown, sub=None):
    """A list on the chart: names appear one by one, each with a small oxblood mark."""
    d = ImageDraw.Draw(img, "RGBA")
    fk, fn, fs = font(COND, 46), font(SERIF, 92), font(COND_M, 40)
    x0, y0, x1 = W - 1250, 330, W - 170
    y1 = y0 + 170 + 150 * len(rows) + (60 if sub else 0)
    d.rectangle([x0, y0, x1, y1], fill=PANEL + (242,), outline=INK + (255,), width=4)
    d.rectangle([x0, y0, x0 + 14, y1], fill=OX)
    draw_text(d, x0 + 70, y0 + 90, title, fk, OX, tracking=7)
    for i, (name, note) in enumerate(rows[:shown]):
        y = y0 + 220 + i * 150
        sounding_x(d, x0 + 100, y - 34, 22, OX, width=8)
        draw_text(d, x0 + 160, y, name, fn, INK)
        if note:
            draw_text(d, x1 - 60, y - 6, note, fs, MUTED, tracking=4, align="r")
    if sub:
        draw_text(d, x0 + 70, y1 - 40, sub, fs, MUTED, tracking=4)
    return img


def night(img, amount=0.72):
    a = np.asarray(img, np.float32)
    tint = np.array((16, 24, 34), np.float32)
    return Image.fromarray(np.clip(a * (1 - amount) + tint * amount, 0, 255).astype(np.uint8))


def light(img, c, lon, lat, text):
    """A lighthouse symbol: a warm dot with soft rays."""
    lay = Layer(c)
    x, y = lay.p(lon, lat)
    for r, a in ((120, 30), (80, 60), (46, 120)):
        lay.d.ellipse([x - r, y - r, x + r, y + r], fill=(246, 214, 140, a))
    lay.d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(255, 236, 190, 255))
    img = lay.composite(img)
    d = ImageDraw.Draw(img, "RGBA")
    sx, sy = c.xy(lon, lat)
    draw_text(d, sx + 70, sy + 16, text, font(COND, 52), (246, 226, 180), tracking=8)
    return img


def build(ne, out):
    data, wdata = Data(ne), WrapData(ne)

    def put(img, name):
        save(img, os.path.join(out, name))
        print("wrote", name)

    # ---- 1. Across the Pacific, 1931 (section 02)
    c = Chart(196, 20, 200)
    b = base_chart(c, wdata, "ne_50m_land.geojson", grid=30, waterlines=False, bathy=False)
    img = b.copy()
    lay = Layer(c)
    route = [pt("New York", 1), (288.5, 33.0), (287.0, 23.0), (285.6, 19.9), (281.5, 13.0), pt("Canal Zone", 1),
             (275.0, 7.5), (250.0, 16.0),
             pt("Hawaii", 1), (175.0, 20.0), (145.0, 17.5), pt("Manila")]
    lay.path(route, OX, width=7, dash=(26, 18))
    lay.arrow_head(route[-2:], OX)
    img = lay.composite(img)
    img = mark(img, c, *pt("Newport News", 1), "NEWPORT NEWS, VIRGINIA", align="r")
    img = mark(img, c, *pt("Canal Zone", 1), "CANAL ZONE", align="r", dy=60)
    img = mark(img, c, *pt("Hawaii", 1), "HAWAII", dy=-30)
    img = mark(img, c, *pt("Manila"), "MANILA", align="r")
    label(img, c, 200, 4, "Pacific Ocean", "sea")
    label(img, c, 262, 40, "UNITED STATES", "land")
    label(img, c, 118, 34, "CHINA", "land")
    card(img, "1931", "To the Asiatic Fleet", "NEW YORK · CANAL ZONE · HAWAII · MANILA (DANFS)", where="bl")
    put(illus(img, "ILLUSTRATION · NOT A LOGGED TRACK"), "maps/m01_pacific_1931.png")

    # ---- 2. The Netherlands East Indies, February 1942 (section 03)
    c2 = Chart(118, -1, 56)
    b2 = base_chart(c2, data, "ne_50m_land.geojson", grid=10, waterlines=True)

    def indies(img):
        label(img, c2, 123.0, 11.4, "PHILIPPINES", "land")
        label(img, c2, 114.2, 0.6, "BORNEO", "land")
        label(img, c2, 102.0, -0.8, "SUMATRA", "land")
        label(img, c2, 110.2, -7.5, "JAVA", "land", color=INK + (255,))
        label(img, c2, 126.0, -9.4, "TIMOR", "land")
        label(img, c2, 132.5, -14.6, "AUSTRALIA", "land")
        label(img, c2, 112.0, -4.6, "Java Sea", "sea")
        label(img, c2, 104.0, -11.5, "Indian Ocean", "sea")
        return img

    img = indies(b2.copy())
    lay = Layer(c2)
    for a, z in (((111.5, 11.0), (110.0, 3.5)), ((120.0, 12.5), (117.8, 3.0)), ((128.6, 8.0), (126.6, 1.0)),
                 ((104.0, 8.0), (104.5, 2.0))):
        lay.path([a, z], OX + (150,), width=26)
        lay.arrow_head([a, z], OX + (150,), size=70)
    img = lay.composite(img)
    label(img, c2, 106.5, 10.0, "JAPANESE ADVANCE", "small", color=OX)
    card(img, "FEBRUARY 1942", "The Netherlands East Indies", where="bl")
    put(illus(img), "maps/m02_east-indies_1942.png")

    # ---- 3. Darwin to Koepang: the convoy that turned back (section 03)
    c3 = Chart(127.6, -10.6, 14)
    b3 = base_chart(c3, data, "ne_10m_land.geojson", grid=2, waterlines=True)
    img = b3.copy()
    out_leg = [pt("Darwin"), (129.6, -11.6), (128.2, -11.1), (127.2, -10.9)]
    back = [(127.2, -10.9), (128.0, -11.5), (129.4, -12.0), (130.6, -12.3)]
    lay = Layer(c3)
    lay.path([(127.2, -10.9), (125.6, -10.5), pt("Koepang")], MUTED + (160,), width=6, dash=(18, 22))
    lay.path(out_leg, OX, width=9)
    lay.path(back, INK, width=7, dash=(26, 18))
    lay.arrow_head(back, INK)
    lay.x_mark(127.2, -10.9, r=26)
    img = lay.composite(img)
    img = mark(img, c3, *pt("Darwin"), "DARWIN", dy=50)
    img = mark(img, c3, *pt("Koepang"), "KOEPANG (KUPANG)", align="r", dy=-30)
    label(img, c3, 125.5, -9.05, "TIMOR", "land")
    label(img, c3, 132.2, -13.6, "AUSTRALIA", "land")
    label(img, c3, 127.2, -10.9, "CONVOY BOMBED, SECOND DAY OUT", "small", dx=0, dy=-60, align="c", color=OX)
    label(img, c3, 129.0, -12.7, "ORDERED BACK TO DARWIN", "small", dx=0, dy=0, align="c")
    label(img, c3, 128.0, -9.3, "Timor Sea", "sea")
    card(img, "FEBRUARY 1942", "The Timor convoy", where="bl")
    put(illus(img), "maps/m03_darwin-timor_convoy.png")

    # ---- 4. The Java Sea, 27 February 1942 (sections 04, 09)
    c4 = Chart(111.6, -5.4, 13.5)
    b4 = base_chart(c4, data, "ne_10m_land.geojson", grid=2, waterlines=True)

    def javasea(img):
        label(img, c4, 110.5, -7.25, "JAVA", "land")
        label(img, c4, 113.0, -2.3, "BORNEO", "land")
        label(img, c4, 109.6, -4.8, "Java Sea", "sea")
        img = mark(img, c4, *pt("Surabaya"), "SURABAYA", dy=60)
        img = mark(img, c4, *pt("Tandjong Priok"), "TANDJONG PRIOK", dy=-30)
        return img

    def battle(img):
        lay = Layer(c4)
        for k in range(5):
            lay.diamond(111.9 + k * 0.28, -6.15 + k * 0.03, r=15, color=INK)
        for k in range(8):
            lay.diamond(111.6 + (k % 4) * 0.3, -4.55 - (k // 4) * 0.22, r=11, color=MUTED)
        img = lay.composite(img)
        label(img, c4, 112.5, -6.15, "ALLIED STRIKING FORCE", "small", dx=0, dy=80, align="c")
        label(img, c4, 112.05, -4.55, "JAPANESE CONVOY", "small", dx=0, dy=-50, align="c", color=MUTED)
        return img

    jbase = javasea(b4.copy())
    img = battle(jbase.copy())
    card(img, "27 FEBRUARY 1942", "The Java Sea", where="bl")
    put(illus(img), "maps/m04_java-sea_a.png")
    lost = [("De Ruyter", "DUTCH CRUISER"), ("Java", "DUTCH CRUISER"), ("Kortenaer", "DUTCH DESTROYER"),
            ("Electra", "BRITISH DESTROYER"), ("Jupiter", "BRITISH DESTROYER")]
    for n in range(1, 6):
        img = panel(battle(jbase.copy()), "ALLIED SHIPS LOST", lost, n)
        put(illus(img), f"maps/m04_java-sea_b{n}.png")
    for k, upto in ((1, 0.45), (2, 1.0)):
        img = jbase.copy()
        lay = Layer(c4)
        track = [(112.3, -6.0), (111.0, -5.75), (109.5, -5.95), (108.2, -6.0), (107.2, -5.85), (106.9, -6.0)]
        lay.path(track, OX, width=9, upto=upto)
        if upto == 1.0:
            lay.arrow_head(track[-2:], OX)
        img = lay.composite(img)
        if upto == 1.0:
            label(img, c4, 109.5, -5.95, "HOUSTON AND PERTH", "small", dx=0, dy=-70, align="c", color=OX)
        put(illus(img), f"maps/m04_java-sea_c{k}_to-priok.png")
    gone = [("De Ruyter", "GONE"), ("Java", "GONE"), ("Kortenaer", "CUT UP"), ("Exeter", "WRECK HIT")]
    for n in (3, 4):
        img = panel(jbase.copy(), "THE WRECKS, NOVEMBER 2016", gone, n, sub="AS REPORTED BY THE DUTCH GOVERNMENT")
        card(img, "NOVEMBER 2016", "The Java Sea", where="bl")
        put(illus(img), f"maps/m09_java-sea-2016_{n}.png")

    # ---- 5. Tandjong Priok to Sunda Strait, 28 February (section 05)
    c5 = Chart(105.95, -6.0, 2.9)
    b5 = base_chart(c5, data, "ne_10m_land.geojson", grid=0.5, waterlines=True)

    def strait(img, col_land=None):
        label(img, c5, 106.35, -6.55, "JAVA", "land", color=col_land)
        label(img, c5, 105.0, -5.35, "SUMATRA", "land", color=col_land)
        label(img, c5, 105.45, -6.45, "Sunda Strait", "sea")
        label(img, c5, 106.55, -5.55, "Java Sea", "sea")
        return img

    img = strait(b5.copy())
    img = mark(img, c5, *pt("Tandjong Priok"), "TANDJONG PRIOK", align="r", dy=60)
    route = [(106.86, -6.06), (106.6, -5.92), (106.3, -5.84), (106.05, -5.8), (105.9, -5.84), (105.78, -5.98)]
    lay = Layer(c5)
    lay.path(route, OX, width=8, dash=(22, 16))
    lay.arrow_head(route[-2:], OX)
    img = lay.composite(img)
    card(img, "28 FEBRUARY 1942", "Tandjong Priok", "WEST TO SUNDA STRAIT", where="bl")
    put(illus(img), "maps/m05_priok-to-sunda.png")

    dark = night(strait(b5.copy()))
    put(illus(dark.copy(), "ILLUSTRATION · POSITIONS APPROXIMATE"), "maps/m06_night_a.png")
    img = light(dark.copy(), c5, *TOPPERS, "TOPPERS ISLAND")
    put(illus(img, "ILLUSTRATION · POSITIONS APPROXIMATE"), "maps/m06_night_b_toppers.png")
    img = veil(img, 0.0)
    lay = Layer(c5)
    lay.ring(106.14, -5.875, r=150, color=(200, 80, 70, 170), w=5)
    img = lay.composite(img)
    label(img, c5, 106.14, -5.875, "BANTEN BAY", "small", dx=0, dy=-170, align="c", color=(236, 226, 206))
    put(illus(img, "ILLUSTRATION · POSITIONS APPROXIMATE"), "maps/m06_night_c_banten.png")

    # ---- 6. Banten Bay: no coordinates, soft circles only (sections 07, 09, 10)
    c6 = Chart(106.12, -5.95, 0.75)
    b6 = base_chart(c6, data, "ne_10m_land.geojson", grid=5, waterlines=True)

    def soft(img, lon, lat, r, text, color=OX, dy=-130):
        lay = Layer(c6)
        x, y = lay.p(lon, lat)
        R = r * 2
        lay.d.ellipse([x - R, y - R, x + R, y + R], fill=color + (40,), outline=color + (210,), width=12)
        img = lay.composite(img)
        label(img, c6, lon, lat, text, "small", dx=0, dy=dy, align="c", color=color)
        return img

    label(b6, c6, 106.18, -6.08, "JAVA", "land")
    label(b6, c6, 106.2, -5.9, "Banten Bay", "sea")
    img = soft(b6.copy(), *WRECK_AREA, 95, "USS HOUSTON")
    card(img, "BANTEN BAY", "About a mile off the coast", "“ABOUT A MILE OFF INDONESIA’S COAST” · NHHC, 2014",
         where="bl")
    put(illus(img, "ILLUSTRATION · NO COORDINATES"), "maps/m07_banten-bay.png")
    img2 = soft(b6.copy(), *WRECK_AREA, 95, "USS HOUSTON")
    img2 = soft(img2, *PERTH_AREA, 80, "HMAS PERTH", color=INK, dy=150)
    card(img2, "2017", "HMAS Perth", "ABOUT FORTY PER CENT LEFT", where="bl")
    put(illus(img2, "ILLUSTRATION · NO COORDINATES"), "maps/m08_banten-bay_perth.png")
    img3 = soft(b6.copy(), *WRECK_AREA, 95, "USS HOUSTON")
    card(img3, "NOVEMBER 2026", "Banten Bay", where="bl")
    put(illus(img3, "ILLUSTRATION · NO COORDINATES"), "maps/m10_banten-bay_2026.png")
    img4 = soft(b6.copy(), *WRECK_AREA, 95, "USS HOUSTON")
    card(img4, "2026–2028", "Community watch", "THREE COMMUNITY GROUPS AROUND THE BAY", where="bl")
    put(illus(img4, "ILLUSTRATION · NO COORDINATES"), "maps/m10_banten-bay_watch.png")
    img5 = b6.copy()
    lay = Layer(c6)
    lay.x_mark(*WRECK_AREA, r=40)
    img5 = lay.composite(img5)
    put(illus(img5, "ILLUSTRATION · NO COORDINATES"), "maps/m11_banten-bay_x.png")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
