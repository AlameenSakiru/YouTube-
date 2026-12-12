"""Video 11: stand-ins for the files that did not arrive before publishing (12 December 2026).

The plan wanted the U.S. Coast Guard's video of the tow and some public-domain and CC BY photos. The user could not send
them in time, so each slot below draws its own picture instead. If the real file is later saved under
video-11/footage, the original graphic in video11.py / video11b.py is used again automatically.
"""
import math
import numpy as np
import cairo
from style import W, H, ease_out, ease_in_out, ramp
from video11_kit import *          # noqa: F401,F403
from video11_kit import _font, _w, _draw
import video11_kit as K
import video11 as A
import video11b as B

ORIG = dict(K.G)
TOW_TAG = "DRAWING · THE TOW, 27 TO 30 NOV 2026 · THE COAST GUARD'S VIDEO IS LINKED IN THE DESCRIPTION"


def sub(gid, have):
    """Use the drawing below for `gid` unless have() finds the real file."""
    def deco(fn):
        orig = ORIG[gid]
        def run(cr, t, d, fn=fn, orig=orig):
            if have(): return orig(cr, t, d)
            k = max(1.0, 3.0 / max(d, 0.5)); fn(cr, t * k, d * k)
        K.G[gid] = run; return fn
    return deco


has_tow = lambda: K.find_video(A.TOW) is not None
has = lambda name: (lambda: K.find_photo(name) is not None)
STILL = 'uscg-tow-still-2026-11-29'      # one frame of the Coast Guard's video, via gCaptain (public domain)
STILL_TAG = 'U.S. COAST GUARD VIDEO STILL · LAKE SUPERIOR, 29 NOV 2026 · PUBLIC DOMAIN'
has_still = lambda: K.find_photo(STILL) is not None


def still(cr, t, d, fx, fy, z0, z1, credit=None, fade_out=False, tagline=STILL_TAG):
    """The Coast Guard's own picture of the tow, framed differently for each slot. Nothing is painted onto it."""
    photo(cr, t, d, STILL, tagline, fx=fx, fy=fy, z0=z0, z1=z1)
    if credit: tag(cr, credit, t, 0.8, MUTED, W - 60, H - 80, 'right')
    if fade_out: cr.set_source_rgba(0, 0, 0, 0.6 * ramp(t, d - 1.5, 1.4)); cr.paint()


# ---------------------------------------------------------------- the tow, drawn
def tug(cr, x, y, s=1.0, a=1.0):
    """A small harbour tug, bow to the right, waterline at y."""
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-70, -18); cr.line_to(55, -18); cr.line_to(75, -10); cr.line_to(62, 10); cr.line_to(-62, 10); cr.close_path()
    cr.set_source_rgba(0.14, 0.15, 0.17, a); cr.fill_preserve(); cr.set_source_rgba(0.75, 0.75, 0.72, a); cr.set_line_width(2); cr.stroke()
    cr.rectangle(-10, -48, 40, 30); cr.set_source_rgba(0.88, 0.88, 0.85, a); cr.fill()
    cr.rectangle(-2, -42, 26, 8); cr.set_source_rgba(0.25, 0.30, 0.34, a); cr.fill()
    cr.rectangle(-30, -38, 14, 20); cr.set_source_rgba(0.15, 0.15, 0.16, a); cr.fill()
    cr.move_to(10, -48); cr.line_to(10, -70); cr.set_source_rgba(0.75, 0.75, 0.72, a); cr.set_line_width(2); cr.stroke()
    cr.restore()


