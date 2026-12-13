"""Title cards, text cards, overlays and diagrams for Last Sounding video 01.

usage: python3 make_cards.py OUT_DIR
Full-frame cards are 3840x2160 RGB on chart paper. Overlays (labels, lower
thirds, evidence tabs) are 3840x2160 RGBA with a transparent background, so
they line up with the footage in any editor.
Anything that depends on a line still marked ⚠ in the script is written to
OUT_DIR/check-before-use/ instead of cards/.
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import (W, H, PAPER, INK, OX, VERD, MUTED, PANEL, SERIF, ITALIC, COND, COND_M, COND_R,
                      font, paper, frame, draw_text, text_width, wrap, cap_height, sounding_x, save)

OUT = None


def put(img, rel, rgb=True):
    p = save(img, os.path.join(OUT, rel), rgb=rgb)
    print("wrote", rel)
    return p


def base():
    return frame(paper())


# ------------------------------------------------------------ generic stacked card

STYLE = {
    "kicker": (COND, 66, OX, 16, 1.0),
    "head": (SERIF, 196, INK, 0, 1.12),
    "head_s": (SERIF, 150, INK, 0, 1.14),
    "big": (SERIF, 640, INK, 0, 0.9),
    "sub": (COND, 88, INK, 10, 1.3),
    "note": (COND_M, 58, MUTED, 7, 1.4),
    "italic": (ITALIC, 104, MUTED, 2, 1.25),
}


def stack(items, img=None, max_w=3000, x=None, align="c", y_center=H / 2):
    """items: list of (style, text) or ("rule",) or ("gap", px) or ("x",)."""
    img = img or base()
    d = ImageDraw.Draw(img)
    blocks = []
    for it in items:
        k = it[0]
        if k == "rule":
            blocks.append(("rule", None, 70))
        elif k == "gap":
            blocks.append(("gap", None, it[1]))
        elif k == "x":
            blocks.append(("x", None, 150))
        else:
            name, size, col, tr, lh = STYLE[k]
            f = font(name, size)
            lines = wrap(it[1], f, max_w, tr)
            while len(lines) > 3 and size > 60:
                size = int(size * 0.9)
                f = font(name, size)
                lines = wrap(it[1], f, max_w, tr)
            if len(lines) > 1:
                total_w = text_width(f, it[1], tr)
                for frac in (1.0, 1.05, 1.1, 1.2, 1.3):
                    trial = wrap(it[1], f, total_w / len(lines) * frac, tr)
                    if len(trial) == len(lines):
                        lines = trial
                        break
            ch = cap_height(f)
            for i, ln in enumerate(lines):
                blocks.append(("text", (ln, f, col, tr, ch), int(size * lh) if i < len(lines) - 1 else int(ch * 1.0)))
            blocks.append(("gap", None, int(size * 0.30) + 64))
    if blocks and blocks[-1][0] == "gap":
        blocks.pop()
    total = sum(b[2] for b in blocks)
    y = y_center - total / 2
    cx = W / 2 if x is None else x
    for kind, data, hgt in blocks:
        if kind == "text":
            ln, f, col, tr, ch = data
            draw_text(d, cx, y + ch, ln, f, col, tracking=tr, align=align)
        elif kind == "rule":
            rw = 300
            x0 = cx - rw / 2 if align == "c" else cx
            d.rectangle([x0, y + 26, x0 + rw, y + 36], fill=OX)
        elif kind == "x":
            xx = cx if align == "c" else cx + 60
            sounding_x(d, xx, y + 60, 46, OX, width=16)
        y += hgt
    return img


# ------------------------------------------------------------ specific layouts

def section_title(date, title):
    return stack([("x",), ("kicker", "LOG ENTRY"), ("head", date), ("rule",), ("italic", title)])


def quote_card(quote, attribution, note=None):
    img = base()
    d = ImageDraw.Draw(img)
    fq = font(SERIF, 150)
    lines = wrap(quote, fq, 2700)
    lh = 180
    total = len(lines) * lh + 200
    y = H / 2 - total / 2 + 140
    draw_text(d, 470, y + 70, "“", font(SERIF, 520), OX)
    for i, ln in enumerate(lines):
        draw_text(d, 700, y + 110 + i * lh, ln, fq, INK)
    y2 = y + 110 + (len(lines) - 1) * lh + 150
    d.rectangle([700, y2 - 40, 940, y2 - 30], fill=OX)
    draw_text(d, 700, y2 + 50, attribution, font(COND, 66), INK, tracking=12)
    if note:
        draw_text(d, 700, y2 + 140, note, font(COND_M, 52), MUTED, tracking=6)
    return img


def placard(title, subtitle, rows, note):
    img = base()
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 760, 300, 3080, 1860
    d.rectangle([x0, y0, x1, y1], fill=PANEL, outline=INK, width=6)
    d.rectangle([x0 + 22, y0 + 22, x1 - 22, y1 - 22], outline=INK, width=2)
    draw_text(d, (x0 + x1) / 2, y0 + 240, title, font(SERIF, 170), INK, align="c")
    draw_text(d, (x0 + x1) / 2, y0 + 350, subtitle, font(ITALIC, 86), MUTED, align="c")
    d.rectangle([(x0 + x1) / 2 - 150, y0 + 410, (x0 + x1) / 2 + 150, y0 + 420], fill=OX)
    fk, fv = font(COND, 70), font(SERIF, 96)
    y = y0 + 560
    for k, v in rows:
        draw_text(d, x0 + 170, y, k, fk, OX, tracking=12)
        tw = text_width(fv, v)
        draw_text(d, x1 - 170, y, v, fv, INK, align="r")
        # dotted leader
        lx0 = x0 + 170 + text_width(fk, k, 12) + 40
        lx1 = x1 - 170 - tw - 40
        xx = lx0
        while xx < lx1:
            d.ellipse([xx, y - 12, xx + 8, y - 4], fill=MUTED)
            xx += 30
        y += 170
    draw_text(d, (x0 + x1) / 2, y1 - 70, note, font(COND_M, 46), MUTED, tracking=6, align="c")
    return img


def checklist(title, rows, ticked):
    """Recap card: rows of (question, answer). ticked = how many show their answer."""
    img = base()
    d = ImageDraw.Draw(img)
    draw_text(d, W / 2, 470, title, font(COND, 70), OX, tracking=16, align="c")
    fq, fa = font(SERIF, 140), font(COND, 84)
    y = 760
    for i, (q, a) in enumerate(rows):
        x = 820
        d.rectangle([x, y - 110, x + 110, y], outline=INK, width=7)
        if i < ticked and a:
            d.line([(x + 18, y - 58), (x + 46, y - 22), (x + 100, y - 118)], fill=OX, width=16)
        draw_text(d, x + 190, y, q, fq, INK)
        if i < ticked and a:
            draw_text(d, x + 196, y + 120, a, fa, OX, tracking=8)
        elif i < ticked:
            draw_text(d, x + 196, y + 120, "STILL OPEN", fa, MUTED, tracking=8)
        y += 420
    return img


def strike_card(rows, shown):
    img = base()
    d = ImageDraw.Draw(img)
    draw_text(d, W / 2, 400, "SETTING THE RECORD STRAIGHT", font(COND, 76), OX, tracking=18, align="c")
    fc, fr = font(SERIF, 118), font(COND, 72)
    y = 720
    for i, (claim, fix) in enumerate(rows[:shown]):
        tw = draw_text(d, W / 2, y, claim, fc, INK, align="c")
        d.rectangle([W / 2 - tw / 2 - 20, y - 52, W / 2 + tw / 2 + 20, y - 40], fill=OX)
        draw_text(d, W / 2, y + 120, fix, fr, OX, tracking=6, align="c")
        y += 440
    return img


def calendar_card():
    img = base()
    d = ImageDraw.Draw(img)

    def leaf(cx, cy, month, day, year):
        w, h = 760, 860
        d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=PANEL, outline=INK, width=6)
        d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 190], fill=OX)
        draw_text(d, cx, cy - h / 2 + 135, month, font(COND, 110), PANEL, tracking=22, align="c")
        draw_text(d, cx, cy + 210, day, font(SERIF, 440), INK, align="c")
        draw_text(d, cx, cy + 350, year, font(COND, 80), MUTED, tracking=18, align="c")

    leaf(1060, 1020, "SEPTEMBER", "26", "1918")
    leaf(2780, 1020, "NOVEMBER", "11", "1918")
    d.line([(1560, 1020), (2280, 1020)], fill=INK, width=8)
    d.polygon([(2300, 1020), (2240, 985), (2240, 1055)], fill=INK)
    draw_text(d, 1920, 930, "46 DAYS", font(COND, 120), OX, tracking=14, align="c")
    draw_text(d, 1060, 1660, "TAMPA LOST", font(COND, 70), INK, tracking=12, align="c")
    draw_text(d, 2780, 1660, "ARMISTICE", font(COND, 70), INK, tracking=12, align="c")
    return img


def headline_card(paper_name, place, headline, date):
    """Stand-in for a newspaper front page: the headline as printed, quoted exactly."""
    return stack([("kicker", f"{paper_name} · {place}"), ("head_s", f"“{headline}”"), ("rule",),
                  ("sub", date)])


def wmec_card():
    return stack([("kicker", "TODAY"), ("head", "USCGC Tampa (WMEC-902)"), ("rule",),
                  ("sub", "COMMISSIONED 1984 · NOT THE 1918 SHIP")])


def thiesen_card():
    return stack([("kicker", "U.S. COAST GUARD HISTORIAN’S OFFICE"), ("head", "William Thiesen"),
                  ("rule",), ("sub", "ATLANTIC AREA HISTORIAN")])


def log_card(rows, head, note):
    img = base()
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = 560, 420, 3280, 1740
    d.rectangle([x0, y0, x1, y1], fill=PANEL, outline=INK, width=5)
    draw_text(d, x0 + 90, y0 + 150, head, font(COND, 74), INK, tracking=12)
    d.line([(x0, y0 + 230), (x1, y0 + 230)], fill=INK, width=4)
    d.line([(x0 + 520, y0 + 230), (x0 + 520, y1)], fill=INK, width=3)
    draw_text(d, x0 + 90, y0 + 330, "TIME", font(COND, 56), MUTED, tracking=10)
    draw_text(d, x0 + 600, y0 + 330, "ENTRY (PARAPHRASE)", font(COND, 56), MUTED, tracking=10)
    y = y0 + 560
    for t, e in rows:
        draw_text(d, x0 + 90, y, t, font(SERIF, 150), OX)
        for i, ln in enumerate(wrap(e, font(SERIF, 120), 2000)):
            draw_text(d, x0 + 600, y + i * 150, ln, font(SERIF, 120), INK)
        y += 300
    draw_text(d, (x0 + x1) / 2, y1 + 110, note, font(COND_M, 52), MUTED, tracking=7, align="c")
    return img


# ------------------------------------------------------------ overlays (transparent)

def clear():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def tab(text, sub=None, where="bl", accent=OX):
    """A paper tab with a label, for placing over archive photos."""
    img = clear()
    d = ImageDraw.Draw(img)
    f, fs = font(COND, 72), font(COND_M, 52)
    tw = max(text_width(f, text, 10), text_width(fs, sub or "", 6))
    bw, bh = tw + 140, 150 + (76 if sub else 0)
    x = 170 if where[1] == "l" else W - 170 - bw
    y = H - 190 - bh if where[0] == "b" else 170
    d.rectangle([x, y, x + bw, y + bh], fill=PANEL + (238,), outline=INK + (255,), width=4)
    d.rectangle([x, y, x + 16, y + bh], fill=accent + (255,))
    draw_text(d, x + 76, y + 100, text, f, INK, tracking=10)
    if sub:
        draw_text(d, x + 76, y + 182, sub, fs, MUTED, tracking=6)
    return img


def lower_third(head, sub):
    img = clear()
    d = ImageDraw.Draw(img)
    fh, fs = font(SERIF, 110), font(COND, 62)
    tw = max(text_width(fh, head), text_width(fs, sub, 10))
    x, y = 250, H - 520
    d.rectangle([x, y, x + tw + 200, y + 300], fill=PANEL + (240,), outline=INK + (255,), width=4)
    sounding_x(d, x + 80, y + 90, 26, OX, width=9)
    draw_text(d, x + 140, y + 130, head, fh, INK)
    draw_text(d, x + 140, y + 230, sub, fs, OX, tracking=10)
    return img


def evidence_tab(word, n):
    """Evidence labels: right-hand paper panel, one item each."""
    img = clear()
    d = ImageDraw.Draw(img)
    x0, x1 = W - 1150, W - 170
    y0, y1 = 760, 1400
    d.rectangle([x0, y0, x1, y1], fill=PANEL + (240,), outline=INK + (255,), width=4)
    draw_text(d, x0 + 80, y0 + 140, "FOUND ON THE WRECK", font(COND, 54), OX, tracking=10)
    d.rectangle([x0 + 80, y0 + 180, x0 + 300, y0 + 188], fill=OX)
    for i, ln in enumerate(wrap(word, font(SERIF, 120), x1 - x0 - 160)):
        draw_text(d, x0 + 80, y0 + 360 + i * 140, ln, font(SERIF, 120), INK)
    draw_text(d, x0 + 80, y1 - 60, "AS REPORTED BY THE DIVE TEAM", font(COND_M, 42), MUTED, tracking=6)
    return img


# ------------------------------------------------------------ diagrams

def depth_graphic(label_ft=300):
    img = paper()
    d = ImageDraw.Draw(img, "RGBA")
    top, bot = 300, 1960            # surface and 350 ft
    ft = lambda v: top + (bot - top) * v / 350
    # sea gradient from paper to deep verdigris
    for y in range(top, H - 74):
        t = min(1, (y - top) / (bot - top))
        c = tuple(int(PAPER[i] * (1 - t * 0.75) + (VERD[i] * 0.55) * t * 0.75) for i in range(3))
        d.line([(74, y), (W - 74, y)], fill=c)
    d.line([(74, top), (W - 74, top)], fill=INK, width=5)
    draw_text(d, 560, top - 30, "SURFACE", font(COND, 54), INK, tracking=10)
    # depth scale
    sx = 520
    d.line([(sx, top), (sx, bot)], fill=INK, width=5)
    for v in range(0, 351, 50):
        y = ft(v)
        d.line([(sx - 40, y), (sx, y)], fill=INK, width=5)
        draw_text(d, sx - 60, y + 20, f"{v} FT", font(COND, 56), INK, tracking=4, align="r")
    for v in range(0, 351, 10):
        y = ft(v)
        d.line([(sx - 18, y), (sx, y)], fill=INK, width=3)
    # 300+ line
    y3 = ft(label_ft)
    d.line([(sx, y3), (W - 200, y3)], fill=OX, width=7)
    draw_text(d, W - 220, y3 - 30, "TAMPA: MORE THAN 300 FT", font(COND, 82), OX, tracking=10, align="r")
    # comparison: the Statue of Liberty, ground to torch, 305 ft (NPS)
    bx = 1300
    d.rectangle([bx, ft(0), bx + 110, ft(305)], fill=INK + (40,), outline=INK, width=4)
    draw_text(d, bx + 150, ft(150), "STATUE OF LIBERTY", font(COND, 56), INK, tracking=6)
    draw_text(d, bx + 150, ft(150) + 70, "GROUND TO TORCH · 305 FT", font(COND_M, 48), MUTED, tracking=4)
    # comparison: Tampa's length stood on end, 190 ft
    tx = 2150
    d.rectangle([tx, ft(0), tx + 110, ft(190)], fill=OX + (60,), outline=OX, width=4)
    draw_text(d, tx + 150, ft(95), "TAMPA'S LENGTH", font(COND, 56), INK, tracking=6)
    draw_text(d, tx + 150, ft(95) + 70, "STOOD ON END · 190 FT", font(COND_M, 48), MUTED, tracking=4)
    # a diver, simple figure, near the bottom
    dx, dy = 3150, ft(240)
    d.ellipse([dx - 140, dy - 40, dx + 120, dy + 40], fill=INK)
    d.ellipse([dx + 110, dy - 50, dx + 190, dy + 30], fill=INK)
    d.rectangle([dx - 110, dy - 80, dx + 60, dy - 38], fill=INK)
    d.polygon([(dx - 140, dy), (dx - 290, dy - 70), (dx - 300, dy + 20)], fill=INK)
    d.polygon([(dx - 140, dy + 10), (dx - 280, dy + 60), (dx - 260, dy + 110)], fill=INK)
    for k in range(4):
        r = 12 + k * 6
        d.ellipse([dx + 170 + k * 18 - r, dy - 140 - k * 130 - r, dx + 170 + k * 18 + r, dy - 140 - k * 130 + r],
                  outline=INK + (160,), width=4)
    frame(img)
    draw_text(d, W - 110, H - 104, "ILLUSTRATION · TO SCALE BY DEPTH", font(COND_M, 30), MUTED, tracking=3, align="r")
    return img


def ship_profile():
    """A simplified outline; check against NHHC NH 1226 before use."""
    img = base()
    d = ImageDraw.Draw(img)
    L = 2700                       # 190 ft
    x0 = (W - L) / 2
    s = L / 190
    wl = 1180                      # waterline
    hull = [(x0 + 4 * s, wl - 22 * s), (x0 + 186 * s, wl - 24 * s), (x0 + 190 * s, wl - 25 * s),
            (x0 + 183 * s, wl + 10 * s), (x0 + 20 * s, wl + 11 * s), (x0 + 6 * s, wl + 2 * s),
            (x0, wl - 18 * s)]
    d.polygon(hull, fill=PANEL, outline=INK)
    d.line(hull + [hull[0]], fill=INK, width=7)
    d.line([(x0 - 120, wl), (x0 + L + 120, wl)], fill=VERD, width=5)
    d.rectangle([x0 + 70 * s, wl - 34 * s, x0 + 128 * s, wl - 22 * s], outline=INK, width=6, fill=PANEL)
    d.rectangle([x0 + 92 * s, wl - 52 * s, x0 + 101 * s, wl - 34 * s], outline=INK, width=6, fill=PANEL)
    for mx in (52, 150):
        d.line([(x0 + mx * s, wl - 24 * s), (x0 + mx * s, wl - 86 * s)], fill=INK, width=6)
    # dimension line
    y = wl + 260
    d.line([(x0, y), (x0 + L, y)], fill=INK, width=4)
    for xx in (x0, x0 + L):
        d.line([(xx, y - 50), (xx, y + 50)], fill=INK, width=4)
    draw_text(d, W / 2, y - 40, "ABOUT 190 FT", font(COND, 96), INK, tracking=12, align="c")
    draw_text(d, W / 2, 430, "Miami, 1912", font(SERIF, 170), INK, align="c")
    draw_text(d, W / 2, 540, "LATER USCGC TAMPA · DISPLACEMENT AROUND 1,100 TONS", font(COND, 66), OX, tracking=10,
              align="c")
    draw_text(d, W / 2, 1830, "ILLUSTRATION · SIMPLIFIED OUTLINE, NOT A PLAN OF THE SHIP", font(COND_M, 52), MUTED,
              tracking=7, align="c")
    return img


def merchant(d, x, y, s=1.0, col=INK):
    w, h = 150 * s, 46 * s
    d.polygon([(x - w / 2, y - h / 2), (x + w / 2 - 34 * s, y - h / 2), (x + w / 2, y), (x + w / 2 - 34 * s, y + h / 2),
               (x - w / 2, y + h / 2)], fill=col)


def escort_path(x0, y0, x1, y1, amp=60, waves=11):
    """A zigzag that runs along the top flank, across the front and back along the bottom flank."""
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    L = [math.dist(a, b) for a, b in zip(corners[:-1], corners[1:])]
    pts = []
    n = 400
    for i in range(n + 1):
        t = i / n * sum(L)
        k = 0
        while k < 2 and t > L[k]:
            t -= L[k]
            k += 1
        a, b = corners[k], corners[k + 1]
        u = min(1, t / L[k])
        x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        nx, ny = -(b[1] - a[1]) / L[k], (b[0] - a[0]) / L[k]
        z = amp * math.sin(2 * math.pi * waves * i / n)
        pts.append((x + nx * z, y + ny * z))
    return pts


def convoy_still(phase=0.0, n_cols=5, n_rows=4, bg=None):
    """Merchant ships in columns heading right; one escort weaving round them. Illustration."""
    img = bg.copy() if bg is not None else paper()
    d = ImageDraw.Draw(img, "RGBA")
    gx0, gy0, dx, dy = 1050 + phase * 600, 820, 330, 200
    for r in range(n_rows):
        for c in range(n_cols):
            merchant(d, gx0 + c * dx, gy0 + r * dy)
    pts = escort_path(gx0 - 200, gy0 - 210, gx0 + (n_cols - 1) * dx + 330, gy0 + (n_rows - 1) * dy + 210)
    for a, b in zip(pts[::2], pts[1::2]):
        d.line([a, b], fill=OX + (190,), width=7)
    k = int(min(len(pts) - 2, (0.3 + phase * 0.65) * (len(pts) - 1)))
    (ax, ay), (bx, by) = pts[k], pts[k + 1]
    ang = math.atan2(by - ay, bx - ax)
    ca, sa = math.cos(ang), math.sin(ang)
    shape = [(70, 0), (-50, -28), (-50, 28)]
    d.polygon([(bx + px * ca - py * sa, by + px * sa + py * ca) for px, py in shape], fill=OX)
    frame(img)
    draw_text(d, W / 2, 400, "How a convoy was escorted", font(SERIF, 150), INK, align="c")
    draw_text(d, gx0 - 75, gy0 + (n_rows - 1) * dy + 360, "MERCHANT SHIPS", font(COND, 60), INK, tracking=8)
    draw_text(d, gx0 + (n_cols - 1) * dx + 380, gy0 - 260, "ESCORT", font(COND, 60), OX, tracking=8)
    d.line([(W - 520, 1960), (W - 260, 1960)], fill=INK, width=5)
    d.polygon([(W - 240, 1960), (W - 290, 1935), (W - 290, 1985)], fill=INK)
    draw_text(d, W - 560, 1980, "HEADING", font(COND, 48), INK, tracking=8, align="r")
    draw_text(d, W / 2, 1990, "ILLUSTRATION · NOT TO SCALE", font(COND, 56), MUTED, tracking=10, align="c")
    return img


# ------------------------------------------------------------ build list

SECTIONS = [
    ("14 April 1924", "A plate on the beach"), ("10 February 1912", "A cutter called Miami"),
    ("6 April 1917", "Plan One, Acknowledge"), ("26 September 1918", "Alone"),
    ("3 October 1918", "A week of silence"), ("21 November 1918", "The U-boat that came to Wales"),
    ("23 May 1928", "Remembered"), ("2023", "Ten targets"), ("26 April 2026", "The weight of the evidence"),
    ("30 March 2026", "Protected before she was found"),
]


def build(out):
    global OUT
    OUT = out

    for i, (date, title) in enumerate(SECTIONS, 1):
        put(section_title(date, title), f"cards/c00_section-{i:02d}_{date.lower().replace(' ', '-')}.png")

    # 01
    put(placard("USCGC Tampa", "ex-Miami",
                [("BUILT", "1912"), ("LENGTH", "About 190 ft"), ("LOST", "26 September 1918"),
                 ("ABOARD", "131"), ("FOUND", "26 April 2026"), ("DEPTH", "More than 300 ft")],
                "LAST SOUNDING · FROM THE RECORDS"), "cards/c01_placard.png")
    put(tab("REST BAY, PORTHCAWL, WALES", "14 APRIL 1924"), "overlays/o01_rest-bay-1924.png", rgb=False)

    # 02
    put(stack([("kicker", "1915"), ("head_s", "Revenue Cutter Service"), ("head_s", "+"),
               ("head_s", "Life-Saving Service"), ("rule",), ("head", "U.S. Coast Guard")]),
        "cards/c02_1915-coast-guard.png")
    put(stack([("kicker", "1 FEBRUARY 1916"), ("head", "Miami becomes Tampa")]), "cards/c02_1916-renamed.png")
    put(stack([("kicker", "HER CAPTAIN"), ("head", "Capt. Charles Satterlee"), ("sub", "U.S. COAST GUARD")]),
        "cards/c02_satterlee.png")
    put(lower_third("Capt. Charles Satterlee", "U.S. COAST GUARD"), "overlays/o02_satterlee_lower-third.png", rgb=False)
    put(tab("SISTER CUTTER MANNING"), "overlays/o02_sister-cutter-manning.png", rgb=False)
    put(tab("ILLUSTRATION"), "overlays/o00_illustration.png", rgb=False)
    put(ship_profile(), "check-before-use/x02_ship-profile_compare-with-NH-1226.png")

    # 03
    put(stack([("kicker", "6 APRIL 1917"), ("head", "PLAN ONE, ACKNOWLEDGE")]), "cards/c03_plan-one.png")
    put(stack([("kicker", "SAME SHIP"), ("head", "USCGC Tampa = “U.S.S. Tampa”"),
               ("note", "AS NAMED IN 1917–1918 NEWSPAPERS")]), "cards/c03_same-ship.png")
    put(stack([("kicker", "REAR ADMIRAL ALBERT P. NIBLACK · SEPTEMBER 1918"),
               ("head_s", "A special commendation for Tampa and her crew")]), "cards/c03_niblack.png")
    put(convoy_still(0.0), "cards/c03_convoy-illustration.png")

    # 04
    put(tab("A UB III-CLASS BOAT LIKE UB-91", "UB-88, 1919"), "overlays/o04_ub88-like-ub91.png", rgb=False)
    put(log_card([("19:30", "“Single small steamer” sighted at dusk")],
                 "U-BOAT WAR DIARY · AS QUOTED BY THE U.S. NAVY", "PARAPHRASE OF THE RECORD, NOT A FACSIMILE"),
        "cards/c04_war-diary-1930.png")
    put(stack([("big", "131")]), "cards/c04_131.png")

    # 05
    put(calendar_card(), "cards/c05_46-days.png")
    rows = [("America’s deadliest naval loss of the war", "THE NAVY’S HISTORIANS GIVE THAT TO USS CYCLOPS"),
            ("The Coast Guard’s greatest loss", "THAT WAS USS SERPENS, 1945"),
            ("Eighteen convoys without losing a ship", "THE ADMIRALTY’S LETTER SAYS TWO WERE LOST")]
    for n in (1, 2, 3):
        put(strike_card(rows, n), f"check-before-use/x05_record-straight_{n}.png")
    put(stack([("kicker", "30 SEPTEMBER 1918"), ("head", "USS Ticonderoga"), ("sub", "SUNK BY U-152 · 213 LOST")]),
        "cards/c05_ticonderoga.png")
    put(stack([("kicker", "1945"), ("head", "USS Serpens"), ("sub", "THE COAST GUARD’S GREATEST LOSS")]),
        "cards/c05_serpens.png")
    put(stack([("kicker", "1918"), ("head", "USCGC Tampa"), ("sub", "THE COAST GUARD’S GREATEST LOSS OF WORLD WAR I")]),
        "cards/c05_tampa-ww1.png")
    put(lower_third("Last Sounding", "SUBSCRIBE · LOST SHIPS, TOLD FROM THE RECORDS"),
        "overlays/o05_subscribe_lower-third.png", rgb=False)

    # 06
    put(tab("SURRENDERED U-BOATS, 1918–19", "NOT UB-91"), "overlays/o06_surrendered-uboats.png", rgb=False)
    put(stack([("kicker", "1921"), ("head", "Briton Ferry"), ("sub", "BROKEN UP")]), "cards/c06_briton-ferry.png")
    put(stack([("kicker", "JANUARY 1922"), ("head", "Chepstow"), ("sub", "HER GUN BECOMES PART OF THE WAR MEMORIAL")]),
        "cards/c06_chepstow.png")

    put(headline_card("EVENING PUBLIC LEDGER", "PHILADELPHIA", "U-Boat Sinks U.S.S. Tampa; 118 Lives Lost",
                      "3 OCTOBER 1918 · FRONT PAGE"), "cards/c05_headline-epl.png")
    put(headline_card("OCALA EVENING STAR", "FLORIDA", "Ship Went Down With All on Board", "3 OCTOBER 1918"),
        "cards/c05_headline-ocala.png")

    # 07
    put(tab("TODAY’S CUTTER TAMPA (WMEC-902)", "COMMISSIONED 1984 · NOT THE 1918 SHIP"),
        "check-before-use/x07_wmec-902_confirm-dates.png", rgb=False)
    put(wmec_card(), "check-before-use/x07_wmec-902_card.png")
    rec = [("Why was she alone?", "SENT OFF TO COAL"), ("What happened?", "ONE TORPEDO, UNDER THREE MINUTES"),
           ("How was she found?", None)]
    for n in (0, 1, 2, 3):
        put(checklist("THREE QUESTIONS", rec, n), f"cards/c07_recap_{n}.png")

    # 08
    put(stack([("kicker", "UNITED KINGDOM"), ("head", "The Gasperados"), ("sub", "VOLUNTEER TECHNICAL DIVERS")]),
        "cards/c08_gasperados.png")
    put(stack([("kicker", "2023"), ("head_s", "The team contacts the U.S. Coast Guard Historian’s Office")]),
        "cards/c08_2023.png")
    put(thiesen_card(), "cards/c08_thiesen.png")
    put(tab("ILLUSTRATIVE RECORD"), "overlays/o08_illustrative-record.png", rgb=False)
    put(depth_graphic(), "cards/c08_depth-300ft.png")

    # 09
    for i, w in enumerate(["Anchor", "Water-tube boiler", "Helm", "Brass portholes", "Shells",
                           "A plate marked “Trenton, New Jersey”", "Fire extinguishers"], 1):
        put(evidence_tab(w, i), f"overlays/o09_evidence_{i}.png", rgb=False)
    put(quote_card("Weight of evidence says that has to be Tampa.", "STEVE MORTIMER, GASPERADOS · 2026"),
        "cards/c09_quote-mortimer.png")
    put(stack([("kicker", "29 APRIL 2026"), ("head_s", "The U.S. Coast Guard announces the discovery")]),
        "cards/c09_29-april.png")
    put(quote_card("approximately 50 miles off Newquay, Cornwall … at a depth exceeding 300 feet",
                   "U.S. COAST GUARD · 29 APRIL 2026"), "cards/c09_quote-coast-guard.png")
    put(lower_third("Like the film", "IF YOU THINK THE DIVERS DESERVE THE CREDIT"),
        "overlays/o09_like_lower-third.png", rgb=False)
    put(stack([("kicker", "26 APRIL"), ("sub", "THE TEAM POSTS THE FIND"), ("gap", 60), ("kicker", "27–28 APRIL"),
               ("sub", "BRITISH NEWS REPORTS"), ("gap", 60), ("kicker", "U.S. COAST GUARD"),
               ("sub", "“ASSESSING”")]), "check-before-use/x09_news-timeline.png")

    # 10
    put(stack([("kicker", "PROTECTION OF MILITARY REMAINS ACT 1986"), ("head_s", "Designation Order 2026"),
               ("rule",), ("note", "SCHEDULE 1 · IN FORCE 30 MARCH 2026"), ("head", "“USCG Tampa 26th September 1918”")]),
        "cards/c10_uk-order.png")
    put(stack([("x",), ("head_s", "In memory of the 131 aboard USCGC Tampa"), ("rule",),
               ("sub", "26 SEPTEMBER 1918")]), "cards/c10_memorial.png")

    # needs-check quote cards
    put(quote_card("the only known recovered distinguishing part", "U.S. VICE-CONSUL · 1924",
                   "CONFIRM THE WORDING IN DANFS BEFORE USE"), "check-before-use/x01_quote-vice-consul.png")
    put(quote_card("deep regret at the loss of the U.S.S. Tampa", "BRITISH ADMIRALTY TO VICE ADMIRAL SIMS · 1918",
                   "CONFIRM THE WORDING IN THE COAST GUARD WWI NARRATIVE BEFORE USE"),
        "check-before-use/x05_quote-admiralty.png")
    put(stack([("kicker", "THE RECORDS DISAGREE"), ("sub", "U-BOAT LOG: ABOUT 20:15"),
               ("sub", "CONVOY: AN EXPLOSION FELT ABOUT 20:45")]), "check-before-use/x04_records-disagree.png")


if __name__ == "__main__":
    build(sys.argv[1])
