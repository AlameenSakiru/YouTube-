"""Graphics for video 12: the City of Bangor (1926-27) and the Senator (1929). Every shot is described in
video-12/shot-plan.txt as a small spec ("type; key=value; ..."); this module reads the timed plan and draws each one with
the kit in video12_kit.py (the look: THE MORGUE, a newspaper clippings library)."""
import math, os, json
import numpy as np
import cairo
from PIL import Image
from style import W, H, ease_out, ease_in_out, ramp
from maps import View
import video12_kit as K
from video12_kit import (clouds, fog_drift, sea, godrays, particles, ship_lights, smoke, compass, paper_bg, headline, typed, txt, tag, stamp, photo, clipping, card, quote, wire, chart, place,
                         cross, route, steamer, car, snow, waves, fog_layers, rocks, trees, pencil_line, pencil_box, rule,
                         vignette, fade, PAPER, DESK, INK, GREY, RED, LAKE, LAKE_D, LAND, NIGHT, FOG, SNOW, HEAD, BODY, TYPE)
from video11_kit import dot, line, polyline, rrect, wrap, _font, _w

G = K.G


def spec(desc):
    parts = [p.strip() for p in desc.split(';')]
    kind = parts[0]; kv = {}
    for p in parts[1:]:
        if '=' in p:
            k, v = p.split('=', 1); kv[k.strip()] = v.strip()
    return kind, kv


def zpair(s, default=(1.0, 1.12)):
    if not s: return default
    a, b = s.split('>'); return float(a), float(b)


# ---------------------------------------------------------------- places and routes
P = {
    'Detroit': (42.33, -83.05), 'Duluth': (46.78, -92.10), 'Soo': (46.50, -84.35), 'Keweenaw Point': (47.40, -87.71),
    'Copper Harbor': (47.468, -87.888), 'Eagle Harbor': (47.459, -88.159), 'Calumet': (47.247, -88.454),
    'Point Isabelle': (47.346, -87.94), 'Gay': (47.225, -88.164), 'Bismarck': (46.81, -100.78),
    'Neebish Island': (46.27, -84.15), 'Milwaukee': (43.04, -87.90), 'Port Washington': (43.39, -87.87),
    'Kenosha': (42.58, -87.82), 'Racine': (42.73, -87.78), 'Sheboygan': (43.75, -87.71), 'Manitowoc': (44.09, -87.66),
}
LABEL = {'Soo': 'Sault Ste. Marie'}
ALIGN = {'Keweenaw Point': 'left', 'Copper Harbor': 'right', 'Eagle Harbor': 'right', 'Calumet': 'right', 'Gay': 'right',
         'Point Isabelle': 'left', 'Milwaukee': 'right', 'Port Washington': 'right', 'Kenosha': 'right', 'Racine': 'right',
         'Sheboygan': 'right', 'Manitowoc': 'right', 'Duluth': 'left', 'Detroit': 'left', 'Soo': 'left', 'Bismarck': 'left'}
BANGOR, MAYTHAM, COLLIDE = (47.456, -87.746), (47.34, -87.96), (43.45, -87.46)
VIEWS = {
    'lakes': View(45.2, -85.6, 150), 'west': View(46.0, -90.0, 100), 'superior': View(47.4, -87.4, 255),
    'keweenaw': View(47.33, -88.02, 1700), 'keweenaw-tip': View(47.42, -87.88, 4000), 'soo': View(46.37, -84.25, 2100),
    'michigan': View(43.45, -87.55, 500),
}
RES = {'keweenaw': 'f', 'keweenaw-tip': 'f', 'soo': 'f', 'michigan': 'f', 'superior': 'h'}
DD = [(42.33, -83.05), (42.45, -82.75), (42.99, -82.42), (43.7, -82.3), (44.6, -82.5), (45.5, -83.3), (45.95, -83.85),
      (46.12, -84.02), (46.30, -84.13), (46.50, -84.35), (46.62, -84.62), (46.80, -85.1), (47.10, -86.1), (47.55, -87.35),
      (47.62, -88.0), (47.35, -89.6), (47.0, -91.0), (46.78, -92.10)]
ROUTES = {
    'detroit-duluth': (DD, None), 'soo-duluth': (DD[9:], None),
    'rail-home': ([(47.247, -88.454), (46.1, -87.2), (44.6, -84.9), (42.33, -83.05)], [16, 12]),
    'maytham-help': ([MAYTHAM, (47.29, -88.05), (47.225, -88.164)], [4, 10]),
    'coastguard': ([(47.459, -88.159), (47.50, -88.02), (47.495, -87.86), (47.46, -87.66), (47.37, -87.68), (47.345, -87.92),
                    (47.38, -87.66), (47.47, -87.71), (47.485, -87.86), (47.468, -87.888)], [14, 10]),
    'copper-bangor': ([(47.468, -87.888), (47.488, -87.82), BANGOR], [14, 10]),
    'ice-road': ([BANGOR, (47.462, -87.79), (47.47, -87.84), (47.468, -87.888)], None),
    'senator-out': ([(43.035, -87.87), (43.20, -87.70), COLLIDE], None),
}


