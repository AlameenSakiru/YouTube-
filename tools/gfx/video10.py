"""Every graphic in video 10 (the Ironton and the Ohio), keyed by its G number in video-10/edit-plan.json.
Selected by render.py when GFX_SET=video10. The look and the drawing helpers are in video10_kit.py.

Facts and quotes are word for word from scripts/10-ironton-and-ohio.md. NOAA does not publish the positions of the
two wrecks, so every position on these maps is approximate and says so. The sanctuary's boundaries are simplified.
Sonar pictures, the point cloud and the ship profiles are drawings, labelled as such.
"""
import math
import numpy as np
import cairo
from style import W, H, ease_out, ease_in_out, ramp
from video10_kit import *
from video10_kit import _font, _draw, _w, _poly, G

APPROX = 'POSITIONS APPROXIMATE · NOAA DOES NOT PUBLISH THEM'


def tally(cr, t, n, lost_from, start, lost_start, x0, y, gap=70, h=120):
    """n upright marks; from `lost_from` on they turn hollow at `lost_start` (no figures: the dead are not shown)."""
    for i in range(n):
        a = ramp(t, start + i * 0.08, 0.3)
        if a <= 0: continue
        x = x0 + i * gap
        lost = i >= lost_from and t >= lost_start
        k = ramp(t, lost_start + (i - lost_from) * 0.12, 0.4) if i >= lost_from else 0
        rrect(cr, x - 14, y - h, 28, h, 14)
        if k > 0:
            cr.set_source_rgba(*BRONZE, a * (1 - k)); cr.fill_preserve()
            cr.set_source_rgba(*PALE, a * (0.35 + 0.4 * (1 - k))); cr.set_line_width(2.5); cr.stroke()
        else:
            cr.set_source_rgba(*BRONZE, a); cr.fill()


def person_plate(cr, gid, t, d, name, role, kick):
    backdrop(cr, gid, t, d, 6, 0.62); neat(cr)
    g = cairo.LinearGradient(0, 0, 1200, 0)
    g.add_color_stop_rgba(0, NAVY[0], NAVY[1], NAVY[2], 0.88); g.add_color_stop_rgba(1, NAVY[0], NAVY[1], NAVY[2], 0)
    cr.set_source(g); cr.rectangle(0, H - 440, 1200, 320); cr.fill()
    kicker(cr, kick, 200, H - 330, t, 0.0)
    head(cr, name, 140, H - 228, 104, WHITE, 'left', t, 0.15)
    grow(cr, 146, H - 196, 446, H - 196, t, 0.35, 0.5, BRONZE, 1, 2)
    mono(cr, role.upper(), 146, H - 150, 30, PALE, 'left', t, 0.5)


def scene_title(cr, kick, title, t, x=150, y=210, start=0.0, size=60):
    kicker(cr, kick, x + 54, y - 70, t, start)
    head(cr, title, x, y, size, WHITE, 'left', t, start + 0.1)


def lake_dots(seed, n, poly, v):
    """n points inside the water of the simplified sanctuary, crowded toward Thunder Bay. They show how many, not where."""
    rng = np.random.default_rng(seed); out = []
    import maps as M
    path = [v.xy(*p) for p in poly]
    def inside(x, y):
        c = False; j = len(path) - 1
        for i in range(len(path)):
            (xi, yi), (xj, yj) = path[i], path[j]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi: c = not c
            j = i
        return c
    tries = 0
    while len(out) < n and tries < 20000:
        tries += 1
        if rng.random() < 0.55: la, lo = rng.normal(45.03, 0.12), rng.normal(-83.25, 0.16)
        else: la, lo = rng.uniform(44.5, 45.62), rng.uniform(-83.7, -82.35)
        x, y = v.xy(la, lo)
        if inside(x, y) and M.in_lake(la, lo): out.append((x, y))
    return out


_DOTS = {}


def sanctuary_dots(cr, t, start, known=True, faint=False, a_max=1.0):
    key = ('k' if known else 'f')
    if key not in _DOTS: _DOTS[key] = lake_dots(3 if known else 9, 100, SANCT_2014, SANCT)
    for i, (x, y) in enumerate(_DOTS[key]):
        a = ramp(t, start + i * 0.012, 0.25) * a_max
        if a <= 0: continue
        if faint: dot(cr, x, y, 6, PALE, a * 0.75, fill=False, width=1.6)
        else: dot(cr, x, y, 5, BRONZE, a * 0.9)


def sanct_poly(cr, v, poly, t, start, col=BRONZE, fill=0.16, dash=None, dur=0.6):
    a = ramp(t, start, dur)
    if a <= 0: return
    cr.save(); lake_clip(cr, v); poly_ll(cr, v, poly); cr.set_source_rgba(*col, fill * a); cr.fill(); cr.restore()
    cr.save(); poly_ll(cr, v, poly); cr.set_source_rgba(*col, 0.9 * a); cr.set_line_width(2.5); cr.set_dash(dash or []); cr.stroke(); cr.restore()


def lawnmower(cr, v, poly, frac, n=22, col=BRONZE, a=1.0):
    """Survey lines filling a quadrilateral, back and forth, up to `frac` of the job. Returns the boat position."""
    p = [v.xy(*q) for q in poly]
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p    # p0->p1 is one long side, p3->p2 the other
    segs = []
    for i in range(n):
        f = (i + 0.5) / n
        a_ = (x0 + (x3 - x0) * f, y0 + (y3 - y0) * f); b_ = (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)
        segs.append((a_, b_) if i % 2 == 0 else (b_, a_))
    tot = frac * n; pos = None
    cr.save(); cr.set_line_width(max(2, 0.9 * math.hypot(x3 - x0, y3 - y0) / n)); cr.set_source_rgba(*col, 0.35 * a)
    for i, (a_, b_) in enumerate(segs):
        if i >= tot: break
        k = min(1, tot - i)
        e = (a_[0] + (b_[0] - a_[0]) * k, a_[1] + (b_[1] - a_[1]) * k)
        cr.move_to(*a_); cr.line_to(*e); pos = e
    cr.stroke(); cr.restore()
    return pos


def frame_poly(cr, v, poly, col=WHITE, a=1.0, dash=(10, 6), width=2.5):
    if a <= 0: return
    poly_ll(cr, v, poly); cr.set_source_rgba(*col, a); cr.set_line_width(width); cr.set_dash(list(dash) if dash else []); cr.stroke(); cr.set_dash([])


def lerp_poly(pa, pb, k):
    return [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) for a, b in zip(pa, pb)]


# ================================================================ SECTION 1: still standing
@reg('G01')
def g01(cr, t, d):
    card(cr, 'G01', t, d, 'SANK IN', ['1894'], cols=[BRONZE], size=230, fam=LIGHT)


@reg('G02')
def g02(cr, t, d):
    def draw(k):
        schooner(cr, 610, 930, 600, k, WHITE, lw=2.2)
        waterline(cr, 930, 460, 1460, k, t)
    name_card(cr, 'G02', t, d, 'Ironton', ['SCHOONER BARGE', '1873 TO 1894'], kick='HER NAME', drawing=draw)


@reg('G03')
def g03(cr, t, d):
    timeline(cr, 'G03', t, d, 1885, 2030, [(1894, 'SANK', RED, 0.15), (2019, 'FOUND', BRONZE, 0.45)],
             span=(1894, 2019, '125 years', 0.8), kick='NOBODY KNEW WHERE SHE WAS')


@reg('G04')
def g04(cr, t, d):
    v = PI_WIDE
    chart_map(cr, v, t); neat(cr)
    town(cr, v, PRESQUE, 'PRESQUE ISLE LIGHT', t, 0.0, 'right')
    xo, yo = sea_glyph(cr, v, OHIO_AT, 0.9, t, 0.3)
    xi, yi = sea_glyph(cr, v, IRONTON_AT, 0.9, t, 0.6)
    a = ramp(t, 1.0, 0.5)
    if a > 0:
        line(cr, xo + 30, yo - 20, xi - 30, yi + 20, BRONZE, 0.6 * a, 2, [6, 6])
    label_box(cr, 'SAME COLLISION', xi + 60, yi - 70, t, 1.0, sub='SAME NIGHT · 1894')
    scene_title(cr, 'LAKE HURON', 'Two wrecks', t)
    note(cr, APPROX, t, 0.8)


@reg('G05')
def g05(cr, t, d):
    question(cr, 'G05', t, d, ['How do two ships sink together', 'and stay upright', 'for more than a century?'], size=92)


@reg('G06')
def g06(cr, t, d):
    question(cr, 'G06', t, d, ['Why did it take', '125 years to find them?'], size=100)


@reg('G07')
def g07(cr, t, d):
    backdrop(cr, 'G07', t, d, 18, 0.40); neat(cr)
    t1 = TT('G07', 0, 0.4); t2 = TT('G07', 1, 2.2)
    tally(cr, t, 7, 2, 0.1, t2, W / 2 - 3 * 90, 520, gap=90, h=150)
    head(cr, '7 men aboard', W / 2, 680, 92, WHITE, 'center', t, t1)
    head(cr, '5 never came home', W / 2, 800, 92, BRONZE, 'center', t, t2)


# ================================================================ SECTION 2: Shipwreck Alley
@reg('G08')
def g08(cr, t, d):
    v = View(44.75, -84.0, 205)
    chart_map(cr, v, t, lake_labels=[('LAKE HURON', (44.55, -82.35)), ('LAKE MICHIGAN', (43.9, -87.0))]); neat(cr)
    _font(cr, LIGHT, 34); _draw(cr, 'MICHIGAN', *v.xy(43.7, -84.75), PALE, 0.55, 'center', tr=10, shadow=False)
    x, y = v.xy(*ALPENA); ping(cr, x, y, t, BRONZE, 8, ramp(t, 0.2, 0.4))
    label_box(cr, 'THUNDER BAY', x + 40, y - 40, t, 0.4, sub='ALPENA, MICHIGAN')


@reg('G09')
def g09(cr, t, d):
    backdrop(cr, 'G09', t, d, 10, 0.45); neat(cr)
    kicker(cr, 'WHAT SAILORS CALLED IT', W / 2, 420, t, 0.0, 'center')
    head(cr, 'SHIPWRECK ALLEY', W / 2, 590, 140, WHITE, 'center', t, 0.1, tr=18)


def _sanct_base(cr, t, poly_a=1.0):
    v = SANCT
    chart_map(cr, v, t, lake_labels=[('LAKE HURON', (44.75, -82.0))]); neat(cr)
    town(cr, v, ALPENA, 'ALPENA', t, 0.0, 'right')
    return v


@reg('G10')
def g10(cr, t, d):
    v = _sanct_base(cr, t)
    sanctuary_dots(cr, t, 0.2, known=True)
    label_box(cr, 'ABOUT 100 KNOWN WRECKS', 1180, 230, t, 0.4, size=30)
    note(cr, 'THE DOTS SHOW HOW MANY, NOT WHERE', t, 0.6)


