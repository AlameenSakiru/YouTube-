"""Video 11's graphics: "The Last Ship to Talk to the Edmund Fitzgerald Is in Dry Dock". The drawing kit is video11_kit.py.

Sections 1 to 4 are here; sections 5 to 10 are in video11b.py, which registers into the same table G.
Positions on the maps are approximate and say so. Report pages carry the 1977 Marine Board report's exact words.
"""
import math
import numpy as np
import cairo
from style import W, H, ease_out, ease_in_out, ramp
from video11_kit import *          # noqa: F401,F403
from video11_kit import _font, _w, _draw
import video11_kit as K

DRAWN = 'DRAWN MAP · POSITIONS APPROXIMATE'
CG_TAG = 'U.S. COAST GUARD VIDEO · LAKE SUPERIOR, 29 NOV 2026'
CG_CREDIT = 'COURTESY OF AIR STATION TRAVERSE CITY · PUBLIC DOMAIN'
TOW = 'uscg-tow-2026-11-29'

# places (lat, lon), approximate where it matters and labelled so on screen
SOO_MI, SOO_ON = (46.492, -84.355), (46.525, -84.33)
SCRAP = (46.513, -84.385)            # the scrap dock on the Ontario side (approximate)
SHERMAN = (46.493, -84.402)          # Sherman Park, Sault Ste. Marie, Michigan (approximate)
TOLEDO = (41.66, -83.55)
YARD = (41.668, -83.513)             # Toledo Shipyard (approximate)
LAYUP = (41.700, -83.470)            # near the coal and ore docks at the river mouth (approximate)
TWO_HARBORS, SUPERIOR_WI = (47.02, -91.67), (46.72, -92.06)
WFP = (46.771, -84.957)
CARIBOU, MICHI_ISL, MICHI_RIV = (47.38, -85.82), (47.72, -85.83), (47.93, -84.85)
ISLE_ROYALE, THUNDER_BAY = (48.0, -88.9), (48.38, -89.25)
KEWEENAW, MARQUETTE, LORAIN = (47.47, -87.87), (46.54, -87.40), (41.47, -82.18)


# ================================================================ shared pieces
def salute(cr, t, d, quiet=False, fade_out=False, title=True):
    """The master's salute drawn as sound: three long blasts and two short, each bar lighting as it sounds."""
    bg(cr, glow=0.03)
    seq = [(0.0, 1.6), (2.0, 1.6), (4.0, 1.6), (6.0, 0.5), (6.8, 0.5)]
    span = 7.4; k = max(0.6, min(1.0, (d - 0.6) / span))
    x = 300; y = H / 2; unit = 200
    if title: mono(cr, "THE MASTER'S SALUTE", W / 2, 300, 32, AMBER, 'center', t, 0.0, tr=5)
    for i, (s0, ln) in enumerate(seq):
        s0 *= k; ln *= k
        w = unit * (1.6 if i < 3 else 0.5)
        on = 1.0 if s0 <= t < s0 + ln else 0.0
        done = ramp(t, s0, 0.2)
        a = (0.25 + 0.75 * done) * (0.55 if quiet else 1.0)
        if fade_out: a *= 1 - ramp(t, d - 1.6, 1.4)
        rrect(cr, x, y - 30, w, 60, 30)
        cr.set_source_rgba(*(AMBER if done else DIM), a * (1.0 if on else 0.65)); cr.fill()
        if on:
            for r in (1, 2):
                rrect(cr, x - 10 * r, y - 30 - 10 * r, w + 20 * r, 60 + 20 * r, 30 + 10 * r)
                cr.set_source_rgba(*AMBER, 0.18 / r); cr.set_line_width(4); cr.stroke()
        x += w + 60
    head(cr, 'THREE LONG', 300 + unit * 2.4 + 60, H / 2 + 140, 40, INK, 'center', t, 0.2, fam=SEMI)
    head(cr, 'TWO SHORT', 300 + unit * 4.8 + 3 * 60 + unit * 0.55, H / 2 + 140, 40, INK, 'center', t, 6.0 * k, fam=SEMI)
    tag(cr, 'DRAWN · SYNTHESISED HORN, NOT A RECORDING', t, 0.5)


def drydock(cr, t, d, step, dated=None, dusk=False, zoom=1.0, worker=False, labels=True, starts=(0.3, 2.0, 4.0)):
    """Cutaway of a graving dock. step 0: flooded, empty; 1: the ship comes in; 2: gate shut, water pumped out;
    3: the ship stands on her blocks. With step 'seq' the three steps play at `starts`."""
    bg(cr, (0.02, 0.035, 0.05) if dusk else NAVY, 0.03)
    cr.save()
    if zoom != 1.0:
        cr.translate(W * 0.72, H * 0.62); cr.scale(zoom, zoom); cr.translate(-W * 0.72, -H * 0.62)
    floor, top, x0, x1 = 860, 520, 220, 1760
    cr.set_source_rgba(*STEEL, 0.25)                       # walls and floor
    cr.rectangle(x0 - 80, top, 80, floor - top + 60); cr.rectangle(x1, top, 80, floor - top + 60)
    cr.rectangle(x0 - 80, floor, x1 - x0 + 160, 60); cr.fill()
    for k in range(9):                                     # keel blocks
        bx = x0 + 180 + k * 150; cr.rectangle(bx, floor - 34, 60, 34); cr.set_source_rgba(*AMBER, 0.55); cr.fill()
    if step == 'seq':
        s1, s2, s3 = starts
        come = ease_in_out(ramp(t, s1, 1.6)); gate = ramp(t, s2, 0.6); pump = ease_in_out(ramp(t, s2 + 0.5, 1.6)); sit = ramp(t, s3, 0.5)
    else:
        come = 1.0 if step >= 1 else 0.0; gate = 1.0 if step >= 2 else 0.0
        pump = 1.0 if step >= 2 else 0.0; sit = 1.0 if step >= 3 else 0.0
        if step == 1: come = ease_in_out(ramp(t, 0.2, max(1.0, d * 0.7)))
    wl = top + 70 + (floor - 34 - 52 - top - 70) * pump     # water level falls as it is pumped out
    cr.rectangle(x0, wl, x1 - x0, floor - wl); cr.set_source_rgba(*WATER2, 0.85); cr.fill()
    cr.rectangle(0, top + 70, x0 - 80, H - top); cr.set_source_rgba(*WATER2, 0.85); cr.fill()   # the river outside
    gy = top + 70 - 40 + (1 - gate) * 400                  # gate rises out of its slot
    cr.rectangle(x0 - 30, max(top - 20, gy), 30, floor - max(top - 20, gy)); cr.set_source_rgba(*INK, 0.25 + 0.6 * gate); cr.fill()
    L = 1300; sx = -L + (x0 + 120 + L) * come
    sy = min(wl, floor - 34) + 30
    laker(cr, sx, sy, L, col=INK, a=0.95, hull=HULL, boom=True)
    if labels and step == 'seq':
        head(cr, '1  THE SHIP FLOATS IN', 160, 170, 40, INK, t=t, start=s1, fam=SEMI)
        head(cr, '2  THE GATE CLOSES, THE WATER IS PUMPED OUT', 160, 230, 40, INK, t=t, start=s2, fam=SEMI)
        head(cr, '3  SHE SITS ON THE BLOCKS', 160, 290, 40, AMBER, t=t, start=s3, fam=SEMI)
    cr.restore()
    if worker:
        wx, wy = W * 0.80, floor + (H * 0.62 - floor) * (1 - zoom) * 0 - 2
        cr.set_source_rgba(*AMBER, 0.95); cr.rectangle(wx, wy - 30, 8, 30); cr.fill(); dot(cr, wx + 4, wy - 36, 6, AMBER)
    if dusk:
        for k in range(8):
            lx = 240 + k * 200; dot(cr, lx, 500, 6, AMBER, 0.9); dot(cr, lx, 500, 30, AMBER, 0.08)
        snow(cr, t, 120, 0.35)
    if dated: mono(cr, dated, W - 90, 120, 34, AMBER, 'right', t, 0.3, tr=4)
    tag(cr, 'DRAWING · A DRY DOCK, SIMPLIFIED', t, 0.4)