def map_shot(cr, t, d, kv):
    view = kv.get('view', 'lakes'); v = VIEWS[view]
    chart(cr, v, RES.get(view, 'h'), lake_labels=view in ('lakes', 'west', 'superior', 'michigan'), river=view in ('soo',))
    marks = [m for m in kv.get('marks', '').split('/') if m]
    if kv.get('shoreice'):
        a = fade(t, 0.4, 1.0)
        for seg in ([(47.40, -87.71), (47.46, -87.75), (47.47, -87.9), (47.46, -88.1), (47.40, -88.3), (47.32, -88.45), (47.22, -88.55)],
                    [(47.40, -87.71), (47.36, -87.85), (47.30, -87.98), (47.20, -88.2)]):
            polyline(cr, [v.xy(*q) for q in seg], SNOW, 0.9 * a, 16, None, ease_out(ramp(t, 0.4, 1.4)))
        typed(cr, 'ICE ALONG THE SHORE', *v.xy(47.62, -87.6), 26, INK, 'center', t, 0.8)
        typed(cr, 'OPEN, STORMY LAKE', *v.xy(47.9, -86.0), 26, LAKE_D, 'center', t, 1.2)
    if kv.get('forest'):
        a = fade(t, 0.3)
        txt(cr, 'FOREST', *v.xy(47.38, -87.95), HEAD, 40, (0.2, 0.3, 0.22), 0.6 * a, 'center', italic=True, tr=10)
        typed(cr, 'NO ROAD', *v.xy(47.43, -87.80), 28, RED, 'center', t, 0.6)
    if kv.get('ice'):
        x, y = v.xy(*P['Soo'])
        pencil_box(cr, x - 70, y - 50, x + 110, y + 150, ramp(t, 0.5, 0.9))
        for k2, ln in enumerate(['ICE TRAPS 40 SHIPS IN THE ST. MARYS RIVER', 'ASSOCIATED PRESS, 3 DECEMBER 1926']):
            typed(cr, ln, x - 120, y + 230 + k2 * 40, 30 if k2 == 0 else 24, RED if k2 == 0 else GREY, 'right', t, 1.0)
    rk = kv.get('route')
    if rk:
        pts, dash = ROUTES[rk]
        st = 0.2 if not kv.get('step') else 0.1
        route(cr, v, pts, t, st, max(1.0, d * 0.65), RED, 7 if view in ('lakes', 'west', 'superior') else 6, dash)
        if rk == 'rail-home':
            typed(cr, 'BY RAIL (ROUTE NOT SHOWN)', *v.xy(45.1, -86.6), 28, RED, 'center', t, 1.0)
        if rk == 'maytham-help':
            typed(cr, 'ON FOOT, THEN BY LAUNCH', *v.xy(47.26, -87.96), 24, RED, 'left', t, 0.9)
            if kv.get('step'):
                route(cr, v, [(47.225, -88.164), (47.459, -88.159)], t, d * 0.55, 0.8, RED, 4, [3, 9], 0.8, 16)
                typed(cr, 'WORD SENT TO THE COAST GUARD', *v.xy(47.30, -88.55), 24, RED, 'center', t, d * 0.7)
        if rk == 'ice-road' or kv.get('miles'):
            typed(cr, 'ABOUT %s MILES ACROSS THE ICE' % kv.get('miles', '8'), *v.xy(47.50, -87.82), 30, RED, 'center', t, 1.0)
    if kv.get('ship'):
        f = float(kv['ship']); pts = ROUTES['detroit-duluth'][0]
        k = min(len(pts) - 1, int(f * (len(pts) - 1))); x, y = v.xy(*pts[k])
        if fade(t, 0.8) > 0: K.steamer(cr, x - 30, y + 8, 60, INK, fade(t, 0.8), masts=False)
    for wname in [w for w in kv.get('wrecks', '').split('/') if w]:
        la, lo = BANGOR if wname == 'bangor' else MAYTHAM
        x, y = v.xy(la, lo); a = fade(t, 0.4)
        cross(cr, x, y, 14, RED, a)
        nm = 'CITY OF BANGOR' if wname == 'bangor' else 'THOMAS MAYTHAM'
        typed(cr, nm, x + (24 if wname == 'bangor' else -24), y - 22, 26, RED, 'left' if wname == 'bangor' else 'right', t, 0.5)
    if kv.get('collision'):
        x, y = v.xy(*COLLIDE); cross(cr, x, y, 16, RED, fade(t, 0.5))
        typed(cr, 'SENATOR', x + 26, y - 20, 28, RED, 'left', t, 0.7)
        typed(cr, 'ABOUT 20 MILES OFF PORT WASHINGTON', x + 26, y + 18, 22, RED, 'left', t, 0.9)
    if kv.get('sanctuary'):
        a = fade(t, 0.6)
        x, y = v.xy(43.95, -87.35)
        for k, ln in enumerate(['WISCONSIN SHIPWRECK COAST', 'NATIONAL MARINE SANCTUARY', '(DESIGNATED 2021 · BOUNDARY NOT SHOWN)']):
            typed(cr, ln, x, y + k * 36, 28 if k < 2 else 20, INK if k < 2 else GREY, 'left', a_max=a)
    if kv.get('preserve'):
        x, y = v.xy(47.50, -87.80)
        typed(cr, 'KEWEENAW UNDERWATER PRESERVE', x, y, 28, INK, 'center', t, 0.6)
    if kv.get('pin'):
        la, lo = P[kv['pin']]; x, y = v.xy(la, lo)
        pencil_box(cr, x - 30, y - 30, x + 30, y + 30, ramp(t, 0.6, 0.8))
        if kv.get('note'):
            for k, ln in enumerate(wrap(cr, kv['note'], TYPE, 30, 900, bold=True)):
                typed(cr, ln, 180, 220 + k * 44, 30, RED, 'left', t, 1.0)
    for i, m in enumerate(marks):
        la, lo = P[m]
        place(cr, v, la, lo, LABEL.get(m, m), t, 0.25 + 0.18 * i, INK, 8, 32 if view in ('keweenaw', 'keweenaw-tip', 'soo') else 30, ALIGN.get(m, 'left'))
    if kv.get('rail'):
        x, y = v.xy(*P['Calumet']); typed(cr, 'RAILROAD', x - 20, y + 50, 26, RED, 'right', t, 0.8)
    tag(cr, 'DRAWN MAP · POSITIONS APPROXIMATE' if (kv.get('wrecks') or kv.get('collision')) else 'DRAWN MAP', t, 0.3)


# ---------------------------------------------------------------- drawn scenes
def sky(cr, top, bottom):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bottom)
    cr.set_source(g); cr.paint()


def scene_storm(cr, t, d, kv, dawn=False, ashore=False):
    """A blizzard on Lake Superior: the ship driven toward a rocky, wooded shore. Night, or grey dawn."""
    sky(cr, (0.05, 0.06, 0.075) if not dawn else (0.34, 0.36, 0.38), (0.13, 0.15, 0.17) if not dawn else (0.56, 0.58, 0.59))
    horizon = H * 0.60
    sea = (0.06, 0.075, 0.09) if not dawn else (0.26, 0.29, 0.31)
    cr.set_source_rgba(*sea, 1); cr.rectangle(0, horizon, W, H - horizon); cr.fill()
    lite = (0.78, 0.80, 0.82) if not dawn else (0.12, 0.12, 0.12)
    shore_fill = (0.02, 0.025, 0.03) if not dawn else (0.16, 0.17, 0.17)
    ground = rocks(cr, W * 0.58, H * 0.74, W * 0.44, lite, 1, shore_fill, rise=230)
    trees(cr, W * 0.66, W + 40, 0, 34, 170, shore_fill, 1, 4, snowy=True, ground=ground)
    x = W * 0.12 + (0 if dawn else t * 10); y = horizon + 60 + (0 if dawn else 8 * math.sin(t * 1.3))
    ang = (math.sin(t * 1.6) * 0.035 - 0.02) if not dawn else 0.06
    if ashore or dawn:
        f = ease_in_out(ramp(t, 0.2, max(1.0, d * 0.8))) if ashore else 1.0
        x = W * (0.10 + 0.20 * f); y = horizon + 60 - 26 * f; ang = -0.02 + 0.09 * f + (math.sin(t * 1.6) * 0.02 * (1 - f))
    steamer(cr, x, y, 800, lite, 1, ang, fill=(0.035, 0.045, 0.055) if not dawn else (0.30, 0.31, 0.32), draft=0.15)
    for k in range(5):                                            # smoke torn off by the wind
        ph = ((t * 0.8 + k * 0.2) % 1.0)
        dot(cr, x + 70 + ph * 260, y - 230 + ph * 30 - k * 4, 18 + ph * 30, (0.5, 0.52, 0.55) if not dawn else (0.2, 0.2, 0.2), 0.25 * (1 - ph))
    waves(cr, horizon + 70, t, lite, 0.40 if not dawn else 0.3, 12, 8, 36, 1.8 if not dawn else 0.8, 2.0)
    for k in range(60 if not dawn else 0):                       # wind-driven streaks of snow
        rng = np.random.default_rng(k); u, v_ = rng.random(2)
        sx = (u * W + t * 900) % (W + 200) - 100; sy = (v_ * H + t * 300) % H
        line(cr, sx, sy, sx - 60, sy - 20, (0.9, 0.92, 0.95), 0.25, 1.5)
    snow(cr, t, 320 if not dawn else 140, 0.8, wind=260 if not dawn else 60)
    if kv.get('stamp'): typed(cr, kv['stamp'], 90, 140, 34, (0.95, 0.93, 0.88), 'left', t, 0.4)
    tag(cr, kv.get('tag', 'ILLUSTRATION'), t, 0.3)


def diagram_bg(cr):
    paper_bg(cr)


def waterline(cr, y, t, a=0.8):
    cr.set_source_rgba(*LAKE, 0.85); cr.rectangle(0, y, W, H - y); cr.fill()
    waves(cr, y, t, LAKE_D, a, 4, 4, 22, 0.8)


def scene_riding_high(cr, t, d, kv):
    diagram_bg(cr); y = H * 0.62; waterline(cr, y, t)
    above, below = steamer(cr, W * 0.12, y, 1500, INK, 1, 0, draft=0.1)
    typed(cr, 'CARS ARE LIGHT FOR THEIR SIZE: THE HULL SITS HIGH', W * 0.12, y + 150, 30, INK, 'left', t, 0.5)
    if kv.get('step'):
        for k in range(5):
            yy = y - 40 - k * 42; x0 = W * 0.02 + (t * 120 + k * 90) % 160
            polyline(cr, [(x0, yy), (x0 + 220, yy)], RED, fade(t, 0.3 + k * 0.1), 6, None, 1, 22)
        typed(cr, 'WIND', 80, y - 260, 40, RED, 'left', t, 0.4)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_hulls(cr, t, d, kv):
    """Two freighters side by side: one loaded with ore (deep), one with cars (high). The water is drawn over the hulls."""
    diagram_bg(cr)
    yy = H * 0.52
    for k, (lab, dr, x0) in enumerate((('LOADED WITH ORE OR GRAIN', 0.95, 90), ('LOADED WITH CARS', 0.05, 1010))):
        a = fade(t, 0.2 + k * 0.9)
        steamer(cr, x0, yy, 800, INK, a, 0, draft=dr, masts=False)
        cr.set_source_rgba(*LAKE, 0.78 * a); cr.rectangle(x0 - 40, yy, 880, 240); cr.fill()
        line(cr, x0 - 40, yy, x0 + 840, yy, LAKE_D, a, 3)
        typed(cr, lab, x0 + 400, yy + 320, 34, RED if k else INK, 'center', a_max=a)
        typed(cr, 'SITS DEEP' if k == 0 else 'RIDES HIGH', x0 + 400, yy + 370, 30, RED if k else INK, 'center', a_max=a)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_driven_ashore(cr, t, d, kv):
    scene_storm(cr, t, d, kv, ashore=True)


