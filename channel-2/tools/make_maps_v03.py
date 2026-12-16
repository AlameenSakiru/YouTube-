"""Channel-made charts for Last Sounding video 03 (SS United States).

usage: python3 make_maps_v03.py NE_DIR OUT_DIR
Same chart style and data as make_maps.py (Natural Earth, public domain).
Every chart is an illustration: routes, arrows and markers show what the
script says, not logged tracks. The reef is never given a position: it is a
soft circle, "about 22 nautical miles off Destin", with no graticule.
"""
import math
import os
import sys

from PIL import ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import W, INK, OX, MUTED, PANEL, COND, font, draw_text, text_width, save
import numpy as np
from make_maps import Chart, Data, Layer, base_chart, label, card, _mask, inv_merc

P = {
    "Philadelphia": (-75.14, 39.92), "Newport News": (-76.43, 36.98), "Norfolk": (-76.29, 36.85),
    "New York": (-74.0, 40.70), "Ambrose": (-73.80, 40.46), "Bishop Rock": (-6.45, 49.87),
    "Tuzla": (29.30, 40.82), "Sevastopol": (33.52, 44.60), "Mobile": (-88.04, 30.69),
    "Destin": (-86.50, 30.39), "Pensacola": (-87.22, 30.42), "Cape May": (-74.95, 38.93),
}
REEF_AREA = (-86.80, 30.13)      # soft circle only: "about 22 nautical miles off Destin"
ORISKANY_AREA = (-87.01, 30.04)  # soft circle only: "about 22 nautical miles off Pensacola"


def great_circle(a, b, n=60):
    """Points along the great circle from a to b (lon, lat in degrees)."""
    (lo1, la1), (lo2, la2) = [(math.radians(x), math.radians(y)) for x, y in (a, b)]
    p1 = (math.cos(la1) * math.cos(lo1), math.cos(la1) * math.sin(lo1), math.sin(la1))
    p2 = (math.cos(la2) * math.cos(lo2), math.cos(la2) * math.sin(lo2), math.sin(la2))
    om = math.acos(sum(x * y for x, y in zip(p1, p2)))
    out = []
    for i in range(n + 1):
        t = i / n
        s1, s2 = math.sin((1 - t) * om) / math.sin(om), math.sin(t * om) / math.sin(om)
        x, y, z = (s1 * u + s2 * v for u, v in zip(p1, p2))
        out.append((math.degrees(math.atan2(y, x)), math.degrees(math.atan2(z, math.hypot(x, y)))))
    return out


def water_route(chart, data, key, waypoints, step=4, keep_off=6.0):
    """A route through open water joining the waypoints: shortest path on a coarse grid of the chart,
    with a cost that rises near land so the line keeps to mid-channel. Returns (lon, lat) points."""
    import heapq
    from scipy import ndimage
    rings = data.rings(key, chart.bbox(pad=2))
    if key == "ne_10m_land.geojson":
        rings += data.rings("ne_10m_minor_islands.geojson", chart.bbox(pad=2))
    m = np.asarray(_mask(chart, rings, s=1), np.float32) / 255
    gh, gw = chart.h // step, chart.w // step
    land = m[:gh * step, :gw * step].reshape(gh, step, gw, step).mean((1, 3)) > 0.5
    comp, n = ndimage.label(~land)
    sizes = ndimage.sum(np.ones_like(comp), comp, range(1, n + 1))
    land = comp != (1 + int(np.argmax(sizes)))   # only water joined to the open sea counts
    dist = ndimage.distance_transform_edt(~land)
    cost = 1.0 + keep_off / (dist + 0.5)

    def to_cell(lon, lat):
        x, y = chart.xy(lon, lat)
        c = (min(gh - 1, max(0, int(y / step))), min(gw - 1, max(0, int(x / step))))
        if land[c]:
            ys, xs = np.nonzero(~land)
            k = np.argmin((ys - c[0]) ** 2 + (xs - c[1]) ** 2)
            c = (int(ys[k]), int(xs[k]))
        return c

    def dijkstra(a, b):
        best = {a: 0.0}
        prev = {}
        q = [(0.0, a)]
        nb = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414),
              (1, 1, 1.414)]
        while q:
            dcur, u = heapq.heappop(q)
            if u == b:
                break
            if dcur > best.get(u, 1e18):
                continue
            for dy, dx, w in nb:
                v = (u[0] + dy, u[1] + dx)
                if not (0 <= v[0] < gh and 0 <= v[1] < gw) or land[v]:
                    continue
                nd = dcur + w * (cost[u] + cost[v]) / 2
                if nd < best.get(v, 1e18):
                    best[v] = nd
                    prev[v] = u
                    heapq.heappush(q, (nd, v))
        path = [b]
        while path[-1] != a:
            path.append(prev[path[-1]])
        return path[::-1]

    cells = []
    for p0, p1 in zip(waypoints[:-1], waypoints[1:]):
        seg = dijkstra(to_cell(*p0), to_cell(*p1))
        cells += seg if not cells else seg[1:]
    xy = np.array([(c[1] * step + step / 2, c[0] * step + step / 2) for c in cells], np.float64)
    k = 9  # smooth the staircase
    if len(xy) > 2 * k:
        pad = np.vstack([np.repeat(xy[:1], k, 0), xy, np.repeat(xy[-1:], k, 0)])
        ker = np.ones(2 * k + 1) / (2 * k + 1)
        xy = np.stack([np.convolve(pad[:, 0], ker, "valid"), np.convolve(pad[:, 1], ker, "valid")], 1)
    xy = xy[::3]
    out = []
    for x, y in xy:
        lon = chart.lon0 + math.degrees(x / chart.k)
        lat = inv_merc(chart.yc - (y - chart.h / 2) / chart.k)
        out.append((lon, lat))
    return out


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


