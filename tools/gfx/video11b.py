"""Video 11's graphics, sections 5 to 10 (imported by video11.py; registers into the same table G)."""
import math, os
import numpy as np
import cairo
from style import W, H, ease_out, ease_in_out, ramp
from video11_kit import *          # noqa: F401,F403
from video11_kit import _font, _w, _draw
import video11_kit as K
import video11 as A

DRAWN = A.DRAWN


# ================================================================ shared pieces
def timeline(cr, t, x0, x1, y, y0, y1, marks, col=INK):
    """A horizontal timeline from year y0 to y1. marks: (year, top, bottom, at, colour)."""
    grow(cr, x0, y, x1, y, t, 0.0, 0.6, DIM, 1, 4)
    for yr in range(int(math.ceil(y0)), int(y1) + 1):
        x = x0 + (yr - y0) / (y1 - y0) * (x1 - x0)
        line(cr, x, y - 10, x, y + 10, DIM, ramp(t, 0.3, 0.4), 2)
        mono(cr, str(yr), x, y + 50, 22, DIM, 'center', t, 0.3, bold=False, tr=0)
    for m in marks:
        yr, top, bottom, at, c = m[:5]; lift = m[5] if len(m) > 5 else 0
        a = ramp(t, at, 0.4)
        if a <= 0: continue
        x = x0 + (yr - y0) / (y1 - y0) * (x1 - x0)
        dot(cr, x, y, 12, c, a)
        line(cr, x, y - 20, x, y - 90 - lift, c, a, 2)
        if top: head(cr, top, x, y - 110 - lift, 36, c, 'center', a_max=a, fam=SEMI)
        if bottom: mono(cr, bottom, x, y + 100, 26, MUTED, 'center', a_max=a)


def stern(cr, t, d, label, sub, swap=False):
    """Cutaway of a laker's stern: the engine room, with a steam turbine, or a diesel going in."""
    bg(cr)
    x, y = 300, 760
    laker(cr, x - 1400 * 0.0, y, 1700, col=INK, a=0.9, fill=0.08)
    ex, ey, ew, eh = x + 40, y - 60, 230, 110
    rrect(cr, ex, ey, ew, eh, 8); cr.set_source_rgba(*AMBER, 0.15); cr.fill_preserve(); cr.set_source_rgba(*AMBER, 0.8); cr.set_line_width(3); cr.stroke()
    if swap:
        out = ease_in_out(ramp(t, 0.4, 1.2)); inn = ease_in_out(ramp(t, TT('G78', 0, 2.0), 1.2))
        rrect(cr, ex + 30, ey + 20 - 260 * out, 170, 70, 6); cr.set_source_rgba(*DIM, 1 - out * 0.6); cr.fill()
        mono(cr, 'STEAM TURBINE', ex + 115, ey - 30 - 260 * out, 24, MUTED, 'center', a_max=1 - out * 0.5)
        rrect(cr, ex + 30, ey + 20 - 260 * (1 - inn), 170, 70, 6); cr.set_source_rgba(*AMBER, 0.9 * ramp(t, TT('G78', 0, 2.0), 0.2)); cr.fill()
        mono(cr, 'DIESEL', ex + 115, ey - 30 - 260 * (1 - inn), 24, AMBER, 'center', a_max=ramp(t, TT('G78', 0, 2.0), 0.2))
    else:
        rrect(cr, ex + 30, ey + 20, 170, 70, 6); cr.set_source_rgba(*AMBER, 0.8); cr.fill()
        for k in range(6):
            ph = (t * 0.8 + k * 0.18) % 1.0
            dot(cr, x + 105 + 20 * math.sin(ph * 6), y - 300 - ph * 260, 14 + 30 * ph, (0.8, 0.8, 0.8), 0.25 * (1 - ph))
    head(cr, label, 160, 220, 66, INK, t=t, start=0.2)
    mono(cr, sub, 162, 290, 30, AMBER, t=t, start=0.5)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


def section_view(cr, cx, cy, ang, water_y, tank=0.0, col=INK):
    """A ship's cross-section seen end-on, tilted by ang radians; tank is how full the right-side ballast tank is."""
    cr.save(); cr.translate(cx, cy); cr.rotate(ang)
    w, h = 360, 300
    cr.move_to(-w / 2, -h / 2); cr.line_to(w / 2, -h / 2); cr.line_to(w / 2, h / 2 - 40); cr.curve_to(w / 2, h / 2, w / 2 - 20, h / 2, w / 2 - 40, h / 2)
    cr.line_to(-w / 2 + 40, h / 2); cr.curve_to(-w / 2 + 20, h / 2, -w / 2, h / 2, -w / 2, h / 2 - 40); cr.close_path()
    cr.set_source_rgba(*col, 0.08); cr.fill_preserve(); cr.set_source_rgba(*col, 0.9); cr.set_line_width(4); cr.stroke()
    cr.rectangle(-w / 2 + 50, -h / 2 + 40, w - 100, h - 110); cr.set_source_rgba(0.35, 0.33, 0.32, 0.8); cr.fill()   # the hold, with cargo
    if tank > 0:
        cr.rectangle(w / 2 - 46, h / 2 - 20 - (h - 60) * tank, 40, (h - 60) * tank); cr.set_source_rgba(*WATER2, 1); cr.fill()
    cr.rectangle(w / 2 - 46, -h / 2 + 40, 40, h - 60); cr.set_source_rgba(*AMBER, 0.8); cr.set_line_width(3); cr.stroke()
    cr.restore()


def beam(cr, t, d, state):
    """The ship as a long steel beam floating on the water. state: morph, even, heap, crack."""
    bg(cr)
    y = 640; x0, x1 = 160, W - 160
    water(cr, y + 20, WATER2, 0.85, t, 4)
    bend = {'morph': 0.0, 'even': 0.0, 'heap': 1.0, 'crack': 1.0}[state]
    if state == 'heap':
        bend = 0.5 + 0.5 * math.sin(t * 2.2) ** 2
    pts = []
    for i in range(61):
        u = i / 60; x = x0 + (x1 - x0) * u
        pts.append((x, y - 40 + bend * 38 * math.sin(math.pi * u)))
    if state == 'morph':
        m = ease_in_out(ramp(t, 0.6, 1.6))
        laker(cr, x0, y, x1 - x0, col=INK, a=1 - m, fill=0.1)
        a = m
    else:
        a = 1.0
    cr.move_to(*pts[0])
    for p in pts[1:]: cr.line_to(*p)
    for p in reversed(pts): cr.line_to(p[0], p[1] + 46)
    cr.close_path(); cr.set_source_rgba(*STEEL, 0.85 * a); cr.fill_preserve(); cr.set_source_rgba(*INK, a); cr.set_line_width(2); cr.stroke()
    if state == 'morph':
        head(cr, 'A LONG STEEL BEAM, FLOATING', W / 2, 300, 60, INK, 'center', t, 1.4)
    if state == 'even':
        for k in range(10):
            bx = x0 + 60 + k * (x1 - x0 - 120) / 9
            cr.rectangle(bx - 40, y - 40 - 70, 80, 70); cr.set_source_rgba(*AMBER, 0.75 * ramp(t, 0.1 + k * 0.08, 0.3)); cr.fill()
        head(cr, 'LOADED EVENLY: IT CARRIES THE WEIGHT', W / 2, 300, 54, INK, 'center', t, 0.4)
    if state in ('heap', 'crack'):
        mid = x0 + (x1 - x0) * 0.5
        for k, (dx, lvl) in enumerate([(-90, 0), (0, 0), (90, 0), (-45, 1), (45, 1), (0, 2)]):
            cr.rectangle(mid + dx - 42, y - 40 + bend * 38 - 72 * (lvl + 1), 84, 70); cr.set_source_rgba(*AMBER, 0.85 * ramp(t, 0.1 + k * 0.1, 0.3)); cr.fill()
        if state == 'heap':
            head(cr, 'TOO MUCH, OR IN THE WRONG PLACE: IT BENDS', W / 2, 300, 50, INK, 'center', t, 0.3)
            mono(cr, 'EVERY TRIP', W / 2, 380, 36, AMBER, 'center', t, TT('G118', 0, d * 0.6))
            mono(cr, 'BEND EXAGGERATED', W - 160, 980, 22, MUTED, 'right')
        else:
            n = int(1 + 140 * ease_in_out(ramp(t, 0.0, max(1.0, d * 0.7))))
            mono(cr, 'TRIP %d' % n, W / 2, 300, 60, INK, 'center')
            c = ramp(t, max(0.8, d * 0.6), 0.5)
            if c > 0:
                cx = mid; cy = y - 40 + 38 + 46
                cr.move_to(cx, cy); cr.line_to(cx - 8, cy - 14 * c); cr.line_to(cx + 6, cy - 26 * c); cr.line_to(cx - 4, cy - 40 * c)
                cr.set_source_rgba(*RED, 1); cr.set_line_width(4); cr.stroke()
                head(cr, 'IT CAN CRACK', cx + 40, cy + 70, 46, RED, a_max=c)
    tag(cr, 'DRAWING · A SIMPLE MODEL, NOT THE SHIP\'S REAL FORCES', t, 0.4)