def scene_deck_cars(cr, t, d, kv):
    sky(cr, (0.10, 0.11, 0.13), (0.18, 0.20, 0.22)); horizon = H * 0.62
    cr.set_source_rgba(0.08, 0.09, 0.10, 1); cr.rectangle(0, horizon, W, H); cr.fill()
    col = (0.82, 0.84, 0.86)
    above, below = steamer(cr, W * 0.08, horizon + 30, 1100, col, 1, -0.05, fill=(0.05, 0.06, 0.07), draft=0.15)
    for k in range(6):
        ph = ramp(t, 0.4 + k * 0.35, 1.2)
        x = W * 0.30 + k * 120 + ph * 40; y = horizon - 60 + ph * ph * 200
        car(cr, x, y, 90, col, 1 - ph * 0.6, ph * 1.2, fill=(0.06, 0.06, 0.07))
    waves(cr, horizon + 60, t, col, 0.35, 10, 6, 34)
    snow(cr, t, 200, 0.7, wind=150)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_shore_ice(cr, t, d, kv):
    sky(cr, (0.55, 0.57, 0.60), (0.80, 0.81, 0.82)); y = H * 0.55
    cr.set_source_rgba(0.88, 0.90, 0.92, 1); cr.rectangle(0, y, W, H); cr.fill()
    trees(cr, 0, W * 0.5, y + 10, 26, 160, (0.16, 0.18, 0.17), 1, 6, snowy=True)
    for k in range(5):
        x = W * 0.45 + k * 210; yy = y + 160 + (k % 2) * 60
        car(cr, x, yy, 150, INK, 0.85, 0.08 * (k - 2), fill=(0.25, 0.25, 0.26))
        cr.set_source_rgba(0.93, 0.95, 0.97, 0.55); cr.rectangle(x - 20, yy - 40, 200, 50); cr.fill()
    snow(cr, t, 90, 0.5, wind=40)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_lifeboats(cr, t, d, kv):
    sky(cr, (0.30, 0.32, 0.35), (0.48, 0.50, 0.52)); horizon = H * 0.50
    cr.set_source_rgba(0.22, 0.25, 0.27, 1); cr.rectangle(0, horizon, W, H); cr.fill()
    ground = rocks(cr, W * 0.55, H * 0.78, W * 0.50, (0.1, 0.1, 0.1), 1, (0.30, 0.30, 0.30), rise=200)
    trees(cr, W * 0.62, W + 30, 0, 26, 170, (0.10, 0.12, 0.11), 1, 8, snowy=True, ground=ground)
    steamer(cr, W * 0.05, horizon + 40, 640, (0.1, 0.1, 0.1), 1, 0.06, fill=(0.35, 0.36, 0.37), draft=0.15)
    for k in range(2):
        f = ramp(t, 0.3 + k * 0.6, d * 0.8)
        x = W * 0.30 + f * W * 0.25 + k * 60; y = horizon + 110 + k * 60 + f * 70
        cr.move_to(x, y); cr.line_to(x + 90, y); cr.line_to(x + 75, y + 22); cr.line_to(x + 12, y + 22); cr.close_path()
        cr.set_source_rgba(0.08, 0.08, 0.08, 1); cr.fill()
    waves(cr, horizon + 40, t, (0.1, 0.1, 0.1), 0.35, 6, 6, 40)
    snow(cr, t, 150, 0.7, wind=90)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_forest(cr, t, d, kv):
    sky(cr, (0.45, 0.47, 0.50), (0.78, 0.79, 0.80))
    cr.set_source_rgba(0.90, 0.91, 0.92, 1); cr.rectangle(0, H * 0.72, W, H); cr.fill()
    for layer, (y, h, a, n) in enumerate([(H * 0.62, 140, 0.35, 50), (H * 0.70, 220, 0.6, 30), (H * 0.86, 360, 0.95, 16)]):
        trees(cr, -100 + t * 6 * (layer + 1), W + 100, y, n, h, (0.10, 0.12, 0.11), a, 10 + layer, snowy=True)
    snow(cr, t, 220, 0.8, wind=60)
    tag(cr, kv.get('tag'), t, 0.3)


def hull_cut(cr, x, y, L, t, cars=True, bulk=0, water=0.0, deck_cars=True, elevator=False):
    """A cutaway of a car carrier: the hold as a long box under the deck, cars in rows."""
    hh = 300; cr.save(); cr.translate(x, y)
    cr.move_to(0, 0); cr.line_to(L, 0); cr.line_to(L + 60, -30); cr.line_to(L + 40, hh); cr.line_to(30, hh); cr.line_to(0, hh * 0.4); cr.close_path()
    cr.set_source_rgba(0.98, 0.97, 0.93, 1); cr.fill_preserve(); cr.set_source_rgba(*INK, 1); cr.set_line_width(4); cr.stroke()
    eng = L * 0.16
    if water:
        cr.rectangle(4, hh * (1 - water), eng - 4, hh * water - 4); cr.set_source_rgba(*LAKE_D, 0.8); cr.fill()
        typed(cr, 'FLOODED', eng / 2, hh * 0.55, 26, (0.98, 0.98, 0.98), 'center')
    else:
        typed(cr, 'ENGINE', eng / 2, hh * 0.55, 24, GREY, 'center')
    if bulk:
        cr.rectangle(eng - 6, -4, 14, hh + 4); cr.set_source_rgba(*RED, bulk); cr.fill()
    else:
        line(cr, eng, 0, eng, hh, INK, 1, 3)
    if cars:
        for row in range(2):
            for k in range(int((L - eng - 80) / 120)):
                car(cr, eng + 40 + k * 120, hh * (0.45 + 0.45 * row), 100, INK, 1, fill=(0.30, 0.30, 0.31))
        line(cr, eng, hh * 0.5, L + 20, hh * 0.5, INK, 0.6, 2)
    if deck_cars:
        for k in range(int((L - eng - 200) / 140)):
            car(cr, eng + 120 + k * 140, -4, 105, INK, 1, fill=(0.30, 0.30, 0.31))
    if elevator:
        ex = L * 0.55; line(cr, ex, -20, ex, hh, RED, 0.8, 3); line(cr, ex + 110, -20, ex + 110, hh, RED, 0.8, 3)
        yy = hh * 0.5 - 40 + (hh * 0.4) * (0.5 + 0.5 * math.sin(t * 1.2))
        car(cr, ex + 6, yy, 98, RED, 1, fill=RED)
        typed(cr, 'CARGO ELEVATOR', ex + 55, -50, 26, RED, 'center')
    cr.restore()