def tow_scene(cr, t, d, variant='wide', fade_out=False):
    hz = 560 if variant != 'open' else 520
    g = cairo.LinearGradient(0, 0, 0, hz)
    g.add_color_stop_rgb(0, 0.34, 0.38, 0.42); g.add_color_stop_rgb(1, 0.60, 0.63, 0.65); cr.set_source(g); cr.rectangle(0, 0, W, hz); cr.fill()
    g = cairo.LinearGradient(0, hz, 0, H)
    g.add_color_stop_rgb(0, 0.40, 0.45, 0.48); g.add_color_stop_rgb(1, 0.13, 0.17, 0.20); cr.set_source(g); cr.rectangle(0, hz, W, H - hz); cr.fill()
    rng = np.random.default_rng(5)
    if variant != 'open':                                   # far shore: a low wooded line, white with snow
        cr.move_to(0, hz)
        for x in range(0, W + 30, 30): cr.line_to(x, hz - 18 - 14 * rng.random() - 10 * math.sin(x * 0.004))
        cr.line_to(W, hz); cr.close_path(); cr.set_source_rgba(0.30, 0.33, 0.35, 0.9); cr.fill()
    for k in range(70):                                     # streaks on the water
        y = hz + 10 + (H - hz) * (k / 70) ** 1.6; x = (rng.random() * W + t * 12) % W
        line(cr, x, y, x + 60 + 120 * (k / 70), y, (0.8, 0.85, 0.88), 0.06 + 0.06 * (k / 70), 2)
    drift = t * 9
    if variant in ('wide', 'again', 'last'):
        L, sx, sy, ts = (1150 if variant != 'again' else 950), 180 + drift, 690, 1.25
    elif variant == 'tug':
        L, sx, sy, ts = 1800, -900 + drift * 1.5, 860, 2.1
    elif variant == 'harbor':
        L, sx, sy, ts = 900, 120 + drift * 2, 700, 1.0
    else:
        L, sx, sy, ts = 700, 520 + drift, 600, 0.75
    a_all = 1.0 - (0.85 * ramp(t, d - 1.8, 1.6) if fade_out else 0)
    if variant == 'last':                                   # the scrap dock: heaps and a crane on the right
        for (x0, w_, h_) in [(1500, 220, 70), (1660, 260, 110), (1820, 200, 60)]:
            cr.move_to(x0, sy); cr.line_to(x0 + w_ / 2, sy - h_); cr.line_to(x0 + w_, sy); cr.close_path()
            cr.set_source_rgba(0.22, 0.20, 0.19, 0.95); cr.fill()
        cr.rectangle(1440, sy - 10, 480, 20); cr.set_source_rgba(0.18, 0.18, 0.18, 1); cr.fill()
        line(cr, 1700, sy - 110, 1700, sy - 320, (0.2, 0.2, 0.2), 1, 10); line(cr, 1700, sy - 320, 1520, sy - 270, (0.2, 0.2, 0.2), 1, 8)
    laker(cr, sx, sy, L, col=PALEHULL, a=a_all, fill=0.55, boom=True)
    bx, by = sx + L, sy - L * 0.055 * 0.8
    tx, ty = bx + 230 * ts, sy + 8 * ts
    cr.set_source_rgba(0.12, 0.12, 0.12, 0.9 * a_all); cr.set_line_width(2.5 * ts)
    cr.move_to(bx, by); cr.curve_to(bx + 70 * ts, by + 40 * ts, tx - 140 * ts, ty + 6 * ts, tx - 70 * ts, ty - 12 * ts); cr.stroke()
    tug(cr, tx, ty, ts, a_all)
    for k in range(6):                                      # wake behind the tug
        line(cr, tx - 90 * ts - k * 30 * ts, ty + 12 * ts, tx - 60 * ts - k * 30 * ts, ty + 12 * ts, (0.9, 0.92, 0.92), 0.25 * a_all, 2)
    if variant == 'harbor':                                 # breakwaters with their lights, in front
        for (x0, x1, lx) in [(0, 520, 470), (1400, W, 1450)]:
            cr.rectangle(x0, 820, x1 - x0, 40); cr.set_source_rgba(0.20, 0.21, 0.22, 1); cr.fill()
            cr.rectangle(lx, 700, 34, 120); cr.set_source_rgba(0.85, 0.30, 0.25, 1); cr.fill()
            dot(cr, lx + 17, 692, 10, AMBER, 0.9)
    snow(cr, t, 260, 0.55 if variant != 'again' else 0.35, speed=1.3)
    cr.set_source_rgba(0.85, 0.88, 0.9, 0.10); cr.paint()          # snow haze
    vignette(cr, 0.4)
    if fade_out: cr.set_source_rgba(0, 0, 0, 0.6 * ramp(t, d - 1.5, 1.4)); cr.paint()
    tag(cr, TOW_TAG, t, 0.4)


@sub('G01', has_tow)
def g01(cr, t, d):
    if has_still(): return still(cr, t, d, 0.47, 0.45, 1.0, 1.12, 'COURTESY OF AIR STATION TRAVERSE CITY')
    tow_scene(cr, t, d, 'wide')


@sub('G02', has_tow)
def g02(cr, t, d):
    if has_still(): return still(cr, t, d, 0.45, 0.30, 1.9, 2.15)
    tow_scene(cr, t, d, 'tug')


@sub('G65', has_tow)
def g65(cr, t, d):
    if has_still(): return still(cr, t, d, 0.48, 0.52, 1.55, 1.35)
    tow_scene(cr, t, d, 'again')