def top_view(cr, x, y, L, col=INK, a=1.0, holds=7, glow=None):
    """A laker seen from above, bow to the right; glow = index of a hold to light."""
    w = L * 0.1
    cr.move_to(x, y - w / 2); cr.line_to(x + L * 0.93, y - w / 2); cr.curve_to(x + L, y - w / 2, x + L, y + w / 2, x + L * 0.93, y + w / 2)
    cr.line_to(x, y + w / 2); cr.close_path()
    cr.set_source_rgba(*col, 0.08 * a); cr.fill_preserve(); cr.set_source_rgba(*col, a); cr.set_line_width(3); cr.stroke()
    hw = L * 0.7 / holds
    for k in range(holds):
        hx = x + L * 0.14 + k * hw
        cr.rectangle(hx + 6, y - w / 2 + 14, hw - 12, w - 28)
        if glow is not None and k == glow: cr.set_source_rgba(*AMBER, 0.85 * a); cr.fill_preserve()
        cr.set_source_rgba(*col, 0.6 * a); cr.set_line_width(2); cr.stroke()
    cr.rectangle(x + L * 0.88, y - w / 2 + 8, L * 0.07, w - 16); cr.set_source_rgba(*col, 0.3 * a); cr.fill()
    cr.rectangle(x + 4, y - w / 2 + 8, L * 0.09, w - 16); cr.set_source_rgba(*col, 0.3 * a); cr.fill()


def comment_button(cr, x, y, a):
    if a <= 0: return
    rrect(cr, x - 200, y, 400, 76, 38); cr.set_source_rgba(*AMBER, a); cr.fill()
    _font(cr, 'Inter', 32, bold=True); _draw(cr, 'TELL US WHERE', x, y + 50, NAVY, a, 'center', shadow=False)