def scene_bangor_cutaway(cr, t, d, kv):
    diagram_bg(cr); hull_cut(cr, 150, H * 0.42, 1500, t)
    typed(cr, 'CARS ON DECK', 450, H * 0.42 - 120, 28, RED, 'left', t, 0.6)
    typed(cr, 'CARS IN THE HOLD', 450, H * 0.42 + 360, 28, RED, 'left', t, 1.0)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_bulkhead(cr, t, d, kv):
    diagram_bg(cr); step = int(kv.get('step', 0))
    hull_cut(cr, 150, H * 0.40, 1500, t, cars=step >= 2 or step == 0, bulk=fade(t, 0.3) if step >= 1 else 0,
             water=0.75 if step >= 1 else 0.0, deck_cars=False)
    if step >= 1: typed(cr, 'WATERTIGHT BULKHEAD', 390, H * 0.40 - 50, 30, RED, 'left', t, 0.4)
    if step >= 2: typed(cr, 'THE MAIN HOLD STAYED DRY (MINING GAZETTE)', 430, H * 0.40 + 380, 30, INK, 'left', t, 0.6)
    if step == 0: typed(cr, 'INSIDE THE HULL', 150, 200, 34, INK, 'left', t, 0.3)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_ice(cr, t, d, kv, breaks=False):
    """Shore ice spreading out around the stranded ship (or, when breaks, waves cracking it open)."""
    sky(cr, (0.62, 0.64, 0.67), (0.84, 0.85, 0.86)); y = H * 0.58
    cr.set_source_rgba(*LAKE_D, 1); cr.rectangle(0, y, W, H); cr.fill()
    trees(cr, W * 0.72, W + 30, y + 4, 20, 150, (0.14, 0.15, 0.15), 1, 9, snowy=True)
    steamer(cr, W * 0.18, y + 30, 900, INK, 1, 0.02, fill=(0.30, 0.31, 0.32), draft=0.2)
    f = ramp(t, 0.2, max(1.0, d * 0.8)) if not breaks else 1.0
    ice_w = W * (0.30 + 0.70 * ease_in_out(f))
    cr.set_source_rgba(0.93, 0.95, 0.97, 0.97); cr.rectangle(W - ice_w, y + 22, ice_w, H); cr.fill()
    line(cr, W - ice_w, y + 22, W, y + 22, (0.75, 0.78, 0.82), 1, 2)
    if breaks:
        rng = np.random.default_rng(5)
        for k in range(9):
            x0 = W * 0.20 + k * 90 + rng.uniform(-20, 20); pts = [(x0, y + 30)]
            for j in range(5): pts.append((pts[-1][0] + rng.uniform(-60, 60), pts[-1][1] + rng.uniform(40, 80)))
            pr = ramp(t, 0.3 + k * 0.12, 0.6)
            polyline(cr, pts, (0.25, 0.32, 0.36), 0.9, 6, None, pr)
            polyline(cr, pts, (0.12, 0.18, 0.21), 0.9, 2, None, pr)
        waves(cr, y + 26, t, (0.35, 0.42, 0.46), 0.6, 6, 2, 16)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_senator_cutaway(cr, t, d, kv):
    diagram_bg(cr); hull_cut(cr, 150, H * 0.42, 1500, t, deck_cars=True, elevator=True)
    typed(cr, 'REBUILT FOR THE CAR TRADE, SUMMER 1929', 150, 190, 34, INK, 'left', t, 0.3)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_fog(cr, t, d, kv, ship=None, tug=False):
    sky(cr, (0.66, 0.68, 0.68), (0.80, 0.81, 0.81)); y = H * 0.60
    cr.set_source_rgba(0.55, 0.58, 0.59, 1); cr.rectangle(0, y, W, H); cr.fill()
    waves(cr, y + 20, t, (0.40, 0.43, 0.44), 0.4, 3, 6, 30, 0.5)
    if ship == 'loom':
        a = 0.15 + 0.55 * ramp(t, 0.2, d * 0.8)
        steamer(cr, W * 0.25 - 200 * (1 - ramp(t, 0, d)), y + 20, 1200, (0.25, 0.27, 0.28), a, 0, fill=(0.40, 0.42, 0.43), draft=0.8)
    elif ship == 'far':
        steamer(cr, W * 0.55, y + 8, 420, (0.30, 0.32, 0.33), 0.35, 0, fill=(0.50, 0.52, 0.53), draft=0.2)
    if tug:
        x = W * 0.28 + t * 30; k = 2.2
        cr.move_to(x, y + 40 * k); cr.line_to(x + 170 * k, y + 40 * k); cr.line_to(x + 150 * k, y + 70 * k); cr.line_to(x + 10 * k, y + 70 * k); cr.close_path()
        cr.set_source_rgba(0.20, 0.21, 0.22, 0.85); cr.fill()
        cr.rectangle(x + 50 * k, y + 8 * k, 60 * k, 32 * k); cr.fill(); cr.rectangle(x + 72 * k, y - 16 * k, 14 * k, 26 * k); cr.fill()
    fog_layers(cr, t, 1.0, (0.86, 0.87, 0.87))
    tag(cr, kv.get('tag'), t, 0.3)


def scene_fog200(cr, t, d, kv):
    paper_bg(cr, (0.80, 0.81, 0.80))
    cx, cy = W / 2, H / 2 + 50; ft = 1.75                    # pixels per foot
    a = fade(t, 0.2)
    cr.save(); cr.translate(cx, cy)
    cr.move_to(-200 * ft, -20); cr.line_to(180 * ft, -20); cr.line_to(200 * ft, 0); cr.line_to(180 * ft, 20); cr.line_to(-200 * ft, 20); cr.close_path()
    cr.set_source_rgba(*INK, a); cr.fill()
    cr.restore()
    r = 200 * ft * ease_out(ramp(t, 0.6, 1.0))
    if r > 0:
        g = cairo.RadialGradient(cx, cy, r * 0.8, cx, cy, r * 1.25)
        g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0.86, 0.87, 0.87, 1)
        cr.set_source(g); cr.paint()
        cr.set_source_rgba(*RED, 0.9); cr.set_line_width(4); cr.set_dash([14, 10]); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.stroke(); cr.set_dash([])
    typed(cr, 'THE SENATOR: ABOUT 400 FEET LONG', cx, cy - 60, 30, INK, 'center', t, 0.4)
    typed(cr, 'HOW FAR YOU COULD SEE: ABOUT 200 FEET', cx, 120, 34, RED, 'center', t, 1.2)
    typed(cr, 'AS THE FEDERAL INSPECTORS PUT IT', cx, 165, 24, GREY, 'center', t, 1.4)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_whistles(cr, t, d, kv):
    scene_fog(cr, t, d, {'tag': kv.get('tag')}, ship='far')
    for k, (x, lab) in enumerate(((W * 0.30, 'SENATOR: ONE WHISTLE'), (W * 0.70, 'MARQUETTE: ONE WHISTLE'))):
        a = fade(t, 0.4 + k * 1.2)
        for r in (40, 70, 100):
            cr.new_sub_path(); cr.set_source_rgba(*RED, a * (1 - r / 130)); cr.set_line_width(4); cr.arc(x, H * 0.38, r, -0.7, 0.7); cr.stroke()
        typed(cr, lab, x, H * 0.38 + 160, 30, INK, 'center', a_max=a)


def scene_collision(cr, t, d, kv):
    """Top view, north up. The Senator heads east (bow right), so her port side is the top edge. The Marquette, heading
    south, comes down from the north and strikes that side behind the middle of the ship, as the 1929 testimony says."""
    paper_bg(cr, (0.82, 0.83, 0.82))
    def top_ship(cx, cy, L, ang, col):
        cr.save(); cr.translate(cx, cy); cr.rotate(ang)
        cr.move_to(-L / 2, -26); cr.line_to(L / 2 - 50, -26); cr.line_to(L / 2, 0); cr.line_to(L / 2 - 50, 26); cr.line_to(-L / 2, 26); cr.close_path()
        cr.set_source_rgba(*col, 1); cr.fill(); cr.restore()
    sx, sy = W * 0.50, H * 0.60
    top_ship(sx, sy, 760, 0, INK)
    typed(cr, 'SENATOR', sx, sy + 80, 30, INK, 'center')
    typed(cr, 'BOW', sx + 400, sy + 8, 22, GREY, 'left')
    typed(cr, 'PORT SIDE', sx - 300, sy - 44, 22, GREY, 'center', t, 0.3)
    f = ease_in_out(ramp(t, 0.3, max(1.0, d * 0.5)))
    hx, hy = sx - 110, sy - 26; ang = 1.45; L = 640
    back = L / 2 + (1 - f) * 320
    top_ship(hx - math.cos(ang) * back, hy - math.sin(ang) * back, L, ang, (0.35, 0.36, 0.37))
    typed(cr, 'MARQUETTE', hx + 60, hy - 260, 28, INK, 'left', t, 0.4)
    typed(cr, 'HEADING SOUTH', hx + 60, hy - 222, 22, GREY, 'left', t, 0.5)
    if f >= 1:
        pencil_box(cr, hx - 40, hy - 30, hx + 40, hy + 30, ramp(t, d * 0.55, 0.6))
        typed(cr, 'HIT ON THE PORT SIDE, BEHIND THE MIDDLE OF THE SHIP', W / 2, H * 0.88, 30, RED, 'center', t, d * 0.6)
    compass(cr, W - 150, 170)
    tag(cr, kv.get('tag'), t, 0.3)