def radar(cr, t, d, mode, gid=None, title=True):
    """A ship's radar, heading up, rings every 6 miles to 24. An illustration with distances from the report."""
    cr.set_source_rgb(0.01, 0.02, 0.02); cr.paint()
    cx, cy, R = W / 2 + 220, H / 2 + 10, 455
    g = cairo.RadialGradient(cx, cy, 0, cx, cy, R)
    g.add_color_stop_rgba(0, 0.02, 0.09, 0.05, 1); g.add_color_stop_rgba(1, 0.0, 0.03, 0.02, 1)
    cr.new_sub_path(); cr.arc(cx, cy, R, 0, 2 * math.pi); cr.set_source(g); cr.fill()
    cr.set_line_width(1.4)
    for k in range(1, 5):
        cr.new_sub_path(); cr.arc(cx, cy, R * k / 4, 0, 2 * math.pi); cr.set_source_rgba(*PHOS, 0.18); cr.stroke()
        _font(cr, MONO, 18); _draw(cr, '%d' % (6 * k), cx + 8, cy - R * k / 4 + 20, PHOS, 0.35, shadow=False)
    line(cr, cx, cy, cx, cy - R, PHOS, 0.45, 2)
    sweep = (t / 2.6) % 1.0 * 2 * math.pi
    for k in range(40):
        a0 = sweep - k * 0.02
        cr.move_to(cx, cy); cr.new_sub_path(); cr.arc(cx, cy, R, a0 - math.pi / 2 - 0.02, a0 - math.pi / 2); cr.close_path()
        cr.set_source_rgba(*PHOS, 0.10 * (1 - k / 40)); cr.fill()

    def blip(dist, east, size, alpha, label=None, la=0.0, col=PHOS):
        x = cx + east / 24 * R; y = cy - dist / 24 * R
        ang = (math.atan2(x - cx, cy - y)) % (2 * math.pi)
        since = (sweep - ang) % (2 * math.pi) / (2 * math.pi)
        glow = alpha * (0.35 + 0.65 * math.exp(-since * 3.0))
        dot(cr, x, y, size, PHOS, glow); dot(cr, x, y, size * 2.4, PHOS, glow * 0.18)
        if label and la > 0:
            _font(cr, 'Inter', 24, bold=True); _draw(cr, label, x + 22, y + 8, col, la)
        return x, y

    rng = np.random.default_rng(11); CL = rng.random((900, 3))
    snow_a = {'snow': 1.0, 'ahead': 0.6, 'track': 0.8, 'm0': 1.0, 'clear': 1 - ramp(t, 0.4, 2.5), 'empty': 0.0,
              'three': 0.0, 'q': 0.3}[mode]
    if snow_a > 0:
        for (u, v_, z) in CL:
            r = R * (0.08 + 0.85 * u) ** 1.4; ang = v_ * 2 * math.pi
            dot(cr, cx + r * math.cos(ang), cy + r * math.sin(ang), 1.0 + 1.6 * z, PHOS, 0.22 * snow_a * (0.3 + z) * (1 - u * 0.6))
    dot(cr, cx, cy, 6, (1, 1, 1), 0.9)
    _font(cr, 'Inter', 22, bold=True); _draw(cr, 'ANDERSON', cx + 14, cy + 34, INK, 0.8)
    clk, sub = None, "10 NOVEMBER 1975 · THE ANDERSON'S RADAR"
    if mode == 'ahead':
        blip(16, 0.8, 7, 1.0, 'FITZGERALD, ABOUT 16 MILES AHEAD', ramp(t, 0.8, 0.6)); clk = 'AFTERNOON'
    elif mode == 'track':
        for k, f in enumerate([0.0, 0.25, 0.5, 0.75]):
            blip(15 - k * 1.5, 0.9 + k * 0.1, 4, 0.25 * ramp(t, 0.3 + k * 0.5, 0.4))
        blip(10, 1.3, 7, 1.0, 'FITZGERALD', ramp(t, 0.5, 0.5))
        head(cr, 'KEEPING TRACK OF HER', 92, 620, 46, AMBER, t=t, start=TT(gid, 0, 1.0) if gid else 1.0)
        clk = '4:10 PM'
    elif mode == 'snow':
        blip(9, 1.2, 6, 0.45 + 0.2 * math.sin(t * 3), 'FITZGERALD', 0.5); clk = '7:10 PM'
    elif mode == 'm0':
        blip(9, 1.2, 7, 1.0, 'FITZGERALD, 9 MILES AHEAD', ramp(t, 1.4, 0.8))
        blip(19, -2.0, 6, ramp(t, 3.5, 0.8), 'ANOTHER SHIP, 19 MILES', ramp(t, 4.3, 0.8)); clk = '7:10 PM'
    elif mode == 'clear':
        blip(9, 1.2, 6, 0.7, 'FITZGERALD', 0.7)
        for (dd, e) in [(17.2, -3.0), (17.8, -0.4), (18.3, 2.4)]: blip(dd, e, 6, ramp(t, 1.5, 1.0))
        head(cr, 'THE SNOW STOPS', 92, 620, 46, INK, t=t, start=0.6); clk = '7:15 PM'
    elif mode == 'empty':
        for (dd, e) in [(17.2, -3.0), (17.8, -0.4), (18.3, 2.4)]: blip(dd, e, 6, 1.0)
        _font(cr, 'Inter', 24, bold=True); _draw(cr, 'SHIPS, 17 TO 18 MILES AHEAD', cx + 40, cy - R * 0.80, PHOS, ramp(t, 0.2, 0.5))
        x = cx + 1.2 / 24 * R; y = cy - 9 / 24 * R; a = ramp(t, 0.8, 0.6)
        cr.set_dash([6, 6]); dot(cr, x, y, 30, AMBER, 0.7 * a, fill=False, width=2.5); cr.set_dash([])
        _draw(cr, 'WHERE THE FITZGERALD SHOULD BE', x + 44, y + 8, AMBER, a); clk = '7:20 PM'
    elif mode == 'three':
        for (dd, e) in [(17.2, -3.0), (17.8, -0.4), (18.3, 2.4)]: blip(dd, e, 6, 1.0)
        _font(cr, 'Inter', 24, bold=True); _draw(cr, 'THREE TARGETS AHEAD', cx + 40, cy - R * 0.80, PHOS, 1)
        x = cx + 1.2 / 24 * R; y = cy - 9 / 24 * R
        cr.set_dash([6, 6]); dot(cr, x, y, 30, AMBER, 0.7, fill=False, width=2.5); cr.set_dash([])
        _draw(cr, 'NONE OF THEM HER', x + 44, y + 8, AMBER, ramp(t, 0.6, 0.5))
        c0 = TT(gid, 0, d * 0.55) if gid else d * 0.55
        k = (t - c0) % 1.2 / 1.2
        mono(cr, 'VHF: CALLING FITZGERALD', 92, 620, 30, INK, a_max=ramp(t, c0 - 0.2, 0.3) * (0.55 + 0.45 * (k < 0.6)))
        mono(cr, 'NO REPLY', 92, 670, 30, AMBER, t=t, start=c0 + 1.0); clk = '7:20 PM'
    if title and clk:
        clock(cr, clk, sub, t, 0.0)
    if mode in ('m0', 'snow', 'clear'):
        for k, s in enumerate(['POSITION  25 MI NNW OF WHITEFISH PT', 'WIND      NORTHWEST, 50 KNOTS', 'WAVES     16 FEET',
                               'WEATHER   ' + ('SNOW' if mode != 'clear' else 'SNOW STOPPING')]):
            mono(cr, s, 92, 300 + k * 44, 26, MUTED, bold=False, a_max=0.85, tr=1)
        _font(cr, 'Inter', 20); _draw(cr, "The Anderson's 7 pm weather report and position, from the Coast Guard report", 92, 482, MUTED, 0.6)
    tag(cr, 'RADAR ILLUSTRATION · DISTANCES FROM THE COAST GUARD REPORT', t, 0.3)


