"""Cards, diagrams and drawings for Last Sounding video 04 (the Java Sea warships).

usage: python3 make_cards_v04.py OUT_DIR
Same house style as make_cards_v02.py and make_cards_v03.py. Everything here is
drawn by the channel: no photos, no footage, nothing that needs permission.
Ship drawings are simplified outlines, labelled ILLUSTRATION; seabed scenes are
labelled RECONSTRUCTION or DIAGRAM and never shown as evidence. Words in
quotation marks are quoted from the sources named under them (see the script's
fact check). No wreck position appears anywhere.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import (W, H, INK, OX, MUTED, PANEL, PAPER, VERD, SERIF, ITALIC, COND, COND_M,
                      font, frame, paper, draw_text, text_width, wrap, sounding_x)
import make_cards as mc
from make_cards_v02 import typed, dark, checklist, figure, slug, MONO
from make_cards_v03 import two_sides

SECTIONS = [
    ("01", "NOVEMBER 2016", "The disappearance"),
    ("02", "FEBRUARY 2017", "The wrong place?"),
    ("03", "27 FEBRUARY 1942", "The man who came looking"),
    ("04", "1 DECEMBER 2002", "The ships were there"),
    ("05", "JUNE 2019", "What was left"),
    ("06", "MAY 2023", "How you steal a warship"),
    ("07", "1945", "Why go to that much trouble?"),
    ("08", "1 MARCH 1942", "Not just two ships"),
    ("09", "14 OCTOBER 2019", "Who did it?"),
    ("10", "DECEMBER 2026", "What's left"),
]

SEA = (214, 222, 214)      # pale verdigris wash for water in cross-sections
BED = (196, 184, 160)      # seabed sand


def corner(img, text):
    """The small label every channel-made picture carries, bottom right."""
    d = ImageDraw.Draw(img)
    f = font(COND, 40)
    tw = text_width(f, text, 6)
    x, y = W - 150 - tw - 60, H - 230
    d.rectangle([x, y, x + tw + 60, y + 76], fill=PANEL, outline=INK, width=3)
    draw_text(d, x + 30, y + 54, text, f, OX, tracking=6)
    return img


def heading(d, text, x=640, y=420):
    draw_text(d, x, y, text, font(COND, 70), OX, tracking=16)
    d.rectangle([x, y + 46, x + 300, y + 56], fill=OX)


# ---------------------------------------------------------------- the cruiser outline

def cruiser(d, x0, wl, L, ink=INK, fill=PANEL, width=7, dashed=False):
    """A simplified 1930s light cruiser in profile, bow to the right. Not a plan of any ship."""
    s = L / 170.0          # px per metre
    hh = 9 * s             # freeboard
    hull = [(x0, wl - hh * 0.8), (x0 + 60 * s, wl - hh * 0.85), (x0 + 120 * s, wl - hh),
            (x0 + 160 * s, wl - hh * 1.25), (x0 + L, wl - hh * 1.45), (x0 + L - 4 * s, wl - hh * 0.4),
            (x0 + L - 12 * s, wl + 5 * s), (x0 + 14 * s, wl + 5.5 * s), (x0 + 3 * s, wl + 2 * s)]
    parts = []
    # superstructure: aft deckhouse, funnel, tower bridge
    parts.append([(x0 + 52 * s, wl - hh * 0.85), (x0 + 52 * s, wl - hh - 6 * s), (x0 + 78 * s, wl - hh - 6 * s),
                  (x0 + 78 * s, wl - hh * 0.9)])
    parts.append([(x0 + 82 * s, wl - hh * 0.92), (x0 + 86 * s, wl - hh - 19 * s), (x0 + 95 * s, wl - hh - 19 * s),
                  (x0 + 95 * s, wl - hh * 0.95)])                              # funnel, a little raked
    parts.append([(x0 + 98 * s, wl - hh * 0.95), (x0 + 98 * s, wl - hh - 8 * s), (x0 + 104 * s, wl - hh - 8 * s),
                  (x0 + 104 * s, wl - hh - 24 * s), (x0 + 112 * s, wl - hh - 24 * s),
                  (x0 + 113 * s, wl - hh - 8 * s), (x0 + 121 * s, wl - hh - 7 * s), (x0 + 121 * s, wl - hh * 1.0)])
    turrets = [(30, 0.85), (40, 0.85), (128, 1.05), (139, 1.12)]
    if dashed:
        for poly in [hull] + parts:
            dash_poly(d, poly, ink, width)
        return
    d.polygon(hull, fill=fill)
    d.line(hull + [hull[0]], fill=ink, width=width, joint="curve")
    for poly in parts:
        d.polygon(poly, fill=fill)
        d.line(poly + [poly[0]], fill=ink, width=width - 1, joint="curve")
    for tx, k in turrets:
        x = x0 + tx * s
        y = wl - hh * k
        d.rounded_rectangle([x - 5 * s, y - 4.2 * s, x + 4 * s, y], radius=int(1.5 * s), fill=fill, outline=ink,
                            width=width - 2)
        gun = 1 if tx > 100 else -1
        d.line([(x + gun * 4 * s, y - 2.6 * s), (x + gun * 13 * s, y - 3.2 * s)], fill=ink, width=width - 1)
    d.line([(x0 + 70 * s, wl - hh - 6 * s), (x0 + 70 * s, wl - hh - 30 * s)], fill=ink, width=width - 2)  # mainmast


def dash_poly(d, poly, col, width, on=34, off=24):
    pts = poly + [poly[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.dist(a, b)
        n = max(1, int(L // (on + off)))
        for k in range(n + 1):
            t0 = k * (on + off) / L
            t1 = min(1, (k * (on + off) + on) / L)
            if t0 >= 1:
                break
            d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                    (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=col, width=width)


def profile_card(name, sub, ruler=None):
    img = mc.base()
    d = ImageDraw.Draw(img)
    L, x0, wl = 2900, (W - 2900) / 2, 1330
    d.line([(x0 - 140, wl), (x0 + L + 140, wl)], fill=VERD, width=5)
    cruiser(d, x0, wl, L)
    if ruler:
        y = wl + 250
        d.line([(x0, y), (x0 + L, y)], fill=INK, width=4)
        for xx in (x0, x0 + L):
            d.line([(xx, y - 50), (xx, y + 50)], fill=INK, width=4)
        draw_text(d, W / 2, y - 40, ruler, font(COND, 96), INK, tracking=12, align="c")
    draw_text(d, W / 2, 430, name, font(SERIF, 170), INK, align="c")
    draw_text(d, W / 2, 540, sub, font(COND, 66), OX, tracking=10, align="c")
    draw_text(d, W / 2, 1880, "ILLUSTRATION · A SIMPLIFIED OUTLINE, NOT A PLAN OF THE SHIP", font(COND_M, 52), MUTED,
              tracking=7, align="c")
    return img


def metals_card():
    img = mc.base()
    d = ImageDraw.Draw(img)
    L, x0, wl = 2900, (W - 2900) / 2, 1250
    d.line([(x0 - 140, wl), (x0 + L + 140, wl)], fill=VERD, width=5)
    cruiser(d, x0, wl, L)
    s = L / 170
    heading(d, "WHAT A CRUISER IS MADE OF", 640, 420)
    for (px, py), (tx, ty), head, sub in [
            ((x0 + 10 * s, wl + 4 * s), (x0 - 4 * s, 1700), "PROPELLERS", "BRONZE"),
            ((x0 + 70 * s, wl - 4 * s), (x0 + 52 * s, 1700), "HULL", "STEEL · THOUSANDS OF TONNES"),
            ((x0 + 118 * s, wl - 22 * s), (x0 + 122 * s, 1700), "CABLES", "COPPER")]:
        d.line([(px, py), (tx + 40, ty - 120)], fill=OX, width=5)
        d.ellipse([px - 16, py - 16, px + 16, py + 16], fill=OX)
        draw_text(d, tx, ty, head, font(SERIF, 110), INK)
        draw_text(d, tx, ty + 80, sub, font(COND, 56), OX, tracking=8)
    draw_text(d, W - 110, H - 104, "ILLUSTRATION · SIMPLIFIED", font(COND_M, 30), MUTED, tracking=3, align="r")
    return img


# ---------------------------------------------------------------- seabed scenes (cross-section)

def seabed(kind):
    """kind: hull (2008), dashed (2016: outline only), empty, x (the channel's mark on an empty bed)."""
    img = paper()
    d = ImageDraw.Draw(img, "RGBA")
    top = 300
    for y in range(top, H - 74):
        t = (y - top) / (H - top)
        c = tuple(int(PAPER[i] * (1 - t * 0.55) + SEA[i] * 0.4 * t + VERD[i] * 0.15 * t) for i in range(3))
        d.line([(74, y), (W - 74, y)], fill=c)
    d.line([(74, top), (W - 74, top)], fill=INK, width=5)
    draw_text(d, 260, top - 34, "SURFACE", font(COND, 50), INK, tracking=10)
    rng = np.random.default_rng(4)
    bed_y = 1620
    xs = np.linspace(74, W - 74, 90)
    ys = bed_y + np.convolve(rng.normal(0, 18, 90), np.ones(7) / 7, mode="same")
    if kind in ("dashed", "empty", "x"):
        # a long shallow depression where something heavy lay
        ys = ys + 60 * np.exp(-((xs - W / 2) / 900) ** 6)
    poly = list(zip(xs, ys)) + [(W - 74, H - 74), (74, H - 74)]
    d.polygon(poly, fill=BED)
    d.line(list(zip(xs, ys)), fill=INK, width=6)
    for _ in range(260):
        x, y = rng.uniform(80, W - 80), rng.uniform(bed_y + 80, H - 90)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=MUTED + (90,))
    L, x0 = 2700, (W - 2700) / 2
    if kind == "hull":
        cruiser(d, x0, bed_y - 70, L, fill=(226, 218, 198))
        label = "RECONSTRUCTION · NOT A PICTURE OF THE WRECK"
    elif kind == "dashed":
        cruiser(d, x0, bed_y - 70, L, ink=OX, width=7, dashed=True)
        label = "RECONSTRUCTION · WHERE A SHIP SHOULD HAVE BEEN"
    else:
        for _ in range(9):   # a few scattered pieces
            x, y = rng.uniform(x0, x0 + L), bed_y + rng.uniform(10, 60)
            w = rng.uniform(30, 90)
            d.polygon([(x, y), (x + w, y - 12), (x + w * 0.8, y + 16), (x - 10, y + 14)], fill=MUTED + (200,))
        if kind == "x":
            sounding_x(d, W / 2, bed_y + 20, 60, OX, width=20)
        label = "RECONSTRUCTION"
    frame(img)
    corner(img, label)
    return img