def soft(img, c, lon, lat, r, text, color=OX, dy=-130):
    lay = Layer(c)
    x, y = lay.p(lon, lat)
    R = r * 2
    lay.d.ellipse([x - R, y - R, x + R, y + R], fill=color + (40,), outline=color + (210,), width=12)
    img = lay.composite(img)
    label(img, c, lon, lat, text, "small", dx=0, dy=dy, align="c", color=color)
    return img


def build(ne, out):
    data = Data(ne)

    def put(img, name):
        save(img, os.path.join(out, name))
        print("wrote", name)

    # ---- 1. The Atlantic coast: Philadelphia, New York, Newport News (sections 02, 07)
    c1 = Chart(-75.3, 38.45, 8.0)
    b1 = base_chart(c1, data, "ne_10m_land.geojson", grid=2, waterlines=True)
    img = b1.copy()
    img = mark(img, c1, *P["Newport News"], "NEWPORT NEWS", dy=-20)
    img = mark(img, c1, *P["Philadelphia"], "PHILADELPHIA", align="r")
    img = mark(img, c1, *P["New York"], "NEW YORK")
    label(img, c1, -72.0, 37.6, "Atlantic Ocean", "sea")
    label(img, c1, -78.6, 37.9, "VIRGINIA", "land")
    card(img, "1950–1952", "Built at Newport News", "NEWPORT NEWS SHIPBUILDING AND DRY DOCK COMPANY", where="tl", y=240)
    put(illus(img), "maps/m01_newport-news.png")

    # ---- 2. The Atlantic: Ambrose to Bishop Rock (section 04)
    c2 = Chart(-40.0, 47.0, 82)
    b2 = base_chart(c2, data, "ne_50m_land.geojson", grid=10, waterlines=False)
    # the North Atlantic track runs south of Newfoundland, then close to the great circle
    route = [P["Ambrose"], (-69.5, 40.3), (-60.0, 41.4), (-50.0, 43.4)] + great_circle((-50.0, 43.4), P["Bishop Rock"], 40)[1:]

    def atlantic(img):
        img = mark(img, c2, *P["New York"], "NEW YORK", align="r", dy=50)
        img = mark(img, c2, *P["Bishop Rock"], "BISHOP ROCK", dy=-30)
        label(img, c2, -38.0, 37.0, "Atlantic Ocean", "sea")
        label(img, c2, -96.0, 42.0, "NORTH AMERICA", "land")
        label(img, c2, 4.0, 47.5, "EUROPE", "land")
        return img

    for k, upto in (("a", 0.0), ("b", 1.0)):
        img = atlantic(b2.copy())
        if upto:
            lay = Layer(c2)
            lay.path(route, OX, width=9)
            lay.arrow_head(route[-2:], OX)
            img = lay.composite(img)
            card(img, "EASTBOUND · JULY 1952", "3 days, 10 hours, 40 minutes",
                 "AMBROSE LIGHT VESSEL TO BISHOP ROCK", where="bl")
        else:
            card(img, "3 JULY 1952", "Her maiden voyage", "NEW YORK TO BISHOP ROCK, OFF THE TIP OF ENGLAND", where="bl")
        put(illus(img, "ILLUSTRATION · NOT A LOGGED TRACK"), f"maps/m02_atlantic_{k}.png")
    img = atlantic(b2.copy())
    lay = Layer(c2)
    back = list(reversed(route))
    lay.path(route, OX + (90,), width=7)
    lay.path(back, INK, width=9, dash=(26, 18))
    lay.arrow_head(back[-2:], INK)
    img = lay.composite(img)
    card(img, "WESTBOUND · JULY 1952", "3 days, 12 hours, 12 minutes", "A RECORD BOTH WAYS", where="bl")
    put(illus(img, "ILLUSTRATION · NOT A LOGGED TRACK"), "maps/m02_atlantic_c.png")

    # ---- 3. 1992–1996: Turkey, Ukraine, and back to Philadelphia (section 07)
    c3 = Chart(-20.5, 41.0, 117)
    b3 = base_chart(c3, data, "ne_50m_land.geojson", grid=10, waterlines=False, bathy=False)
    out_leg = [P["Norfolk"], (-60.0, 38.0), (-35.0, 37.0), (-12.0, 36.3), (-5.6, 35.95), (4.0, 37.6),
               (12.0, 37.6), (20.0, 35.6), (25.5, 37.0), (26.2, 40.0), (28.0, 40.75), P["Tuzla"]]
    on_leg = [P["Tuzla"], (29.05, 41.15), (31.0, 42.8), P["Sevastopol"]]
    home = [P["Sevastopol"], (31.0, 42.6), (29.05, 41.15), (26.2, 40.0), (25.0, 36.8), (20.0, 35.4),
            (12.0, 37.3), (4.0, 37.3), (-5.6, 35.85), (-12.0, 36.0), (-35.0, 37.6), (-60.0, 38.6),
            (-73.5, 38.9), P["Philadelphia"]]

    def med(img):
        img = mark(img, c3, *P["Philadelphia"], "PHILADELPHIA", dy=-24)
        img = mark(img, c3, *P["Norfolk"], "NORFOLK", dy=60)
        img = mark(img, c3, *P["Tuzla"], "TUZLA", align="r", dy=60)
        img = mark(img, c3, *P["Sevastopol"], "SEVASTOPOL", align="r", dy=-30)
        label(img, c3, -40.0, 30.0, "Atlantic Ocean", "sea")
        label(img, c3, 18.0, 33.3, "Mediterranean", "sea")
        label(img, c3, 33.0, 42.3, "Black Sea", "sea")
        return img

    steps = [("a", [(out_leg, 1.0, OX)], "1992", "Towed to Turkey", "A SHIPYARD AT TUZLA, NEAR ISTANBUL"),
             ("b", [(out_leg, 1.0, MUTED + (150,)), (on_leg, 1.0, OX)], "1993–1994", "On to Sevastopol, Ukraine",
              "HER ASBESTOS, AND ALMOST ALL HER INTERIOR, STRIPPED OUT"),
             ("c", [(out_leg, 1.0, MUTED + (110,)), (on_leg, 1.0, MUTED + (150,)), (home, 1.0, INK)], "1996",
              "Back across the Atlantic", "TO PIER 82, PHILADELPHIA")]
    for k, legs, kick, head, sub in steps:
        img = med(b3.copy())
        lay = Layer(c3)
        for pts, upto, col in legs:
            lay.path(pts, col, width=8, dash=(24, 16))
        lay.arrow_head(legs[-1][0][-2:], legs[-1][2])
        img = lay.composite(img)
        card(img, kick, head, sub, where="bl")
        put(illus(img, "ILLUSTRATION · NOT A LOGGED TRACK"), f"maps/m03_tow-1992-96_{k}.png")

    # ---- 4. Philadelphia and the Delaware River (sections 07, 09)
    c4 = Chart(-75.2, 39.68, 1.7)
    b4 = base_chart(c4, data, "ne_10m_land.geojson", grid=0.5, waterlines=True)

    def delaware(img):
        label(img, c4, -75.55, 39.98, "PENNSYLVANIA", "land")
        label(img, c4, -74.75, 39.80, "NEW JERSEY", "land")
        label(img, c4, -75.80, 39.50, "DELAWARE", "land")
        label(img, c4, -75.38, 39.48, "Delaware River", "sea")
        return img

    img = delaware(b4.copy())
    img = mark(img, c4, *P["Philadelphia"], "PIER 82, PHILADELPHIA", align="r", color=OX, r=14)
    card(img, "1996–2025", "Pier 82, Philadelphia", "ON THE DELAWARE RIVER · TWENTY-NINE YEARS", where="bl")
    put(illus(img), "maps/m04_pier-82.png")
    c4b = Chart(-75.15, 39.33, 3.2)
    b4b = base_chart(c4b, data, "ne_10m_land.geojson", grid=0.5, waterlines=True)
    river = water_route(c4b, data, "ne_10m_land.geojson",
                        [P["Philadelphia"], (-75.32, 39.10), (-74.70, 38.70)], step=2, keep_off=4.0)
    img = b4b.copy()
    label(img, c4b, -75.85, 39.80, "PENNSYLVANIA", "land")
    label(img, c4b, -74.75, 39.55, "NEW JERSEY", "land")
    label(img, c4b, -75.70, 38.95, "DELAWARE", "land")
    label(img, c4b, -75.10, 39.08, "Delaware Bay", "sea")
    lay = Layer(c4b)
    lay.path(river, OX, width=9, dash=(24, 16))
    lay.arrow_head(river[-2:], OX)
    img = lay.composite(img)
    img = mark(img, c4b, *P["Philadelphia"], "PIER 82, PHILADELPHIA", color=OX, r=14)
    card(img, "19 FEBRUARY 2025", "Leaving Philadelphia", "TRAFFIC ON THE BRIDGES STOPPED AS SHE PASSED", where="bl")
    put(illus(img, "ILLUSTRATION · NOT A LOGGED TRACK"), "maps/m05_delaware.png")

    # ---- 5. The tow: Philadelphia to Mobile (section 09)
    c5 = Chart(-81.5, 31.8, 36.0)
    b5 = base_chart(c5, data, "ne_10m_land.geojson", grid=5, waterlines=True)
    tow = water_route(c5, data, "ne_10m_land.geojson",
                      [P["Philadelphia"], (-74.6, 38.6), (-74.9, 35.0), (-79.8, 26.5), (-81.8, 24.25),
                       (-86.0, 28.5), P["Mobile"]], step=3, keep_off=5.0)

    def coast(img):
        img = mark(img, c5, *P["Philadelphia"], "PHILADELPHIA", align="r", dy=70)
        img = mark(img, c5, *P["Mobile"], "MOBILE, ALABAMA", align="r", dy=60)
        label(img, c5, -84.0, 33.5, "UNITED STATES", "land")
        label(img, c5, -81.6, 27.6, "FLORIDA", "land")
        label(img, c5, -73.0, 30.5, "Atlantic Ocean", "sea")
        label(img, c5, -90.0, 28.2, "The Gulf", "sea")
        return img

    for k, upto in (("a", 0.45), ("b", 1.0)):
        img = coast(b5.copy())
        lay = Layer(c5)
        lay.path(tow, OX, width=9, dash=(24, 16), upto=upto)
        if upto == 1.0:
            lay.arrow_head(tow[-2:], OX)
        img = lay.composite(img)
        if upto == 1.0:
            card(img, "19 FEBRUARY – 3 MARCH 2025", "Twelve days under tow", "PHILADELPHIA TO MOBILE", where="bl")
        else:
            card(img, "FEBRUARY 2025", "South, down the Atlantic coast", where="bl")
        put(illus(img, "ILLUSTRATION · NOT A LOGGED TRACK"), f"maps/m06_tow-to-mobile_{k}.png")

    # ---- 6. The Gulf coast: Mobile, Pensacola, Destin, the reef (sections 08, 10)
    c6 = Chart(-87.2, 30.15, 2.9)
    b6 = base_chart(c6, data, "ne_10m_land.geojson", grid=5, waterlines=True)

    def gulf(img):
        img = mark(img, c6, *P["Mobile"], "MOBILE", align="r")
        img = mark(img, c6, *P["Pensacola"], "PENSACOLA", dy=-26)
        img = mark(img, c6, *P["Destin"], "DESTIN", dy=-26)
        label(img, c6, -86.70, 30.85, "FLORIDA", "land")
        label(img, c6, -88.30, 31.05, "ALABAMA", "land")
        label(img, c6, -86.30, 29.70, "The Gulf", "sea")
        return img

    img = gulf(b6.copy())
    label(img, c6, -86.62, 30.62, "OKALOOSA COUNTY", "small", dx=0, dy=0, align="c", color=OX)
    card(img, "OCTOBER 2024", "Okaloosa County, Florida", "BUYS HER FOR $1 MILLION, TO SINK AS A REEF", where="bl")
    put(illus(img), "maps/m07_okaloosa.png")
    last_tow = [P["Mobile"], (-88.05, 30.25), (-87.8, 30.05), (-87.3, 30.0), REEF_AREA]
    img = gulf(b6.copy())
    lay = Layer(c6)
    lay.path(last_tow, OX, width=9, dash=(24, 16))
    img = lay.composite(img)
    img = soft(img, c6, *REEF_AREA, 70, "ABOUT 22 NAUTICAL MILES OFF DESTIN", dy=150)
    card(img, "9 NOVEMBER 2026", "Her last tow", "FROM MOBILE TO THE REEF SITE", where="bl")
    put(illus(img, "ILLUSTRATION · NO COORDINATES"), "maps/m08_last-tow.png")
    img = gulf(b6.copy())
    img = soft(img, c6, *ORISKANY_AREA, 60, "ORISKANY · SUNK 2006", color=INK, dy=140)
    img = soft(img, c6, *REEF_AREA, 70, "SS UNITED STATES · SUNK 2026", dy=-130)
    card(img, "17 MAY 2006", "The Oriskany", "ABOUT 22 NAUTICAL MILES OFF PENSACOLA", where="bl")
    put(illus(img, "ILLUSTRATION · POSITIONS APPROXIMATE"), "maps/m09_oriskany.png")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