@sub('G98', has_tow)
def g98(cr, t, d):
    tow_scene(cr, t, d, 'harbor')
    mono(cr, 'FRI 27 NOV · LEAVING SUPERIOR, WISCONSIN', 90, 120, 30, INK, t=t, start=0.4)


@sub('G101', has_tow)
def g101(cr, t, d):
    if has_still():
        still(cr, t, d, 0.47, 0.45, 1.3, 1.05)
        mono(cr, 'LAKE SUPERIOR · ABOUT 450 MILES UNDER TOW', 90, 120, 30, INK, t=t, start=0.3); return
    tow_scene(cr, t, d, 'open')
    mono(cr, 'LAKE SUPERIOR · ABOUT 450 MILES UNDER TOW', 90, 120, 30, INK, t=t, start=0.3)


@sub('G102', has_tow)
def g102(cr, t, d):
    if has_still(): return still(cr, t, d, 0.48, 0.48, 1.05, 1.2, tagline='U.S. COAST GUARD VIDEO STILL, COURTESY OF AIR STATION TRAVERSE CITY · 29 NOV 2026 · PUBLIC DOMAIN')
    card(cr, t, d, [('eyebrow', 'U.S. COAST GUARD · AIR STATION TRAVERSE CITY', 0.0), ('title', 'FILMED FROM THE AIR', 0.1),
                    ('line', 'by a helicopter crew, 29 November', 0.3), ('note', 'their video: link in the description', 0.6)])


@sub('G139', has_tow)
def g139(cr, t, d):
    if has_still(): return still(cr, t, d, 0.47, 0.45, 1.15, 1.0, fade_out=True)
    tow_scene(cr, t, d, 'last', fade_out=True)


@sub('G110', has_tow)
def g110(cr, t, d):
    card(cr, t, d, [('eyebrow', 'THE REAL FOOTAGE OF BOTH MOVES', 0.0), ('line', 'U.S. Coast Guard · WTVG · ship watchers', 0.2),
                    ('note', 'links in the description', 0.4), ('gap', '', 0),
                    ('line', 'Some tow and dry-dock scenes here are drawings.', TT('G110', 0, 2.5) + 0.6),
                    ('note', 'Real pictures are labelled.', TT('G110', 0, 2.5) + 0.9)])


# ---------------------------------------------------------------- photos that did not arrive
@sub('G20', has('drydock-1'))
def g20(cr, t, d):
    A.drydock(cr, t, d, 3, zoom=1.0 + 0.12 * ease_in_out(t / max(d, 0.1)), labels=False)
    head(cr, 'TONY LAMANTIA', 160, 200, 54, INK, t=t, start=0.4)
    mono(cr, 'PRESIDENT AND OWNER, IRONHEAD MARINE', 162, 256, 28, AMBER, t=t, start=0.7)


@sub('G22', has('drydock-2'))
def g22(cr, t, d):
    bg(cr)
    floor = 880; y = 600; x0 = 260
    cr.rectangle(0, floor, W, 60); cr.set_source_rgba(*STEEL, 0.25); cr.fill()
    for k in range(6):
        cr.rectangle(x0 + 260 + k * 240, y + 70, 70, floor - y - 70); cr.set_source_rgba(*AMBER, 0.5); cr.fill()
    cr.move_to(x0, y - 300); cr.line_to(W + 50, y - 300); cr.line_to(W + 50, y + 70); cr.line_to(x0 + 160, y + 70)
    cr.curve_to(x0 + 60, y + 70, x0, y, x0, y - 120); cr.close_path()
    cr.set_source_rgba(*HULL, 1); cr.fill_preserve(); cr.set_source_rgba(*INK, 0.9); cr.set_line_width(3); cr.stroke()
    px, py = x0 + 60, y + 40; s = 1 + 0.03 * math.sin(t * 2)
    for k in range(4):                                       # propeller
        ang = k * math.pi / 2 + 0.3
        cr.save(); cr.translate(px, py); cr.rotate(ang); cr.scale(s, s)
        cr.move_to(0, 0); cr.curve_to(30, -20, 90, -14, 100, 0); cr.curve_to(90, 12, 30, 16, 0, 0)
        cr.set_source_rgba(0.80, 0.62, 0.30, 1); cr.fill(); cr.restore()
    dot(cr, px, py, 16, (0.6, 0.45, 0.2))
    cr.rectangle(x0 - 70, y - 110, 34, 230); cr.set_source_rgba(*STEEL, 1); cr.fill()   # rudder
    for lab, (lx, ly), (tx_, ty_), at in [('PROPELLER', (px, py + 90), (px + 180, py + 190), 0.4), ('RUDDER', (x0 - 53, y + 120), (x0 - 160, y + 230), 0.8),
                                          ('THE HULL', (x0 + 700, y + 70), (x0 + 820, y + 200), 1.2)]:
        a = ramp(t, at, 0.4); line(cr, lx, ly, tx_, ty_ - 20, AMBER, a, 2); mono(cr, lab, tx_, ty_, 30, AMBER, 'center', a_max=a)
    for wx in (x0 + 500, x0 + 980):
        cr.set_source_rgba(*INK, 0.85); cr.rectangle(wx, floor - 46, 10, 46); cr.fill(); dot(cr, wx + 5, floor - 54, 7, INK, 0.85)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@sub('G70', has('soo-locks-usace'))