def lakebed(cr, t, depth_label=True, ship=True, sand_cars=False, hold=False, detail=False, rov=False, laser=False):
    """The Senator on the bottom, upright, in a section view: surface at the top, the lake floor below."""
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.30, 0.40, 0.44); g.add_color_stop_rgb(1, 0.03, 0.05, 0.07)
    cr.set_source(g); cr.paint()
    floor = H * 0.80
    cr.set_source_rgba(0.16, 0.14, 0.11, 1); cr.rectangle(0, floor, W, H); cr.fill()
    line(cr, 0, 70, W, 70, (0.85, 0.9, 0.92), 0.6, 2)
    txt(cr, 'SURFACE', 60, 58, TYPE, 22, (0.85, 0.9, 0.92), 0.7, bold=True)
    col = (0.62, 0.68, 0.70)
    if ship:
        above, below = steamer(cr, W * 0.20, floor - 60, 1200, col, 1, 0, fill=(0.10, 0.13, 0.15), draft=0.5)
        if hold:
            cr.rectangle(W * 0.20 + 300, floor - 120, 760, 80); cr.set_source_rgba(0.05, 0.07, 0.08, 1); cr.fill()
            for k in range(7): car(cr, W * 0.20 + 320 + k * 105, floor - 48, 88, col, 1, fill=(0.18, 0.2, 0.21))
            typed(cr, 'CARS STILL CHAINED IN THE HOLD', W * 0.20 + 300, floor - 190, 28, (0.95, 0.6, 0.55), 'left', t, 0.5)
        if detail:
            typed(cr, 'PILOT HOUSE: INTACT', W * 0.20 + 1050, floor - 330, 26, (0.95, 0.6, 0.55), 'center', t, 0.5)
            typed(cr, 'ENGINE SPACES: INTACT', W * 0.20 + 100, floor - 330, 26, (0.95, 0.6, 0.55), 'center', t, 1.0)
    if sand_cars:
        for k in range(4): car(cr, W * 0.06 + k * 70, floor + 10 + (k % 2) * 6, 80, col, 1, 0.15 * (k - 1.5), fill=(0.18, 0.2, 0.21))
        typed(cr, 'DECK CARS SLID OFF ONTO THE SAND', W * 0.04, floor + 120, 26, (0.95, 0.6, 0.55), 'left', t, 0.5)
    if depth_label:
        line(cr, W - 120, 70, W - 120, floor, (0.85, 0.9, 0.92), 0.7, 2)
        for k in range(5):
            yy = 70 + (floor - 70) * k / 4; line(cr, W - 135, yy, W - 105, yy, (0.85, 0.9, 0.92), 0.7, 2)
            txt(cr, '%d FT' % (k * 100 + (15 if k == 4 else 0)) if k < 4 else 'ABOUT 415-450 FT', W - 150, yy + 8, TYPE, 20, (0.85, 0.9, 0.92), 0.8, 'right', bold=True)
    if rov:
        f = ease_in_out(ramp(t, 0.2, 4.0)); x, y = W * 0.62, 140 + f * (floor - 520)
        line(cr, x, 70, x, y, (0.8, 0.8, 0.8), 0.6, 1.5)
        cr.rectangle(x - 50, y, 100, 60); cr.set_source_rgba(0.85, 0.75, 0.25, 1); cr.fill()
        g2 = cairo.RadialGradient(x, y + 60, 10, x, y + 260, 260)
        g2.add_color_stop_rgba(0, 1, 1, 0.9, 0.35); g2.add_color_stop_rgba(1, 1, 1, 0.9, 0); cr.set_source(g2); cr.paint()
    if laser:
        x = W * 0.20 + (t * 160) % 1300; y = H * 0.30
        cr.rectangle(x - 60, y - 25, 120, 50); cr.set_source_rgba(0.85, 0.75, 0.25, 1); cr.fill()
        for k in range(30):
            ang = -0.6 + 1.2 * k / 29
            line(cr, x, y + 25, x + math.sin(ang) * 500, y + 25 + math.cos(ang) * 500, (0.5, 1.0, 0.6), 0.10, 2)
        rng = np.random.default_rng(1)
        for k in range(int(min(1, t / 6) * 900)):
            px = W * 0.20 + rng.random() * 1260; py = floor - 60 - rng.random() * 240
            if px < x: dot(cr, px, py, 1.6, (0.5, 1.0, 0.6), 0.7)


def scene_wreck(cr, t, d, kv, **k):
    lakebed(cr, t, **k)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_ice_road_sketch(cr, t, d, kv):
    scene_ice(cr, t, d, kv)


SCENES = {
    'storm': lambda cr, t, d, kv: scene_storm(cr, t, d, kv),
    'storm-dawn': lambda cr, t, d, kv: scene_storm(cr, t, d, kv, dawn=True),
    'riding-high': scene_riding_high, 'hulls': scene_hulls, 'driven-ashore': scene_driven_ashore,
    'deck-cars': scene_deck_cars, 'shore-ice-cars': scene_shore_ice, 'lifeboats': scene_lifeboats, 'forest': scene_forest,
    'bangor-cutaway': scene_bangor_cutaway, 'bulkhead': scene_bulkhead,
    'ice-forms': lambda cr, t, d, kv: scene_ice(cr, t, d, kv), 'ice-breaks': lambda cr, t, d, kv: scene_ice(cr, t, d, kv, breaks=True),
    'senator-cutaway': scene_senator_cutaway,
    'fog': lambda cr, t, d, kv: scene_fog(cr, t, d, kv, ship='far'), 'fog-loom': lambda cr, t, d, kv: scene_fog(cr, t, d, kv, ship='loom'),
    'fog-empty': lambda cr, t, d, kv: scene_fog(cr, t, d, kv), 'fog-tug': lambda cr, t, d, kv: scene_fog(cr, t, d, kv, tug=True),
    'fog-200': scene_fog200, 'whistles': scene_whistles, 'collision': scene_collision,
    'wreck-deep': lambda cr, t, d, kv: scene_wreck(cr, t, d, kv),
    'rov': lambda cr, t, d, kv: scene_wreck(cr, t, d, kv, rov=True, depth_label=False),
    'depth': lambda cr, t, d, kv: scene_wreck(cr, t, d, kv),
    'wreck-detail': lambda cr, t, d, kv: scene_wreck(cr, t, d, kv, detail=True, depth_label=False),
    'wreck-hold': lambda cr, t, d, kv: scene_wreck(cr, t, d, kv, hold=True, depth_label=False),
    'wreck-sand': lambda cr, t, d, kv: scene_wreck(cr, t, d, kv, sand_cars=True, depth_label=False),
    'laser': lambda cr, t, d, kv: scene_wreck(cr, t, d, kv, laser=True, depth_label=False),
}