@reg('G11')
def g11(cr, t, d):
    v = _sanct_base(cr, t)
    sanctuary_dots(cr, t, -9, known=True)
    t1 = TT('G11', 0, 1.6)
    sanctuary_dots(cr, t, t1, known=False, faint=True)
    label_box(cr, 'ABOUT 100 KNOWN WRECKS', 1180, 230, t, -9, size=30)
    label_box(cr, 'ABOUT 100 MORE NEVER FOUND', 1180, 310, t, t1 + 0.3, col=WHITE, size=30)
    note(cr, 'THE DOTS SHOW HOW MANY, NOT WHERE', t, -9)


@reg('G12')
def g12(cr, t, d):
    v = PI_WIDE
    chart_map(cr, v, t); neat(cr)
    town(cr, v, PRESQUE, 'PRESQUE ISLE', t, 0.0, 'right')
    x, y = v.xy(45.50, -83.20)
    area(cr, x, y, 220, 140, BRONZE, ramp(t, 0.2, 0.6), 0.10)
    head(cr, '?', x, y + 40, 150, BRONZE, 'center', t, 0.5)
    label_box(cr, 'THE IRONTON', x + 290, y - 120, t, 0.8, sub='ONE OF THE LOST ONES')
    note(cr, 'AREA APPROXIMATE', t, 0.8)


@reg('G13')
def g13(cr, t, d):
    chart_bg(cr); neat(cr)
    t0, t1, t2 = TT('G13', 0, 0.3), TT('G13', 1, 2.4), TT('G13', 2, 4.0)
    x0, y, L = 330, 760, 1120
    k = ramp(t, 0.0, 0.8)
    s = schooner(cr, x0, y, L, k, WHITE, lw=2.6, yawl=False)
    waterline(cr, y, 200, 1760, k, t)
    scene_title(cr, 'SCHOONER BARGE', 'Ironton', t)
    label_box(cr, 'BUILT 1873', 1300, 230, t, t0)
    if s and t >= t1:
        for (mx, my, tx, ty) in s['masts']:
            dot(cr, tx, ty, 7, BRONZE, ramp(t, t1, 0.3))
        label_box(cr, 'THREE MASTS', s['masts'][0][2] + 40, s['masts'][0][3] + 20, t, t1)
    ka = ease_out(ramp(t, t2, 0.8))
    if ka > 0:
        yy = y + 70
        line(cr, x0, yy, x0 + L * ka, yy, BRONZE, 1, 2.5)
        line(cr, x0, yy - 16, x0, yy + 16, BRONZE, 1, 2.5)
        if ka > 0.99: line(cr, x0 + L, yy - 16, x0 + L, yy + 16, BRONZE, 1, 2.5)
        mono(cr, 'ABOUT 190 FT', x0 + L / 2, yy + 52, 30, BRONZE, 'center', t, t2 + 0.5)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


@reg('G14')
def g14(cr, t, d):
    chart_bg(cr); neat(cr)
    y = 700; k = ramp(t, 0.0, 0.6); dx = 10 * math.sin(t * 0.8)
    st = steamer(cr, 1080 + dx, y, 640, k, WHITE, smoke=1, t=t, lw=2.3)
    sc = schooner(cr, 170 + dx, y, 560, k, BRONZE, lw=2.3, sails=0.35)
    if st and sc:
        towline(cr, st['tow_stern'], (sc['bow'][0] - 6, sc['bow'][1] + 10), PALE, k, 26, 2.5, ease_out(ramp(t, 0.4, 0.8)))
    waterline(cr, y, 150, 1770, k, t)
    head(cr, 'Built to be towed', W / 2, 300, 96, WHITE, 'center', t, 0.3)
    mono(cr, 'A STEAMER PULLED ONE OR MORE BARGES', W / 2, 370, 28, PALE, 'center', t, 0.6)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


@reg('G15')
def g15(cr, t, d):
    def draw(k):
        steamer(cr, 600, 930, 720, k, WHITE, smoke=1, t=t, lw=2.2)
        waterline(cr, 930, 420, 1500, k, t)
    name_card(cr, 'G15', t, d, 'Charles J. Kershaw', ['WOODEN STEAMER', 'SEPTEMBER 1894 · TWO BARGES IN TOW'], drawing=draw, size=96)


@reg('G16')
def g16(cr, t, d):
    v = UPPER
    chart_map(cr, v, t, lake_labels=[('LAKE ERIE', (42.0, -80.6)), ('LAKE HURON', (44.4, -81.6)), ('LAKE SUPERIOR', (47.7, -87.6))]); neat(cr)
    route(cr, v, UP_LAKES, t, 0.2, 1.8)
    town(cr, v, MARQUETTE, 'MARQUETTE', t, 1.6, 'center', dy=-22)
    label_box(cr, 'SAILING EMPTY', 1190, 830, t, 0.6, sub='TWO BARGES IN TOW')
    note(cr, 'ROUTE SIMPLIFIED', t, 0.6)


@reg('G17')
def g17(cr, t, d):
    def draw(k):
        schooner(cr, 610, 930, 600, k, WHITE, sails=1.0, lw=2.2)
        waterline(cr, 930, 460, 1460, k, t)
    name_card(cr, 'G17', t, d, 'Moonlight', ['SCHOONER · BUILT 1874', 'MILWAUKEE'], drawing=draw)


@reg('G18')
def g18(cr, t, d):
    quote(cr, 'G18', t, d, 'The queen of the lake schooners', 'What many people called her', size=96)


def _tow(cr, t, lit=None, label_t=(0, 0, 0), k=1.0, dim_others=False):
    y = 720
    ph = 6 * math.sin(t * 0.8)
    a_k = 0.35 if (dim_others and lit != 'k') else 1
    a_m = 0.35 if (dim_others and lit != 'm') else 1
    a_i = 0.35 if (dim_others and lit != 'i') else 1
    ck = BRONZE if lit == 'k' else WHITE; cm = BRONZE if lit == 'm' else WHITE; ci = BRONZE if lit == 'i' else WHITE
    st = steamer(cr, 1290 + ph, y, 480, k * a_k, ck, smoke=1, t=t, lw=2.2)
    mo = schooner(cr, 735 + ph, y, 400, k * a_m, cm, lw=2.0)
    ir = schooner(cr, 170 + ph, y, 400, k * a_i, ci, lw=2.0)
    if st and mo: towline(cr, st['tow_stern'], (mo['bow'][0] - 4, mo['bow'][1] + 8), PALE, k * min(a_k, a_m), 22, 2.5)
    if mo and ir: towline(cr, (mo['stern'][0] + 4, mo['stern'][1] + 6), (ir['bow'][0] - 4, ir['bow'][1] + 8), BRONZE if lit == 'i' else PALE,
                          k * min(a_m, a_i), 22, 2.5)
    waterline(cr, y, 120, 1800, k, t)
    mono(cr, 'KERSHAW', 1530 + ph, y + 90, 28, ck, 'center', t, label_t[0], a_max=a_k)
    mono(cr, 'MOONLIGHT', 935 + ph, y + 90, 28, cm, 'center', t, label_t[1], a_max=a_m)
    mono(cr, 'IRONTON', 370 + ph, y + 90, 28, ci, 'center', t, label_t[2], a_max=a_i)


@reg('G19')
def g19(cr, t, d):
    chart_bg(cr); neat(cr)
    t0, t1, t2 = TT('G19', 0, 0.6), TT('G19', 1, 1.5), TT('G19', 2, 2.6)
    _tow(cr, t, label_t=(t1, t2, t2 + 0.8), k=ramp(t, 0.0, 0.6))
    scene_title(cr, 'SEPTEMBER 1894', 'The tow', t)
    mono(cr, 'THREE SHIPS · TWO ROPES', W - 150, 210, 28, BRONZE, 'right', t, t0)
    note(cr, 'SIMPLIFIED DRAWING · NOT TO SCALE', t, 0.6)


@reg('G20')
def g20(cr, t, d):
    chart_bg(cr); neat(cr)
    _tow(cr, t, lit='i', label_t=(-9, -9, -9), dim_others=True)
    scene_title(cr, 'SEPTEMBER 1894', 'The tow', t, start=-9)
    label_box(cr, 'AT THE END OF THE LINE', 170, 930, t, 0.2, size=30)
    note(cr, 'SIMPLIFIED DRAWING · NOT TO SCALE', t, -9)


# ================================================================ SECTION 3: the Ohio
@reg('G21')
def g21(cr, t, d):
    chart_bg(cr); neat(cr)
    x0, y, L = 330, 760, 1180
    k = ramp(t, 0.0, 0.7)
    st = steamer(cr, x0, y, L, k, WHITE, smoke=0.6, t=t, lw=2.6)
    waterline(cr, y, 200, 1760, k, t)
    scene_title(cr, 'WOODEN BULK FREIGHTER', 'Ohio', t)
    if st:
        px = x0 + 0.895 * L; py = st['deck_y'] - 0.075 * L
        a = ramp(t, 0.6, 0.4)
        line(cr, px, py - 10, px, py - 120, BRONZE, a, 2)
        label_box(cr, 'PILOTHOUSE AT THE BOW', px, py - 140, t, 0.6, align='right')
    ka = ease_out(ramp(t, 1.0, 0.8))
    if ka > 0:
        yy = y + 80
        line(cr, x0, yy, x0 + L * ka, yy, BRONZE, 1, 2.5); line(cr, x0, yy - 16, x0, yy + 16, BRONZE, 1, 2.5)
        if ka > 0.99: line(cr, x0 + L, yy - 16, x0 + L, yy + 16, BRONZE, 1, 2.5)
        mono(cr, 'ABOUT 200 FT', x0 + L / 2, yy + 52, 30, BRONZE, 'center', t, 1.5)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


@reg('G22')
def g22(cr, t, d):
    v = ROUTE_E
    chart_map(cr, v, t, lake_labels=[('LAKE SUPERIOR', (47.75, -88.2)), ('LAKE HURON', (44.55, -81.7)), ('LAKE ERIE', (41.85, -81.0)),
                                      ('LAKE ONTARIO', (43.95, -77.7))]); neat(cr)
    t0 = TT('G22', 0, 2.0)
    town(cr, v, DULUTH, 'DULUTH', t, 0.0, 'right')
    route(cr, v, DOWN_LAKES, t, 0.3, max(1.2, t0 - 0.2))
    town(cr, v, OGDENSBURG, 'OGDENSBURG, N.Y.', t, t0, 'right', dy=-22)
    label_box(cr, 'GRAIN', 200, 900, t, 0.5, sub='DULUTH TO OGDENSBURG')
    note(cr, 'ROUTE SIMPLIFIED', t, 0.6)


@reg('G23')
def g23(cr, t, d):
    card(cr, 'G23', t, d, 'THE OHIO', ['Crew of 16'], size=150)