def g70(cr, t, d):
    bg(cr)
    cy = H / 2 + 40
    cr.rectangle(120, cy - 140, W - 240, 280); cr.set_source_rgba(*WATER2, 0.9); cr.fill()
    for yy in (cy - 160, cy + 140):
        cr.rectangle(120, yy, W - 240, 20); cr.set_source_rgba(*STEEL, 0.8); cr.fill()
    for xx in (140, W - 160):
        line(cr, xx, cy - 140, xx, cy + 140, INK, 0.9, 6)
    f = ease_in_out(ramp(t, 0.2, max(1.2, d * 0.7)))
    L = 1500; x = -L + (240 + L) * f
    B.top_view(cr, x, cy, L, INK, 1.0, holds=7)
    a = ramp(t, max(0.8, d * 0.6), 0.4)
    for yy, sgn in ((cy - 75, -1), (cy + 75, 1)):
        line(cr, W / 2, yy, W / 2, yy + sgn * 60, AMBER, a, 3)
    mono(cr, 'A FEW FEET TO SPARE', W / 2, cy - 200, 34, AMBER, 'center', a_max=a)
    head(cr, 'BUILT TO FIT THE LOCKS', 160, 220, 60, INK, t=t, start=0.1)
    tag(cr, 'DRAWING · A LOCK SEEN FROM ABOVE · NOT TO SCALE', t, 0.4)


@sub('G79', has('michipicoten-at-anchor-2017'))
def g79(cr, t, d):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.30, 0.38, 0.46); g.add_color_stop_rgb(0.6, 0.62, 0.66, 0.70)
    g.add_color_stop_rgb(0.61, 0.32, 0.42, 0.50); g.add_color_stop_rgb(1, 0.12, 0.18, 0.23); cr.set_source(g); cr.paint()
    laker(cr, 260 + t * 10, 0.61 * H + 6, 1200, col=PALEHULL, a=1, fill=0.55, boom=True)
    cr.set_source_rgba(0, 0, 0, 0.2); cr.paint()
    mono(cr, 'MICHIPICOTEN · 2024', 160, 200, 30, AMBER, t=t, start=0.2)
    head(cr, '72 YEARS OLD,', W - 120, 170, 60, INK, 'right', t, 0.5)
    head(cr, 'STILL WORKING', W - 120, 245, 60, AMBER, 'right', t, 0.8)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@sub('G82', has('michipicoten-8032208422'))
def g82(cr, t, d):
    fr = K.reuse_image('video-03', 75, t / max(d, 0.1), 0.45, 0.4, 1.05, 1.15)
    if fr is not None: cr.set_source_surface(K.to_surface(fr), 0, 0); cr.paint()
    vignette(cr, 0.3)
    tag(cr, 'ILLUSTRATION · A LAKER ON CALM LAKE SUPERIOR · NOT THE MICHIPICOTEN', t, 0.4)