# ================================================================ SECTION 1: two horns in the snow
@reg('G01')
def g01(cr, t, d): video(cr, t, d, 'G01', TOW, 0.0, CG_TAG, CG_CREDIT)


@reg('G02')
def g02(cr, t, d): video(cr, t, d, 'G02', TOW, 8.0, CG_TAG)


@reg('G03')
def g03(cr, t, d):
    v = View(46.505, -84.37, 5200); basemap(cr, v, 'f', lake_labels=False)
    _font(cr, 'Inter', 30, italic=True); x, y = v.xy(46.47, -84.47); _draw(cr, 'St. Marys River', x, y, MUTED, 0.8, tr=2)
    place(cr, v, *SOO_ON, 'SAULT STE. MARIE, ONTARIO', t, 0.2, size=30)
    place(cr, v, *SOO_MI, 'SAULT STE. MARIE, MICHIGAN', t, 0.6, size=30, dy=44)
    mono(cr, 'SAID "SOO SAINT MARIE"', 160, 160, 30, MUTED, t=t, start=0.9)
    place(cr, v, *SCRAP, 'SCRAP DOCK', t, 1.4, col=AMBER, size=32, align='right', pin=True)
    snow(cr, t, 120, 0.4)
    tag(cr, DRAWN, t, 0.3)


@reg('G04')
def g04(cr, t, d): salute(cr, t, d)


@reg('G05')
def g05(cr, t, d):
    v = View(44.05, -83.2, 205); basemap(cr, v, 'i')
    pts = [SOO_MI, (46.1, -83.9), (45.6, -83.0), (44.6, -82.6), (43.6, -82.45), (42.95, -82.42), (42.55, -82.7), (42.3, -83.1),
           (41.95, -83.2), (41.70, -83.45)]
    route(cr, v, pts, t, 0.1, max(1.2, d * 0.6), AMBER, 5, head_=22)
    place(cr, v, *SOO_MI, 'THE SOO', t, 0.0, size=28, align='right')
    place(cr, v, 41.66, -83.55, 'TOLEDO, OHIO', t, d * 0.55, col=AMBER, size=34, align='right', pin=True)
    tag(cr, DRAWN, t, 0.3)


@reg('G06')
def g06(cr, t, d): drydock(cr, t, d, 1)


@reg('G07')
def g07(cr, t, d):
    bg(cr)
    laker(cr, 140, 640, 760, col=PALEHULL, a=ramp(t, 0.0, 0.5), boom=True, fill=0.15)
    laker(cr, 1020, 640, 760, col=INK, a=ramp(t, 0.2, 0.5), boom=True, hull=HULL)
    head(cr, 'MICHIPICOTEN', 520, 760, 40, INK, 'center', t, 0.2, fam=SEMI)
    head(cr, 'ARTHUR M. ANDERSON', 1400, 760, 40, INK, 'center', t, 0.4, fam=SEMI)
    stamp(cr, 'BUILT 1952', 520, 420, t, 0.5, 50)
    stamp(cr, 'BUILT 1952', 1400, 420, t, 0.9, 50, ang=0.05)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@reg('G08')
def g08(cr, t, d):
    bg(cr)
    f = ramp(t, TT('G08', 0, 0.6), 1.0); g = ramp(t, TT('G08', 1, 2.6), 0.8)
    laker(cr, 140, 640, 760, col=PALEHULL, a=1 - 0.7 * f, boom=True, fill=0.15)
    laker(cr, 1020, 640, 760, col=INK, a=0.5 + 0.5 * g, boom=True, hull=HULL)
    head(cr, 'MICHIPICOTEN', 520, 760, 40, INK, 'center', a_max=1 - 0.4 * f, fam=SEMI)
    head(cr, 'ARTHUR M. ANDERSON', 1400, 760, 40, INK, 'center', fam=SEMI)
    head(cr, 'SCRAP', 520, 880, 64, RED, 'center', t, TT('G08', 0, 0.6))
    mono(cr, 'SAULT STE. MARIE', 520, 940, 30, MUTED, 'center', t, TT('G08', 0, 0.6) + 0.3)
    head(cr, 'DRY DOCK', 1400, 880, 64, AMBER, 'center', t, TT('G08', 1, 2.6))
    mono(cr, 'TOLEDO', 1400, 940, 30, MUTED, 'center', t, TT('G08', 1, 2.6) + 0.3)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@reg('G09')