@reg('G24')
def g24(cr, t, d):
    v = HURON
    chart_map(cr, v, t, lake_labels=[('LAKE HURON', (44.3, -81.9))]); neat(cr)
    cr.save(); lake_clip(cr, v)
    wind_arrows(cr, t, (250, 150, 1650, 1000), -math.pi / 2, ramp(t, 0.1, 0.5), n=26, col=WHITE, length=110)
    cr.restore()
    scene_title(cr, '25 SEPTEMBER 1894, NIGHT', 'A strong south wind', t)
    label_box(cr, 'CLEAR SKY · ROUGH WATER', 1240, 930, t, 0.6)


def _ship_on_track(cr, v, a_ll, b_ll, f, L, col, a, label=None, lab_dx=30, lab_dy=-30, t=0, start=0, n=1, gap=0.35):
    """n ship icons in a line along a track from a to b, the first at fraction f (a tow when n > 1)."""
    (xa, ya), (xb, yb) = v.xy(*a_ll), v.xy(*b_ll)
    ang = math.atan2(yb - ya, xb - xa); D = math.hypot(xb - xa, yb - ya)
    for k in range(n):
        ff = f - k * 1.25 * L / D
        x, y = xa + (xb - xa) * ff, ya + (yb - ya) * ff
        top_ship(cr, x, y, ang, L * (1.0 if k == 0 else 0.9), col, a, 0.35)
        if k > 0:
            x2, y2 = xa + (xb - xa) * (ff + 1.25 * L / D), ya + (yb - ya) * (ff + 1.25 * L / D)
            line(cr, x + math.cos(ang) * L * 0.45, y + math.sin(ang) * L * 0.45, x2 - math.cos(ang) * L * 0.5, y2 - math.sin(ang) * L * 0.5,
                 PALE, a * 0.8, 1.5)
    x, y = xa + (xb - xa) * f, ya + (yb - ya) * f
    if label: label_box(cr, label, x + lab_dx, y + lab_dy, t, start, col=col, size=24)


@reg('G25')
def g25(cr, t, d):
    v = PI
    chart_map(cr, v, t); neat(cr)
    town(cr, v, PRESQUE, 'PRESQUE ISLE LIGHT', t, 0.0, 'right')
    f = 0.25 + 0.30 * ease_in_out(ramp(t, 0.3, 4.5))
    _ship_on_track(cr, v, (45.30, -83.36), (45.52, -83.46), f, 80, WHITE, ramp(t, 0.2, 0.5), 'KERSHAW AND TWO BARGES', 40, 0, t, 0.5, n=3)
    g = 0.15 + 0.25 * ease_in_out(ramp(t, 1.0, 4.0))
    _ship_on_track(cr, v, (45.62, -83.32), (45.40, -83.36), g, 80, BRONZE, ramp(t, 1.0, 0.5), 'OHIO', 40, 0, t, 1.3)
    scene_title(cr, 'SHORTLY AFTER MIDNIGHT', 'Heading for each other', t)
    note(cr, 'POSITIONS AND TRACKS APPROXIMATE', t, 0.8)


# ================================================================ SECTION 4: twelve thirty
@reg('G26')
def g26(cr, t, d):
    backdrop(cr, 'G26', t, d, 14, 0.40); neat(cr)
    cx, cy, R = 560, 560, 230
    a = ramp(t, 0.0, 0.4)
    dot(cr, cx, cy, R, NAVY, 0.6 * a); dot(cr, cx, cy, R, PALE, 0.8 * a, fill=False, width=3)
    for i in range(60):
        ang = math.radians(i * 6 - 90); r0 = R - (26 if i % 5 == 0 else 12)
        line(cr, cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + (R - 4) * math.cos(ang), cy + (R - 4) * math.sin(ang),
             PALE, a * (0.9 if i % 5 == 0 else 0.4), 3 if i % 5 == 0 else 1.5)
    k = ease_in_out(ramp(t, 0.2, 1.4))
    mins = 30 * k
    am = math.radians(mins * 6 - 90); ah = math.radians((mins / 60) * 30 - 90)
    line(cr, cx, cy, cx + R * 0.82 * math.cos(am), cy + R * 0.82 * math.sin(am), BRONZE, a, 6)
    line(cr, cx, cy, cx + R * 0.52 * math.cos(ah), cy + R * 0.52 * math.sin(ah), WHITE, a, 9)
    dot(cr, cx, cy, 12, BRONZE, a)
    head(cr, '12:30 a.m.', 900, 520, 150, WHITE, 'left', t, 0.4)
    mono(cr, '26 SEPTEMBER 1894', 908, 600, 34, BRONZE, 'left', t, 0.8)
    mono(cr, 'A FEW MILES NORTH OF', 908, 680, 28, PALE, 'left', t, TT('G26', 0, 1.6), bold=False)
    mono(cr, 'THE PRESQUE ISLE LIGHTHOUSE', 908, 724, 28, PALE, 'left', t, TT('G26', 0, 1.6), bold=False)


@reg('G27')
def g27(cr, t, d):
    chart_bg(cr); neat(cr)
    y = 700
    k = ease_in_out(ramp(t, 0.6, 3.0))
    st = steamer(cr, 1300, y, 480, 1, WHITE, smoke=0.0, lw=2.2)
    mo = schooner(cr, 735 + 110 * k, y, 400, 1, WHITE, lw=2.0)
    ir = schooner(cr, 170 + 190 * k, y, 400, 1, BRONZE, lw=2.0)
    if st and mo: towline(cr, st['tow_stern'], (mo['bow'][0] - 4, mo['bow'][1] + 8), PALE, 1, 22 + 26 * k, 2.5)
    if mo and ir: towline(cr, (mo['stern'][0] + 4, mo['stern'][1] + 6), (ir['bow'][0] - 4, ir['bow'][1] + 8), PALE, 1, 22 + 30 * k, 2.5)
    waterline(cr, y, 120, 1800, 1, t)
    wind_arrows(cr, t, (150, 380, 1200, 560), 0.0, ramp(t, 0.2, 0.5), n=12, col=PALE, length=100)
    label_box(cr, 'ENGINE FAILED', 1540, 470, t, 0.2, col=RED)
    mono(cr, 'WIND FROM THE SOUTH  →', 160, 340, 26, PALE, 'left', t, 0.3)
    head(cr, 'Pushed straight toward her', W / 2, 960, 70, WHITE, 'center', t, 1.2)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6, y=H - 150)


@reg('G28')
def g28(cr, t, d):
    card(cr, 'G28', t, d, 'SOME ACCOUNTS', ['The line snapped'], size=120)


@reg('G29')
def g29(cr, t, d):
    backdrop(cr, 'G29', t, d, 16, 0.44); neat(cr)
    kicker(cr, "NOAA'S ACCOUNT, FROM THE SURVIVORS", W / 2, 400, t, 0.0, 'center')
    head(cr, 'It was cut', W / 2, 560, 130, BRONZE, 'center', t, 0.2)
    head(cr, 'to avoid a collision', W / 2, 690, 96, WHITE, 'center', t, TT('G29', 0, 2.2))


@reg('G30')
def g30(cr, t, d):
    chart_bg(cr); neat(cr)
    wind_arrows(cr, t, (200, 250, 1700, 950), -math.pi / 2, ramp(t, 0.1, 0.5), n=18, col=PALE, length=90)
    p0 = (700, 900)
    want = [(700, 900), (700, 600), (700, 330)]
    took = [(700, 900), (760, 700), (900, 520), (1120, 380), (1300, 300)]
    arrow(cr, want, WHITE, 0.6 * ramp(t, 0.2, 0.4), 3, 16, 1.0, [10, 8])
    mono(cr, 'WHERE THEY MEANT TO GO', 730, 330, 24, PALE, 'left', t, 0.3)
    k = ease_in_out(ramp(t, 0.5, 2.6))
    arrow(cr, took, BRONZE, 1, 4, 20, k)
    # the ship at the tip of the bronze track
    seg = took; Ls = [math.hypot(seg[i + 1][0] - seg[i][0], seg[i + 1][1] - seg[i][1]) for i in range(len(seg) - 1)]
    L = sum(Ls) * k; acc = 0; pos, ang = seg[0], -math.pi / 2
    for i, s in enumerate(Ls):
        if acc + s >= L:
            f = (L - acc) / s; pos = (seg[i][0] + (seg[i + 1][0] - seg[i][0]) * f, seg[i][1] + (seg[i + 1][1] - seg[i][1]) * f)
            ang = math.atan2(seg[i + 1][1] - seg[i][1], seg[i + 1][0] - seg[i][0]); break
        acc += s
    top_ship(cr, pos[0], pos[1], ang, 80, BRONZE, 1, 0.4)
    label_box(cr, 'IRONTON: RUNNING OFF COURSE', 1150, 560, t, 1.4)
    scene_title(cr, 'ON HER OWN', 'With the wind behind her', t, x=150, y=210)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


# ================================================================ SECTION 5: the collision
@reg('G31')
def g31(cr, t, d):
    person_plate(cr, 'G31', t, d, 'William Wooley', 'Ironton sailor · survivor', 'TOLD A NEWSPAPER THE NEXT DAY')


@reg('G32')
def g32(cr, t, d):
    quote(cr, 'G32', t, d, 'At this time we sighted a steamer on our starboard bow.', 'William Wooley', 'Ironton sailor',
          size=78, src='Duluth News Tribune, 27 September 1894')


@reg('G33')
def g33(cr, t, d):
    chart_bg(cr); neat(cr)
    x0, y, L = 330, 700, 1200
    st = steamer(cr, x0, y, L, 1, WHITE, lw=2.6)
    waterline(cr, y, 200, 1760, 1, t)
    scene_title(cr, 'THE OHIO', 'Struck on the quarter', t)
    t0 = TT('G33', 0, 1.8)
    hx, hy = x0 + 0.10 * L, y - 0.02 * L
    hw = 0.06 * L                       # about 12 ft of a 200 ft ship
    a = ramp(t, t0 - 0.6, 0.5)
    if a > 0:
        rng = np.random.default_rng(4)
        cr.move_to(hx - hw / 2, hy)
        for k in range(1, 14):
            ang = math.pi + k / 14 * 2 * math.pi
            r = hw / 2 * (0.75 + 0.35 * rng.random())
            cr.line_to(hx + r * math.cos(ang), hy + r * 0.7 * math.sin(ang))
        cr.close_path(); cr.set_source_rgba(*NAVY, a); cr.fill_preserve(); cr.set_source_rgba(*RED, a); cr.set_line_width(3); cr.stroke()
        arrow(cr, [(hx - 260, hy + 260), (hx - 40, hy + 40)], BRONZE, a, 4, 20, ease_out(ramp(t, t0 - 0.6, 0.6)))
        mono(cr, "THE IRONTON'S BOW", hx - 270, hy + 300, 26, BRONZE, 'left', t, t0 - 0.4)
    ka = ease_out(ramp(t, t0, 0.5))
    if ka > 0:
        yy = hy - 0.11 * L
        line(cr, hx - hw / 2, yy, hx - hw / 2 + hw * ka, yy, RED, 1, 2.5)
        line(cr, hx - hw / 2, yy - 10, hx - hw / 2, yy + 10, RED, 1, 2.5)
        if ka > 0.99: line(cr, hx + hw / 2, yy - 10, hx + hw / 2, yy + 10, RED, 1, 2.5)
        label_box(cr, 'A HOLE ABOUT 12 FT ACROSS', hx + 160, y + 170, t, t0 + 0.3, col=RED, sub='ACCORDING TO NOAA')
        line(cr, hx + 30, hy + 30, hx + 150, y + 140, RED, ramp(t, t0 + 0.3, 0.3), 2)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