@sub('G86', has('dvids-8461010'))
def g86(cr, t, d):
    bg(cr)
    water(cr, 700, WATER2, 0.8, t)
    laker(cr, 120, 700, 1150, col=PALEHULL, a=1, fill=0.2, ang=-0.03)
    boat_x = 1560
    cr.move_to(boat_x - 130, 690); cr.line_to(boat_x + 150, 690); cr.line_to(boat_x + 120, 730); cr.line_to(boat_x - 110, 730); cr.close_path()
    cr.set_source_rgba(*AMBER, 0.9); cr.fill()
    f = ease_in_out(ramp(t, 0.5, max(1.2, d * 0.6)))
    for i in range(22):
        hx, hy = 330 + (i % 11) * 62, 600 - (i // 11) * 50
        if i >= 11:
            tx, ty = boat_x - 110 + (i - 11) * 22, 670
            hx, hy = hx + (tx - hx) * f, hy + (ty - hy) * f
        dot(cr, hx, hy - 16, 8, INK, 0.95); cr.rectangle(hx - 6, hy - 8, 12, 22); cr.set_source_rgba(*INK, 0.95); cr.fill()
    head(cr, 'HALF OF HER CREW OF 22', 160, 220, 56, INK, t=t, start=0.1)
    mono(cr, 'TAKEN OFF TO A RESCUE BOAT', 162, 280, 30, AMBER, t=t, start=0.4)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@sub('G92', has('dvids-8461009'))
def g92(cr, t, d):
    B.crack_panel(cr, 99, d, 0.0, dim=0.55)
    head(cr, 'SHE MIGHT HAVE CRACKED', W / 2, H / 2 - 10, 80, INK, 'center', t, 0.1)
    head(cr, 'ON HER OWN', W / 2, H / 2 + 90, 80, AMBER, 'center', t, 0.4)


@sub('G95', has('michipicoten-laid-up'))   # no photo of her laid up: the drawing shows the years passing
def g95(cr, t, d):
    bg(cr, (0.05, 0.06, 0.07))
    cr.rectangle(0, 720, W, 40); cr.set_source_rgba(*STEEL, 0.35); cr.fill()            # the pier
    water(cr, 760, WATER2, 0.8, t, 2)
    laker(cr, 260, 742, 1250, col=PALEHULL, a=1, fill=0.45, boom=True)
    line(cr, 1650, 720, 1650, 260, (0.3, 0.3, 0.3), 1, 14); line(cr, 1650, 270, 1350, 330, (0.3, 0.3, 0.3), 1, 10)  # a crane
    f = ease_in_out(ramp(t, 0.2, max(1.2, d * 0.8)))
    mono(cr, 'LAID UP AT FRASER SHIPYARDS', 160, 200, 30, AMBER, t=t, start=0.1)
    head(cr, '2024' if f < 0.33 else '2025' if f < 0.75 else '2026', 160, 320, 90, INK, t=t, start=0.0)
    snow(cr, t, int(60 + 200 * f), 0.5, speed=0.8)
    tag(cr, 'DRAWING · NOT TO SCALE', t, 0.4)


@sub('G120', has('lake-freighter-michipicoten-at-the-ore-dock-in-marquette'))
def g120(cr, t, d):
    fr = K.reuse_image('video-07', 11, t / max(d, 0.1), 0.5, 0.55, 1.04, 1.14)
    if fr is not None: cr.set_source_surface(K.to_surface(fr), 0, 0); cr.paint()
    vignette(cr, 0.3)
    tag(cr, 'ILLUSTRATION · A SELF-UNLOADER TAKING ON CARGO · NOT THE MICHIPICOTEN', t, 0.4)


@sub('G126', has('michipicoten-8032208422'))
def g126(cr, t, d):
    bg(cr)
    a0 = ramp(t, 0.1, 0.4)
    cr.rectangle(140, 260, 760, 460); cr.set_source_rgba(0.22, 0.28, 0.33, a0); cr.fill()
    laker(cr, 190, 540, 660, col=PALEHULL, a=a0, fill=0.5, boom=True)
    head(cr, 'MICHIPICOTEN', 520, 800, 36, INK, 'center', a_max=a0, fam=SEMI)
    im = K.load_photo('arthur-m-anderson-in-buffalo-nov-2024'); a1 = ramp(t, 0.3, 0.4)
    if im is not None:
        fr = K.kenburns(im, 0.5, 0.5, 0.5, 1.05, 1.05, out=(760, 460))
        cr.save(); cr.translate(1020, 260); cr.set_source_surface(K.to_surface(np.asarray(fr, np.uint8)), 0, 0); cr.paint_with_alpha(a1); cr.restore()
    head(cr, 'ARTHUR M. ANDERSON', 1400, 800, 36, INK, 'center', a_max=a1, fam=SEMI)
    grow(cr, 900, 490, 1020, 490, t, 0.8, 0.6, RED, 1, 6)
    head(cr, 'ONE MORE LINE IN THE REPORT', W / 2, 170, 44, AMBER, 'center', t, 0.2, fam=SEMI)
    tag(cr, 'DRAWING (LEFT) · REAL PHOTO (RIGHT): WSROWER, CC0', t, 0.4)