def g09(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-2', 'REAL PHOTO · THE ANDERSON RETURNS TO DULUTH, NOV 1975 · GARY TODD · CC0', film=True)


def question(cr, t, n, q1, q2):
    mono(cr, 'QUESTION %d OF 3' % n, 160, 430, 30, AMBER, t=t, start=0.0, tr=5)
    head(cr, q1, 160, 540, 76, INK, t=t, start=0.15)
    if q2: head(cr, q2, 160, 640, 76, INK, t=t, start=0.3)


@reg('G10')
def g10(cr, t, d):
    radar(cr, t, d, 'q', title=False); cr.set_source_rgba(0, 0, 0, 0.55); cr.paint()
    question(cr, t, 1, 'WHAT DID SHE HEAR', "ON THE FITZGERALD'S LAST NIGHT?")


@reg('G11')
def g11(cr, t, d):
    gr = cairo.LinearGradient(0, 0, 0, H); gr.add_color_stop_rgb(0, 0.42, 0.47, 0.52); gr.add_color_stop_rgb(0.55, 0.62, 0.66, 0.69)
    gr.add_color_stop_rgb(0.56, 0.30, 0.37, 0.42); gr.add_color_stop_rgb(1, 0.12, 0.17, 0.21); cr.set_source(gr); cr.paint()
    laker(cr, 1180, 0.555 * H + 4, 520, col=(0.86, 0.86, 0.84), a=0.85, boom=True, fill=0.3)
    cr.set_source_rgba(0, 0, 0, 0.45); cr.paint()
    question(cr, t, 2, 'WHAT BROKE THE OTHER SHIP,', 'ON A CALM LAKE?')


@reg('G12')
def g12(cr, t, d):
    drydock(cr, t, d, 3, labels=False); cr.set_source_rgba(0, 0, 0, 0.6); cr.paint()
    question(cr, t, 3, 'WHY DOES THE INSPECTION', 'IN TOLEDO MATTER?')


@reg('G13')
def g13(cr, t, d):
    f = ease_in_out(ramp(t, 0.0, max(1.5, d * 0.9)))
    v = View.lerp(View(42.2, -82.6, 300), View(41.685, -83.50, 3800), f)
    basemap(cr, v, 'f' if f > 0.4 else 'h', river=True, lake_labels=f < 0.5)
    place(cr, v, *TOLEDO, 'TOLEDO, OHIO', t, 0.3, size=34, dy=48)
    if f > 0.6: place(cr, v, *YARD, 'TOLEDO SHIPYARD', t, d * 0.6, col=AMBER, size=30, align='right', pin=True)
    tag(cr, DRAWN, t, 0.3)


# ================================================================ SECTION 2: Toledo, the first of December
@reg('G14')
def g14(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-in-buffalo-nov-2024', 'REAL PHOTO · BUFFALO, NOVEMBER 2024 · WSROWER · CC0', fx=0.55, fy=0.5, z0=1.25, z1=1.0)
    a = ramp(t, 0.4, 0.5)
    rrect(cr, 120, 120, 760, 200, 10); cr.set_source_rgba(0, 0, 0, 0.55 * a); cr.fill()
    head(cr, 'ARTHUR M. ANDERSON', 160, 200, 56, INK, t=t, start=0.4)
    mono(cr, 'BUILT 1952 · 767 FT', 162, 262, 32, AMBER, t=t, start=0.7)
    mono(cr, 'HER LAST SEASON BEFORE LAY-UP: 2024', 162, 300, 24, MUTED, t=t, start=TT('G14', 0, d * 0.6))


@reg('G15')
def g15(cr, t, d):
    if K.find_photo('arthur-m-anderson-drone-photo-buffalo'):
        photo(cr, t, d, 'arthur-m-anderson-drone-photo-buffalo', 'REAL PHOTO · BUFFALO, NOVEMBER 2024 · WSROWER · CC0', z0=1.0, z1=1.1)
    else:
        photo(cr, t, d, 'arthur-m-anderson-in-buffalo-nov-2024', 'REAL PHOTO · BUFFALO, NOVEMBER 2024 · WSROWER · CC0', fx=0.35, fy=0.45, z0=1.3, z1=1.45)


@reg('G16')
def g16(cr, t, d):
    bg(cr)
    months = ['N', 'D', 'J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D', 'J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N']
    x0, w = 160, (W - 320) / len(months); f = ease_out(ramp(t, 0.1, max(1.2, d * 0.75)))
    for i, m in enumerate(months):
        a = 1.0 if i / len(months) <= f else 0.25
        cr.rectangle(x0 + i * w + 3, 560, w - 6, 60); cr.set_source_rgba(*(AMBER if i / len(months) <= f else DIM), 0.35 * a); cr.fill()
        mono(cr, m, x0 + i * w + w / 2, 600, 22, INK, 'center', a_max=a, bold=False, tr=0)
    for i, y_ in [(0, '2024'), (2, '2025'), (14, '2026')]:
        mono(cr, y_, x0 + i * w + 4, 540, 26, MUTED, bold=True)
    laker(cr, 200, 760, 520, col=INK, a=0.9, hull=HULL, boom=True)
    mono(cr, 'LAID UP · NOT MOVING', 200, 860, 28, MUTED, t=t, start=0.3)
    head(cr, 'NEARLY TWO YEARS', W - 160, 300, 80, AMBER, 'right', t, max(0.6, d * 0.5))
    tag(cr, 'DRAWING', t, 0.4)


@reg('G17')
def g17(cr, t, d):
    v = View(41.685, -83.49, 6500); basemap(cr, v, 'f', river=True, lake_labels=False)
    _font(cr, 'Inter', 28, italic=True); x, y = v.xy(41.655, -83.565); _draw(cr, 'Maumee River', x, y, MUTED, 0.8, tr=2)
    x, y = v.xy(41.715, -83.40); _draw(cr, 'Lake Erie', x, y, MUTED, 0.8, tr=2)
    place(cr, v, *LAYUP, 'LAID UP HERE, NEAR THE COAL AND ORE DOCKS', t, 0.2, size=26, align='right')
    pts = [LAYUP, (41.690, -83.488), (41.678, -83.502), YARD]
    p = route(cr, v, pts, t, 0.8, max(1.5, d * 0.5), AMBER, 5, dash=[14, 10], head_=20)
    place(cr, v, *YARD, 'TOLEDO SHIPYARD', t, 0.8 + max(1.5, d * 0.5), col=AMBER, size=30, align='right', pin=True)
    clock(cr, 'TUE 1 DEC', '2026 · TWO TUGS', t, 0.3)
    tag(cr, DRAWN, t, 0.3)


@reg('G18')
def g18(cr, t, d):
    card(cr, t, d, [('eyebrow', 'TOLEDO, OHIO', 0.0), ('title', 'TOLEDO SHIPYARD', 0.1), ('note', 'run by Ironhead Marine', 0.35),
                    ('gap', '', 0), ('mono', 'TUE 1 DEC   MOVED TO THE YARD', TT('G18', 0, 1.2)),
                    ('mono', 'THU 3 DEC   WINCHED INTO THE DRY DOCK', TT('G18', 1, 2.6))])


@reg('G19')
def g19(cr, t, d):
    drydock(cr, t, d, 'seq', starts=(0.3, TT('G19', 0, 2.4), TT('G19', 1, 4.8)))


@reg('G20')
def g20(cr, t, d):
    photo(cr, t, d, 'drydock-1', 'REAL PHOTO · A DRAINED DRY DOCK · PUBLIC DOMAIN (NOT THE TOLEDO DOCK)', z0=1.0, z1=1.1)


@reg('G21')
def g21(cr, t, d):
    quote(cr, t, d, 'That allows us to get the vessel completely out of the water and dry so we can get under it and do repairs.',
          'TONY LAMANTIA, PRESIDENT AND OWNER, IRONHEAD MARINE', 'QUOTED BY WTVG (13ABC), TOLEDO, 7 DEC 2026', t1=d * 0.8, size=62)


@reg('G22')
def g22(cr, t, d):
    photo(cr, t, d, 'drydock-2', "REAL PHOTO · A SHIP'S PROPELLER AND RUDDER IN DRY DOCK · PUBLIC DOMAIN (NOT THE ANDERSON)", z0=1.05, z1=1.15)


@reg('G23')
def g23(cr, t, d):
    bg(cr)
    L, x, y = 1500, 210, 560
    laker(cr, x, y, L, col=INK, a=0.9, hull=HULL, boom=True)
    a = ramp(t, 0.3, 0.6)
    cr.rectangle(x - 20, y, L + 40, 120); cr.set_source_rgba(*AMBER, 0.30 * a); cr.fill()
    line(cr, 120, y, W - 120, y, (0.6, 0.8, 0.9), 0.8, 2, [10, 8])
    mono(cr, 'WATERLINE', W - 120, y - 14, 22, (0.6, 0.8, 0.9), 'right')
    dot(cr, x + 20, y + 50, 26, AMBER, a); mono(cr, 'PROPELLER, RUDDER', x - 10, y + 150, 24, AMBER, t=t, start=0.4)
    serif(cr, '"all the pieces of the vessel that are normally submerged"', W / 2, 860, 50, INK, 'center', t, 0.5)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@reg('G24')
def g24(cr, t, d):
    card(cr, t, d, [('eyebrow', 'WHY SHE IS IN DRY DOCK', 0.0), ('title', 'HER FIVE-YEAR SURVEY', 0.1),
                    ('line', 'Inspection and repair', TT('G24', 0, 1.2)),
                    ('note', 'needed to keep her insurance certificate (Toledo Blade)', TT('G24', 1, 2.6))])


@reg('G25')
def g25(cr, t, d):
    card(cr, t, d, [('eyebrow', 'WHY SHE IS IN DRY DOCK', 0.0), ('title', 'HER FIVE-YEAR SURVEY', 0.0),
                    ('line', 'Coast Guard inspections too', 0.2), ('note', 'according to WTVG', 0.4), ('gap', '', 0),
                    ('mono', 'EXPECTED TO TAKE: ABOUT A MONTH', TT('G25', 0, d * 0.5))])


@reg('G26')
def g26(cr, t, d):
    bg(cr)
    mono(cr, 'NEWS REPORTS SAY SHE', 160, 360, 32, MUTED, t=t, start=0.0)
    head(cr, 'COULD', 160, 520, 150, AMBER, t=t, start=0.2)
    head(cr, 'RETURN TO SERVICE IN 2027', 160, 620, 62, INK, t=t, start=0.4)
    grow(cr, 160, 545, 640, 545, t, TT('G26', 0, 2.2), 0.4, AMBER, 1, 8)
    mono(cr, 'HER OWNER: NOT ANNOUNCED', 160, 760, 36, INK, t=t, start=TT('G26', 1, 3.4))


@reg('G27')
def g27(cr, t, d): drydock(cr, t, d, 3, zoom=1.0 + 0.25 * ease_in_out(t / max(d, 0.1)), worker=True)


@reg('G28')
def g28(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-at-cn-ore-docks-view-from-enger-tower-dulu', 'REAL PHOTO · THE ANDERSON AT THE DULUTH ORE DOCKS, 2017 · GARY TODD · CC0',
          fx=0.3, fy=0.55, z0=1.15, z1=1.0)


@reg('G29')
def g29(cr, t, d):
    bg(cr, (0.02, 0.03, 0.04))
    f = ease_in_out(ramp(t, 0.2, max(1.5, d * 0.7)))
    yr = int(round(2026 - 51 * f))
    rng = np.random.default_rng(int(t * 30))
    for _ in range(int(500 * f)):
        dot(cr, rng.random() * W, rng.random() * H, 1.2, (1, 1, 1), 0.15 * rng.random())
    head(cr, str(yr), W / 2, H / 2 + 80, 260, AMBER if yr == 1975 else INK, 'center', tr=10)
    mono(cr, '51 YEARS EARLIER', W / 2, H / 2 + 200, 32, MUTED, 'center', t=t, start=max(0.6, d * 0.7))


# ================================================================ SECTION 3: two ships, one storm
VSUP = View(47.45, -87.8, 300)
NORTH_ROUTE = [TWO_HARBORS, (47.45, -90.6), (47.95, -89.3), (48.15, -88.2), (47.95, -86.9), (47.75, -86.2), (47.45, -85.85), (47.1, -85.4), WFP]
LANE = [(46.80, -91.9), (47.1, -90.6), (47.45, -88.4), (47.55, -87.8), (47.2, -87.0), (46.95, -86.2), (46.82, -85.4), WFP]


def superior(cr, t, title=None):
    basemap(cr, VSUP, 'h')
    if title: clock(cr, title[0], title[1], t, 0.0)


@reg('G30')
def g30(cr, t, d):
    superior(cr, t, ('9 NOV 1975', 'THE ANDERSON SAILS, LOADED WITH IRON ORE'))
    place(cr, VSUP, *TWO_HARBORS, 'TWO HARBORS, MINNESOTA', t, 0.3, size=28, align='left')
    a = ramp(t, 0.9, 0.5)
    x, y = VSUP.xy(46.3, -87.3)
    polyline(cr, [VSUP.xy(*TWO_HARBORS), (x - 300, y - 40), (x, y + 120)], AMBER, a, 5, [14, 10], ease_out(ramp(t, 0.9, 1.4)), 22)
    head(cr, 'BOUND FOR GARY, INDIANA', x + 20, y + 120, 34, AMBER, t=t, start=1.6, fam=SEMI)
    tag(cr, DRAWN, t, 0.3)


@reg('G31')
def g31(cr, t, d):
    superior(cr, t, ('9 NOV 1975, ABOUT 5 PM', 'TWO LOADED ORE BOATS, THE SAME WAY'))
    place(cr, VSUP, *TWO_HARBORS, 'ANDERSON', t, 0.0, size=26)
    place(cr, VSUP, *SUPERIOR_WI, 'EDMUND FITZGERALD · 729 FT', t, 0.2, col=AMBER, size=28, dy=40)
    route(cr, VSUP, [SUPERIOR_WI, (46.95, -91.4), (47.25, -90.9)], t, 0.3, 1.2, AMBER, 4)
    route(cr, VSUP, [TWO_HARBORS, (47.25, -90.9)], t, 0.3, 1.2, INK, 4)
    tag(cr, DRAWN, t, 0.3)


@reg('G32')
def g32(cr, t, d):
    bg(cr, (0.06, 0.06, 0.055))
    rows = [('9 NOV 1975 · EVENING', 'GALE WARNINGS', TT('G32', 0, 0.3)), ('10 NOV 1975 · EARLY MORNING', 'STORM WARNINGS IN FORCE', TT('G32', 1, 2.8))]
    y = 380
    for sub, s, at in rows:
        mono(cr, sub, 200, y, 30, MUTED, t=t, start=at)
        n = int(len(s) * min(1, max(0, (t - at - 0.2) / 1.0)))
        mono(cr, s[:n] + ('_' if 0 < n < len(s) and int(t * 4) % 2 else ''), 200, y + 80, 72, AMBER, a_max=1 if n else 0)
        y += 260
    tag(cr, 'WEATHER WARNINGS, FROM THE COAST GUARD REPORT', t, 0.3)


@reg('G33')
def g33(cr, t, d):
    superior(cr, t, ('10 NOV 1975, AFTER 2 AM', 'THE CAPTAINS AGREE BY RADIO'))
    route(cr, VSUP, LANE, t, 0.2, 1.2, MUTED, 3, dash=[10, 10])
    x, y = VSUP.xy(46.85, -86.4); mono(cr, 'THE USUAL LANE', x, y + 50, 24, MUTED, t=t, start=0.8)
    route(cr, VSUP, NORTH_ROUTE[1:6], t, TT('G33', 0, 2.0), 2.0, AMBER, 5, head_=20)
    x, y = VSUP.xy(48.25, -88.0); head(cr, 'NORTH, FOR THE SHELTER OF THE CANADIAN SHORE', x - 300, y - 40, 30, AMBER, t=t, start=TT('G33', 0, 2.0) + 0.8, fam=SEMI)
    tag(cr, DRAWN + ' · ROUTE APPROXIMATE', t, 0.3)


@reg('G34')
def g34(cr, t, d):
    v = View(47.45, -85.95, 1100); basemap(cr, v, 'h')
    place(cr, v, *CARIBOU, 'Caribou Island', t, 0.0, col=MUTED, r=5, size=24, bold=False)
    a_, f_ = (47.66, -86.22), (47.45, -85.80)
    place(cr, v, *a_, 'ANDERSON', t, 0.0, size=28, align='right')
    place(cr, v, *f_, 'FITZGERALD', t, 0.2, col=AMBER, size=28)
    xa, ya = v.xy(*a_); xf, yf = v.xy(*f_)
    grow(cr, xa, ya, xf, yf, t, 0.4, 0.8, INK, 0.7, 2, [8, 8])
    mono(cr, 'ABOUT 16 MILES', (xa + xf) / 2 + 20, (ya + yf) / 2 - 20, 30, INK, t=t, start=0.8)
    snow(cr, t, 260, 0.25 + 0.5 * ramp(t, 0.5, 2.0), speed=1.4)
    clock(cr, '2:45 PM', '10 NOVEMBER 1975 · IT STARTS TO SNOW', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


NEVER = ('... FITZGERALD was observed to be approximately 16 miles ahead, winds had increased to 42 knots from 315°T, '
         'and it had started snowing. As a result, ANDERSON lost sight of FITZGERALD and it was never seen again.')
PUMPS = ('FITZGERALD called ANDERSON. ... Reports of this conversation varied, but it was generally agreed that FITZGERALD '
         'reported a fence rail down, two vents lost or damaged, and a list. ¶ ... CAPT Cooper asked CAPT McSorley if he had '
         '"his pumps going" and the reply was: "Yes, both of them."')


@reg('G35')
def g35(cr, t, d):
    doc(cr, t, d, 'G35', NEVER, ['ANDERSON lost sight of FITZGERALD and it was never seen again.'], [TT('G35', 0, 0.3)], [max(1.5, d * 0.7)],
        label=K.LABEL_DOC + ' · EXCERPT')


@reg('G36')
def g36(cr, t, d): radar(cr, t, d, 'ahead')


@reg('G37')
def g37(cr, t, d):
    """A 1970s ship's radiotelephone, drawn: the signal needle moves while a voice comes in."""
    bg(cr, (0.04, 0.04, 0.035))
    x, y, w, h = 360, 300, 1200, 480
    rrect(cr, x, y, w, h, 24); cr.set_source_rgba(0.16, 0.16, 0.15, 1); cr.fill()
    rrect(cr, x + 60, y + 60, 520, 220, 12); cr.set_source_rgba(0.95, 0.62, 0.22, 0.85); cr.fill()
    _font(cr, MONO, 90, bold=True); _draw(cr, 'VHF', x + 120, y + 200, (0.25, 0.12, 0.02), 1, shadow=False)
    cx, cy = x + 900, y + 230
    cr.new_sub_path(); cr.arc(cx, cy, 170, math.pi, 2 * math.pi); cr.set_source_rgba(0.9, 0.88, 0.8, 1); cr.fill()
    sig = 0.5 + 0.35 * math.sin(t * 7.3) * math.sin(t * 2.1) + 0.1 * math.sin(t * 23) if t > 0.6 else 0.05
    ang = math.pi + math.pi * max(0.05, min(0.95, sig))
    line(cr, cx, cy, cx + 150 * math.cos(ang), cy + 150 * math.sin(ang), (0.1, 0.1, 0.1), 1, 4)
    for k in range(10):
        dot(cr, x + 120 + k * 100, y + 380, 22, (0.1, 0.1, 0.1), 1)
    head(cr, 'A VOICE ON THE RADIO', W / 2, 900, 46, INK, 'center', t, 0.3, fam=SEMI)
    tag(cr, 'ILLUSTRATION · A SHIP\'S RADIO OF THE 1970s', t, 0.3)


@reg('G38')
def g38(cr, t, d):
    bg(cr, (0.06, 0.06, 0.055))
    clock(cr, 'ABOUT 3:30 PM', '10 NOVEMBER 1975 · THE FITZGERALD CALLS THE ANDERSON', t, 0.0)
    mono(cr, 'REPORTS OF THE CALL VARIED. GENERALLY AGREED:', 200, 380, 28, MUTED, t=t, start=0.3)
    for k, s in enumerate(['A FENCE RAIL DOWN', 'TWO VENTS LOST OR DAMAGED', 'A LIST']):
        at = TT('G38', k, 1.2 + k * 1.2)
        mono(cr, '>', 200, 500 + k * 100, 56, AMBER, t=t, start=at)
        head(cr, s, 270, 500 + k * 100, 60, INK, t=t, start=at)
    tag(cr, 'FROM THE COAST GUARD REPORT', t, 0.3)


@reg('G39')
def g39(cr, t, d):
    doc(cr, t, d, 'G39', PUMPS, ['"Yes, both of them."'], [TT('G39', 0, d * 0.6)], [1.0], label=K.LABEL_DOC + ' · EXCERPT')


@reg('G40')
def g40(cr, t, d):
    bg(cr, (0.06, 0.06, 0.055))
    clock(cr, 'ABOUT 4:10 PM', '10 NOVEMBER 1975 · ANOTHER CALL', t, 0.0)
    head(cr, "THE FITZGERALD'S RADARS:", 200, 470, 60, INK, t=t, start=0.2)
    head(cr, 'NOT WORKING', 200, 560, 80, RED, t=t, start=0.5)
    mono(cr, 'SHE ASKS THE ANDERSON TO KEEP TRACK OF HER', 200, 690, 34, AMBER, t=t, start=TT('G40', 0, 1.6))
    tag(cr, 'FROM THE COAST GUARD REPORT', t, 0.3)


@reg('G41')
def g41(cr, t, d): radar(cr, t, d, 'track', gid='G41')


@reg('G42')
def g42(cr, t, d):
    """A plotting sheet: the Fitzgerald's position, pencilled from the Anderson's radar, hour by hour."""
    cr.set_source_rgb(0.90, 0.88, 0.82); cr.paint()
    cr.set_line_width(1)
    for k in range(0, W, 60):
        cr.set_source_rgba(0.3, 0.5, 0.6, 0.25); cr.move_to(k, 0); cr.line_to(k, H); cr.stroke()
    for k in range(0, H, 60):
        cr.set_source_rgba(0.3, 0.5, 0.6, 0.25); cr.move_to(0, k); cr.line_to(W, k); cr.stroke()
    pts = [(420, 250), (640, 380), (860, 520), (1080, 650), (1300, 780)]
    labels = ['4:10', '5:00', '5:45', '6:30', '7:10']
    n = int(min(len(pts), 1 + t / max(0.5, d * 0.8 / len(pts))))
    for i in range(n):
        x, y = pts[i]
        cr.set_source_rgba(0.15, 0.15, 0.15, 0.9); cr.set_line_width(3)
        cr.move_to(x - 14, y); cr.line_to(x + 14, y); cr.move_to(x, y - 14); cr.line_to(x, y + 14); cr.stroke()
        _font(cr, 'Courier 10 Pitch', 34); _draw(cr, labels[i] + ' PM', x + 24, y - 12, (0.15, 0.15, 0.15), 0.9, shadow=False)
        if i: line(cr, *pts[i - 1], x, y, (0.15, 0.15, 0.15), 0.5, 2, [6, 6])
    _font(cr, 'Courier 10 Pitch', 30); _draw(cr, 'WHITEFISH POINT', 1500, 930, (0.15, 0.15, 0.15), 0.7, shadow=False)
    dot(cr, 1480, 920, 8, (0.15, 0.15, 0.15), 0.8)
    tag(cr, 'ILLUSTRATION · TIMES APPROXIMATE', t, 0.3)


@reg('G43')
def g43(cr, t, d):
    bg(cr)
    mono(cr, '10 NOVEMBER 1975 · AFTER DARK', 160, 360, 30, MUTED, t=t, start=0.0)
    head(cr, 'WHITEFISH POINT', 160, 480, 96, INK, t=t, start=0.1)
    head(cr, 'RADIO BEACON', 160, 590, 96, INK, t=t, start=0.2)
    stamp(cr, 'NOT WORKING', 1350, 560, t, TT('G43', 0, d * 0.65), 64, RED)
    tag(cr, 'FROM THE COAST GUARD REPORT', t, 0.3)


@reg('G44')
def g44(cr, t, d):
    bg(cr)
    cx, cy, R = W / 2 + 300, H / 2 + 120, 330
    cr.set_line_width(26); cr.new_sub_path(); cr.arc(cx, cy, R, math.pi, 2 * math.pi); cr.set_source_rgba(*DIM, 0.4); cr.stroke()
    f = ease_out(ramp(t, 0.3, max(1.2, d * 0.6))); v = 58 * f
    cr.new_sub_path(); cr.arc(cx, cy, R, math.pi, math.pi + math.pi * v / 70); cr.set_source_rgba(*AMBER, 0.9); cr.stroke()
    for k in range(0, 71, 10):
        a = math.pi + math.pi * k / 70
        mono(cr, str(k), cx + (R + 60) * math.cos(a), cy + (R + 60) * math.sin(a) + 10, 24, MUTED, 'center', bold=False, tr=0)
    head(cr, '%d' % round(v), cx, cy - 20, 150, INK, 'center', tr=2)
    mono(cr, 'KNOTS', cx, cy + 50, 34, MUTED, 'center')
    clock(cr, 'JUST BEFORE 5 PM', "10 NOVEMBER 1975 · THE ANDERSON'S LOG", t, 0.0, x=160, y=260)
    head(cr, 'THE STRONGEST', 160, 560, 64, AMBER, t=t, start=max(1.0, d * 0.6))
    head(cr, 'OF HER VOYAGE', 160, 640, 64, AMBER, t=t, start=max(1.0, d * 0.6) + 0.2)
    tag(cr, 'WIND SPEED FROM THE COAST GUARD REPORT', t, 0.3)


@reg('G45')
def g45(cr, t, d):
    fr = K.reuse_image('video-03', 64, t / max(d, 0.1))
    if fr is not None: cr.set_source_surface(K.to_surface(fr), 0, 0); cr.paint()
    vignette(cr, 0.4)
    k = ease_out(ramp(t, TT('G45', 0, 1.0), 1.2))
    x, yb, ht = 230, 960, 620
    line(cr, x, yb, x, yb - ht * k, AMBER, 1, 6)
    line(cr, x - 30, yb, x + 30, yb, AMBER, 1, 6); line(cr, x - 30, yb - ht * k, x + 30, yb - ht * k, AMBER, 1, 6)
    head(cr, 'UP TO 25 FT', x + 50, yb - ht * k + 20, 64, AMBER, a_max=k)
    tag(cr, 'ILLUSTRATION · WAVE HEIGHT FROM THE COAST GUARD REPORT', t, 0.3)


# ================================================================ SECTION 4: holding our own
DOC1 = ('As the Mate started to sign off, he asked, "Oh, by the way, how are you making out with your problems?" and FITZGERALD replied, '
        '"We are holding our own." The Mate replied, "Okay, fine, I will be talking to you later." This was the last transmission heard '
        'from FITZGERALD. Just as this conversation ended, at around 1910, CAPT Cooper returned to the pilothouse, and he testified that at '
        'that time ANDERSON was 25 miles north-northwest of Whitefish Point, with the radar showing FITZGERALD 9 miles ahead.')
DOC1_Q = ['"Oh, by the way, how are you making out with your problems?"', '"We are holding our own."',
          '"Okay, fine, I will be talking to you later."', 'This was the last transmission heard from FITZGERALD.']
DOC2 = ('FITZGERALD reported damage, but did not, at that time or in subsequent communications, indicate that it was of a serious nature '
        'or that there was any immediate concern for the safety of the vessel. No distress message was received. ¶ 11. The Marine '
        'Board concludes that the first notification that the Coast Guard received of the problem with FITZGERALD was at approximately '
        '2025 Eastern Standard Time on 10 November in a radiotelephone call from CAPT Cooper, Master of ANDERSON.')
DOC3 = ('12. The response by the merchant vessels in the area to the Coast Guard\'s request for assistance was in keeping with the finest '
        'traditions of mariners. The response of the vessels ARTHUR M. ANDERSON and WILLIAM CLAY FORD is considered exemplary and worthy '
        'of special note. These vessels proceeded to the scene on the night of 10 November and searched under conditions of extreme '
        'weather and sea on 10 and 11 November.')


@reg('G46')
def g46(cr, t, d): radar(cr, t, d, 'm0')


@reg('G47')
def g47(cr, t, d):
    st = [TT('G47', i, dflt) for i, dflt in enumerate([0.2, 3.6, 7.0, 10.6])]
    du = [max(0.6, (b - a) * 0.85) for a, b in zip(st, st[1:] + [d])]
    doc(cr, t, d, 'G47', DOC1, DOC1_Q, st, du, folio='28')


@reg('G48')
def g48(cr, t, d): radar(cr, t, d, 'snow')


@reg('G49')
def g49(cr, t, d):
    v = View(46.95, -85.05, 820); basemap(cr, v, 'h')
    a_ = (47.12, -85.16); f_ = (47.0, -85.08)
    place(cr, v, *WFP, 'Whitefish Point', t, 0.0, col=MUTED, r=5, size=24, bold=False, align='right')
    place(cr, v, *a_, 'ANDERSON · 25 MI NNW OF WHITEFISH POINT', t, 0.2, size=26)
    place(cr, v, *f_, 'FITZGERALD · 9 MILES AHEAD BY RADAR', t, 0.6, col=AMBER, size=26)
    clock(cr, 'ABOUT 7:10 PM', '10 NOVEMBER 1975 · CAPTAIN COOPER RETURNS TO THE PILOTHOUSE', t, 0.0)
    tag(cr, DRAWN + ' · AS THE REPORT GIVES THEM', t, 0.3)


@reg('G50')
def g50(cr, t, d): radar(cr, t, d, 'clear')


@reg('G51')
def g51(cr, t, d): radar(cr, t, d, 'empty')


@reg('G52')
def g52(cr, t, d): radar(cr, t, d, 'three', gid='G52')


@reg('G53')
def g53(cr, t, d):
    doc(cr, t, d, 'G53', DOC2, ['No distress message was received.', 'in a radiotelephone call from CAPT Cooper, Master of ANDERSON.'],
        [TT('G53', 0, 0.3), TT('G53', 1, d * 0.45)], [1.4, 2.4], folio='99')


# Whitefish Bay maps (from edit sample 2)
VMAP = View(46.86, -84.95, 820)
ANDE_710 = (47.12, -85.16); BAY = (46.62, -84.80); SEARCH = (46.998, -85.11)
BOAT1, BOAT2 = (47.00, -84.92), (46.94, -84.92)
ANCHORED = [(46.60, -84.70), (46.63, -84.74), (46.58, -84.76), (46.65, -84.68), (46.61, -84.83), (46.56, -84.71), (46.67, -84.79)]
FORD_I = 4
ANDE_RUN = [ANDE_710, (46.95, -85.02), (46.78, -84.92), BAY]
BACK = [BAY, (46.78, -84.93), (46.93, -85.02), SEARCH]
WINDP = np.random.default_rng(12).random((140, 3))


def bay_base(cr, t, wind=1.0):
    v = VMAP; basemap(cr, v, 'h', lake_labels=False)
    _font(cr, 'Inter', 30, italic=True); x, y = v.xy(47.02, -85.62); _draw(cr, 'LAKE SUPERIOR', x, y, MUTED, 0.6, 'center', tr=5)
    for nm, (la, lo), dx, dy, al in [('Whitefish Point', WFP, -22, 34, 'right'), ('Whitefish Bay', (46.50, -84.58), 0, 0, 'center')]:
        x, y = v.xy(la, lo); _font(cr, 'Inter', 24, italic=True); _draw(cr, nm, x + dx, y + dy, MUTED, 0.85, al)
    for (u, w_, z) in WINDP:
        sx = (u * W + t * 90 * (0.6 + z)) % W; sy = (w_ * H + t * 60 * (0.6 + z)) % H
        line(cr, sx, sy, sx + 26 + 30 * z, sy + 16 + 18 * z, (1, 1, 1), 0.08 * wind, 1.5)
    return v


@reg('G54')
def g54(cr, t, d):
    v = bay_base(cr, t)
    f = ease_in_out(min(1, t / max(1.0, d * 0.8)))
    ps = K.polyline(cr, [v.xy(*p) for p in ANDE_RUN], INK, 0.75, 4, [12, 8], f)
    if ps: dot(cr, *ps, 10, INK); head(cr, 'ARTHUR M. ANDERSON', ps[0] + 20, ps[1] - 18, 26, INK, fam='Inter', tr=1)
    for (la, lo) in ANCHORED: dot(cr, *v.xy(la, lo), 7, INK, 0.6 * ramp(t, 0.8, 0.6))
    clock(cr, '8:45 PM', '10 NOVEMBER 1975 · IN SHELTER', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


@reg('G55')
def g55(cr, t, d):
    v = bay_base(cr, t)
    stroke = [v.xy(*p) for p in ANDE_RUN]; K.polyline(cr, stroke, INK, 0.5, 3, [12, 8])
    x, y = v.xy(*BAY); dot(cr, x, y, 10, INK)
    for (la, lo) in ANCHORED: dot(cr, *v.xy(la, lo), 7, INK, 0.6)
    u = ramp(t, TT('G55', 0, 0.8), 1.4)
    if u > 0:
        p = K.polyline(cr, [v.xy(*q) for q in BACK], AMBER, 0.95, 5, None, ease_in_out(u) * 0.55)
        if p: dot(cr, *p, 8, AMBER); head(cr, 'ASKED TO GO BACK OUT', p[0] + 22, p[1] + 10, 30, AMBER, fam=SEMI, a_max=u)
    clock(cr, 'ABOUT 9 PM', '10 NOVEMBER 1975', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


@reg('G56')
def g56(cr, t, d):
    bg(cr, (0.02, 0.03, 0.04), 0.02)
    a = TT('G56', 0, d * 0.25); b = d * 0.92
    mono(cr, 'COAST GUARD RADIO RECORDING · 10 NOVEMBER 1975, ABOUT 9 PM', W / 2, 250, 26, AMBER, 'center', t, 0.2, tr=3)
    lines = ['"Oh God, I don\'t know.', 'That sea out there is tremendously large.', 'If you want me to, I can,', 'but I\'m not going to be making any time."']
    for i, s in enumerate(lines):
        at = a + (b - a) * i / len(lines)
        _font(cr, 'Inter', 56 if i == 1 else 48, italic=True, bold=(i == 1))
        _draw(cr, s, W / 2, 420 + i * 92, INK if i == 1 else MUTED, ramp(t, at, 0.5), 'center')
    head(cr, 'CAPTAIN JESSE COOPER, ARTHUR M. ANDERSON', W / 2, 860, 30, INK, 'center', t, a + 0.8, fam=SEMI, tr=2)
    tag(cr, "TRANSCRIPT: MICHIGAN PUBLIC, FROM THE COAST GUARD'S RECORDING OF THAT NIGHT", t, 0.6)


@reg('G57')
def g57(cr, t, d):
    v = bay_base(cr, t)
    K.polyline(cr, [v.xy(*p) for p in ANDE_RUN], INK, 0.25, 3, [10, 8]); K.polyline(cr, [v.xy(*p) for p in BACK], AMBER, 0.6, 4)
    cx, cy = v.xy(*SEARCH); r = 115 + 6 * math.sin(t * 1.3)
    dot(cr, cx, cy, r, AMBER, 0.10); cr.set_dash([10, 8]); dot(cr, cx, cy, r, AMBER, 0.55, fill=False, width=2.5); cr.set_dash([])
    head(cr, 'SEARCH AREA', cx, cy - r - 18, 26, AMBER, 'center', fam='Inter', tr=1)
    x, y = v.xy(SEARCH[0] + 0.02, SEARCH[1] - 0.05); dot(cr, x, y, 9, INK); head(cr, 'ANDERSON', x - 18, y - 18, 24, INK, 'right', fam='Inter', tr=1)
    b0 = TT('G57', 0, 0.3)
    for i, (la, lo) in enumerate(ANCHORED):
        x, y = v.xy(la, lo)
        if i == FORD_I:
            f = ease_in_out(ramp(t, b0 + 3.0, 2.6))
            x, y = v.xy(la + (SEARCH[0] - 0.03 - la) * f, lo + (SEARCH[1] + 0.07 - lo) * f); al = 1.0
            head(cr, 'WILLIAM CLAY FORD', x - 18, y + 8, 24, INK, 'right', t, b0 + 2.4, fam='Inter', tr=1)
        else:
            al = 1 - 0.75 * ramp(t, b0 + 2.2, 1.0)
        dot(cr, x, y, 7, INK, al * ramp(t, b0, 0.6))
    x, y = v.xy(46.645, -84.60); head(cr, 'SEVEN SHIPS ASKED TO HELP', x, y, 26, INK, t=t, start=b0 + 0.6, fam='Inter', tr=1)
    clock(cr, '2:00 AM', '11 NOVEMBER 1975', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


@reg('G58')
def g58(cr, t, d):
    v = bay_base(cr, t, 0.5)
    cx, cy = v.xy(*SEARCH); dot(cr, cx, cy, 115, AMBER, 0.08)
    a0 = 0.3
    for (la, lo), lab, at in [(BOAT1, '8:07 AM · PART OF A LIFEBOAT', a0), (BOAT2, 'JUST AFTER 9 · THE OTHER', TT('G58', 0, d * 0.6))]:
        al = ramp(t, at, 0.6); x, y = v.xy(la, lo)
        dot(cr, x, y, 12, (1, 1, 1), al, fill=False, width=3); head(cr, lab, x + 24, y + 9, 24, INK, a_max=al, fam='Inter', tr=1)
    clock(cr, '8:07 AM' if t < TT('G58', 0, d * 0.6) else '9:05 AM', '11 NOVEMBER 1975', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


@reg('G59')
def g59(cr, t, d):
    cr.set_source_rgb(0, 0, 0); cr.paint()
    head(cr, '29 CREW', W / 2, H / 2 - 10, 90, INK, 'center', t, 0.3, fam=LIGHT, tr=8)
    head(cr, 'NONE FOUND', W / 2, H / 2 + 90, 50, MUTED, 'center', t, 0.8, fam=LIGHT, tr=8)


@reg('G60')
def g60(cr, t, d):
    doc(cr, t, d, 'G60', DOC3, ['exemplary and worthy of special note.'], [TT('G60', 0, d * 0.5)], [1.6], folio='100')


@reg('G61')
def g61(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-1', 'REAL PHOTO · THE ANDERSON BACK IN DULUTH, NOVEMBER 1975 · GARY TODD · CC0', film=True)


import video11b  # noqa: E402,F401  sections 5 to 10 register into G
import video11c  # noqa: E402,F401  stand-ins for files that did not arrive (used only while each file is missing)