@reg('G34')
def g34(cr, t, d):
    backdrop(cr, 'G34', t, d, 16, 0.40); neat(cr)
    kicker(cr, 'THE MOONLIGHT', 420, 340, t, 0.0)
    rows = [('1', 'Cut the Ironton loose'), ('2', "Picked up the Ohio's crew")]
    for i, (n, s) in enumerate(rows):
        st = 0.2 + i * 0.6; y = 480 + i * 170
        a = ramp(t, st, 0.4)
        if a <= 0: continue
        dot(cr, 400, y - 30, 40, BRONZE, a, fill=False, width=3)
        mono(cr, n, 400, y - 16, 40, BRONZE, 'center', t, st)
        head(cr, s, 480, y, 88, WHITE, 'left', t, st)


@reg('G35')
def g35(cr, t, d):
    card(cr, 'G35', t, d, "THE OHIO'S FIRST MATE", ['Nearly two hours', 'on a floating ladder'], sub='PICKED UP BY THE KERSHAW', size=104)


@reg('G36')
def g36(cr, t, d):
    card(cr, 'G36', t, d, 'THE OHIO', ['Everyone saved'], sub='ALL 16 OF HER CREW', cols=[BRONZE], size=130)


# ================================================================ SECTION 6: out of sight
@reg('G37')
def g37(cr, t, d):
    chart_bg(cr); neat(cr)
    # A close view of the Ironton's bow. Drawn bow-left, so we look at her port side, where the hole was.
    y = 700; x0 = -1700; L = 3000
    fb, dr = 0.05 * L, 0.035 * L
    P = [(x0 + L, y - fb - 0.012 * L), (x0 + L - 0.04 * L * 0.3, y - fb * 0.2), (x0 + L - 0.04 * L, y + dr * 0.6),
         (x0 + L - 0.04 * L * 1.9, y + dr)]
    def stem(u):
        a_, b_, c_, d_ = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        return (a_ * P[0][0] + b_ * P[1][0] + c_ * P[2][0] + d_ * P[3][0], a_ * P[0][1] + b_ * P[1][1] + c_ * P[2][1] + d_ * P[3][1])
    flip = lambda x: W - x
    cr.save(); cr.translate(W, 0); cr.scale(-1, 1)
    cr.rectangle(0, 0, W, H); cr.clip()
    schooner(cr, x0, y, L, ramp(t, 0.0, 0.5), WHITE, lw=3, deckhouse=False)
    a = ramp(t, 0.5, 0.4)
    rng = np.random.default_rng(2)
    hx, hy = x0 + L - 330, y - 30
    if a > 0:
        for k in range(9):                          # the splintered stem
            sx, sy = stem(0.08 + k * 0.06)
            ang = math.radians(-20 - 30 * rng.random())
            ln = 26 + 22 * rng.random()
            line(cr, sx, sy, sx + ln * math.cos(ang), sy + ln * math.sin(ang), RED, a, 3)
        cr.move_to(hx - 60, hy)
        for k in range(1, 12):
            ang = math.pi + k / 12 * 2 * math.pi; r = 60 * (0.7 + 0.4 * rng.random())
            cr.line_to(hx + r * math.cos(ang), hy + r * 0.6 * math.sin(ang))
        cr.close_path(); cr.set_source_rgba(*NAVY, a); cr.fill_preserve(); cr.set_source_rgba(*RED, a); cr.set_line_width(3); cr.stroke()
    cr.restore()
    waterline(cr, y, 120, 1800, 1, t, amp=7)
    sx, sy = stem(0.1)
    label_box(cr, 'A HOLE IN THE PORT BOW', flip(hx) + 90, hy + 150, t, 0.7, col=RED)
    line(cr, flip(hx) + 40, hy + 30, flip(hx) + 110, hy + 110, RED, ramp(t, 0.7, 0.3), 2)
    label_box(cr, 'STEM SPLINTERED', flip(sx) - 30, sy - 70, t, 1.1, col=RED)
    scene_title(cr, 'THE IRONTON', 'What the light showed', t, x=W - 760)
    note(cr, "FROM WOOLEY'S ACCOUNT · SIMPLIFIED DRAWING", t, 0.6)


@reg('G38')
def g38(cr, t, d):
    v = PI
    chart_map(cr, v, t); neat(cr)
    town(cr, v, PRESQUE, 'PRESQUE ISLE LIGHT', t, 0.0, 'right')
    xo, yo = sea_glyph(cr, v, OHIO_AT, 0.9, t, 0.0)
    mono(cr, 'OHIO', xo - 50, yo + 10, 24, PALE, 'right', t, 0.2)
    pts = [v.xy(*COLLIDE), v.xy(45.46, -83.37), v.xy(45.49, -83.33), v.xy(*IRONTON_AT)]
    k = ease_in_out(ramp(t, 0.3, 2.6))
    arrow(cr, pts, BRONZE, 1, 3, 16, k, [4, 8])
    seg = pts; Ls = [math.hypot(seg[i + 1][0] - seg[i][0], seg[i + 1][1] - seg[i][1]) for i in range(len(seg) - 1)]
    L = sum(Ls) * k; acc = 0; pos, ang = seg[0], -1.0
    for i, s in enumerate(Ls):
        if acc + s >= L:
            f = (L - acc) / s; pos = (seg[i][0] + (seg[i + 1][0] - seg[i][0]) * f, seg[i][1] + (seg[i + 1][1] - seg[i][1]) * f)
            ang = math.atan2(seg[i + 1][1] - seg[i][1], seg[i + 1][0] - seg[i][0]); break
        acc += s
    top_ship(cr, pos[0], pos[1], ang + 0.6 * math.sin(t), 60, BRONZE, 1, 0.4)
    label_box(cr, 'MORE THAN AN HOUR ADRIFT', 1250, 300, t, 0.6, sub="ACCORDING TO NOAA'S ACCOUNT")
    label_box(cr, 'OUT OF SIGHT', 1250, 420, t, 1.4, col=WHITE)
    note(cr, 'POSITIONS AND DRIFT APPROXIMATE', t, 0.8)


@reg('G39')
def g39(cr, t, d):
    quote(cr, 'G39', t, d, 'Wooley was a short distance from me on a box. I swam to where he was.', 'William W. Parry',
          'Ironton sailor, survivor', size=76, src='Duluth News Tribune, 27 September 1894')


@reg('G40')
def g40(cr, t, d):
    card(cr, 'G40', t, d, 'WITHIN HOURS', ['Two rescued'], sub='BY THE PASSING STEAMER CHARLES HEBARD', size=140)


@reg('G41')
def g41(cr, t, d):
    chart_bg(cr, grid=False, soundings=False); neat(cr, 0.7)
    head(cr, 'Five lost', W / 2, 560, 140, WHITE, 'center', t, 0.3)
    mono(cr, 'HER CAPTAIN AMONG THEM', W / 2, 660, 30, PALE, 'center', t, 1.0, bold=False)


@reg('G42')
def g42(cr, t, d):
    v = PI_WIDE
    chart_map(cr, v, t); neat(cr)
    town(cr, v, PRESQUE, 'PRESQUE ISLE', t, 0.0, 'right')
    x, y = v.xy(45.50, -83.12)
    area(cr, x, y, 360, 220, WHITE, ramp(t, 0.1, 0.5), 0.06)
    head(cr, 'Where?', x, y + 40, 130, WHITE, 'center', t, 0.3)


# ================================================================ SECTION 7: the queen of the lake schooners
@reg('G43')
def g43(cr, t, d):
    v = MICH
    chart_map(cr, v, t, lake_labels=[('LAKE MICHIGAN', (43.6, -86.75))]); neat(cr)
    x, y = v.xy(*MILWAUKEE); ping(cr, x, y, t, BRONZE, 8, ramp(t, 0.1, 0.4))
    mono(cr, 'MILWAUKEE', x - 22, y + 9, 26, WHITE, 'right', t, 0.2)
    label_box(cr, 'THE MOONLIGHT', x + 60, y - 60, t, 0.4, sub='LAUNCHED 1874')


@reg('G44')
def g44(cr, t, d):
    v = THREE
    chart_map(cr, v, t, lake_labels=[('LAKE ERIE', (42.0, -80.8)), ('LAKE HURON', (44.4, -81.7)), ('LAKE MICHIGAN', (43.2, -87.6))]); neat(cr)
    town(cr, v, BUFFALO, 'BUFFALO', t, 0.0, 'right', dy=-18)
    route(cr, v, RACE, t, 0.2, 2.0)
    town(cr, v, MILWAUKEE, 'MILWAUKEE', t, 1.8, 'right')
    label_box(cr, 'THE RACE, 1880', 1300, 300, t, 0.4, sub='MOONLIGHT AND PORTER')
    note(cr, 'ROUTE SIMPLIFIED', t, 0.6)


@reg('G45')
def g45(cr, t, d):
    card(cr, 'G45', t, d, 'WHO WON?', ['Accounts still disagree'], size=110)


@reg('G46')
def g46(cr, t, d):
    def draw(k):
        schooner(cr, 610, 930, 600, k, WHITE, sails=1.0, lw=2.2)
        waterline(cr, 930, 460, 1460, k, t)
    name_card(cr, 'G46', t, d, 'Denis Sullivan', ['A MODERN SCHOONER', "CARRIES THE NAME OF THE MOONLIGHT'S CAPTAIN"], drawing=draw, size=100)


@reg('G47')
def g47(cr, t, d):
    backdrop(cr, 'G47', t, d, 16, 0.44); neat(cr)
    t0 = TT('G47', 0, 3.6)
    kicker(cr, 'BY 1894', W / 2, 380, t, 0.0, 'center')
    head(cr, 'A barge on a towline', W / 2, 520, 110, WHITE, 'center', t, 0.15)
    mono(cr, 'HER RACING DAYS LONG GONE', W / 2, 600, 30, PALE, 'center', t, 0.6)
    grow(cr, W / 2 - 120, 680, W / 2 + 120, 680, t, t0, 0.4, BRONZE, 1, 2)
    mono(cr, '1895 · TOWED TOWARD MARQUETTE', W / 2, 760, 34, BRONZE, 'center', t, t0 + 0.1)
    mono(cr, 'BY THE SAME KERSHAW', W / 2, 812, 34, BRONZE, 'center', t, t0 + 0.4)