# ================================================================ SECTION 5: fifty more years
@reg('G62')
def g62(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-3', 'REAL PHOTO · THE ANDERSON IN DULUTH, NOVEMBER 1975 · GARY TODD · CC0', film=True, portrait_rise=(-40, 120))
    head(cr, 'ALMOST 50 MORE YEARS', W - 120, 180, 64, INK, 'right', t, TT('G62', 0, d * 0.5))


@reg('G63')
def g63(cr, t, d):
    bg(cr)
    f = ease_in_out(ramp(t, 0.1, max(1.2, d * 0.5)))
    yr = int(round(1975 - 23 * f))
    head(cr, str(yr), W / 2, 330, 140, AMBER if yr == 1952 else INK, 'center', tr=6)
    s = ramp(t, max(0.8, d * 0.5), 0.8)
    if s > 0:
        x0 = 260; x1 = x0 + 1400 * ease_out(s)
        line(cr, x0, 560, x1, 560, HULL, 1, 10); line(cr, x0, 720, x1, 720, PALEHULL, 1, 10)
        dot(cr, x0, 560, 14, INK); dot(cr, x0, 720, 14, INK)
        head(cr, 'ARTHUR M. ANDERSON', x0 + 30, 530, 36, INK, a_max=s, fam=SEMI)
        head(cr, 'THE SHIP IN THE SNOW', x0 + 30, 690, 36, INK, a_max=s, fam=SEMI)


@reg('G64')
def g64(cr, t, d):
    card(cr, t, d, [('eyebrow', 'THE ANDERSON', 0.0), ('mono', '1952    UNITED STATES STEEL', 0.2), ('note', 'mostly carrying iron ore', 0.5),
                    ('gap', '', 0), ('mono', 'TODAY   GREAT LAKES FLEET', TT('G64', 0, 2.0)), ('note', 'part of Canadian National', TT('G64', 0, 2.0) + 0.3)])


@reg('G65')
def g65(cr, t, d): video(cr, t, d, 'G65', A.TOW, 20.0, A.CG_TAG)


@reg('G66')
def g66(cr, t, d):
    bg(cr)
    laker(cr, 140, 560, 760, col=INK, a=1, hull=HULL, boom=False)
    laker(cr, 1020, 560, 760, col=PALEHULL, a=1, fill=0.15)
    head(cr, 'ARTHUR M. ANDERSON', 520, 700, 40, INK, 'center', t, 0.1, fam=SEMI)
    mono(cr, 'BUILT AT LORAIN, OHIO', 520, 760, 28, MUTED, 'center', t, 0.3)
    head(cr, 'ELTON HOYT 2ND', 1400, 700, 40, INK, 'center', t, TT('G66', 0, 1.6), fam=SEMI)
    mono(cr, 'BUILT BY BETHLEHEM STEEL', 1400, 760, 28, MUTED, 'center', t, TT('G66', 0, 1.6) + 0.2)
    head(cr, 'NOT SISTERS', W / 2, 260, 70, AMBER, 'center', t, 0.4)
    tag(cr, 'DRAWING · BOTH AS BUILT, BEFORE LATER CHANGES', t, 0.4)


@reg('G67')
def g67(cr, t, d): stern(cr, t, d, 'ELTON HOYT 2ND', 'OIL-FIRED STEAM TURBINE · INTERLAKE STEAMSHIP COMPANY')


@reg('G68')
def g68(cr, t, d):
    bg(cr)
    timeline(cr, t, 200, W - 200, 600, 1950, 1968, [(1952, 'INTERLAKE', 'ENTERS SERVICE', 0.3, INK),
                                                     (1966, 'SOLD', '14 YEARS LATER', TT('G68', 0, d * 0.6), AMBER)])
    head(cr, 'ELTON HOYT 2ND', 200, 260, 56, INK, t=t, start=0.0)


@reg('G69')
def g69(cr, t, d):
    bg(cr)
    laker(cr, 160, 420, 1600, col=INK, a=1, fill=0.08)
    mono(cr, 'PILOTHOUSE AT THE BOW', 1760, 150, 26, AMBER, 'right', t, 0.3)
    mono(cr, 'ENGINE AT THE STERN', 160, 150, 26, AMBER, t=t, start=0.5)
    m = ramp(t, TT('G69', 0, 2.5), 0.5)
    if m > 0:
        cr.rectangle(120, 640, 1680, 150); cr.set_source_rgba(*WATER2, 0.7 * m); cr.fill()
        cr.rectangle(120, 640, 1680, 150); cr.set_source_rgba(*INK, 0.8 * m); cr.set_line_width(4); cr.stroke()
        top_view(cr, 160, 715, 1600, INK, m, holds=7)
        head(cr, 'LONG AND NARROW, TO FIT THE LOCKS', W / 2, 900, 48, INK, 'center', a_max=m, fam=SEMI)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@reg('G70')
def g70(cr, t, d):
    photo(cr, t, d, 'soo-locks-usace', 'REAL PHOTO · A LAKER IN THE SOO LOCKS · U.S. ARMY CORPS OF ENGINEERS · PUBLIC DOMAIN', z0=1.0, z1=1.08)


@reg('G71')
def g71(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-in-buffalo-nov-2024', "REAL PHOTO · THE ANDERSON'S HULL, BUFFALO, NOV 2024 · WSROWER · CC0", fx=0.48, fy=0.6, z0=2.2, z1=2.4)


@reg('G72')
def g72(cr, t, d):
    bg(cr)
    rows = [('A LAKER', '50+ YEARS', 50, AMBER, 'FRESH WATER', 0.3), ('MANY OCEAN SHIPS', '25 TO 30 YEARS', 27.5, STEEL, 'SALT WATER', 1.0)]
    for k, (lab, val, yrs, col, water_, at) in enumerate(rows):
        y = 420 + k * 220
        head(cr, lab, 160, y, 44, INK, t=t, start=at, fam=SEMI)
        mono(cr, water_, 160, y + 46, 24, MUTED, t=t, start=at)
        w = 1000 * yrs / 60 * ease_out(ramp(t, at + 0.2, 1.0))
        cr.rectangle(700, y - 50, w, 70); cr.set_source_rgba(*col, 0.85); cr.fill()
        mono(cr, val, 700 + w + 20, y, 34, col, a_max=ramp(t, at + 0.8, 0.3))
    tag(cr, 'TYPICAL WORKING LIVES', t, 0.4)


@reg('G73')
def g73(cr, t, d):
    bg(cr)
    s = ease_in_out(ramp(t, 0.6, 1.4)); L = 1100
    cr.save(); cr.rectangle(0, 0, 160 + L * 0.5 + 1, H); cr.clip()
    laker(cr, 160 + 0, 600, L, col=PALEHULL, a=1, fill=0.12); cr.restore()
    cr.save(); cr.rectangle(160 + L * 0.5 + 300 * s, 0, W, H); cr.clip()
    laker(cr, 160 + 300 * s, 600, L, col=PALEHULL, a=1, fill=0.12); cr.restore()
    if s > 0:
        a = ramp(t, 1.6, 0.5)
        cr.rectangle(160 + L * 0.5, 600 - L * 0.055, 300 * s, L * 0.055 * 1.55); cr.set_source_rgba(*AMBER, 0.35 + 0.4 * a); cr.fill()
        head(cr, 'A NEW SECTION IN THE MIDDLE', 160 + L * 0.5 + 150 * s, 820, 36, AMBER, 'center', a_max=a, fam=SEMI)
    head(cr, 'MADE LONGER', 160, 260, 70, INK, t=t, start=0.1)
    mono(cr, 'TO CARRY MORE CARGO', 162, 320, 30, MUTED, t=t, start=0.4)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@reg('G74')
def g74(cr, t, d):
    bg(cr)
    L, x, y = 1500, 200, 640
    laker(cr, x, y, L, col=INK, a=1, hull=HULL)
    sw = ease_in_out(ramp(t, 0.6, 1.6))
    px, py = x + L * 0.14, y - L * 0.055 - 10
    blen = L * 0.62
    ang = -0.02 - 0.55 * sw
    ex, ey = px + blen * math.cos(ang), py + blen * math.sin(ang)
    line(cr, px, py, ex, ey, AMBER, 1, 9)
    a = ramp(t, 1.8, 0.6)
    if a > 0:
        for k in range(5):
            ph = (t * 1.5 + k * 0.2) % 1.0
            dot(cr, ex + 10 * math.sin(k), ey + ph * 120, 6, (0.6, 0.55, 0.5), a * (1 - ph))
    head(cr, 'SELF-UNLOADER', 160, 240, 70, INK, t=t, start=0.1)
    mono(cr, 'HER OWN CONVEYOR BOOM · NO HELP FROM SHORE', 162, 300, 28, MUTED, t=t, start=0.4)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@reg('G75')
def g75(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-unloading-sand', 'REAL PHOTO · THE ANDERSON UNLOADING SAND, BUFFALO, NOV 2024 · WSROWER · CC0', z0=1.0, z1=1.1)


@reg('G76')
def g76(cr, t, d):
    bg(cr)
    mono(cr, '2003', 160, 300, 40, AMBER, t=t, start=0.0)
    head(cr, 'SOLD TO LOWER LAKES TOWING', 160, 400, 60, INK, t=t, start=0.1)
    mono(cr, 'A CANADIAN COMPANY', 162, 460, 28, MUTED, t=t, start=0.3)
    at = TT('G76', 0, d * 0.5)
    old = 'ELTON HOYT 2ND'; new = 'MICHIPICOTEN'
    k = ramp(t, at, 1.0)
    head(cr, old, 160, 680, 90, DIM, a_max=1 - k)
    head(cr, new, 160, 680, 110, INK, a_max=k)
    if k > 0: grow(cr, 160, 650, 160 + 820, 650, t, at, 0.3, DIM, 0.6 * (1 - k), 6)


@reg('G77')
def g77(cr, t, d):
    v = View(47.55, -85.6, 640); basemap(cr, v, 'h')
    place(cr, v, *A.MICHI_ISL, 'MICHIPICOTEN ISLAND', t, 0.2, col=AMBER, size=30)
    place(cr, v, *A.MICHI_RIV, 'MICHIPICOTEN RIVER', t, 0.8, col=AMBER, size=30, align='right')
    tag(cr, DRAWN, t, 0.3)


@reg('G78')
def g78(cr, t, d): stern(cr, t, d, 'MICHIPICOTEN · 2011', 'THE STEAM TURBINE OUT, A DIESEL ENGINE IN', swap=True)


@reg('G79')
def g79(cr, t, d):
    photo(cr, t, d, 'michipicoten-at-anchor-2017', 'REAL PHOTO · THE MICHIPICOTEN AT ANCHOR, NOV 2017 · MIKE STEELE · CC BY 2.0', fx=0.55, fy=0.55, z0=1.05, z1=1.18)
    head(cr, '72 YEARS OLD,', W - 120, 170, 60, INK, 'right', t, 0.5)
    head(cr, 'STILL WORKING', W - 120, 245, 60, AMBER, 'right', t, 0.8)


@reg('G80')
def g80(cr, t, d):
    bg(cr)
    head(cr, 'SATURDAY', W / 2, 420, 60, MUTED, 'center', t, 0.0, fam=LIGHT, tr=10)
    head(cr, '8 JUNE 2024', W / 2, 580, 140, INK, 'center', t, 0.1)


# ================================================================ SECTION 6: a bang on a calm morning
V6 = View(47.6, -89.3, 380)
POS = (47.62, -89.55)          # southwest of Isle Royale (approximate)


@reg('G81')
def g81(cr, t, d):
    basemap(cr, V6, 'h')
    place(cr, V6, *A.TWO_HARBORS, 'TWO HARBORS', t, 0.0, size=26, align='right')
    place(cr, V6, *A.ISLE_ROYALE, 'ISLE ROYALE', t, 0.2, col=MUTED, r=0, size=26, bold=False)
    route(cr, V6, [A.TWO_HARBORS, (47.35, -90.6), POS, (47.4, -88.2), (47.1, -86.8)], t, 0.3, 2.0, MUTED, 3, dash=[10, 10], head_=18)
    x, y = V6.xy(47.0, -86.6); mono(cr, 'TO SAULT STE. MARIE', x, y + 40, 24, MUTED, t=t, start=1.6)
    place(cr, V6, *POS, 'ABOUT HERE', t, TT('G81', 0, d * 0.6), col=AMBER, size=30, align='right', pin=True)
    clock(cr, 'SAT 8 JUNE 2024', 'EARLY MORNING · LOADED WITH TACONITE', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


@reg('G82')
def g82(cr, t, d):
    photo(cr, t, d, 'michipicoten-8032208422', 'REAL PHOTO · THE MICHIPICOTEN, 2012 · TONY HISGETT · CC BY 2.0', fx=0.4, fy=0.6, z0=1.12, z1=1.0)


@reg('G83')
def g83(cr, t, d):
    bg(cr)
    top_view(cr, 260, 560, 1400, PALEHULL, 1.0)
    at = TT('G83', 0, d * 0.45)
    f = ramp(t, at, 0.15)
    if f > 0:
        x, y = 260 + 1400 * 0.55, 560 + 70
        for r, a in ((40, 0.9), (90, 0.35), (160, 0.12)):
            dot(cr, x, y, r * (0.6 + 0.4 * f), AMBER, a * (1 - ramp(t, at + 0.6, 1.5)) + 0.15)
        head(cr, 'BANG', x, y + 220, 70, AMBER, 'center', a_max=f)
        mono(cr, 'RIGHT-HAND (STARBOARD) SIDE', x, y + 280, 28, INK, 'center', a_max=ramp(t, at + 0.4, 0.4))
    mono(cr, 'BOW', 260 + 1400 + 30, 570, 24, MUTED, t=t, start=0.2)
    tag(cr, 'DRAWING · SEEN FROM ABOVE · POSITION OF THE DAMAGE APPROXIMATE', t, 0.4)


@reg('G84')
def g84(cr, t, d):
    bg(cr)
    water(cr, 640, WATER2, 0.6, t)
    section_view(cr, W / 2, 600, 0.0, 640, tank=ease_in_out(ramp(t, 0.6, max(1.5, d * 0.6))))
    mono(cr, 'BALLAST TANK', W / 2 + 230, 420, 30, AMBER, t=t, start=0.4)
    head(cr, 'WATER COMING IN', 160, 220, 64, INK, t=t, start=0.0)
    mono(cr, 'A TANK SHIPS FILL OR EMPTY TO SIT RIGHT IN THE WATER', 162, 280, 26, MUTED, t=t, start=TT('G84', 0, 1.5))
    tag(cr, 'DRAWING · A CROSS-SECTION, SIMPLIFIED', t, 0.4)


@reg('G85')
def g85(cr, t, d):
    bg(cr)
    k = ease_in_out(ramp(t, 0.3, max(1.2, d * 0.6)))
    water(cr, 640, WATER2, 0.6, t)
    section_view(cr, W / 2, 600, math.radians(15) * k, 640, tank=1.0)
    head(cr, '%d°' % round(15 * k), W / 2 + 420, 560, 110, AMBER, 'center')
    mono(cr, 'LIST, BY ONE ACCOUNT', W / 2 + 420, 620, 28, MUTED, 'center', t, 0.6)
    tag(cr, 'DRAWING · A CROSS-SECTION, SIMPLIFIED', t, 0.4)


@reg('G86')
def g86(cr, t, d):
    photo(cr, t, d, 'dvids-8461010', 'REAL PHOTO · U.S. COAST GUARD, 8 JUNE 2024 · PUBLIC DOMAIN', z0=1.0, z1=1.1)


@reg('G87')
def g87(cr, t, d):
    bg(cr)
    water(cr, 520, (0.12, 0.23, 0.30), 0.6, t)
    laker(cr, 160, 520, 1600, col=STEEL, a=0.75, hull=HULL, stern_cabins=True)
    water(cr, 760, WATER2, 0.9, t)
    laker(cr, 420, 770, 1050, col=PALEHULL, a=1, fill=0.2, boom=True, ang=-0.035 * ramp(t, 0.0, 0.8))
    head(cr, 'MICHIPICOTEN', 945, 900, 34, INK, 'center', t, 0.2, fam=SEMI)
    head(cr, 'EDWIN H. GOTT', 960, 300, 34, INK, 'center', t, 0.5, fam=SEMI)
    mono(cr, 'STAYED BESIDE HER', 960, 350, 26, AMBER, 'center', t, 0.8)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@reg('G88')
def g88(cr, t, d):
    basemap(cr, V6, 'h')
    place(cr, V6, *POS, 'WHERE IT HAPPENED (APPROX.)', t, 0.0, col=MUTED, size=24, align='right')
    route(cr, V6, [POS, (47.9, -89.4), (48.25, -89.2), A.THUNDER_BAY], t, 0.2, max(1.2, d * 0.5), AMBER, 5, head_=20)
    place(cr, V6, *A.THUNDER_BAY, 'THUNDER BAY, ONTARIO', t, max(1.0, d * 0.55), col=AMBER, size=30, pin=True)
    tag(cr, DRAWN, t, 0.3)


@reg('G89')
def g89(cr, t, d):
    bg(cr)
    head(cr, 'NOBODY WAS HURT', W / 2, H / 2 + 30, 96, INK, 'center', t, 0.1)


def crack_panel(cr, t, d, at=0.4, inner_at=None, dim=0.0):
    bg(cr, (0.05, 0.06, 0.07))
    cr.rectangle(160, 240, 1600, 560); cr.set_source_rgba(*HULL, 0.55); cr.fill()
    for k in range(1, 8):
        line(cr, 160 + k * 200, 240, 160 + k * 200, 800, (0, 0, 0), 0.3, 2)
    line(cr, 160, 520, 1760, 520, (0, 0, 0), 0.3, 2)
    f = ease_out(ramp(t, at, 1.2))
    pts = [(420, 560), (560, 540), (700, 575), (860, 548), (1000, 572), (1160, 550), (1300, 566)]
    K.polyline(cr, pts, (0.02, 0.02, 0.02), 1.0, 8, None, f)
    if dim: cr.set_source_rgba(0, 0, 0, dim); cr.paint()
    return pts


@reg('G90')
def g90(cr, t, d):
    pts = crack_panel(cr, t, d, 0.4)
    a = ramp(t, TT('G90', 0, 1.6), 0.5)
    line(cr, 420, 660, 1300, 660, AMBER, a, 3); line(cr, 420, 640, 420, 680, AMBER, a, 3); line(cr, 1300, 640, 1300, 680, AMBER, a, 3)
    head(cr, 'ABOUT 13 FEET', 860, 730, 52, AMBER, 'center', a_max=a)
    px = 1480; ph = 880 / 13 * 6                                   # a 6-foot person at the same scale
    cr.set_source_rgba(*INK, 0.8 * a); dot(cr, px, 800 - ph + 14, 14, INK, 0.8 * a)
    cr.rectangle(px - 12, 800 - ph + 30, 24, ph - 30); cr.fill()
    mono(cr, '6 FT', px, 830, 22, MUTED, 'center', a_max=a)
    b = ramp(t, TT('G90', 1, d * 0.55), 0.5)
    if b > 0:
        rrect(cr, 1240, 120, 520, 260, 10); cr.set_source_rgba(0, 0, 0, 0.75 * b); cr.fill()
        K.polyline(cr, [(1300, 260), (1400, 250), (1480, 266)], RED, b, 6)
        mono(cr, 'INSIDE: A SECOND CRACK', 1290, 180, 24, INK, a_max=b)
        mono(cr, '55 INCHES, IN A STEEL WALL', 1290, 330, 24, AMBER, a_max=b)
    head(cr, 'WHAT THE DIVERS FOUND', 160, 170, 52, INK, t=t, start=0.0)
    tag(cr, 'DRAWING · SIZES FROM THE U.S. COAST GUARD, JUNE 2024', t, 0.4)


@reg('G91')
def g91(cr, t, d):
    q0 = TT('G91', 0, 2.6)
    if t < q0:
        card(cr, t, d, [('eyebrow', 'THE FIRST GUESS', 0.0), ('title', 'SHE HIT SOMETHING?', 0.2)])
    else:
        quote(cr, t - q0, d - q0, 'Although a collision with a submerged object has not been ruled out, the current cause of the crack is '
              'suspected to be fatigue or structural failure.', 'U.S. COAST GUARD, JUNE 2024', 'U.S. COAST GUARD STATEMENT, JUNE 2024',
              t0=0.2, t1=(d - q0) * 0.85, hl='fatigue or structural failure.', size=56)


@reg('G92')
def g92(cr, t, d):
    photo(cr, t, d, 'dvids-8461009', 'REAL PHOTO · U.S. COAST GUARD, 8 JUNE 2024 · PUBLIC DOMAIN', z0=1.08, z1=1.0)


@reg('G93')
def g93(cr, t, d):
    bg(cr)
    timeline(cr, t, 240, W - 240, 600, 2024, 2026.5, [(2024.45, 'THE CRACK', 'JUNE 2024', 0.2, INK),
                                                     (2026.1, 'THE REPORT', 'FEBRUARY 2026', 1.2, AMBER)])
    head(cr, 'NEARLY TWO YEARS', W / 2, 300, 70, INK, 'center', t, 1.6)


# ================================================================ SECTION 7: never cleared to sail
V7 = View(47.3, -88.6, 330)
SUPERIOR_DOCK = (46.715, -92.08)     # Fraser Shipyards, Superior, Wisconsin (approximate)


@reg('G94')
def g94(cr, t, d):
    basemap(cr, V7, 'h')
    place(cr, V7, *A.THUNDER_BAY, 'THUNDER BAY', t, 0.0, size=26)
    route(cr, V7, [A.THUNDER_BAY, (48.0, -89.3), (47.55, -90.4), (47.0, -91.6), SUPERIOR_DOCK], t, 0.3, max(1.5, d * 0.5), AMBER, 5, head_=20)
    place(cr, V7, *SUPERIOR_DOCK, 'FRASER SHIPYARDS, SUPERIOR, WISCONSIN', t, max(1.2, d * 0.5), col=AMBER, size=28, pin=True, dy=44)
    mono(cr, 'AND THERE SHE STAYED', 160, 200, 34, INK, t=t, start=max(1.6, d * 0.7))
    tag(cr, DRAWN, t, 0.3)


@reg('G95')
def g95(cr, t, d):
    photo(cr, t, d, 'michipicoten-8032208422', 'REAL PHOTO · THE MICHIPICOTEN, 2012 · TONY HISGETT · CC BY 2.0', fx=0.7, fy=0.5, z0=1.35, z1=1.2)


@reg('G96')
def g96(cr, t, d):
    card(cr, t, d, [('eyebrow', 'TRANSPORT CANADA', 0.0), ('note', 'which oversees Canadian ships', 0.2),
                    ('title', 'NEVER CLEARED HER', 0.3), ('title', 'TO GO BACK TO WORK', 0.45)])


@reg('G97')
def g97(cr, t, d):
    card(cr, t, d, [('eyebrow', 'BOUGHT FOR SCRAP', 0.0), ('title', 'PURVIS MARINE', 0.1), ('gap', '', 0),
                    ('eyebrow', 'HER STEEL, TO BE RECYCLED', TT('G97', 0, d * 0.5)), ('title', 'ALGOMA STEEL', TT('G97', 0, d * 0.5) + 0.1),
                    ('note', 'Sault Ste. Marie, Ontario', TT('G97', 0, d * 0.5) + 0.3)])


@reg('G98')
def g98(cr, t, d): video(cr, t, d, 'G98', A.TOW, 30.0, A.CG_TAG)


@reg('G99')
def g99(cr, t, d): A.salute(cr, t, d, quiet=True)


V100 = View(47.0, -88.2, 300)
TOW_ROUTE = [SUPERIOR_DOCK, (46.85, -91.6), (47.0, -90.8), (47.2, -89.9), (47.45, -88.9), (47.62, -88.1), (47.60, -87.75),
             (47.40, -87.45), (47.05, -87.25), (46.68, -87.30), (46.62, -86.70), (46.70, -85.90), (46.80, -85.20), (46.83, -84.95),
             (46.70, -84.85), (46.55, -84.78), (46.50, -84.64), (46.49, -84.52), (46.50, -84.43), A.SCRAP]


@reg('G100')
def g100(cr, t, d):
    basemap(cr, V100, 'h')
    p = route(cr, V100, TOW_ROUTE, t, 0.2, max(2.5, d * 0.8), AMBER, 5)
    if p: ping(cr, *p, t, AMBER, 8)
    for (la, lo), nm, at, al in [(SUPERIOR_DOCK, 'SUPERIOR', 0.0, 'right'), (A.KEWEENAW, 'KEWEENAW', d * 0.3, 'left'), (A.MARQUETTE, 'MARQUETTE', d * 0.45, 'right'),
                                 (A.WFP, 'WHITEFISH POINT', d * 0.7, 'left'), (A.SOO_MI, 'THE SOO', d * 0.8, 'right')]:
        place(cr, V100, la, lo, nm, t, at, size=24, align=al)
    head(cr, 'ABOUT 450 MILES', W - 140, 200, 56, AMBER, 'right', t, d * 0.5)
    tag(cr, DRAWN + ' · ROUTE APPROXIMATE', t, 0.3)


@reg('G101')
def g101(cr, t, d): video(cr, t, d, 'G101', A.TOW, 40.0, A.CG_TAG)


@reg('G102')
def g102(cr, t, d): video(cr, t, d, 'G102', A.TOW, 50.0, A.CG_TAG, 'U.S. COAST GUARD VIDEO, COURTESY OF AIR STATION TRAVERSE CITY')


@reg('G103')
def g103(cr, t, d):
    bg(cr, (0.06, 0.08, 0.10))
    v = View(46.9, -86.2, 520); basemap(cr, v, 'h', borders=False, lake_labels=False)
    for k in range(0, W, 120): line(cr, k, 0, k, H, (1, 1, 1), 0.04, 1)
    for k in range(0, H, 120): line(cr, 0, k, W, k, (1, 1, 1), 0.04, 1)
    f = 0.35 + 0.3 * ease_in_out(t / max(d, 0.1))
    pts = [v.xy(la, lo) for la, lo in TOW_ROUTE]
    p = K.polyline(cr, pts, AMBER, 0.6, 3, [6, 8], f)
    if p: ping(cr, *p, t, PHOS, 9)
    mono(cr, '● TRACKING SIGNAL ON', 120, 140, 30, PHOS, t=t, start=0.2)
    mono(cr, 'ANYONE ONLINE COULD WATCH HER GO', 120, 190, 26, MUTED, t=t, start=0.5)
    tag(cr, 'OUR OWN DRAWING · NOT A TRACKING WEBSITE', t, 0.3)


VSOO = View(46.50, -84.50, 2400)


def soo_base(cr, t, snow_a=0.35):
    basemap(cr, VSOO, 'f', lake_labels=False)
    _font(cr, 'Inter', 28, italic=True); x, y = VSOO.xy(46.47, -84.62); _draw(cr, 'St. Marys River', x, y, MUTED, 0.8, tr=2)
    x, y = VSOO.xy(46.62, -84.85); _draw(cr, 'Whitefish Bay', x, y, MUTED, 0.8, tr=2)
    if snow_a: snow(cr, t, 160, snow_a)


@reg('G104')
def g104(cr, t, d):
    soo_base(cr, t)
    route(cr, VSOO, [(46.62, -84.82), (46.55, -84.78), (46.50, -84.64), (46.49, -84.52), (46.50, -84.43), A.SCRAP], t, 0.2, max(2.0, d * 0.8), AMBER, 5, head_=20)
    place(cr, VSOO, *A.SOO_ON, 'SAULT STE. MARIE', t, 0.5, size=26)
    clock(cr, 'MON 30 NOV', '2026 · WIND, COLD AND SNOW', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


def soo_close(cr, t, d, tugs=0.0, pin_at=None):
    v = View(46.505, -84.40, 6000); basemap(cr, v, 'f', lake_labels=False)
    snow(cr, t, 160, 0.35)
    place(cr, v, *A.SHERMAN, 'SHERMAN PARK, SAULT STE. MARIE, MICHIGAN', t, 0.2, size=26, align='right', dy=40)
    place(cr, v, *A.SCRAP, 'SCRAP DOCK', t, 0.6 if pin_at is None else pin_at, col=AMBER, size=28, pin=True)
    sx, sy = v.xy(46.500, -84.445)
    cr.save(); cr.translate(sx, sy); cr.rotate(-0.12); top_view(cr, -170, 0, 340, PALEHULL, 1.0, holds=7); cr.restore()
    dot(cr, sx + 240, sy - 30, 8, INK, 0.9)
    if tugs > 0:
        for (dx, dy) in [(200, -20), (-205, 20)]:
            dot(cr, sx + dx, sy + dy, 9, AMBER, tugs)
        mono(cr, '+ TWO MORE TUGS', sx - 200, sy - 70, 26, AMBER, a_max=tugs)
    return v


@reg('G105')
def g105(cr, t, d):
    soo_close(cr, t, d)
    mono(cr, 'SHIP FANS GATHERED HERE', 120, 160, 30, INK, t=t, start=0.8)
    tag(cr, DRAWN, t, 0.3)


@reg('G106')
def g106(cr, t, d):
    soo_close(cr, t, d, tugs=ramp(t, 0.4, 0.6))
    tag(cr, DRAWN, t, 0.3)


@reg('G107')
def g107(cr, t, d): A.salute(cr, t, d)


@reg('G108')
def g108(cr, t, d):
    v = View(46.513, -84.385, 14000); basemap(cr, v, 'f', lake_labels=False)
    snow(cr, t, 180, 0.4)
    place(cr, v, *A.SCRAP, 'HER LAST BERTH', t, 0.3, col=AMBER, size=34, pin=True)
    clock(cr, 'LATE MORNING', '30 NOVEMBER 2026 · BETWEEN SNOW SQUALLS', t, 0.0)
    tag(cr, DRAWN, t, 0.3)


@reg('G109')
def g109(cr, t, d):
    quote(cr, t, d, 'In the end, she brought her crew home safely.', 'ROGER LELIEVRE, PUBLISHER OF KNOW YOUR SHIPS', 'QUOTED BY THE MINNESOTA STAR TRIBUNE',
          t0=TT('G109', 0, d * 0.55), t1=d * 0.85, size=84)


@reg('G110')
def g110(cr, t, d):
    card(cr, t, d, [('eyebrow', 'THE REAL FOOTAGE', 0.0), ('line', 'U.S. Coast Guard video: public domain,', 0.2), ('line', 'shown in this film', 0.3),
                    ('gap', '', 0), ('line', "WTVG's and the ship watchers' footage:", TT('G110', 0, 2.5)), ('line', 'links in the description', TT('G110', 0, 2.5) + 0.1)])


# ================================================================ SECTION 8: too much, in the wrong place
@reg('G111')
def g111(cr, t, d):
    crack_panel(cr, 99, d, 0.0, dim=0.55)
    head(cr, 'SO WHY HAD SHE CRACKED?', W / 2, H / 2 + 30, 86, INK, 'center', t, 0.1)


@reg('G112')
def g112(cr, t, d):
    card(cr, t, d, [('eyebrow', 'FEBRUARY 2026', 0.0), ('title', 'THE U.S. COAST GUARD', 0.1), ('title', 'RELEASES ITS REPORT', 0.25),
                    ('note', 'months before the last tow', 0.6)])


@reg('G113')
def g113(cr, t, d):
    card(cr, t, d, [('eyebrow', 'WHAT IT FOUND', 0.0), ('line', 'As reported and quoted by', 0.2), ('title', 'GCAPTAIN', TT('G113', 0, 1.6)),
                    ('note', 'and', TT('G113', 0, 1.6) + 0.2), ('title', 'THE MINNESOTA STAR TRIBUNE', TT('G113', 0, 1.6) + 0.4)],
         tagline='WE COULD NOT OPEN THE REPORT ITSELF: ITS WORDS HERE ARE AS THOSE OUTLETS QUOTE THEM')


@reg('G114')
def g114(cr, t, d):
    bg(cr)
    mono(cr, 'THE FIRST GUESS', 160, 420, 32, AMBER, t=t, start=0.0)
    head(cr, 'SHE HIT SOMETHING', 160, 540, 90, INK, t=t, start=0.1)
    grow(cr, 150, 512, 1240, 512, t, max(0.8, d * 0.5), 0.35, RED, 1, 10)


@reg('G115')
def g115(cr, t, d):
    card(cr, t, d, [('eyebrow', 'THE REPORT FOUND, ACCORDING TO BOTH OUTLETS', 0.0), ('title', 'OVERLOADED AND', 0.1),
                    ('title', 'OVERSTRESSED', 0.25), ('line', 'again and again', TT('G115', 0, 1.6)),
                    ('note', 'through poor loading practice', TT('G115', 1, 3.0))])


@reg('G116')
def g116(cr, t, d): beam(cr, t, d, 'morph')


@reg('G117')
def g117(cr, t, d): beam(cr, t, d, 'even')


@reg('G118')
def g118(cr, t, d): beam(cr, t, d, 'heap')


@reg('G119')
def g119(cr, t, d): beam(cr, t, d, 'crack')


@reg('G120')
def g120(cr, t, d):
    photo(cr, t, d, 'lake-freighter-michipicoten-at-the-ore-dock-in-marquette',
          'REAL PHOTO · THE MICHIPICOTEN AT THE MARQUETTE ORE DOCK, NOV 2009 · P.GORDON · CC BY 2.0', z0=1.0, z1=1.12)


@reg('G121')
def g121(cr, t, d):
    bg(cr)
    x0, x1, y = 200, W - 300, 600
    k = ease_out(ramp(t, TT('G121', 0, 0.6), 1.6)); v = 113 * k
    sc = (x1 - x0) / 120
    cr.rectangle(x0, y - 50, (x1 - x0), 100); cr.set_source_rgba(*DIM, 0.3); cr.fill()
    cr.rectangle(x0, y - 50, sc * min(v, 100), 100); cr.set_source_rgba(*STEEL, 0.9); cr.fill()
    if v > 100: cr.rectangle(x0 + sc * 100, y - 50, sc * (v - 100), 100); cr.set_source_rgba(*RED, 0.95); cr.fill()
    line(cr, x0 + sc * 100, y - 110, x0 + sc * 100, y + 110, INK, 1, 4)
    mono(cr, '100% = 22,000 TONS', x0 + sc * 100, y + 160, 30, INK, 'center', t, TT('G121', 1, d * 0.6))
    mono(cr, 'THE MOST SHE WAS DESIGNED TO CARRY', x0 + sc * 100, y + 205, 24, MUTED, 'center', t, TT('G121', 1, d * 0.6))
    head(cr, '%d%%' % round(v), x0 + sc * v + 20, y - 80, 90, RED if v > 100 else INK)
    mono(cr, 'HER LAST FIVE VOYAGES: FILLED BEYOND CAPACITY, AT MOST', 200, 300, 30, AMBER, t=t, start=0.2)
    tag(cr, 'FROM THE COAST GUARD REPORT, AS QUOTED BY THE STAR TRIBUNE', t, 0.3)


@reg('G122')
def g122(cr, t, d):
    bg(cr)
    g = ramp(t, 0.6, 0.5)
    top_view(cr, 230, 560, 1460, PALEHULL, 1.0, holds=7, glow=4 if g > 0 else None)
    if g > 0:
        x = 230 + 1460 * 0.14 + 4.5 * 1460 * 0.7 / 7
        mono(cr, 'ABOUT 600 TONS', x, 380, 40, AMBER, 'center', a_max=g)
        mono(cr, 'IN THE WRONG HOLD', x, 430, 30, INK, 'center', a_max=g)
    head(cr, 'THE FINAL TRIP', 160, 220, 60, INK, t=t, start=0.0)
    tag(cr, 'DRAWING · WHICH HOLD IS NOT SHOWN: ONLY THAT ONE WAS WRONG', t, 0.4)


@reg('G123')
def g123(cr, t, d):
    bg(cr)
    serif(cr, '"unsafe distribution of cargo"', 160, 300, 70, INK, t=t, start=TT('G123', 0, 0.3))
    serif(cr, '"excessive stress"', 160, 420, 70, AMBER, t=t, start=TT('G123', 1, 2.0))
    top_view(cr, 360, 720, 1200, PALEHULL, 0.9, holds=7)
    a = ramp(t, TT('G123', 2, d * 0.6), 0.5)
    if a > 0:
        x = 360 + 1200 * 0.55; dot(cr, x, 720 + 60, 18, RED, a)
        mono(cr, 'NEAR WHERE THE HULL FRACTURED (APPROX.)', x, 880, 26, RED, 'center', a_max=a)
    tag(cr, 'THE REPORT\'S WORDS, AS QUOTED BY THE STAR TRIBUNE', t, 0.3)


@reg('G124')
def g124(cr, t, d):
    bg(cr)
    head(cr, 'NOTICED.', W / 2 - 40, H / 2 + 20, 110, INK, 'right', t, 0.1)
    head(cr, 'NOT FIXED.', W / 2 + 40, H / 2 + 20, 110, RED, 'left', t, max(0.5, d * 0.35))


@reg('G125')
def g125(cr, t, d):
    quote(cr, t, d, 'Had the ship adhered to proper loading practices, the stress on the hull would have remained within design specifications '
          'and this casualty may have been avoided.', 'U.S. COAST GUARD REPORT, FEBRUARY 2026', 'AS QUOTED BY THE MINNESOTA STAR TRIBUNE',
          t0=TT('G125', 0, 0.6), t1=d * 0.82, hl='may have been avoided.', size=58, eyebrow='ITS CONCLUSION')


# ================================================================ SECTION 9: the dry dock she put off
@reg('G126')
def g126(cr, t, d):
    bg(cr)
    for k, (name, lab) in enumerate([('michipicoten-8032208422', 'MICHIPICOTEN'), ('arthur-m-anderson-in-buffalo-nov-2024', 'ARTHUR M. ANDERSON')]):
        im = K.load_photo(name)
        x = 140 + k * 880; a = ramp(t, 0.1 + k * 0.2, 0.4)
        if im is not None:
            fr = K.kenburns(im, 0.5, 0.5, 0.5, 1.05, 1.05, out=(760, 460))
            cr.save(); cr.translate(x, 260); cr.set_source_surface(K.to_surface(np.asarray(fr, np.uint8)), 0, 0); cr.paint_with_alpha(a); cr.restore()
        else:
            cr.rectangle(x, 260, 760, 460); cr.set_source_rgba(*DIM, 0.3 * a); cr.fill()
        head(cr, lab, x + 380, 800, 36, INK, 'center', a_max=a, fam=SEMI)
    grow(cr, 900, 490, 1020, 490, t, 0.8, 0.6, RED, 1, 6)
    head(cr, 'ONE MORE LINE IN THE REPORT', W / 2, 170, 44, AMBER, 'center', t, 0.2, fam=SEMI)
    tag(cr, 'REAL PHOTOS · TONY HISGETT, CC BY 2.0 · WSROWER, CC0', t, 0.4)


def put_off(cr, t, d, stage):
    bg(cr)
    y0, y1 = 2020.5, 2025.8
    marks = [(2021.0, 'AGROUND', 'CANADIAN WATERS', 0.2, INK)]
    if stage >= 1: marks.append((2024.3, 'DRY DOCK DUE', 'APRIL 2024', 0.2 if stage > 1 else 0.6, INK))
    if stage >= 2: marks.append((2025.3, 'PUT OFF A YEAR', 'APPROVED', 0.2 if stage > 2 else TT('G129', 0, 1.2), AMBER, 90))
    if stage >= 3: marks.append((2024.45, '', '', 0.0, RED))
    timeline(cr, t, 200, W - 200, 620, y0, y1, marks)
    if stage == 0:
        mono(cr, 'MORE THAN 3 YEARS BEFORE THE CRACK', 200, 260, 32, AMBER, t=t, start=0.3)
        mono(cr, 'ABOUT 115 FEET OF BOTTOM PLATING DAMAGED', 200, 310, 28, INK, t=t, start=TT('G127', 0, 2.0))
        mono(cr, 'POSITION ON THE LINE APPROXIMATE', 200, 980, 22, MUTED)
    if stage == 1:
        mono(cr, 'PERMANENT REPAIRS RECOMMENDED FOR HER NEXT DRY-DOCKING', 200, 260, 30, INK, t=t, start=0.2)
    if stage == 2 and ramp(t, TT('G129', 0, 1.2), 0.4) > 0:
        x0 = 200 + (2024.3 - y0) / (y1 - y0) * (W - 400); x1 = 200 + (2025.3 - y0) / (y1 - y0) * (W - 400)
        polyline(cr, [(x0, 560), ((x0 + x1) / 2, 500), (x1, 560)], AMBER, 1, 4, None, ease_out(ramp(t, TT('G129', 0, 1.2), 0.6)), 18)
    if stage >= 3:
        x = 200 + (2024.45 - y0) / (y1 - y0) * (W - 400)
        a = ramp(t, 0.1, 0.25); dot(cr, x, 620, 22, RED, a)
        head(cr, 'JUNE 2024: THE CRACK', x, 800, 50, RED, 'center', a_max=a)


@reg('G127')
def g127(cr, t, d): put_off(cr, t, d, 0)


@reg('G128')
def g128(cr, t, d): put_off(cr, t, d, 1)


@reg('G129')
def g129(cr, t, d): put_off(cr, t, d, 2)


@reg('G130')
def g130(cr, t, d): put_off(cr, t, d, 3)


@reg('G131')
def g131(cr, t, d):
    card(cr, t, d, [('eyebrow', "THE REPORT'S MAIN FINDING", 0.0), ('title', 'HOW SHE WAS LOADED', 0.1),
                    ('line', 'not the grounding', TT('G131', 0, 1.8))])


@reg('G132')
def g132(cr, t, d):
    photo(cr, t, d, 'coast-guard-cutter-mackinaw-breaks-ice-140110-g-zz999-003',
          'REAL PHOTO · LAKERS BEHIND THE ICEBREAKER MACKINAW, ST. MARYS RIVER, JAN 2014 · U.S. COAST GUARD · PUBLIC DOMAIN', z0=1.0, z1=1.1)


@reg('G133')
def g133(cr, t, d):
    quote(cr, t, d, 'characterized by high use, with substantial cargo loads, and older vessel construction design',
          'THE COAST GUARD REPORT, ON LAKERS LIKE HER', 'AS QUOTED BY BOATNERD', t0=TT('G133', 0, 0.8), t1=d * 0.85, size=62,
          eyebrow='BEYOND ONE SHIP')


@reg('G134')
def g134(cr, t, d):
    quote(cr, t, d, 'may contribute to an increased likelihood of hull failure.', 'THE COAST GUARD REPORT', 'AS QUOTED BY BOATNERD',
          t0=0.2, t1=d * 0.8, hl='hull failure.', size=72)


@reg('G135')
def g135(cr, t, d):
    bg(cr)
    head(cr, 'A LIMIT FOR EACH SHIP', 160, 220, 60, INK, t=t, start=0.0)
    mono(cr, 'ON HOW MUCH STRESS SHE MAY BE LOADED TO', 162, 280, 28, MUTED, t=t, start=0.3)
    for k, v in enumerate([0.62, 0.78, 0.55]):
        y = 460 + k * 160
        laker(cr, 160, y + 30, 380, col=INK, a=0.8, fill=0.1)
        cr.rectangle(640, y - 20, 1000, 50); cr.set_source_rgba(*DIM, 0.3); cr.fill()
        cr.rectangle(640, y - 20, 1000 * v * ease_out(ramp(t, 0.5 + k * 0.2, 0.8)), 50); cr.set_source_rgba(*STEEL, 0.9); cr.fill()
        line(cr, 640 + 850, y - 40, 640 + 850, y + 50, AMBER, ramp(t, 1.2, 0.4), 5)
    mono(cr, 'LIMIT', 640 + 850, 400, 26, AMBER, 'center', t, 1.2)
    tag(cr, 'DRAWING · THE IDEA, NOT REAL VALUES', t, 0.4)


@reg('G136')
def g136(cr, t, d):
    cr.save(); cr.rectangle(W / 2, 0, W / 2, H); cr.clip()
    cr.translate(W / 2 + 40, 170); cr.scale(0.45, 0.45); A.drydock(cr, 99, d, 3, labels=False); cr.restore()
    cr.save(); cr.rectangle(0, 0, W / 2, H); cr.clip(); bg(cr); cr.restore()
    line(cr, W / 2, 140, W / 2, H - 140, DIM, 0.6, 2)
    laker(cr, 160, 560, 640, col=PALEHULL, a=1, fill=0.15)
    head(cr, 'MICHIPICOTEN', 480, 700, 40, INK, 'center', t, 0.0, fam=SEMI)
    head(cr, 'DRY DOCK PUT OFF', 480, 790, 48, RED, 'center', t, 0.3)
    head(cr, 'ARTHUR M. ANDERSON', W / 2 + 480, 700, 40, INK, 'center', t, 0.2, fam=SEMI)
    head(cr, 'IN DRY DOCK NOW', W / 2 + 480, 790, 48, AMBER, 'center', t, TT('G136', 0, 1.6))


# ================================================================ SECTION 10: on the blocks
@reg('G137')
def g137(cr, t, d): A.drydock(cr, t, d, 3, dated='CHECKED 11 DEC 2026: STILL ON HER BLOCKS')


@reg('G138')
def g138(cr, t, d):
    card(cr, t, d, [('eyebrow', 'WHEN WE CHECKED, 11 DECEMBER 2026', 0.0), ('title', 'STILL IN DRY DOCK', 0.1),
                    ('line', 'about a month of work ahead', 0.4), ('gap', '', 0),
                    ('mono', '2027: COULD SAIL, NEWS REPORTS SAY', TT('G138', 0, d * 0.5)), ('mono', 'HER OWNERS: NOT ANNOUNCED', TT('G138', 1, d * 0.7))])


@reg('G139')
def g139(cr, t, d):
    video(cr, t, d, 'G139', A.TOW, 60.0, A.CG_TAG)
    cr.set_source_rgba(0, 0, 0, 0.6 * ramp(t, d - 1.5, 1.4)); cr.paint()


@reg('G140')
def g140(cr, t, d): A.salute(cr, t, d, quiet=True, fade_out=True, title=False)


@reg('G141')
def g141(cr, t, d):
    A.drydock(cr, t, d, 3, dusk=True, labels=False)
    cr.set_source_rgba(0, 0, 0, 0.35); cr.paint()
    head(cr, 'WILL SHE SOUND HER SALUTE AGAIN?', W / 2, 260, 64, INK, 'center', t, max(0.5, d * 0.4))


@reg('G142')
def g142(cr, t, d):
    photo(cr, t, d, 'arthur-m-anderson-at-cn-dm-ir-ore-dock', 'REAL PHOTO · THE ANDERSON AT A DULUTH ORE DOCK, 2017 · GARY TODD · CC0', z0=1.0, z1=1.15, dim=0.25)
    head(cr, 'Have you watched one go by?', W / 2, 420, 70, INK, 'center', t, 0.2, fam=SEMI)
    comment_button(cr, W / 2, 500, ramp(t, TT('G142', 0, d * 0.6), 0.4))


@reg('G143')
def g143(cr, t, d):
    bg(cr)
    p = os.path.join(K.ROOT, 'product/atlas/store-images/1-cover.jpg')
    if os.path.exists(p):
        if 'atlas' not in K._IMG: K._IMG['atlas'] = K.Image.open(p).convert('RGB')
        fr = K.kenburns(K._IMG['atlas'], 0.5, 0.5, 0.5, 1.0, 1.0, out=(760, 760))
        a = ease_out(ramp(t, 0.0, 0.7))
        cr.save(); cr.translate(160, 160 + 30 * (1 - a)); cr.set_source_surface(K.to_surface(np.asarray(fr, np.uint8)), 0, 0); cr.paint_with_alpha(a); cr.restore()
    mono(cr, 'GREAT LAKES SHIPWRECK ATLAS', 1000, 360, 34, AMBER, t=t, start=0.3, tr=3)
    head(cr, 'No. 1', 1000, 480, 80, INK, t=t, start=0.5)
    head(cr, 'EDMUND FITZGERALD', 1000, 570, 60, INK, t=t, start=0.6)
    mono(cr, 'THE ANDERSON IS PART OF HER STORY THERE', 1000, 650, 26, MUTED, t=t, start=0.9)
    mono(cr, 'LINK BELOW', 1000, 760, 34, AMBER, t=t, start=TT('G143', 0, d * 0.6))


@reg('G144')
def g144(cr, t, d):
    bg(cr)
    head(cr, 'THE OTHER SIDE OF THAT NIGHT', 160, 300, 56, INK, t=t, start=0.2)
    mono(cr, 'WHAT HAPPENED TO THE FITZGERALD HERSELF', 162, 360, 28, AMBER, t=t, start=0.5)
    a = ramp(t, 0.8, 0.5)
    rrect(cr, 1000, 420, 760, 428, 14); cr.set_source_rgba(1, 1, 1, 0.06 * a); cr.fill()
    cr.set_dash([12, 10]); rrect(cr, 1000, 420, 760, 428, 14); cr.set_source_rgba(*INK, 0.35 * a); cr.set_line_width(2); cr.stroke(); cr.set_dash([])
    head(cr, 'GREAT LAKES FILES', 160, 900, 40, MUTED, t=t, start=0.6, fam=SEMI, tr=4)