# ---------------------------------------------------------------- other shot types
def split(cr, t, d, kv):
    paper_bg(cr, DESK, seed=8, dark=0.2)
    for k, (nm, lab) in enumerate(((kv['a'], kv.get('la', '')), (kv['b'], kv.get('lb', '')))):
        im = K.load(nm)
        if im is None: continue
        pw, ph = 860, 640; x = 80 + k * 900; y = 150 + k * 30
        fr = K.kenburns(im, t / max(d, 0.1), 0.5, 0.5, 1.35, 1.45, (pw, ph))
        rgb = K.old_tone(fr, t)
        a = fade(t, 0.1 + k * 0.4)
        cr.save(); cr.translate(x + pw / 2, y + ph / 2); cr.rotate(-0.015 + k * 0.03); cr.translate(-pw / 2, -ph / 2)
        cr.set_source_rgba(0, 0, 0, 0.45 * a); cr.rectangle(10, 14, pw, ph); cr.fill()
        cr.set_source_rgba(0.96, 0.95, 0.90, a); cr.rectangle(-16, -16, pw + 32, ph + 120); cr.fill()
        cr.set_source_surface(K.to_surface(rgb), 0, 0); cr.paint_with_alpha(a)
        size = 40 if len(lab) < 26 else 32
        txt(cr, lab, pw / 2, ph + 72, HEAD, size, INK, fade(t, 0.5 + k * 0.4), 'center', bold=True)
        cr.restore()
    tag(cr, 'REAL PHOTOS · ABOUT 1900 · DETROIT PUBLISHING CO., LIBRARY OF CONGRESS', t, 0.4)


def title(cr, t, d, kv):
    paper_bg(cr)
    rule(cr, 160, W - 160, 300, INK, fade(t, 0.1))
    headline(cr, kv.get('text', ''), W / 2, 520, 120, INK, 'center', t, 0.2, 20)
    txt(cr, kv.get('sub', ''), W / 2, 640, BODY, 46, GREY, fade(t, 0.7), 'center', italic=True)
    rule(cr, 160, W - 160, 720, INK, fade(t, 0.4))