@reg('G48')
def g48(cr, t, d):
    card(cr, 'G48', t, d, '29 SEPTEMBER 1895', ['Ashore at Marquette'], sub='PULLED OFF THE BEACH · BACK TO WORK', size=110)


@reg('G49')
def g49(cr, t, d):
    v = APOSTLE
    chart_map(cr, v, t); neat(cr)
    x, y = v.xy(*MICH_ISLAND)
    ping(cr, x, y, t, BRONZE, 7, ramp(t, 0.3, 0.4))
    label_box(cr, 'MICHIGAN ISLAND', x + 40, y - 40, t, 0.4)
    scene_title(cr, 'LAKE SUPERIOR · SEPTEMBER 1903', 'The Apostle Islands', t)


@reg('G50')
def g50(cr, t, d):
    card(cr, 'G50', t, d, 'MOONLIGHT · 1903', ['Every one of her crew', 'saved'], cols=[WHITE, BRONZE], size=110)


@reg('G51')
def g51(cr, t, d):
    v = View(46.86, -90.45, 1150)
    chart_map(cr, v, t); neat(cr)
    xi, yi = v.xy(*MICH_ISLAND); xm, ym = v.xy(*MOONLIGHT_AT)
    dot(cr, xi, yi, 6, WHITE, ramp(t, 0.0, 0.3)); mono(cr, 'MICHIGAN ISLAND', xi - 18, yi + 8, 22, WHITE, 'right', t, 0.0)
    grow(cr, xi + 10, yi + 40, xm - 10, ym + 40, t, 0.2, 0.6, BRONZE, 1, 2)
    mono(cr, '7 MILES EAST', (xi + xm) / 2, yi + 80, 24, BRONZE, 'center', t, 0.6)
    wreck_sym(cr, xm, ym, 0.9, BRONZE, ramp(t, 0.6, 0.4), ring=True)
    g = cairo.LinearGradient(W - 760, 0, W, 0)
    g.add_color_stop_rgba(0, NAVY[0], NAVY[1], NAVY[2], 0); g.add_color_stop_rgba(0.35, NAVY[0], NAVY[1], NAVY[2], 0.85)
    cr.set_source(g); cr.rectangle(W - 760, 0, 760, H); cr.fill()
    depth_col(cr, t, 240, 0.3, x=1600, max_ft=300, label='ABOUT 240 FT')
    scene_title(cr, 'THE MOONLIGHT TODAY', 'About 240 ft down', t)


@reg('G52')
def g52(cr, t, d):
    v = THREE
    chart_map(cr, v, t, lake_labels=[('LAKE SUPERIOR', (47.7, -87.4)), ('LAKE HURON', (44.4, -81.7))]); neat(cr)
    xm, ym = v.xy(*MOONLIGHT_AT)
    wreck_sym(cr, xm, ym, 0.8, BRONZE, ramp(t, 0.1, 0.4), ring=True)
    label_box(cr, 'MOONLIGHT', xm + 50, ym - 30, t, 0.3, sub='FOUND')
    t0 = TT('G52', 0, 2.6)
    xi, yi = v.xy(45.47, -83.30)
    area(cr, xi, yi, 60, 46, RED, ramp(t, t0, 0.4), 0.15)
    mono(cr, '?', xi, yi + 14, 40, RED, 'center', t, t0)
    label_box(cr, 'IRONTON', xi + 70, yi - 30, t, t0 + 0.2, col=RED, sub='NOBODY KNEW WHERE')


# ================================================================ SECTION 8: a hundred square miles
@reg('G53')
def g53(cr, t, d):
    timeline(cr, 'G53', t, d, 1885, 2030, [(1894, 'BOTH SANK', RED, 0.15), (2017, 'THE SEARCH', BRONZE, 0.45)],
             span=(1894, 2017, '123 years', 0.8), kick='BOTH WRECKS LOST FOR')


@reg('G54')
def g54(cr, t, d):
    v = PI_WIDE
    chart_map(cr, v, t); neat(cr)
    town(cr, v, PRESQUE, 'PRESQUE ISLE', t, 0.0, 'right')
    for ll, st in (((45.44, -83.24), 0.1), ((45.56, -83.10), 0.35)):
        x, y = v.xy(*ll)
        area(cr, x, y, 80, 60, WHITE, ramp(t, st, 0.3), 0.06)
        head(cr, '?', x, y + 28, 90, WHITE, 'center', t, st)
    note(cr, 'AREAS APPROXIMATE', t, 0.6)


@reg('G55')
def g55(cr, t, d):
    card(cr, 'G55', t, d, 'THE YEAR 2000', ['Thunder Bay National', 'Marine Sanctuary'], sub='THE FIRST NATIONAL MARINE SANCTUARY IN THE GREAT LAKES',
         size=104)


@reg('G56')
def g56(cr, t, d):
    v = _sanct_base(cr, t)
    t0 = TT('G56', 0, 2.2); t1 = TT('G56', 1, 6.5)
    sanct_poly(cr, v, SANCT_2000, t, 0.2, BRONZE, 0.28)
    label_box(cr, '2000', *v.xy(45.25, -83.25), t, 0.5)
    sanct_poly(cr, v, SANCT_2014, t, t0, WHITE, 0.10, dash=[10, 7], dur=1.0)
    label_box(cr, '2014: MUCH BIGGER', *v.xy(45.55, -82.95), t, t0 + 0.5, col=WHITE)
    label_box(cr, 'THEY GO LOOKING FOR THE LOST ONES', 160, 200, t, t1, size=28)
    note(cr, 'BOUNDARIES SIMPLIFIED', t, 0.6, y=H - 150)


@reg('G57')
def g57(cr, t, d):
    card(cr, 'G57', t, d, 'THE SEARCH', ['Summer 2017'], size=140)


def _pi_base(cr, t, title=None, kick=None):
    v = PI
    chart_map(cr, v, t); neat(cr)
    town(cr, v, PRESQUE, 'PRESQUE ISLE LIGHT', t, -9, 'right')
    if title: scene_title(cr, kick, title, t)
    return v


@reg('G58')
def g58(cr, t, d):
    v = _pi_base(cr, t, 'The survey area', 'SUMMER 2017')
    a = ramp(t, 0.2, 0.6)
    poly_ll(cr, v, SURVEY_2017); cr.set_source_rgba(*BRONZE, 0.12 * a); cr.fill()
    frame_poly(cr, v, SURVEY_2017, BRONZE, a, None)
    label_box(cr, 'ABOUT 100 SQUARE MILES', 1250, 360, t, 0.6, sub='NEVER MAPPED')
    note(cr, 'AREA APPROXIMATE', t, 0.6)


@reg('G59')
def g59(cr, t, d):
    card(cr, 'G59', t, d, '2017', ['Two lost ships', 'found'], cols=[WHITE, BRONZE], size=120)


@reg('G60')
def g60(cr, t, d):
    name_card(cr, 'G60', t, d, 'Choctaw', ['STEEL STEAMER', 'SANK AFTER A COLLISION IN FOG · 1915'])


@reg('G61')
def g61(cr, t, d):
    card(cr, 'G61', t, d, 'THE CHOCTAW', ['The captain and', 'all 21 crew rescued'], size=104)
    mono(cr, 'HIS GRANDDAUGHTER STILL LIVES IN MICHIGAN', W / 2, 820, 30, BRONZE, 'center', t, TT('G61', 0, 2.6))


@reg('G62')
def g62(cr, t, d):
    quote(cr, 'G62', t, d, 'When they found the Choctaw, I got so excited I got tears in my eyes.', "The captain's granddaughter",
          'to NOAA, 2017', size=76)


@reg('G63')
def g63(cr, t, d):
    backdrop(cr, 'G63', t, d, 10, 0.50); neat(cr)
    g = cairo.LinearGradient(0, 0, W * 0.6, 0)
    g.add_color_stop_rgba(0, NAVY[0], NAVY[1], NAVY[2], 0.85); g.add_color_stop_rgba(1, NAVY[0], NAVY[1], NAVY[2], 0)
    cr.set_source(g); cr.paint()
    kicker(cr, 'THE OTHER WRECK', 214, 400, t, 0.0)
    head(cr, 'About 300 ft', 160, 560, 150, WHITE, 'left', t, 0.1)
    head(cr, 'The Ohio', 164, 680, 84, BRONZE, 'left', t, 0.5)
    depth_col(cr, t, 300, 0.2, x=1560, max_ft=350, label='ABOUT 300 FT')


@reg('G64')
def g64(cr, t, d):
    chart_bg(cr); neat(cr)
    x, y, w, h = 210, 230, 1500, 640
    sonar_panel(cr, 'ohio', t, 0.0, x, y, w, h, 1.6)
    scene_title(cr, 'THE ROBOT’S SONAR, 2017', 'Two masts standing', t, x=150, y=170, size=52)
    t0 = TT('G64', 0, 1.8); t1 = TT('G64', 1, 3.4)
    cx = x + (1500 * 0.5 + 330) * w / 1500; cy = y + h / 2; Ls = 640 * 0.66 * h / 640
    for m, st in ((-0.62, t0), (0.55, t0 + 0.3)):
        my = cy + m * Ls / 2
        a = ramp(t, st, 0.4)
        if a <= 0: continue
        arrow(cr, [(cx + 250, y + h + 40), (cx + 200, my + 12)], WHITE, a, 3, 16)
    label_box(cr, 'SHADOWS OF STANDING MASTS', x + w, y + h + 74, t, t0, col=WHITE, size=26, align='right')
    label_box(cr, 'FORE AND AFT', x + 10, y + h + 74, t, t1, size=26)
    note(cr, 'DRAWN ILLUSTRATION · NOT THE REAL SONAR IMAGE', t, 0.4, y=H - 104)


@reg('G65')
def g65(cr, t, d):
    quote(cr, 'G65', t, d, 'Virtually all of their rigging and deck hardware is intact.', 'Charles Labadie', 'maritime historian', size=84)


@reg('G66')
def g66(cr, t, d):
    question(cr, 'G66', t, d, ['How is that', 'even possible?'], size=130)