def rope_scene(with_plate=False):
    img = paper()
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(74, H - 74):
        t = (y - 74) / H
        c = tuple(int(BED[i] * (0.75 + 0.25 * t) + PAPER[i] * 0.25 * (1 - t)) for i in range(3))
        d.line([(74, y), (W - 74, y)], fill=c)
    rng = np.random.default_rng(11)
    for _ in range(900):
        x, y = rng.uniform(80, W - 80), rng.uniform(80, H - 80)
        r = rng.uniform(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=MUTED + (int(rng.uniform(40, 110)),))
    if with_plate:
        px0, py0, px1, py1 = 900, 620, 2900, 1500
        d.polygon([(px0, py0 + 80), (px1 - 60, py0), (px1, py1 - 90), (px0 + 70, py1)], fill=(120, 112, 100),
                  outline=INK)
        d.line([(px0, py0 + 80), (px1 - 60, py0), (px1, py1 - 90), (px0 + 70, py1), (px0, py0 + 80)], fill=INK,
               width=7)
        for k in range(12):   # rivets along the edges
            t = k / 11
            for (ax, ay), (bx, by) in (((px0 + 40, py0 + 120), (px1 - 90, py0 + 50)),
                                       ((px0 + 100, py1 - 60), (px1 - 40, py1 - 130))):
                x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(90, 84, 76), outline=INK, width=3)
        # rope round the plate
        for off in (-40, 0, 40):
            pts = [(px0 - 300, 1240 + off), (px0 + 300, 1080 + off), (1900, 900 + off), (2500, 760 + off),
                   (px1 + 250, 650 + off)]
            rope_line(d, pts, 26)
        label = "RECONSTRUCTION · ROPE TIED AROUND A STEEL PLATE"
    else:
        cx, cy = W / 2, H / 2 + 60
        pts = []
        for k in range(900):
            a = k / 900 * 2 * math.pi * 4.5
            r = 200 + 55 * a / (2 * math.pi)
            pts.append((cx + r * math.cos(a) * 1.35, cy + r * math.sin(a) * 0.62))
        pts += [(pts[-1][0] + 300, pts[-1][1] + 60), (W - 300, H - 300)]
        rope_line(d, pts, 30)
        label = "RECONSTRUCTION · THICK ROPE ON THE SEABED"
    frame(img)
    corner(img, label)
    return img