def desk(cr, t, d, kv):
    paper_bg(cr, DESK, seed=12, dark=0.3)
    names = kv['clips'].split('/')
    for k, nm in enumerate(names):
        im = K.load(nm, 'L', ('clippings',))
        if im is None: continue
        key = ('np', nm)
        if key not in K._IMG: K._IMG[key] = K.newsprint(im)
        src = K._IMG[key]; a = ease_out(ramp(t, 0.2 + k * 0.5, 0.6))
        if a <= 0: continue
        s = min(560 / src.width, 520 / src.height)
        x = 180 + (k % 2) * 820 + (k // 2) * 120; y = 120 + (k // 2) * 430 - (k % 2) * 30
        cr.save(); cr.translate(x + 300, y + 250 - 40 * (1 - a)); cr.rotate((-0.05, 0.04, 0.03, -0.035)[k % 4]); cr.scale(s, s)
        cr.translate(-src.width / 2, -src.height / 2)
        cr.set_source_rgba(0, 0, 0, 0.5 * a); cr.rectangle(14 / s, 18 / s, src.width, src.height); cr.fill()
        cr.set_source_surface(K.to_surface(np.asarray(src)), 0, 0); cr.paint_with_alpha(a)
        cr.restore()
    vignette(cr, 0.35)
    tag(cr, 'REAL CLIPPINGS, 1926-1929 · LIBRARY OF CONGRESS, CHRONICLING AMERICA', t, 0.4)


def timeline(cr, t, d, kv):
    paper_bg(cr)
    ev = kv['events'].split('/'); pairs = [ev[i:i + 2] for i in range(0, len(ev), 2)]
    x0, x1, y = 200, W - 200, H / 2
    line(cr, x0, y, x0 + (x1 - x0) * ease_out(ramp(t, 0.1, 1.0)), y, INK, 1, 4)
    for k, (yr, what) in enumerate(pairs):
        x = x0 + (x1 - x0) * k / max(1, len(pairs) - 1); at = 0.4 + k * min(1.2, d * 0.7 / len(pairs))
        a = fade(t, at)
        dot(cr, x, y, 12, RED if k == 1 else INK, a)
        headline(cr, yr, x, y - 50, 64, INK, 'center', t, at)
        for j, ln in enumerate(wrap(cr, what, TYPE, 26, 330, bold=True)):
            typed(cr, ln, x, y + 70 + j * 36, 26, INK, 'center', a_max=a)
    tag(cr, 'SOURCES: THE MINING GAZETTE (2026); WIKIPEDIA LISTS 1942 OR 1944 FOR THE SCRAPPING', t, 0.5)


def calendar(cr, t, d, kv):
    paper_bg(cr)
    headline(cr, 'OCTOBER 1929', W / 2, 190, 90, INK, 'center', t, 0.1)
    days = [int(x) for x in kv.get('days', '').split('/') if x]
    cw, ch = 200, 120; x0 = W / 2 - 3.5 * cw; y0 = 260
    for i, dn in enumerate(('SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT')):
        typed(cr, dn, x0 + i * cw + cw / 2, y0 + 30, 24, GREY, 'center')
    first = 2                                            # 1 October 1929 was a Tuesday
    for dd in range(1, 32):
        c = (first + dd - 1) % 7; r = (first + dd - 1) // 7
        x = x0 + c * cw; y = y0 + 60 + r * ch
        cr.set_source_rgba(*INK, 0.25); cr.set_line_width(1); cr.rectangle(x, y, cw, ch); cr.stroke()
        txt(cr, str(dd), x + 16, y + 44, HEAD, 36, INK, 0.9, bold=True)
        if dd in days:
            k = days.index(dd)
            pencil_box(cr, x + 20, y + 20, x + cw - 20, y + ch - 20, ramp(t, 0.6 + k * 0.7, 0.6))
    tag(cr, '22 OCT: CAR FERRY MILWAUKEE · 29 OCT: STEAMER WISCONSIN, STOCK MARKET CRASH · 31 OCT: SENATOR', t, 0.5)


def atlas(cr, t, d, kv):
    paper_bg(cr)
    p = os.path.join(K.ROOT, 'product/atlas/store-images/1-cover.jpg')
    if os.path.exists(p):
        if 'atlas' not in K._IMG: K._IMG['atlas'] = Image.open(p).convert('RGB')
        fr = K.kenburns(K._IMG['atlas'], 0.5, 0.5, 0.5, 1.0, 1.0, out=(720, 720))
        a = ease_out(ramp(t, 0.0, 0.7))
        cr.save(); cr.translate(170, 180 + 30 * (1 - a)); cr.set_source_rgba(0, 0, 0, 0.35 * a); cr.rectangle(14, 18, 720, 720); cr.fill()
        cr.set_source_surface(K.to_surface(np.asarray(fr, np.uint8)), 0, 0); cr.paint_with_alpha(a); cr.restore()
    typed(cr, 'GREAT LAKES SHIPWRECK ATLAS', 1000, 330, 32, RED, t=t, start=0.3)
    headline(cr, 'No. 30', 1000, 450, 86, INK, t=t, start=0.5)
    headline(cr, 'THE CAR FERRY MILWAUKEE', 1000, 540, 56, INK, t=t, start=0.6)
    typed(cr, 'LOST ON LAKE MICHIGAN, 22 OCTOBER 1929', 1000, 610, 26, GREY, t=t, start=0.9)
    typed(cr, 'A WALL MAP AND GUIDEBOOK OF 50 WRECKS', 1000, 680, 26, GREY, t=t, start=1.1)
    typed(cr, 'LINK IN THE DESCRIPTION', 1000, 790, 32, RED, t=t, start=d * 0.5)


def end(cr, t, d, kv):
    paper_bg(cr)
    rule(cr, 160, W - 160, 150, INK, fade(t, 0.1))
    headline(cr, 'ANOTHER LAKE SUPERIOR NOVEMBER', 160, 300, 60, INK, t=t, start=0.2)
    typed(cr, 'THE SHIP THAT VANISHED IN 1913', 162, 365, 30, RED, t=t, start=0.5)
    a = ramp(t, 0.8, 0.5)
    cr.set_dash([12, 10]); cr.rectangle(1000, 420, 760, 428); cr.set_source_rgba(*INK, 0.35 * a); cr.set_line_width(2); cr.stroke(); cr.set_dash([])
    headline(cr, 'GREAT LAKES FILES', 160, 900, 44, GREY, t=t, start=0.6)


# ---------------------------------------------------------------- register every graphic in the plan
def _register(gid, kind, kv):
    def fn(cr, t, d, kind=kind, kv=kv):
        if kind == 'photo':
            z0, z1 = zpair(kv.get('z'))
            photo(cr, t, d, kv['name'], kv.get('tag', ''), float(kv.get('fx', 0.5)), float(kv.get('fy', 0.5)), z0, z1,
                  label=kv.get('label'), stamp_=kv.get('stamp'))
        elif kind == 'clip':
            z0, z1 = zpair(kv.get('z'), (1.0, None)) if kv.get('z') else (1.0, None)
            clipping(cr, t, d, kv['name'], kv.get('find'), kv.get('focus'), z0, z1)
        elif kind == 'map': map_shot(cr, t, d, kv)
        elif kind == 'card':
            if kv.get('bg'): background(cr, t, d, kv['bg'])
            card(cr, t, d, kv.get('big'), kv.get('sub'), kv.get('note'), kv['rows'].split('/') if kv.get('rows') else None, kv.get('photo'),
                 dark=bool(kv.get('bg')))
            if kv.get('bg'): tag(cr, bg_tag(kv['bg']), t, 0.4)
        elif kind == 'quote':
            if kv.get('over'):
                background(cr, t, d, kv['over'])
                quote(cr, t, d, kv['text'], kv.get('who', ''), kv.get('hl'), dark=True)
                tag(cr, bg_tag(kv['over']), t, 0.4)
            else:
                quote(cr, t, d, kv['text'], kv.get('who', ''), kv.get('hl'))
        elif kind == 'page': page_shot(cr, t, d, kv)
        elif kind == 'wire': wire(cr, t, d, kv['lines'].split('/'))
        elif kind == 'draw': SCENES[kv['scene']](cr, t, d, kv)
        elif kind == 'split': split(cr, t, d, kv)
        elif kind == 'title': title(cr, t, d, kv)
        elif kind == 'desk': desk(cr, t, d, kv)
        elif kind == 'timeline': timeline(cr, t, d, kv)
        elif kind == 'calendar': calendar(cr, t, d, kv)
        elif kind == 'atlas': atlas(cr, t, d, kv)
        elif kind == 'end': end(cr, t, d, kv)
        else:
            paper_bg(cr); headline(cr, 'UNKNOWN SHOT TYPE: ' + kind, W / 2, H / 2, 40, RED, 'center')
    K.reg(gid)(fn)


def load_plan():
    p = os.path.join(K.V12, 'edit-plan.json')
    if not os.path.exists(p): p = os.path.join(K.V12, 'shots-untimed.json')
    for s in json.load(open(p)):
        if s.get('kind') == 'G':
            kind, kv = spec(s['desc'])
            _register(s['gid'], kind, kv)



# ---------------------------------------------------------------- backgrounds for cards and quotes, and whole pages
BG_TAGS = {
    'city-of-bangor-loc-det-4a22094': 'REAL PHOTO · THE CITY OF BANGOR, ABOUT 1900 · LIBRARY OF CONGRESS',
    'city-of-bangor-loc-det-4a05521': 'REAL PHOTO · THE CITY OF BANGOR, 1896-1901 · LIBRARY OF CONGRESS',
    'senator-loc-det-4a16592': 'REAL PHOTO · THE SENATOR, ABOUT 1900 · LIBRARY OF CONGRESS',
    'chryslers-copper-harbor-1927-postcard': 'REAL PHOTO · COPPER HARBOR, 1927 · PELLETHEPOET / FLICKR, CC BY 2.0',
    'bangor-ice-locked-wirephoto-1927': 'REAL PHOTO · 1927 · PACIFIC & ATLANTIC PHOTOS',
    'marquette-towed-milwaukee-1929': 'REAL PHOTO · THE MARQUETTE, NOVEMBER 1929 · ASSOCIATED PRESS',
    'ad-1926-chrysler-country-gentleman-dec1926': "PERIOD ADVERTISEMENT · CHRYSLER, 1926 · DON O'BRIEN / FLICKR, CC BY 2.0",
    'ad-1927-chrysler-natgeo-may1927': "PERIOD ADVERTISEMENT · CHRYSLER, 1927 · DON O'BRIEN / FLICKR, CC BY 2.0",
    'port-washington-1909-glimpse': 'REAL PHOTO · PORT WASHINGTON, 1909 · R.L. BATTELL, LIBRARY OF CONGRESS',
}


def bg_tag(spec_):
    kind, _, name = spec_.partition(':')
    if kind == 'photo': return BG_TAGS.get(name, 'REAL PHOTO')
    return 'ILLUSTRATION'


def background(cr, t, d, spec_):
    """A full-frame background for a card or quote: photo:<name> (slow zoom, old print tone) or scene:<name> (a drawing)."""
    kind, _, name = spec_.partition(':')
    if kind == 'photo':
        im = K.load(name)
        if im is None: paper_bg(cr); return
        zz = (1.40, 1.50, 0.42) if name.startswith('marquette') else (1.08, 1.18, 0.5)
        fr = K.kenburns(im, t / max(d, 0.1), 0.5, zz[2], zz[0], zz[1])
        rgb = np.asarray(fr, np.uint8) if K.is_color(im) else K.old_tone(fr, t)
        cr.set_source_surface(K.to_surface(rgb), 0, 0); cr.paint()
    else:
        SCENES[name](cr, t, d, {'tag': ''})


PAGES = None


def page_shot(cr, t, d, kv):
    """A whole real newspaper page: the camera starts on the page and moves in to the story, ringed in red pencil."""
    global PAGES
    name = kv['name']; idx = K.clip_index()[name]
    if PAGES is None: PAGES = json.load(open(os.path.join(K.FOOT, 'clippings', 'pages', 'pages.json')))
    pinfo = PAGES[idx['page']]; sc = pinfo['scale']
    im = K.load(idx['page'], 'L', ('clippings/pages',))
    if im is None: paper_bg(cr); return
    key = ('np-page', idx['page'])
    if key not in K._IMG: K._IMG[key] = K.newsprint(im)
    src = K._IMG[key]; pw, ph = src.size
    x0, y0, x1, y1 = [v * sc for v in idx['box']]
    paper_bg(cr, DESK, seed=7, dark=0.25)
    fit = min((W - 200) / pw, (H - 120) / ph)
    zf = min((W * 0.85) / (x1 - x0), (H * 0.80) / (y1 - y0))
    f = ease_in_out(ramp(t, d * 0.18, max(1.0, d * 0.5)))
    s = fit + (zf - fit) * f
    cx = pw / 2 + ((x0 + x1) / 2 - pw / 2) * f; cy = ph / 2 + ((y0 + y1) / 2 - ph / 2) * f
    cr.save(); cr.translate(W / 2, H / 2); cr.rotate(-0.008); cr.scale(s, s); cr.translate(-cx, -cy)
    cr.set_source_rgba(0, 0, 0, 0.45); cr.rectangle(8 / s, 12 / s, pw, ph); cr.fill()
    cr.set_source_surface(K.to_surface(np.asarray(src)), 0, 0); cr.paint()
    pencil_box(cr, x0, y0, x1, y1, ramp(t, 0.3, 0.9), width=max(4, 6 / s))
    cr.restore()
    vignette(cr, 0.35)
    tag(cr, (idx['source'] + ', the whole page').upper() + ' · LIBRARY OF CONGRESS', t, 0.35)


# ---------------------------------------------------------------- richer drawn scenes (they replace the first versions)
def scene_storm2(cr, t, d, kv, dawn=False, ashore=False, deck=False, boats=False):
    """A blizzard on Lake Superior. Moving clouds, rows of breaking waves, a heavy snowfall; the steamer's pilothouse
    lit at night. Variants: ashore (she is driven toward the rocks), deck (her deck cars go over), boats (lifeboats)."""
    if not dawn:
        clouds(cr, t, (0.04, 0.05, 0.06), (0.10, 0.12, 0.14), (0.02, 0.02, 0.03), (0.22, 0.24, 0.27), 60, 11, H)
    else:
        clouds(cr, t, (0.32, 0.34, 0.36), (0.55, 0.57, 0.58), (0.20, 0.21, 0.22), (0.70, 0.72, 0.73), 20, 12, H)
    horizon = H * 0.60
    shore_fill = (0.02, 0.025, 0.03) if not dawn else (0.15, 0.16, 0.16)
    lite = (0.80, 0.82, 0.85) if not dawn else (0.14, 0.14, 0.14)
    sea(cr, t, horizon, (0.05, 0.065, 0.08) if not dawn else (0.25, 0.28, 0.30), (0.01, 0.015, 0.02) if not dawn else (0.12, 0.14, 0.15),
        (0.80, 0.84, 0.88) if not dawn else (0.82, 0.84, 0.85), 0.32, 1.6 if not dawn else 0.6, 1.4 if not dawn else 0.6)
    ground = rocks(cr, W * 0.58, H * 0.74, W * 0.44, lite, 1, shore_fill, rise=230)
    trees(cr, W * 0.66, W + 40, 0, 34, 170, shore_fill, 1, 4, snowy=True, ground=ground)
    x = W * 0.10 + (0 if dawn else t * 10); y = horizon + 60 + (0 if dawn else 8 * math.sin(t * 1.3))
    ang = (math.sin(t * 1.6) * 0.035 - 0.02) if not dawn else 0.06
    if ashore or dawn or deck or boats:
        f = ease_in_out(ramp(t, 0.2, max(1.0, d * 0.8))) if ashore else 1.0
        x = W * (0.10 + 0.20 * f); y = horizon + 60 - 26 * f; ang = -0.02 + 0.09 * f + (math.sin(t * 1.6) * 0.02 * (1 - f))
    L = 800
    smoke(cr, x + L * 0.09, y - L * 0.075 * 4.4, t, 1.4 if not dawn else 0.6, (0.42, 0.44, 0.47) if not dawn else (0.25, 0.25, 0.26), 0.35)
    steamer(cr, x, y, L, lite, 1, ang, fill=(0.035, 0.045, 0.055) if not dawn else (0.30, 0.31, 0.32), draft=0.15)
    if not dawn: ship_lights(cr, x, y, L, ang, t)
    if deck:
        for k in range(6):
            ph = ramp(t, 0.4 + k * 0.35, 1.2)
            cx_ = x + L * (0.30 + 0.07 * k) + ph * 40; cy_ = y - 40 + ph * ph * 180
            car(cr, cx_, cy_, 70, lite, 1 - ph * 0.6, ph * 1.2, fill=(0.06, 0.06, 0.07))
    if boats:
        for k in range(2):
            f2 = ramp(t, 0.3 + k * 0.6, max(1.0, d * 0.8))
            bx = x + L * 0.6 + f2 * W * 0.20 + k * 60; by = horizon + 120 + k * 50 + f2 * 60
            cr.move_to(bx, by); cr.line_to(bx + 90, by); cr.line_to(bx + 75, by + 22); cr.line_to(bx + 12, by + 22); cr.close_path()
            cr.set_source_rgba(0.06, 0.06, 0.06, 1) if dawn else cr.set_source_rgba(*lite, 0.9); cr.fill()
    for k in range(80 if not dawn else 0):
        rng = np.random.default_rng(k); u, v_ = rng.random(2)
        sx = (u * W + t * 900) % (W + 200) - 100; sy = (v_ * H + t * 300) % H
        line(cr, sx, sy, sx - 70, sy - 24, (0.9, 0.92, 0.95), 0.22, 1.5)
    snow(cr, t, 380 if not dawn else 160, 0.85, wind=280 if not dawn else 60)
    vignette(cr, 0.5)
    if kv.get('stamp'): typed(cr, kv['stamp'], 90, 140, 34, (0.95, 0.93, 0.88), 'left', t, 0.4)
    tag(cr, kv.get('tag', 'ILLUSTRATION'), t, 0.3)


def scene_forest2(cr, t, d, kv):
    clouds(cr, t, (0.42, 0.44, 0.47), (0.74, 0.75, 0.76), (0.30, 0.31, 0.33), (0.85, 0.86, 0.87), 12, 14, H)
    cr.set_source_rgba(0.91, 0.92, 0.93, 1); cr.rectangle(0, H * 0.72, W, H); cr.fill()
    for layer, (y, h, a, n) in enumerate([(H * 0.60, 120, 0.25, 70), (H * 0.66, 170, 0.45, 50), (H * 0.74, 250, 0.7, 30), (H * 0.92, 420, 0.97, 14)]):
        trees(cr, -150 + t * 5 * (layer + 1), W + 150, y, n, h, (0.10, 0.12, 0.11), a, 10 + layer, snowy=True)
        if layer < 3:
            cr.set_source_rgba(0.85, 0.86, 0.87, 0.18); cr.rectangle(0, 0, W, H); cr.fill()
    snow(cr, t, 300, 0.85, wind=70)
    vignette(cr, 0.4)
    tag(cr, kv.get('tag'), t, 0.3)


def scene_fog2(cr, t, d, kv, ship=None, tug=False):
    clouds(cr, t, (0.62, 0.64, 0.64), (0.78, 0.79, 0.79), (0.55, 0.57, 0.57), (0.86, 0.87, 0.87), 8, 15, H, 0.8)
    y = H * 0.60
    sea(cr, t, y, (0.56, 0.59, 0.60), (0.38, 0.41, 0.43), (0.70, 0.73, 0.74), 0.35, 0.4, 0.4)
    if ship == 'loom':
        a = 0.15 + 0.6 * ramp(t, 0.2, d * 0.8)
        steamer(cr, W * 0.22 - 200 * (1 - ramp(t, 0, d)), y + 22, 1200, (0.22, 0.24, 0.25), a, 0, fill=(0.36, 0.38, 0.39), draft=0.8)
    elif ship == 'far':
        steamer(cr, W * 0.55, y + 8, 420, (0.30, 0.32, 0.33), 0.45, 0, fill=(0.48, 0.50, 0.51), draft=0.2)
    if tug:
        x = W * 0.28 + t * 30; k = 2.2
        cr.move_to(x, y + 40 * k); cr.line_to(x + 170 * k, y + 40 * k); cr.line_to(x + 150 * k, y + 70 * k); cr.line_to(x + 10 * k, y + 70 * k); cr.close_path()
        cr.set_source_rgba(0.18, 0.19, 0.20, 0.9); cr.fill()
        cr.rectangle(x + 50 * k, y + 8 * k, 60 * k, 32 * k); cr.fill(); cr.rectangle(x + 72 * k, y - 16 * k, 14 * k, 26 * k); cr.fill()
        smoke(cr, x + 79 * k, y - 20 * k, t, -0.4, (0.55, 0.57, 0.58), 0.3)
    fog_drift(cr, t, 0.85, (0.86, 0.87, 0.87), 30, 21, int(H * 0.25), int(H * 0.75))
    fog_drift(cr, t * 1.7, 0.45, (0.90, 0.91, 0.91), 22, 22, 0, H)
    vignette(cr, 0.25)
    tag(cr, kv.get('tag'), t, 0.3)


_lakebed1 = lakebed


def lakebed2(cr, t, **k):
    _lakebed1(cr, t, **k)
    godrays(cr, t, 0.10)
    particles(cr, t, 260, (0.80, 0.90, 0.92), 0.45)
    g = cairo.LinearGradient(0, H * 0.75, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35); cr.set_source(g); cr.paint()


lakebed = lakebed2
SCENES.update({
    'storm': lambda cr, t, d, kv: scene_storm2(cr, t, d, kv),
    'storm-dawn': lambda cr, t, d, kv: scene_storm2(cr, t, d, kv, dawn=True),
    'driven-ashore': lambda cr, t, d, kv: scene_storm2(cr, t, d, kv, ashore=True),
    'deck-cars': lambda cr, t, d, kv: scene_storm2(cr, t, d, kv, deck=True),
    'lifeboats': lambda cr, t, d, kv: scene_storm2(cr, t, d, kv, dawn=True, boats=True),
    'forest': scene_forest2,
    'fog': lambda cr, t, d, kv: scene_fog2(cr, t, d, kv, ship='far'),
    'fog-loom': lambda cr, t, d, kv: scene_fog2(cr, t, d, kv, ship='loom'),
    'fog-empty': lambda cr, t, d, kv: scene_fog2(cr, t, d, kv),
    'fog-tug': lambda cr, t, d, kv: scene_fog2(cr, t, d, kv, tug=True),
})


scene_fog = scene_fog2

load_plan()