# ================================================================ SECTION 9: why they stand
@reg('G67')
def g67(cr, t, d):
    backdrop(cr, 'G67', t, d, 18, 0.38); neat(cr)
    kicker(cr, 'IN SALT WATER', W / 2, 330, t, 0.0, 'center')
    # a plank full of holes, and a rusting bolt
    a = ramp(t, 0.1, 0.4)
    rrect(cr, 330, 470, 560, 120, 8); cr.set_source_rgba(*PALE, 0.15 * a); cr.fill_preserve(); cr.set_source_rgba(*PALE, a); cr.set_line_width(2.5); cr.stroke()
    rng = np.random.default_rng(6)
    for k in range(26):
        dot(cr, 360 + rng.random() * 500, 490 + rng.random() * 80, 4 + 6 * rng.random(), NAVY, a * ramp(t, 0.3 + k * 0.03, 0.2))
    mono(cr, 'CREATURES EAT THE WOOD', 610, 680, 30, WHITE, 'center', t, 0.4)
    b = ramp(t, 0.5, 0.4)
    cr.set_source_rgba(*PALE, b); cr.set_line_width(3); cr.rectangle(1260, 420, 120, 50); cr.stroke()
    cr.rectangle(1295, 470, 50, 170); cr.stroke()
    for k in range(40):
        dot(cr, 1265 + rng.random() * 110, 425 + rng.random() * 210, 3 + 6 * rng.random(), (0.72, 0.36, 0.18), b * 0.8)
    mono(cr, 'METAL RUSTS FAST', 1320, 680, 30, WHITE, 'center', t, 0.7)


@reg('G68')
def g68(cr, t, d):
    backdrop(cr, 'G68', t, d, 16, 0.44); neat(cr)
    kicker(cr, 'NOAA: LAKE HURON', W / 2, 380, t, 0.0, 'center')
    head(cr, 'Cold + fresh', W / 2, 540, 130, WHITE, 'center', t, 0.15)
    head(cr, '= slower decay', W / 2, 680, 130, BRONZE, 'center', t, 0.6)
    mono(cr, 'FEWER CREATURES THAT HARM WRECKS · SLOWER RUST', W / 2, 790, 28, PALE, 'center', t, 1.0)


@reg('G69')
def g69(cr, t, d):
    name_card(cr, 'G69', t, d, 'Nordmeer', ['GERMAN FREIGHTER', 'RAN AGROUND HERE IN 1966'])


@reg('G70')
def g70(cr, t, d):
    backdrop(cr, 'G70', t, d, 10, 0.50); neat(cr)
    g = cairo.LinearGradient(0, 0, W * 0.6, 0)
    g.add_color_stop_rgba(0, NAVY[0], NAVY[1], NAVY[2], 0.85); g.add_color_stop_rgba(1, NAVY[0], NAVY[1], NAVY[2], 0)
    cr.set_source(g); cr.paint()
    kicker(cr, 'THE NORDMEER', 214, 400, t, 0.0)
    head(cr, 'About 35 ft', 160, 560, 150, WHITE, 'left', t, 0.1)
    mono(cr, 'OF WATER', 166, 640, 32, BRONZE, 'left', t, 0.5)
    depth_col(cr, t, 35, 0.2, x=1560, max_ft=50, label='ABOUT 35 FT')


def freighter(cr, x0, y, L, a=1.0, col=WHITE, broken=0.0, sunk=0.0, lw=2.4):
    """A steel freighter of the 1950s in profile, simplified: cabins aft. broken/sunk 0..1."""
    if a <= 0: return
    yy = y + sunk * 0.16 * L
    cr.move_to(x0, yy - 0.05 * L); cr.line_to(x0 + L, yy - 0.06 * L); cr.line_to(x0 + L * 0.97, yy + 0.04 * L)
    cr.line_to(x0 + 0.03 * L, yy + 0.04 * L); cr.close_path()
    cr.set_source_rgba(*col, a * 0.12); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(lw); cr.stroke()
    hgt = 0.14 * L * (1 - 0.65 * broken)
    cr.move_to(x0 + 0.05 * L, yy - 0.05 * L); cr.line_to(x0 + 0.05 * L, yy - 0.05 * L - hgt)
    cr.line_to(x0 + 0.18 * L - broken * 0.04 * L, yy - 0.05 * L - hgt * (1 - 0.4 * broken)); cr.line_to(x0 + 0.20 * L, yy - 0.05 * L)
    cr.set_source_rgba(*col, a); cr.stroke()
    if broken < 0.5:
        cr.rectangle(x0 + 0.88 * L, yy - 0.06 * L - 0.05 * L, 0.06 * L, 0.05 * L); cr.stroke()


@reg('G71')
def g71(cr, t, d):
    chart_bg(cr); neat(cr)
    panels = [('1966', 'AGROUND', 0.0, 0.0), ('FOR DECADES', 'PART OF HER ABOVE WATER', 0.55, 0.30), ('TODAY', 'NOTHING ABOVE THE SURFACE', 1.0, 1.0)]
    for i, (yr, lab, br, sk) in enumerate(panels):
        st = 0.1 + i * 0.5; a = ramp(t, st, 0.4)
        x0 = 200 + i * 540; y = 600
        if a <= 0: continue
        cr.set_source_rgba(0.10, 0.22, 0.29, 0.7 * a); cr.rectangle(x0, y, 460, 230); cr.fill()
        line(cr, x0, y, x0 + 460, y, PALE, a, 2)
        cr.set_source_rgba(0.22, 0.20, 0.17, a); cr.move_to(x0, y + 230); cr.curve_to(x0 + 150, y + 120, x0 + 310, y + 120, x0 + 460, y + 230)
        cr.close_path(); cr.fill()
        freighter(cr, x0 + 40, y + 12, 380, a, WHITE if i < 2 else PALE, br, sk)
        mono(cr, yr, x0 + 230, y - 150, 36, BRONZE, 'center', t, st)
        mono(cr, lab, x0 + 230, y - 100, 22, PALE, 'center', t, st + 0.1, bold=False)
    scene_title(cr, 'THE NORDMEER, IN ABOUT 35 FT', 'Ice and waves', t)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


@reg('G72')
def g72(cr, t, d):
    chart_bg(cr, soundings=False); neat(cr)
    sy = 300
    # the water: shallow on the left, deep on the right
    cr.move_to(140, sy); cr.line_to(1780, sy); cr.line_to(1780, 960); cr.line_to(900, 960)
    cr.curve_to(760, 960, 700, 420, 520, 400); cr.line_to(140, 400); cr.close_path()
    g = cairo.LinearGradient(0, sy, 0, 960)
    g.add_color_stop_rgba(0, 0.14, 0.32, 0.40, 0.9); g.add_color_stop_rgba(1, 0.02, 0.06, 0.09, 0.95)
    cr.set_source(g); cr.fill()
    cr.move_to(140, 400); cr.line_to(520, 400); cr.curve_to(700, 420, 760, 960, 900, 960); cr.line_to(1780, 960)
    cr.set_source_rgba(*PALE, 0.6); cr.set_line_width(2); cr.stroke()
    waterline(cr, sy, 140, 1780, 1, t, amp=9, col=WHITE)
    a1, a2, a3 = ramp(t, 0.2, 0.4), ramp(t, 0.9, 0.4), ramp(t, 1.6, 0.4)
    for k in range(6):                                  # ice and waves at the top
        x = 200 + k * 110
        cr.set_source_rgba(*WHITE, 0.7 * a1); cr.move_to(x, sy - 8); cr.line_to(x + 50, sy - 30); cr.line_to(x + 90, sy - 6); cr.close_path(); cr.fill()
    label_box(cr, 'SURFACE: ICE AND WAVES', 200, sy - 70, t, 0.2, col=WHITE, size=24)
    freighter(cr, 260, 392, 200, a2, PALE, broken=1.0, sunk=0.0)
    label_box(cr, 'ABOUT 35 FT: BATTERED', 200, 480, t, 0.9, col=RED, size=24)
    schooner(cr, 1180, 925, 360, a3, BRONZE, lw=2.0, deckhouse=True)
    label_box(cr, 'HUNDREDS OF FEET: STILL', 1170, 640, t, 1.6, size=24)
    note(cr, 'SIMPLIFIED DRAWING · NOT TO SCALE', t, 0.6)


_WORLD = None


def world():
    """Coarse world coastlines (GSHHG, crude): land and lakes, for the map of where the mussels came from."""
    global _WORLD
    if _WORLD is None:
        D = maps.D; meta = [l.split() for l in open(f'{D}/gshhsmeta_c.dat')]
        raw = open(f'{D}/gshhs_c.dat', 'rb').read(); land, lakes = [], []
        for m in meta:
            off, cnt = int(m[5]), int(m[6])
            a = np.frombuffer(raw[off:off + cnt], dtype='<f4').reshape(-1, 2).astype(float)
            if len(a) < 3: continue
            (land if int(m[0]) in (1, 3) else lakes).append(a)
        _WORLD = (land, lakes)
    return _WORLD


@reg('G73')
def g73(cr, t, d):
    v = View(47.0, -18.0, 17.5)
    cr.set_source_rgb(*WATER); cr.paint()
    land, lakes = world()
    for a in land:
        if a[:, 0].max() < -140 or a[:, 0].min() > 120: continue
        _poly(cr, v.pts(a)); cr.set_source_rgb(*LANDC); cr.fill_preserve(); cr.set_source_rgba(*PALE, 0.5); cr.set_line_width(1.2); cr.stroke()
    for a in lakes:
        if a[:, 0].max() < -140 or a[:, 0].min() > 120: continue
        _poly(cr, v.pts(a)); cr.set_source_rgb(*WATER); cr.fill()
    g = cairo.RadialGradient(W / 2, H / 2, 200, W / 2, H / 2, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45); cr.set_source(g); cr.paint()
    neat(cr)
    t0 = TT('G73', 0, 3.0); t1 = t0 + 0.4
    xb, yb = v.xy(43.4, 34.5); xc, yc = v.xy(42.0, 50.5); xg, yg = v.xy(45.0, -83.0)
    for (x, y), name, st in (((xb, yb), 'BLACK SEA', 0.1), ((xc, yc), 'CASPIAN SEA', 0.3)):
        ping(cr, x, y, t, BRONZE, 6, ramp(t, st, 0.4))
        mono(cr, name, x, y + 46, 22, BRONZE, 'center', t, st)
    k = ease_in_out(ramp(t, max(0.4, t0 - 1.8), 1.8))
    pts = []
    for i in range(41):
        f = i / 40
        x = xb + (xg - xb) * f; y = yb + (yg - yb) * f - 260 * math.sin(math.pi * f)
        pts.append((x, y))
    arrow(cr, pts, WHITE, 1, 4, 20, k, [12, 8])
    ping(cr, xg, yg, t, WHITE, 6, ramp(t, t0, 0.4))
    mono(cr, 'THE GREAT LAKES', xg, yg + 46, 22, WHITE, 'center', t, t0)
    label_box(cr, 'LATE 1980s', 760, 880, t, t1, size=30, sub="MOST LIKELY IN SHIPS' BALLAST WATER")
    scene_title(cr, 'INVASIVE MUSSELS', 'A long way from home', t)