def rope_line(d, pts, w):
    d.line(pts, fill=(70, 58, 40), width=w + 8, joint="curve")
    d.line(pts, fill=(176, 150, 104), width=w, joint="curve")
    # the twist of the strands
    for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
        L = math.dist((ax, ay), (bx, by))
        n = int(L // (w * 0.9))
        for k in range(n):
            t = k / max(1, n)
            x, y = ax + (bx - ax) * t, ay + (by - ay) * t
            nx, ny = -(by - ay) / L * w * 0.45, (bx - ax) / L * w * 0.45
            d.line([(x - nx, y - ny), (x + nx * 0.6 + (bx - ax) / L * w * 0.5, y + ny * 0.6 + (by - ay) / L * w * 0.5)],
                   fill=(110, 92, 62), width=4)


# ---------------------------------------------------------------- sonar look (reconstruction)

def sonar(kind):
    """A side-scan sonar strip in the usual amber, drawn: 'ship' shows a hull shape, 'groove' only a groove."""
    rng = np.random.default_rng(21)
    h, w = H, W
    base = rng.normal(0, 1, (h // 6, w // 6)).astype(np.float32)
    img = np.asarray(Image.fromarray(((base - base.min()) / np.ptp(base) * 255).astype(np.uint8))
                     .resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = w / 2
    dist = np.abs(xx - cx)
    inten = 0.25 + 0.55 * np.clip(dist / (w * 0.45), 0, 1) ** 0.6
    inten = inten * (0.6 + 0.6 * img)
    inten[dist < 70] = 0.04                                         # the nadir (water column)
    hx, top, ln = cx + 620, h / 2 - 820, 1640
    t = (yy - top) / ln                       # 0 at the bow (top), 1 at the stern
    tc = np.clip(t, 0, 1)
    halfw = 190 * np.where(tc < 0.3, np.sqrt(tc / 0.3), np.where(tc > 0.93, np.sqrt((1 - tc) / 0.07), 1.0))
    inside = (t >= 0) & (t <= 1)
    hull = inside & (np.abs(xx - hx) < halfw)
    if kind == "ship":
        inten[hull] = inten[hull] * 0.35 + 0.6
        tower = (((t > 0.33) & (t < 0.42)) | ((t > 0.47) & (t < 0.58))) & (np.abs(xx - hx) < halfw * 0.55)
        inten[tower] = 0.98
        rim = inside & (np.abs(np.abs(xx - hx) - halfw) < 14)
        inten[rim] = 1.0
        tall = 200 + 190 * np.exp(-((t - 0.375) / 0.05) ** 2) + 210 * np.exp(-((t - 0.525) / 0.06) ** 2)
        shadow = inside & (xx >= hx + halfw) & (xx < hx + halfw + tall * (halfw / 190))
        inten[shadow] *= 0.12
    else:
        groove = inside & (np.abs(xx - hx) < halfw * 1.1)
        inten[groove] *= 0.4
        edge = inside & (np.abs(xx - hx) >= halfw * 1.1) & (np.abs(xx - hx) < halfw * 1.1 + 26)
        inten[edge] = inten[edge] * 0.4 + 0.55
        lee = inside & (xx >= hx + halfw * 1.1 + 26) & (xx < hx + halfw * 1.1 + 110)
        inten[lee] *= 0.6
    inten = np.clip(inten, 0, 1)
    col = np.stack([inten * 235, inten * 170, inten * 60], -1)
    out = Image.fromarray(col.astype(np.uint8), "RGB").filter(ImageFilter.GaussianBlur(5))
    d = ImageDraw.Draw(out)
    fl = font(COND, 46)
    draw_text(d, 140, 160, "SIDE-SCAN SONAR", fl, (235, 200, 120), tracking=10)
    note = ("RECONSTRUCTION · HOW A SONAR PICTURE OF A WRECK LOOKS" if kind == "ship" else
            "RECONSTRUCTION · \"ONLY A GROOVE\", AS THEO DOORMAN DESCRIBED IT")
    draw_text(d, W - 140, H - 120, note, fl, (235, 200, 120), tracking=6, align="r")
    return out


# ---------------------------------------------------------------- diagrams

def water_section(top=360, bed=1700):
    img = paper()
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(top, min(bed, H - 74)):
        t = (y - top) / (bed - top)
        c = tuple(int(PAPER[i] * (1 - t * 0.6) + (VERD[i] * 0.55) * t * 0.6) for i in range(3))
        d.line([(74, y), (W - 74, y)], fill=c)
    d.line([(74, top), (W - 74, top)], fill=INK, width=5)
    if bed < H - 74:
        d.rectangle([74, bed, W - 74, H - 74], fill=BED)
        d.line([(74, bed), (W - 74, bed)], fill=INK, width=6)
    return img, d


def boat(d, x, y, s=1.0, crane=False):
    d.polygon([(x - 260 * s, y - 40 * s), (x + 300 * s, y - 40 * s), (x + 240 * s, y + 40 * s),
               (x - 230 * s, y + 40 * s)], fill=PANEL, outline=INK)
    d.line([(x - 260 * s, y - 40 * s), (x + 300 * s, y - 40 * s), (x + 240 * s, y + 40 * s),
            (x - 230 * s, y + 40 * s), (x - 260 * s, y - 40 * s)], fill=INK, width=6)
    d.rectangle([x - 150 * s, y - 120 * s, x + 20 * s, y - 40 * s], fill=PANEL, outline=INK, width=6)
    if crane:
        d.line([(x + 120 * s, y - 40 * s), (x + 120 * s, y - 260 * s)], fill=INK, width=10)
        d.line([(x + 120 * s, y - 250 * s), (x + 420 * s, y - 330 * s)], fill=INK, width=10)
        return (x + 420 * s, y - 330 * s)
    return None


def sidescan():
    img, d = water_section(top=600)
    bx, by = 900, 600
    boat(d, bx, by)
    fx, fy = 1500, 960
    d.line([(bx - 250, by), (fx, fy)], fill=INK, width=4)
    d.rounded_rectangle([fx - 80, fy - 26, fx + 80, fy + 26], radius=20, fill=OX)
    for k in range(9):
        a = math.radians(12 + k * 9)
        L = min((1700 - fy) / math.sin(a), (W - 80 - fx) / math.cos(a))
        d.line([(fx, fy), (fx + L * math.cos(a), fy + L * math.sin(a))], fill=OX + (60,), width=6)
    L = 1500
    cruiser(d, 2050, 1640, L, fill=(226, 218, 198), width=6)
    draw_text(d, 1500, 1080, "TOWED SONAR", font(COND, 56), OX, tracking=10, align="c")
    draw_text(d, 2800, 1850, "A HULL SHAPE ON THE SEABED", font(COND, 56), INK, tracking=10, align="c")
    heading(d, "SIDE-SCAN SONAR", 640, 220)
    frame(img)
    corner(img, "DIAGRAM")
    return img


def depth_m():
    img, d = water_section(top=330, bed=H)
    top, bot = 330, 1960                 # surface and 80 m
    m = lambda v: top + (bot - top) * v / 80
    sx = 520
    d.line([(sx, top), (sx, bot)], fill=INK, width=5)
    for v in range(0, 81, 10):
        y = m(v)
        d.line([(sx - 40, y), (sx, y)], fill=INK, width=5)
        draw_text(d, sx - 60, y + 20, f"{v} M", font(COND, 56), INK, tracking=4, align="r")
    draw_text(d, 600, top - 30, "SURFACE", font(COND, 54), INK, tracking=10)
    d.line([(sx, m(40)), (W - 200, m(40))], fill=VERD, width=8)
    draw_text(d, W - 220, m(40) - 40, "MOST SPORT DIVERS STAY ABOVE 40 METRES", font(COND, 76), VERD, tracking=8,
              align="r")
    draw_text(d, W - 220, m(52), "DEEPER: SPECIAL BREATHING GAS · LONG DECOMPRESSION STOPS", font(COND_M, 56), INK,
              tracking=6, align="r")
    d.line([(sx, m(69)), (W - 200, m(69))], fill=OX, width=9)
    draw_text(d, W - 220, m(69) - 40, "THE WRECKS · MORE THAN 60 METRES DOWN", font(COND, 82), OX, tracking=10,
              align="r")
    frame(img)
    draw_text(d, W - 110, H - 104, "DIAGRAM · TO SCALE BY DEPTH", font(COND_M, 30), MUTED, tracking=3, align="r")
    return img


def scale_pitches():
    img = mc.base()
    d = ImageDraw.Draw(img)
    heading(d, "LAID END TO END, TO SCALE", 400, 380)
    px = 3000 / 330           # px per metre
    x0, y = 420, 900
    cruiser(d, x0, y, 170 * px, width=6)
    cruiser(d, x0 + 170 * px, y, 155 * px, width=6)
    draw_text(d, x0 + 85 * px, y + 150, "DE RUYTER · ABOUT 170 M (558 FT)", font(COND, 58), INK, tracking=6,
              align="c")
    draw_text(d, x0 + (170 + 77) * px, y + 150, "JAVA · ABOUT 155 M (509 FT)", font(COND, 58), INK, tracking=6,
              align="c")
    yp = 1350
    for k in range(3):
        a = x0 + k * 105 * px
        b = a + 105 * px
        d.rectangle([a, yp, b, yp + 68 * px], fill=(200, 214, 190), outline=INK, width=6)
        mid = (a + b) / 2
        d.line([(mid, yp), (mid, yp + 68 * px)], fill=INK, width=4)
        r = 9.15 * px
        d.ellipse([mid - r, yp + 34 * px - r, mid + r, yp + 34 * px + r], outline=INK, width=4)
    draw_text(d, x0 + 157 * px, yp + 68 * px + 110, "THREE FOOTBALL PITCHES · ABOUT 315 M", font(COND, 58), INK,
              tracking=6, align="c")
    draw_text(d, W - 110, H - 104, "DIAGRAM · SIMPLIFIED OUTLINES", font(COND_M, 30), MUTED, tracking=3, align="r")
    return img


def survey_diagram():
    img, d = water_section(top=600)
    bx, by = 1300, 600
    boat(d, bx, by, 1.2)
    for k in range(15):
        a = math.radians(55 + k * 5)
        L = (1700 - by) / math.sin(a)
        d.line([(bx, by + 40), (bx + L * math.cos(a), by + 40 + L * math.sin(a))], fill=OX + (70,), width=6)
    rx, ry = 2700, 1350
    d.line([(bx + 300, by), (2200, 1000), (rx, ry)], fill=INK, width=5, joint="curve")
    d.rounded_rectangle([rx - 120, ry - 70, rx + 120, ry + 70], radius=24, fill=PANEL, outline=INK, width=6)
    d.ellipse([rx + 60, ry - 30, rx + 110, ry + 20], fill=OX)
    draw_text(d, bx, 1550, "MULTIBEAM ECHOSOUNDER · MAPS THE SEABED IN 3D", font(COND, 54), OX, tracking=8,
              align="c")
    draw_text(d, rx, ry + 170, "ROV · AN UNDERWATER CAMERA ROBOT", font(COND, 54), INK, tracking=8, align="c")
    heading(d, "THE JOINT SURVEY · JUNE 2019", 640, 220)
    frame(img)
    corner(img, "DIAGRAM")
    return img


def plan_scene(kind="site"):
    """Plan view of a stripped site, multibeam-style shading. kind: site (2019) or hole (Exeter, 2016)."""
    rng = np.random.default_rng(31)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = rng.normal(0, 1, (H // 40, W // 40)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n - n.min()) / np.ptp(n) * 255).astype(np.uint8))
                   .resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)), np.float32) / 255
    depth = 0.55 + 0.05 * n
    cx, cy = W / 2, H / 2
    if kind == "site":
        for k, (ox, oy, ang, ln) in enumerate([(-500, -150, 0.12, 1500), (200, 180, -0.05, 1700), (900, -80, 0.2, 900)]):
            c, s = math.cos(ang), math.sin(ang)
            u = (xx - cx - ox) * c + (yy - cy - oy) * s
            v = -(xx - cx - ox) * s + (yy - cy - oy) * c
            depth -= 0.22 * np.exp(-(v / 70) ** 2) * np.clip((ln / 2 - np.abs(u)) / 120, 0, 1)
        for _ in range(14):
            hx, hy = cx + rng.uniform(-1300, 1300), cy + rng.uniform(-550, 550)
            depth -= 0.25 * np.exp(-(((xx - hx) ** 2 + (yy - hy) ** 2) / rng.uniform(30, 70) ** 2))
    else:
        u, v = (xx - cx) / 1300, (yy - cy) / 330
        depth -= 0.25 * np.exp(-(u ** 2 + v ** 2) ** 3)
    gx = np.gradient(depth, axis=1)
    shade = np.clip(0.8 + gx * 500, 0, 1.2)
    t = np.clip((depth - 0.25) / 0.5, 0, 1)
    lo, hi = np.array((40, 70, 110), np.float32), np.array((120, 190, 170), np.float32)
    col = (lo * (1 - t[..., None]) + hi * t[..., None]) * shade[..., None]
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img, "RGBA")
    if kind == "site":
        for _ in range(26):  # scattered metal
            x, y = cx + rng.uniform(-1400, 1400), cy + rng.uniform(-600, 600)
            w = rng.uniform(20, 70)
            d.polygon([(x, y), (x + w, y - 10), (x + w * 0.7, y + 18), (x - 8, y + 12)], fill=(220, 220, 210, 230))
        for _ in range(5):   # rope
            x, y = cx + rng.uniform(-1200, 1200), cy + rng.uniform(-500, 500)
            pts = [(x + k * 30, y + 25 * math.sin(k * 0.7)) for k in range(14)]
            d.line(pts, fill=(240, 200, 120, 255), width=8, joint="curve")
        legend = [("TRENCHES", (40, 70, 110)), ("HOLES", (40, 70, 110)), ("METAL", (220, 220, 210)),
                  ("ROPE", (240, 200, 120))]
        note = "DIAGRAM · BASED ON THE 2019 SURVEY'S FINDINGS · NOT A SURVEY IMAGE"
        head = "WHAT THE SURVEY FOUND"
    else:
        legend = []
        note = "RECONSTRUCTION · AFTER THE 2016 REPORTS · NOT A SURVEY IMAGE"
        head = "WHERE EXETER LAY: A HOLE IN THE SEABED"
    d.rectangle([150, 150, 150 + text_width(font(COND, 64), head, 12) + 100, 270], fill=PANEL + (235,),
                outline=INK, width=4)
    draw_text(d, 200, 236, head, font(COND, 64), OX, tracking=12)
    y = 380
    for name, c in legend:
        d.rectangle([170, y - 40, 230, y + 10], fill=c + (255,), outline=(240, 240, 230), width=3)
        draw_text(d, 260, y + 6, name, font(COND, 52), (240, 236, 224), tracking=8)
        y += 90
    draw_text(d, W - 140, H - 120, note, font(COND, 44), (240, 236, 224), tracking=6, align="r")
    return img


def method_step(n):
    img, d = water_section(top=900, bed=1780)
    heading(d, f"SUSPECTED METHOD · STEP {n} OF 4", 640, 230)
    texts = {1: "A SHIP ANCHORS ABOVE THE WRECK", 2: "A HEAVY BLOCK IS DROPPED ON THE HULL",
             3: "THE HULL BREAKS INTO PIECES", 4: "A CRANE LIFTS THE PIECES ABOARD"}
    draw_text(d, 640, 410, texts[n], font(SERIF, 96), INK)
    tip = boat(d, 1300, 900, 1.3, crane=True)
    d.line([(1300 - 300, 900 + 40), (900, 1780)], fill=INK, width=4)          # anchor line
    L, x0, wl = 2200, 1400, 1720
    if n < 3:
        cruiser(d, x0, wl, L, fill=(226, 218, 198), width=6)
    else:
        s = L / 170
        rng = np.random.default_rng(5)
        for k in range(7):
            a = x0 + k * L / 7
            off = rng.uniform(-30, 30)
            d.polygon([(a + 20, wl - 70 + off), (a + L / 7 - 30, wl - 90 - off), (a + L / 7 - 10, wl + 20),
                       (a + 10, wl + 30)], fill=(206, 198, 178), outline=INK)
            d.line([(a + 20, wl - 70 + off), (a + L / 7 - 30, wl - 90 - off), (a + L / 7 - 10, wl + 20),
                    (a + 10, wl + 30), (a + 20, wl - 70 + off)], fill=INK, width=5)
    if n >= 2:
        by = 1450 if n == 2 else 1250
        target_x = 2350
        d.line([tip, (target_x, by)], fill=INK, width=5)
        d.rectangle([target_x - 90, by, target_x + 90, by + 150], fill=INK)
        if n == 2:
            for k in range(3):
                d.line([(target_x - 60 + k * 60, by + 190), (target_x - 60 + k * 60, by + 250)], fill=OX, width=8)
    if n == 4:
        px, py = tip[0], 720
        d.line([tip, (px, py)], fill=INK, width=5)
        d.polygon([(px - 120, py), (px + 120, py - 20), (px + 130, py + 60), (px - 110, py + 70)],
                  fill=(206, 198, 178), outline=INK)
        d.line([(px - 120, py), (px + 120, py - 20), (px + 130, py + 60), (px - 110, py + 70), (px - 120, py)],
               fill=INK, width=5)
        for k in range(4):
            rope_line(d, [(1600 + k * 300, 1790 + 20 * (k % 2)), (1700 + k * 300, 1760), (1780 + k * 300, 1800)],
                      10)
    frame(img)
    corner(img, "DIAGRAM · BASED ON THE DUTCH HERITAGE AGENCY'S 2019 DESCRIPTION")
    return img


def grab_ship():
    img = mc.base()
    d = ImageDraw.Draw(img)
    wl = 1350
    d.line([(300, wl), (W - 300, wl)], fill=VERD, width=5)
    x0, x1 = 700, 3200
    hull = [(x0, wl - 160), (x1 - 80, wl - 160), (x1, wl - 230), (x1 - 40, wl + 80), (x0 + 40, wl + 80)]
    d.polygon(hull, fill=PANEL)
    d.line(hull + [hull[0]], fill=INK, width=7)
    d.rectangle([x0 + 40, wl - 420, x0 + 380, wl - 160], fill=PANEL, outline=INK, width=7)   # bridge aft
    for k in range(4):   # hatches
        a = x0 + 520 + k * 520
        d.rectangle([a, wl - 200, a + 380, wl - 160], fill=PANEL, outline=INK, width=6)
    cx = 1900
    d.line([(cx, wl - 160), (cx, wl - 700)], fill=INK, width=16)
    tip = (cx + 900, wl - 830)
    d.line([(cx, wl - 650), tip], fill=INK, width=14)
    gx, gy = tip[0], wl + 260
    d.line([tip, (gx, gy - 120)], fill=INK, width=5)
    d.polygon([(gx - 120, gy - 120), (gx + 120, gy - 120), (gx + 70, gy + 60), (gx, gy + 20), (gx - 70, gy + 60)],
              fill=INK)
    draw_text(d, gx + 170, gy - 40, "THE GRAB", font(COND, 60), OX, tracking=10)
    draw_text(d, cx - 60, wl - 560, "A LARGE CRANE", font(COND, 60), OX, tracking=10, align="r")
    draw_text(d, W / 2, 330, "A crane fitted with a grab", font(SERIF, 150), INK, align="c")
    draw_text(d, W / 2, 1850, "ILLUSTRATION · A GENERIC SHIP OF THIS KIND, NOT CHUAN HONG 68", font(COND_M, 52), MUTED,
              tracking=7, align="c")
    return img


def radiation_graph():
    img = mc.base()
    d = ImageDraw.Draw(img)
    heading(d, "MAN-MADE RADIATION IN THE AIR, ABOVE NATURAL LEVELS", 520, 360)
    x0, x1, y0, y1 = 620, 3300, 640, 1700
    d.line([(x0, y1), (x1, y1)], fill=INK, width=5)
    d.line([(x0, y0), (x0, y1)], fill=INK, width=5)
    yr = lambda y: x0 + (x1 - x0) * (y - 1940) / (2010 - 1940)
    for y in range(1940, 2011, 10):
        d.line([(yr(y), y1), (yr(y), y1 + 30)], fill=INK, width=4)
        draw_text(d, yr(y), y1 + 100, str(y), font(COND, 54), INK, tracking=4, align="c")
    pts = []
    for k in range(400):
        y = 1940 + 70 * k / 399
        if y < 1945:
            v = 0
        elif y < 1963:
            v = ((y - 1945) / 18) ** 2.2
        else:
            v = 0.045 + 0.955 * math.exp(-(y - 1963) / 7.0)
        pts.append((yr(y), y1 - (y1 - y0) * 0.9 * v))
    d.line(pts, fill=OX, width=10, joint="curve")
    px, py = yr(1963), y1 - (y1 - y0) * 0.9
    d.ellipse([px - 20, py - 20, px + 20, py + 20], fill=OX)
    draw_text(d, px + 50, py + 20, "PEAK · 1963", font(COND, 66), OX, tracking=8)
    qx = yr(2008)
    qy = pts[-1][1] - 6
    d.ellipse([qx - 18, qy - 18, qx + 18, qy + 18], fill=INK)
    draw_text(d, qx, qy - 70, "NEAR NATURAL BY 2008", font(COND, 58), INK, tracking=6, align="r")
    sx = yr(1945)
    d.line([(sx, y0), (sx, y1)], fill=MUTED, width=3)
    draw_text(d, sx + 20, y0 + 40, "1945 · FIRST ATOMIC TESTS", font(COND_M, 50), MUTED, tracking=6)
    draw_text(d, W - 110, H - 104, "DIAGRAM · SHAPE SIMPLIFIED", font(COND_M, 30), MUTED, tracking=3, align="r")
    return img


def nodive_chart():
    img = paper()
    d = ImageDraw.Draw(img, "RGBA")
    rng = np.random.default_rng(8)
    for k in range(14):   # depth-contour feel, no numbers
        pts = [(x, 300 + k * 120 + 40 * math.sin(x / 400 + k)) for x in range(74, W - 74, 40)]
        d.line(pts, fill=VERD + (90,), width=3)
    poly = [(1200, 600), (2500, 520), (2850, 1100), (2400, 1650), (1300, 1550), (1000, 1050)]
    d.polygon(poly, fill=OX + (36,))
    d.line(poly + [poly[0]], fill=OX, width=8)
    for k in range(-30, 60):
        x = 900 + k * 50
        d.line([(x, 500), (x + 900, 1700)], fill=OX + (40,), width=3)
    msk = Image.new("L", (W, H), 0)
    ImageDraw.Draw(msk).polygon(poly, fill=255)
    base = paper()
    bd = ImageDraw.Draw(base, "RGBA")
    for k in range(14):
        pts = [(x, 300 + k * 120 + 40 * math.sin(x / 400 + k)) for x in range(74, W - 74, 40)]
        bd.line(pts, fill=VERD + (90,), width=3)
    img = Image.composite(img, base, msk)
    d = ImageDraw.Draw(img, "RGBA")
    d.line(poly + [poly[0]], fill=OX, width=8)
    for i, ln in enumerate(["NO DIVING", "NO ANCHORING", "NO FISHING"]):
        draw_text(d, 1900, 1000 + i * 120, ln, font(COND, 92), OX, tracking=18, align="c")
    draw_text(d, 1900, 860, "WAR GRAVE", font(SERIF, 120), INK, align="c")
    frame(img)
    corner(img, "DIAGRAM · NOT A REAL CHART · NO POSITIONS")
    return img


def sites(state):
    """Two wreck sites as plain circles, no geography. state: records, swapped, gone."""
    img = mc.base()
    d = ImageDraw.Draw(img)
    heading(d, "TWO WRECK SITES", 640, 420)
    names = {"records": ("DE RUYTER", "JAVA"), "swapped": ("JAVA", "DE RUYTER"), "gone": ("SHIP GONE", "SHIP GONE")}[state]
    sub = {"records": "AS NAMED FROM THE RECORDS", "swapped": "THE OTHER WAY ROUND", "gone": "EITHER WAY"}[state]
    for k, (cx, nm) in enumerate(zip((1250, 2600), names)):
        cy = 1200
        r = 300
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=7, fill=PANEL)
        draw_text(d, cx, cy - 120, f"SITE {'AB'[k]}", font(COND, 60), MUTED, tracking=12, align="c")
        draw_text(d, cx, cy + 40, nm, font(SERIF, 104), OX if state != "records" else INK, align="c")
        if state == "gone":
            sounding_x(d, cx, cy + 160, 40, OX, width=14)
    draw_text(d, W / 2, 1720, sub, font(COND, 80), INK, tracking=14, align="c")
    draw_text(d, W - 110, H - 104, "DIAGRAM · NOT A MAP · NO POSITIONS", font(COND_M, 30), MUTED, tracking=3,
              align="r")
    return img


def title_card(n):
    img = mc.base()
    d = ImageDraw.Draw(img)
    sounding_x(d, W / 2, 360, 54, OX, width=18)
    draw_text(d, W / 2, 640, "Last Sounding", font(SERIF, 230), INK, align="c")
    draw_text(d, W / 2, 770, "No. 04 · THE JAVA SEA WARSHIPS", font(COND, 76), OX, tracking=18, align="c")
    qs = ["Were the ships really gone?",
          "How do you steal a warship from the bottom of the sea?",
          "And who did it?"]
    for i, q in enumerate(qs[:n]):
        y = 1150 + i * 250
        draw_text(d, 560, y, str(i + 1), font(SERIF, 150), OX)
        draw_text(d, 720, y - 10, q, font(SERIF, 92), INK)
    return img


def quote_dual(dutch, english, source):
    """A typed slip with the Dutch words, the English under them."""
    img = typed(dutch, source)
    d = ImageDraw.Draw(img)
    f = font(ITALIC, 76)
    lines = wrap(english, f, 2600)
    y = H - 250 - (len(lines) - 1) * 96
    for i, ln in enumerate(lines):
        draw_text(d, W / 2, y + i * 96, ln, f, MUTED, align="c")
    return img


def build(out):
    mc.OUT = out
    put = mc.put

    for n, date, title in SECTIONS:
        put(mc.section_title(date, title), f"cards/c00_section-{n}_{slug(date)}.png")

    S = mc.stack
    # 01
    put(profile_card("De Ruyter", "DUTCH LIGHT CRUISER · LOST 1942", "ABOUT 170 METRES · MORE THAN 550 FEET"),
        "cards/c01_de-ruyter-profile.png")
    put(figure("1942 → 2008", "66", "YEARS ON THE SEABED"), "cards/c01_66-years.png")
    put(S([("kicker", "NOVEMBER 2016"), ("head", "An expedition goes back"), ("rule",),
           ("sub", "TO RECORD AND FILM THE WRECKS")]), "cards/c01_nov-2016.png")
    put(S([("kicker", "ON BOARD"), ("head", "Theo Doorman, aged 81"), ("rule",),
           ("sub", "SON OF REAR ADMIRAL KAREL DOORMAN · LOST WITH DE RUYTER, 1942")]), "cards/c01_theo-81.png")
    put(sonar("groove"), "cards/c01_sonar-groove.png")
    put(dark(["She wasn't there."]), "cards/c01_wasnt-there.png")
    put(seabed("dashed"), "cards/c01_seabed-dashed.png")
    put(checklist("NOVEMBER 2016", [("", ["De Ruyter · gone", "Java · gone", "Kortenaer · partly gone"])], 3),
        "cards/c01_three-ships.png")
    put(quote_dual("Van de 3 wrakken resteert naar schatting 5 procent tot 15 procent.",
                   "\u201cOf the 3 wrecks, an estimated 5 to 15 per cent remains.\u201d",
                   "DUTCH CULTURAL HERITAGE AGENCY · OCTOBER 2019"), "cards/c01_5-15-dutch.png")
    put(rope_scene(), "cards/c01_rope.png")
    for k in (1, 2, 3):
        put(title_card(k), f"cards/c01_title_{k}.png")

    # 02
    for st in ("records", "swapped", "gone"):
        put(sites(st), f"cards/c02_sites-{st}.png")
    put(S([("kicker", "JAKARTA · 6–9 FEBRUARY 2017"), ("head", "Dutch and Indonesian experts"), ("rule",),
           ("sub", "A JOINT CHECK OF THE SURVEY DATA")]), "cards/c02_jakarta.png")
    put(typed("These are certainly the shipwrecks of De Ruyter, Java and Kortenaer.",
              "JOINT VERIFICATION REPORT · 9 FEBRUARY 2017"), "cards/c02_certainly.png")
    put(checklist("SIGNS OF SALVAGE", [("", ["Large trenches", "Leftover pieces of metal"])], 2),
        "cards/c02_signs.png")
    put(S([("head", "The place wasn't wrong."), ("rule",), ("italic", "The ships were gone.")]),
        "cards/c02_not-wrong.png")

    # 03
    put(S([("kicker", "27–28 FEBRUARY 1942 · LOST"), ("head_s", "De Ruyter · Java · Kortenaer"), ("rule",),
           ("sub", "AND THE BRITISH DESTROYERS ELECTRA AND JUPITER")]), "cards/c03_lost.png")
    put(S([("kicker", "REAR ADMIRAL KAREL DOORMAN"), ("head", "Lost with his flagship"), ("rule",),
           ("sub", "DE RUYTER · 27 FEBRUARY 1942")]), "cards/c03_doorman-lost.png")
    put(figure("SAILORS LOST WITH DE RUYTER, JAVA AND KORTENAER", "915", "MORE THAN NINE HUNDRED MEN",
               "SOURCES DIFFER SLIGHTLY"), "cards/c03_915.png")
    put(two_sides("TWO CRUISERS", "About 345", "About 500", heads=("DE RUYTER", "JAVA")), "cards/c03_toll.png")
    put(S([("kicker", "THE CREWS"), ("head_s", "Dutch and Indonesian sailors"), ("rule",),
           ("sub", "FROM JAVA AND THE OTHER ISLANDS OF THE DUTCH EAST INDIES")]), "cards/c03_crews.png")
    put(S([("kicker", "1942"), ("head", "Theo Doorman, aged six"), ("rule",), ("italic", "His father did not come home.")]),
        "cards/c03_theo-6.png")
    put(quote_dual("Doormans graf verdween uit de Javazee",
                   "\u201cDoorman's grave disappeared from the Java Sea\u201d", "REFORMATORISCH DAGBLAD · 2016"),
        "cards/c03_headline.png")
    put(S([("kicker", "2016 · THE KAREL DOORMAN FUND"), ("head_s", "To record and film the wrecks"), ("rule",),
           ("sub", "AHEAD OF THE BATTLE'S 75TH ANNIVERSARY")]), "cards/c03_fund.png")
    put(S([("kicker", "THEO DOORMAN · AGED 81"), ("head_s", "His first and last journey there"), ("rule",),
           ("note", "AS THE DOCUMENTARY ABOUT THE TRIP DESCRIBED IT")]), "cards/c03_first-last.png")

    # 04
    put(sidescan(), "cards/c04_sidescan.png")
    put(S([("kicker", "1 DECEMBER 2002"), ("head", "Found with side-scan sonar"), ("rule",),
           ("sub", "WRECK DIVERS ON THE DIVE BOAT EMPRESS")]), "cards/c04_found-2002.png")
    put(sonar("ship"), "cards/c04_sonar-ship.png")
    put(depth_m(), "cards/c04_depth.png")
    put(scale_pitches(), "cards/c04_scale.png")
    put(checklist("TAKEN OVER THE YEARS", [("", ["Portholes", "Brass fittings", "Ship's bells"])], 3),
        "cards/c04_small-things.png")
    put(typed("a limited but systematic video survey", "2008 · AS DESCRIBED IN THE 2017 VERIFICATION REPORT"),
        "cards/c04_2008-survey.png")
    put(seabed("hull"), "cards/c04_seabed-hull.png")
    put(two_sides("THE SAME SEABED", "There.", "Gone.", heads=("2008", "2016")), "cards/c04_there-gone.png")
    put(two_sides("WHAT IT TAKES", "One wrench", "Thousands of tonnes, nearly 70 metres down",
                  heads=("A PORTHOLE", "TWO CRUISERS")), "cards/c04_porthole.png")

    # 05
    put(checklist("FOUND AT THE SITES · 2016", [("", ["Two shell cases", "A wine bottle", "A valve"])], 3),
        "cards/c05_objects.png")
    put(S([("kicker", "2022"), ("head_s", "To the navy museum, Den Helder"), ("rule",),
           ("sub", "BROUGHT TO THE NETHERLANDS TO GO ON SHOW")]), "cards/c05_museum.png")
    put(survey_diagram(), "cards/c05_survey.png")
    put(figure("KORTENAER", "1/5", "STILL THERE · OF THE CRUISERS, VERY LITTLE"), "cards/c05_fifth.png")
    put(plan_scene("site"), "cards/c05_scene.png")
    put(checklist("ON THE SEABED", [("", ["Long trenches", "Holes", "Scattered metal", "Thick rope"])], 4),
        "cards/c05_found.png")
    put(rope_scene(True), "cards/c05_rope-plate.png")
    put(two_sides("THE ROPE: TWO READINGS", "Old fishing gear, snagged before the salvage",
                  "Rope the salvagers used themselves"), "cards/c05_two-readings.png")

    # 06
    put(S([("head", "You don't raise the ship."), ("rule",), ("italic", "You break it up where it lies.")]),
        "cards/c06_dont-raise.png")
    put(quote_dual("…een bergingsmethode … waarbij met een zwaar blok de scheepsconstructie in stukken wordt gebroken.",
                   "\u201c…a salvage method in which a heavy block is used to break the ship's structure into pieces.\u201d",
                   "DUTCH CULTURAL HERITAGE AGENCY · 2019"), "cards/c06_method-dutch.png")
    for k in (1, 2, 3, 4):
        put(method_step(k), f"cards/c06_step-{k}.png")
    put(S([("kicker", "A JOINT DUTCH AND INDONESIAN EXPERT MEETING"), ("head_s", "Probably broken up"),
           ("rule",), ("sub", "WITH HEAVY EQUIPMENT")]), "cards/c06_experts.png")
    put(dark(["Nobody filmed it here."]), "cards/c06_nobody-filmed.png")
    put(grab_ship(), "cards/c06_grab-ship.png")
    put(S([("kicker", "ON BOARD"), ("head", "Artillery shells"), ("rule",),
           ("sub", "BELIEVED TO HAVE COME FROM THE WRECKS")]), "cards/c06_shells.png")
    put(S([("kicker", "JULY 2024"), ("head", "Detained again"), ("rule",), ("sub", "THIS TIME OVER ITS PAPERWORK")]),
        "cards/c06_again.png")
    put(S([("kicker", "TO BE CLEAR"), ("head_s", "No link to De Ruyter or Java is claimed"), ("rule",),
           ("italic", "The method is real.")]), "cards/c06_not-linked.png")

    # 07
    put(metals_card(), "cards/c07_metals.png")
    put(S([("head", "Scrap is sold by weight."), ("rule",), ("sub", "THESE SHIPS WEIGHED THOUSANDS OF TONNES")]),
        "cards/c07_weight.png")
    put(S([("kicker", "THE JOINT INVESTIGATION"), ("head_s", "Illegally salvaged"), ("rule",),
           ("sub", "FOR THE VALUE OF THEIR IRON AND STEEL")]), "cards/c07_iron-steel.png")
    put(S([("kicker", "1945"), ("head_s", "\u201cLow-background\u201d steel"), ("rule",),
           ("sub", "MADE BEFORE THE FIRST ATOMIC BOMB TESTS")]), "cards/c07_lbs.png")
    put(radiation_graph(), "cards/c07_radiation.png")
    put(S([("head_s", "No evidence this steel went to a laboratory"), ("rule",),
           ("sub", "THE INVESTIGATORS' CONCLUSION: IRON AND STEEL, TAKEN FOR THEIR VALUE")]), "cards/c07_no-evidence.png")
    put(S([("head", "The metal was worth something."), ("rule",),
           ("italic", "Who sold it, and where it went, nobody has shown.")]), "cards/c07_honest.png")

    # 08
    put(S([("kicker", "1 MARCH 1942"), ("head_s", "HMS Exeter · HMS Encounter"), ("rule",),
           ("sub", "SUNK IN THE SAME SEA · FOUND BY DIVERS IN 2007")]), "cards/c08_exeter.png")
    put(plan_scene("hole"), "cards/c08_hole.png")
    put(checklist("BY 2016", [("ALMOST TOTALLY REMOVED", ["HMS Exeter", "HMS Encounter"]),
                              ("PARTLY GONE", ["HMS Electra"])], 3), "cards/c08_british.png")
    put(typed("condemns the unauthorised disturbance of any wreck containing human remains",
              "UK MINISTRY OF DEFENCE · NOVEMBER 2016"), "cards/c08_uk.png")
    put(S([("kicker", "USS PERCH · SUBMARINE"), ("head_s", "Scuttled by her crew, March 1942"), ("rule",),
           ("sub", "FOUND 2006 · GONE BY 2016 · HER CREW SURVIVED THE SINKING")]), "cards/c08_perch.png")
    put(figure("HMAS PERTH · SURVEYED 2017", "40%", "LEFT"), "cards/c08_perth.png")
    put(S([("kicker", "OFF MALAYSIA"), ("head_s", "O 16 · K XVII"), ("rule",),
           ("sub", "DUTCH SUBMARINES · LARGELY GONE")]), "cards/c08_submarines.png")

    # 09
    put(S([("kicker", "15 NOVEMBER 2016 · DUTCH DEFENCE MINISTRY"), ("head_s", "Seemingly illegally salvaged"),
           ("rule",), ("sub", "THE LOSSES ARE ANNOUNCED")]), "cards/c09_announced.png")
    put(typed("The desecration of a war grave is a serious offence.",
              "DUTCH DEFENCE MINISTRY · NOVEMBER 2016", "AS REPORTED IN ENGLISH"), "cards/c09_offence.png")
    put(S([("kicker", "INDONESIA"), ("head_s", "Agreed to help investigate"), ("rule",),
           ("sub", "AND CONFIRMED NO SALVAGE PERMIT WAS EVER ISSUED")]), "cards/c09_indonesia.png")
    put(S([("kicker", "14 OCTOBER 2019"), ("head_s", "A letter to the Dutch parliament"), ("rule",),
           ("sub", "THE SHIPS HAD BEEN ILLEGALLY SALVAGED")]), "cards/c09_letter.png")
    put(figure("OF THE THREE DUTCH WRECKS", "5–15%", "LEFT"), "cards/c09_5-15.png")
    put(nodive_chart(), "cards/c09_chart.png")
    put(two_sides("THE INVESTIGATION", "Described", "Not named", heads=("THE METHOD", "THE PEOPLE")),
        "cards/c09_method-people.png")
    put(S([("head_s", "No one convicted"), ("rule",), ("sub", "AS FAR AS WE COULD FIND")]), "cards/c09_convicted.png")
    put(checklist("WHAT CAN HONESTLY BE SAID", [("", ["Taken illegally", "A heavy block and a crane",
                                                      "The metal had value"])], 3), "cards/c09_honest.png")
    put(S([("head", "Who did it?"), ("rule",), ("italic", "Never proven.")]), "cards/c09_never.png")

    # 10
    put(S([("kicker", "27 FEBRUARY 1942 → FEBRUARY 2027"), ("big", "85"), ("rule",), ("sub", "YEARS")]),
        "cards/c10_85.png")
    put(mc.quote_card("Ik berust erin.", "THEO DOORMAN · TO THE DUTCH BROADCASTER MAX", "\u201cI ACCEPT IT.\u201d"),
        "cards/c10_quote.png")
    put(S([("head_s", "He could hardly believe what he saw."), ("rule",), ("italic", "He called it sad.")]),
        "cards/c10_sad.png")
    put(seabed("empty"), "cards/c10_seabed-empty.png")
    left = ["A few sections of steel", "Two shell cases in a museum", "Trenches and holes in the seabed",
            "A length of rope"]
    for k in range(1, 5):
        put(checklist("WHAT'S LEFT", [("", left)], k), f"cards/c10_left-{k}.png")
    put(S([("head", "You don't lift it."), ("rule",), ("italic", "You break it, and take it away.")]),
        "cards/c10_dont-lift.png")
    put(seabed("x"), "cards/c10_seabed-x.png")
    put(S([("kicker", "IN THE COMMENTS"), ("head_s", "Should anyone salvage a war grave?"), ("rule",),
           ("sub", "EVEN EIGHTY YEARS LATER? TELL US WHAT YOU THINK")]), "cards/c10_comments.png")

    # labels for the archive photo used in chapter 08
    put(mc.tab("USS HOUSTON · ABOUT 1930", "U.S. NAVY PHOTO · NHHC NH 53586"), "overlays/o08_houston.png", rgb=False)
    extra_cards()


def extra_cards():
    """Cards added after the first timing test, so no picture holds too long."""
    put, S = mc.put, mc.stack
    put(S([("kicker", "THE NETHERLANDS AND INDONESIA"), ("head_s", "A joint investigation"), ("rule",),
           ("sub", "BACK TO THE SITES · JUNE 2019")]), "cards/c05_joint.png")
    put(dark(["Why go to that much trouble?"]), "cards/c06_why.png")
    put(S([("kicker", "THE 2021 STUDY OF THESE WRECKS"), ("head_s", "One reason wrecks are targeted"), ("rule",),
           ("sub", "IT MENTIONS LOW-BACKGROUND STEEL")]), "cards/c07_study.png")
    put(S([("kicker", "LAST SOUNDING · No. 02"), ("head", "USS Houston"), ("rule",),
           ("sub", "SANK BESIDE HMAS PERTH · 1 MARCH 1942")]), "cards/c08_houston.png")
    put(dark(["The question nobody could answer."]), "cards/c09_question.png")
    put(S([("kicker", "LAST SOUNDING"), ("head_s", "See what we look into next"), ("rule",),
           ("sub", "SUBSCRIBE")]), "cards/c10_subscribe.png")
    # after the owner's review of 19 Dec: faster opening, no three-question title
    put(dark(["But now, they were gone."]), "cards/c01_gone.png")
    put(S([("kicker", "JUNE 2019 · THE JOINT SURVEY"), ("head", "Part of Kortenaer"), ("rule",),
           ("sub", "OF THE TWO CRUISERS, VERY LITTLE")]), "cards/c05_part.png")
    put(dark(["So, how do you steal a warship?"]), "cards/c05_how.png")
    put(dark(["So, who did it?"]), "cards/c08_who.png")


if __name__ == "__main__":
    build(sys.argv[1])