@reg('G74')
def g74(cr, t, d):
    backdrop(cr, 'G74', t, d, 18, 0.36); neat(cr)
    kicker(cr, 'THE SAME ANCHOR, ON ONE OF THE SANCTUARY’S WRECKS', W / 2, 220, t, 0.0, 'center')
    t2 = max(1.2, d - 1.8)
    for i, (yr, lab, n, st) in enumerate((('2003', 'A FEW MUSSELS', 9, 0.2), ('2008', 'COMPLETELY COVERED', 520, t2))):
        x = 620 + i * 680; y = 560; s = 230
        a = ramp(t, st, 0.5)
        if a <= 0: continue
        anchor_icon(cr, x, y, s, PALE, a, 6)
        rng = np.random.default_rng(12 + i)
        for k, (px, py) in enumerate(anchor_points(s, n, 3 + i)):
            dot(cr, x + px + rng.normal(0, 4), y + py + rng.normal(0, 4), 5 + 3 * rng.random(), BRONZE, a * 0.9 * ramp(t, st + 0.2 + k * 0.001, 0.4))
        mono(cr, yr, x, 900, 44, BRONZE if i else WHITE, 'center', t, st)
        mono(cr, lab, x, 950, 24, PALE, 'center', t, st + 0.2, bold=False)
    note(cr, "DRAWN FROM NOAA'S PHOTOGRAPHS", t, 0.6)


@reg('G75')
def g75(cr, t, d):
    card(cr, 'G75', t, d, 'RESEARCH IN ANOTHER COLD LAKE', ['Mussels may speed up', 'the rusting of iron'], size=104)


@reg('G76')
def g76(cr, t, d):
    card(cr, 'G76', t, d, None, ['Nobody knows yet'], sub='WHAT IT WILL MEAN FOR SHIPS LIKE THESE', size=130)


@reg('G77')
def g77(cr, t, d):
    chart_bg(cr); neat(cr)
    t0, t1, t2 = TT('G77', 0, 3.0), TT('G77', 1, 7.0), TT('G77', 2, 10.5)
    kicker(cr, 'FROM GREAT LAKES FILES', W / 2, 170, t, 0.0, 'center')
    head(cr, 'The Great Lakes Shipwreck Atlas', W / 2, 250, 72, WHITE, 'center', t, 0.1)
    a = ease_out(ramp(t, 0.3, 0.8))
    image_panel(cr, GFXDIR + '/atlas-cover.jpg', 170 - 60 * (1 - a), 320, 900, a)
    b = ease_out(ramp(t, t0 - 0.2, 0.7))
    if b > 0:
        cr.save(); cr.translate(1290, 320 + 40 * (1 - b)); cr.rotate(0.03)
        image_panel(cr, GFXDIR + '/atlas-card-ironton.jpg', 0, 0, 400, b)
        cr.restore()
    mono(cr, 'No. 15 · IRONTON', 1490, 935, 28, BRONZE, 'center', t, t0)
    mono(cr, '+ 5 MORE FROM SHIPWRECK ALLEY, THE NORDMEER AMONG THEM', 620, 935, 22, PALE, 'center', t, t0 + 0.4, bold=False)
    label_box(cr, 'A WALL MAP AND A GUIDEBOOK YOU CAN PRINT AT HOME', 620, 995, t, t1, col=WHITE, size=24, align='center')
    if t >= t2:
        cr.set_source_rgba(*NAVY, 0.6 * ramp(t, t2, 0.4)); cr.rectangle(0, 0, W, H); cr.fill()
        head(cr, 'Link in the description', W / 2, 520, 96, WHITE, 'center', t, t2)
        head(cr, 'and the pinned comment', W / 2, 640, 96, BRONZE, 'center', t, t2 + 0.25)


@reg('G78')
def g78(cr, t, d):
    v = _pi_base(cr, t, 'The 2017 survey', 'ABOUT 100 SQUARE MILES')
    frac = 0.6 + 0.4 * ease_in_out(ramp(t, 0.0, 2.0))
    cr.save(); poly_ll(cr, v, SURVEY_2017); cr.clip()
    lawnmower(cr, v, SURVEY_2017, frac, 26, BRONZE)
    cr.restore()
    frame_poly(cr, v, SURVEY_2017, BRONZE, 1, None)
    xo, yo = sea_glyph(cr, v, OHIO_AT, 0.8, t, 0.4, WHITE)
    label_box(cr, 'OHIO · FOUND', xo + 70, yo + 150, t, 0.6, col=WHITE)
    label_box(cr, 'NO SIGN OF THE IRONTON', 1230, 820, t, 2.0, col=RED, size=30)
    note(cr, APPROX, t, 0.6)


# ================================================================ SECTION 10: the search box
@reg('G79')
def g79(cr, t, d):
    card(cr, 'G79', t, d, 'TWO YEARS LATER', ['2019'], cols=[BRONZE], size=220)


@reg('G80')
def g80(cr, t, d):
    name_card(cr, 'G80', t, d, 'Ocean Exploration Trust', ['FOUNDED BY ROBERT BALLARD', 'WORKING WITH THE SANCTUARY'], kick='THE PARTNERS', size=84)


@reg('G81')
def g81(cr, t, d):
    card(cr, 'G81', t, d, 'ROBERT BALLARD', ['Found the Titanic'], sub='1985', size=130)


@reg('G82')
def g82(cr, t, d):
    chart_bg(cr); neat(cr)
    y = 520; x0, L = 760, 420
    a = ramp(t, 0.0, 0.5)
    # BEN: a small, squat, uncrewed boat with a short mast of antennas (simplified)
    cr.move_to(x0, y - 50); cr.line_to(x0 + L, y - 56); cr.curve_to(x0 + L - 20, y + 10, x0 + L - 60, y + 30, x0 + L - 110, y + 32)
    cr.line_to(x0 + 30, y + 32); cr.curve_to(x0 + 10, y + 20, x0, y - 10, x0, y - 50); cr.close_path()
    cr.set_source_rgba(*WHITE, 0.12 * a); cr.fill_preserve(); cr.set_source_rgba(*WHITE, a); cr.set_line_width(3); cr.stroke()
    line(cr, x0 + 210, y - 52, x0 + 210, y - 210, WHITE, a, 3)
    for yy, w in ((-170, 50), (-205, 30)):
        line(cr, x0 + 210 - w / 2, y + yy, x0 + 210 + w / 2, y + yy, WHITE, a, 3)
    dot(cr, x0 + 210, y - 220, 9, WHITE, a)
    waterline(cr, y, 200, 1720, a, t)
    # the sonar fan under her
    t0 = TT('G82', 0, 2.6)
    k = ramp(t, t0 - 0.4, 0.6)
    if k > 0:
        cx, cy = x0 + L / 2, y + 34
        sweep = 0.5 + 0.5 * math.sin(t * 2.2)
        cr.move_to(cx, cy); cr.arc(cx, cy, 420, math.pi / 2 - 1.15, math.pi / 2 + 1.15); cr.close_path()
        cr.set_source_rgba(*BRONZE, 0.16 * k); cr.fill()
        ang = math.pi / 2 + (sweep - 0.5) * 2.3
        line(cr, cx, cy, cx + 420 * math.cos(ang), cy + 420 * math.sin(ang), BRONZE, 0.9 * k, 3)
        label_box(cr, 'HIGH-RESOLUTION SONAR', cx + 330, cy + 300, t, t0 - 0.3)
    ka = ease_out(ramp(t, 0.5, 0.6))
    if ka > 0:
        yy = y - 300
        line(cr, x0, yy, x0 + L * ka, yy, BRONZE, 1, 2.5); line(cr, x0, yy - 14, x0, yy + 14, BRONZE, 1, 2.5)
        if ka > 0.99: line(cr, x0 + L, yy - 14, x0 + L, yy + 14, BRONZE, 1, 2.5)
        mono(cr, '12 FT', x0 + L / 2, yy - 24, 30, BRONZE, 'center', t, 0.9)
    scene_title(cr, 'UNCREWED SURVEY BOAT', 'BEN', t)
    mono(cr, 'DRIVES ITSELF', 154, 290, 28, PALE, 'left', t, 1.0)
    mono(cr, 'BUILT AT THE UNIVERSITY OF NEW HAMPSHIRE', 154, 340, 24, PALE, 'left', t, 1.4, bold=False)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


@reg('G83')
def g83(cr, t, d):
    v = _pi_base(cr, t, 'The clue', '2019')
    xo, yo = sea_glyph(cr, v, OHIO_AT, 1.0, t, 0.2, WHITE)
    ping(cr, xo, yo, t, WHITE, 4, ramp(t, 0.2, 0.4))
    label_box(cr, 'THE OHIO', xo + 60, yo + 80, t, 0.4, col=WHITE, sub='POSITION KNOWN SINCE 2017')
    note(cr, APPROX, t, 0.6)


def _drift_fan(cr, v, t, start, a_max=1.0):
    a = ramp(t, start, 0.8) * a_max
    if a <= 0: return
    xo, yo = v.xy(*COLLIDE)
    pts = [v.xy(45.60, -83.42), v.xy(45.62, -83.20), v.xy(45.50, -83.16)]
    cr.move_to(xo, yo)
    for p in pts: cr.line_to(*p)
    cr.close_path()
    g = cairo.RadialGradient(xo, yo, 10, xo, yo, 420)
    g.add_color_stop_rgba(0, BRONZE[0], BRONZE[1], BRONZE[2], 0.35 * a); g.add_color_stop_rgba(1, BRONZE[0], BRONZE[1], BRONZE[2], 0.04 * a)
    cr.set_source(g); cr.fill()


@reg('G84')
def g84(cr, t, d):
    v = _pi_base(cr, t, 'Working out the drift', 'THE WIND OF THAT NIGHT')
    xo, yo = sea_glyph(cr, v, OHIO_AT, 1.0, t, -9, WHITE)
    cr.save(); lake_clip(cr, v)
    wind_arrows(cr, t, (900, 300, 1700, 950), -math.pi / 2 - 0.15, ramp(t, 0.1, 0.5), n=14, col=PALE, length=90)
    cr.restore()
    _drift_fan(cr, v, t, TT('G84', 0, 2.4) - 0.4)
    label_box(cr, 'WHERE A DRIFTING IRONTON', 1280, 260, t, TT('G84', 0, 2.4), sub='COULD HAVE GONE')
    note(cr, 'SIMPLIFIED · ' + APPROX, t, 0.6)


def _box_base(cr, t, title='The search box', kick='2019'):
    v = BOXV
    chart_map(cr, v, t); neat(cr)
    scene_title(cr, kick, title, t, start=-9)
    xo, yo = sea_glyph(cr, v, OHIO_AT, 1.0, t, -9, WHITE)
    _drift_fan(cr, v, t, -9, 0.5)
    note(cr, APPROX, t, -9)
    return v


@reg('G85')
def g85(cr, t, d):
    v = _box_base(cr, t)
    k = ease_out(ramp(t, 0.2, 0.8))
    p = [v.xy(*q) for q in BOX_2019]
    if k > 0:
        arrow(cr, p + [p[0]], BRONZE, 1, 3.5, 0.01, k)
    label_box(cr, 'SEARCH BOX', *v.xy(45.585, -83.36), t, 0.8, size=32)


@reg('G86')
def g86(cr, t, d):
    v = _box_base(cr, t)
    frame_poly(cr, v, BOX_2019, BRONZE, 1, None, 3.5)
    frac = 0.05 + 0.35 * ease_in_out(ramp(t, 0.1, max(1.0, d - 0.4)))
    cr.save(); poly_ll(cr, v, BOX_2019); cr.clip()
    pos = lawnmower(cr, v, BOX_2019, frac, 24, BRONZE)
    cr.restore()
    if pos: dot(cr, pos[0], pos[1], 8, WHITE, 1); ping(cr, pos[0], pos[1], t, WHITE, 4, 0.8)
    label_box(cr, 'MOWING IT WITH SONAR', *v.xy(45.585, -83.36), t, 0.3, size=32)


@reg('G87')
def g87(cr, t, d):
    v = _box_base(cr, t, 'Day after day')
    frame_poly(cr, v, BOX_2019, BRONZE, 1, None, 3.5)
    frac = 0.40 + 0.45 * ease_in_out(ramp(t, 0.0, max(1.5, TT('G87', 0, 4.0) - 0.4)))
    cr.save(); poly_ll(cr, v, BOX_2019); cr.clip()
    pos = lawnmower(cr, v, BOX_2019, frac, 24, BRONZE)
    cr.restore()
    if pos: dot(cr, pos[0], pos[1], 8, WHITE, 1)
    label_box(cr, 'THE FINAL DAYS', *v.xy(45.585, -83.36), t, 0.3, size=32)
    label_box(cr, 'NOTHING', 1380, 900, t, TT('G87', 0, 4.0), col=RED, size=44)


@reg('G88')
def g88(cr, t, d):
    v = _box_base(cr, t, 'A bigger box')
    k = ease_in_out(ramp(t, 0.1, 1.2))
    poly = lerp_poly(BOX_2019, BOX_2019_BIG, k)
    cr.save(); poly_ll(cr, v, BOX_2019); cr.clip(); lawnmower(cr, v, BOX_2019, 0.85, 24, BRONZE); cr.restore()
    frame_poly(cr, v, poly, BRONZE, 1, None, 3.5)


@reg('G89')
def g89(cr, t, d):
    chart_bg(cr); neat(cr)
    x, y, w, h = 210, 230, 1500, 640
    sonar_panel(cr, 'ironton', t, 0.0, x, y, w, h, 1.6)
    scene_title(cr, "BEN'S SONAR, 2019", 'The shape of a shipwreck', t, x=150, y=170, size=52)
    note(cr, 'DRAWN ILLUSTRATION · NOT THE REAL SONAR IMAGE', t, 0.4)


@reg('G90')
def g90(cr, t, d):
    chart_bg(cr); neat(cr)
    sonar_panel(cr, 'ironton', 99, 0, 150, 300, 820, 350, 0.1)
    schooner(cr, 1110, 620, 600, ramp(t, 0.1, 0.5), WHITE, lw=2.2)
    waterline(cr, 620, 1060, 1790, ramp(t, 0.1, 0.5), t)
    mono(cr, 'THE SONAR SHAPE', 560, 280, 24, BRONZE, 'center', t, 0.0)
    mono(cr, "THE IRONTON'S DESCRIPTION", 1410, 280, 24, PALE, 'center', t, 0.2)
    label_box(cr, 'ABOUT 190 FT · THREE MASTS', W / 2, 860, t, 0.5, size=32, align='center')
    head(cr, 'A match', W / 2, 220, 70, WHITE, 'center', t, 0.8)
    note(cr, 'DRAWN ILLUSTRATIONS', t, 0.4)


@reg('G91')
def g91(cr, t, d):
    chart_bg(cr, soundings=False); neat(cr)
    point_cloud(cr, t, W / 2 + 40, H / 2 + 210, 3.7, 0.22 + 0.06 * t, 1.0, min(1.0, 0.2 + t / 1.6))
    scene_title(cr, 'BUILT FROM THE SONAR’S ECHOES', 'The ship as she sits on the bottom', t, size=56)
    note(cr, "DRAWN ILLUSTRATION · NOT NOAA'S SONAR PICTURE", t, 0.6)


@reg('G92')
def g92(cr, t, d):
    card(cr, 'G92', t, d, '2019', ['Ironton', 'found'], cols=[WHITE, BRONZE], size=150)


@reg('G93')
def g93(cr, t, d):
    quote(cr, 'G93', t, d, '…we have not only located a pristine shipwreck lost for over a century…', 'Jeff Gray',
          'sanctuary superintendent', size=80, src='NOAA, 2023')


@reg('G94')
def g94(cr, t, d):
    v = _pi_base(cr, t, 'Together again', 'BACK ON THE MAP')
    xo, yo = sea_glyph(cr, v, OHIO_AT, 1.0, t, 0.1, WHITE)
    label_box(cr, 'OHIO · FOUND 2017', xo + 60, yo + 80, t, 0.3, col=WHITE)
    xi, yi = sea_glyph(cr, v, IRONTON_AT, 1.0, t, 0.6, BRONZE)
    label_box(cr, 'IRONTON · FOUND 2019', xi + 60, yi - 50, t, 0.8)
    note(cr, APPROX, t, 0.6)


# ================================================================ SECTION 11: the stern
@reg('G95')
def g95(cr, t, d):
    backdrop(cr, 'G95', t, d, 20, 0.34); neat(cr)
    t0 = TT('G95', 0, 4.6)
    kicker(cr, 'THE REAL FOOTAGE', W / 2, 330, t, 0.0, 'center')
    head(cr, 'belongs to NOAA and its partners', W / 2, 460, 84, WHITE, 'center', t, 0.15)
    mono(cr, "IT'S LINKED IN THE DESCRIPTION", W / 2, 540, 32, BRONZE, 'center', t, 0.6)
    grow(cr, W / 2 - 120, 640, W / 2 + 120, 640, t, t0, 0.4, PALE, 0.8, 2)
    head(cr, 'The pictures in this video', W / 2, 760, 72, WHITE, 'center', t, t0 + 0.1)
    head(cr, 'are illustrations', W / 2, 850, 72, PALE, 'center', t, t0 + 0.35)


@reg('G96')
def g96(cr, t, d):
    backdrop(cr, 'G96', t, d, 16, 0.40); neat(cr)
    kicker(cr, 'NOAA: SCHOONER BARGES WERE', W / 2, 300, t, 0.0, 'center')
    head(cr, 'The workhorses of the lakes', W / 2, 420, 100, WHITE, 'center', t, 0.1)
    words = ['WHEAT', 'COAL', 'CORN', 'LUMBER', 'IRON ORE']
    xs = [W / 2 - 600, W / 2 - 330, W / 2 - 80, W / 2 + 200, W / 2 + 520]
    for i, (s, x) in enumerate(zip(words, xs)):
        st = TT('G96', i, 1.0 + i * 0.45)
        mono(cr, s, x, 580, 40, BRONZE, 'center', t, st)
        if i: dot(cr, (xs[i - 1] + x) / 2, 566, 4, PALE, ramp(t, st, 0.3))
    mono(cr, 'A LINK BETWEEN THE AGE OF SAIL AND THE AGE OF STEAM', W / 2, 720, 30, PALE, 'center', t, TT('G96', 5, 4.6))


@reg('G97')
def g97(cr, t, d):
    chart_bg(cr); neat(cr)
    t0, t1 = TT('G97', 0, 4.0), TT('G97', 1, 5.4)
    # the Ironton's stern, close, and her yawl tied to it by its line (simplified)
    y = 720; x0 = 720; L = 2100
    cr.save(); cr.rectangle(0, 0, W, H); cr.clip()
    s = schooner(cr, x0, y, L, ramp(t, 0.0, 0.5), WHITE, lw=3, bowsprit=False)
    cr.restore()
    waterline(cr, y, 120, 1800, 1, t, amp=6)
    yb = small_boat(cr, 300, y + 4, 260, ramp(t, 0.3, 0.5), WHITE, 2.6)
    k = ramp(t, 0.5, 0.6)
    if k > 0 and yb:
        towline(cr, (yb['bow'][0] - 6, yb['bow'][1] + 4), (x0 + 0.02 * L, y - 0.05 * L + 10), BRONZE if t >= t1 else PALE, k, 40, 4)
    label_box(cr, 'THE LIFEBOAT (THE YAWL)', 230, y + 150, t, 0.6, col=WHITE, size=26)
    label_box(cr, 'ITS LINE, STILL TIED TO THE SHIP', 230, y + 235, t, t1, size=28)
    scene_title(cr, 'WILLIAM W. PARRY, 1894', 'In the confusion', t)
    head(cr, 'nobody untied the line', 150, 300, 60, BRONZE, 'left', t, t1)
    note(cr, 'SIMPLIFIED DRAWING', t, 0.6)


@reg('G98')
def g98(cr, t, d):
    quote(cr, 'G98', t, d, 'Then the Ironton sank, taking the yawl with her.', 'William W. Parry', 'Ironton sailor, survivor',
          size=86, src='Duluth News Tribune, 27 September 1894')


@reg('G99')
def g99(cr, t, d):
    quote(cr, 'G99', t, d, 'A lifeboat that could have saved five men.', 'NOAA', 'on the discovery, 2023', size=96)


# ================================================================ SECTION 12: the rope
@reg('G100')
def g100(cr, t, d):
    v = _sanct_base(cr, t)
    sanctuary_dots(cr, t, 0.1, known=False, faint=True)
    label_box(cr, 'ABOUT 100 STILL LOST', 1180, 230, t, 0.4, col=WHITE, size=32)
    note(cr, 'THE DOTS SHOW HOW MANY, NOT WHERE', t, 0.6)


@reg('G101')
def g101(cr, t, d):
    quote(cr, 'G101', t, d, 'The more we discover, the more we understand the lives of the men and women who worked the Great Lakes.',
          'Sandra Clark', 'director, Michigan History Center', size=70, src='2023')


@reg('G102')
def g102(cr, t, d):
    backdrop(cr, 'G102', t, d, 20, 0.36); neat(cr)
    head(cr, 'If you had been on the Moonlight,', W / 2, 380, 76, WHITE, 'center', t, 0.0)
    head(cr, 'would you have cut the rope?', W / 2, 520, 104, BRONZE, 'center', t, 0.25)
    comment_button(cr, W / 2, 640, ramp(t, 0.8, 0.4))


@reg('G103')
def g103(cr, t, d):
    chart_bg(cr); neat(cr)
    a = ease_out(ramp(t, 0.0, 0.7))
    image_panel(cr, GFXDIR + '/atlas-cover.jpg', W / 2 - 520, 200 + 30 * (1 - a), 1040, a)
    label_box(cr, 'THE GREAT LAKES SHIPWRECK ATLAS', W / 2, 900, t, 0.4, col=WHITE, size=30, align='center')
    mono(cr, 'IN THE DESCRIPTION AND THE PINNED COMMENT', W / 2, 980, 28, BRONZE, 'center', t, 0.8)
