"""Painted scenery and ships for the drawings of video 20 (tools/gfx/video20.py). All ours; sizes in feet are real where the film says so.

stage()     sky, water with light falling into it, and the muddy floor, as one painted cross-section
schooner()  a two-masted wooden schooner from the side (the Alvin Clark by default: 105 feet, square yards on the front mast)
steamer()   a little wooden steamer from the side (the Hackley: 79 feet)
"""
import math, functools
import numpy as np
import cairo
import cv2
from video20_base import hexc, mix, ease, seg, on, poly, blit, rrect

W, H = 1920, 1080
SKY = {'day': ('#8FB4C8', '#E9E2C8'), 'gold': ('#93A7AF', '#F6CF8C'), 'dusk': ('#4A4C72', '#E89A6A'), 'night': ('#0A1122', '#26344F'), 'storm': ('#3C4A52', '#8D968F')}
SEA = {'day': ('#3E95A0', '#0E4453', '#082C39'), 'gold': ('#4A9294', '#134650', '#0A2C36'), 'dusk': ('#4A5C7C', '#1B2C4A', '#0E1930'), 'night': ('#1D3550', '#0D1C30', '#070F1C'), 'storm': ('#4C7478', '#17414A', '#0B2A32'), 'dark': ('#0F2A34', '#071A22', '#030C11')}
FLOOR = ('#B09A76', '#7C6A50', '#4A3F31')


def rgb(h): return np.float32(hexc(h)) * 255


def ramp(v, xs, cs): return np.dstack([np.interp(v, xs, [c[k] for c in cs]) for k in range(3)]).astype(np.float32)


def fuzz(shape, cx, cy, seed):
    r = np.random.default_rng(seed); a = r.normal(0, 1, (shape[0] // cy + 3, shape[1] // cx + 3)).astype(np.float32); a = cv2.resize(a, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC); return a / a.std()


@functools.lru_cache(24)
def stage(yw=300, yf=860, light='day', sea=None, air=False, seed=3, floor=True):
    """RGB picture: yw = the surface, yf = the floor (a number, or a tuple of heights spread over the width). air = the water has been taken out."""
    x = np.arange(W, dtype=np.float32); y = np.arange(H, dtype=np.float32)[:, None]; F = np.interp(x, np.linspace(0, W, len(yf)), yf).astype(np.float32) if isinstance(yf, tuple) else np.full(W, yf, np.float32)
    if isinstance(yf, tuple): F = cv2.GaussianBlur(F[None], (0, 0), 14)[0]
    F = F + (5 * np.sin(x / 210 + seed) + 3 * np.sin(x / 77 + 2 * seed)) + 2.2 * fuzz((1, W), 26, 1, seed)[0]; a, b = SKY[light]; ybot = max(yw, 200) if not air else float(F.max()); im = np.repeat(ramp(y, [0, ybot], [rgb(a), rgb(b)]), W, 1).reshape(H, W, 3)
    q = fuzz((H, W), 300, 60, seed + 1) + .5 * fuzz((H, W), 90, 22, seed + 2); m = np.clip((q - .2) / 1.8, 0, 1)[..., None] * (.40 if light != 'night' else .12); im = im + (rgb(b) * 1.08 - im) * m
    if not air:
        s0, s1, s2 = [rgb(h) for h in SEA[sea or light]]; dep = np.clip((y - yw) / (H - yw), 0, 1); wat = np.repeat(ramp(dep, [0, .45, 1], [s0, s1, s2]), W, 1).reshape(H, W, 3); wat *= (1 + .030 * fuzz((H, W), 150, 26, seed + 4) + .018 * fuzz((H, W), 40, 9, seed + 5))[..., None]
        im = np.where((y >= yw)[..., None], wat, im)
    if floor:
        d = y - F[None]; f0, f1, f2 = [rgb(h) for h in FLOOR]; k = 1.0 if air else (.30 if (sea or light) in ('dark', 'night') else .62); mud = np.repeat(ramp(np.clip(d, 0, 400), [0, 60, 400], [f0, f1, f2]).reshape(H, W, 3), 1, 0) * k if False else ramp(np.clip(d, 0, 400), [0, 60, 400], [f0, f1, f2]).reshape(H, W, 3) * k
        if not air: mud = mud * np.float32((.72, .92, .92))
        lay = np.sin((d + 7 * fuzz((H, W), 210, 40, seed + 6)) / 13.0) * .035 + .055 * fuzz((H, W), 44, 7, seed + 7) + .035 * fuzz((H, W), 7, 4, seed + 8); mud *= (1 + lay)[..., None]; e = np.clip(1 - np.abs(d) / 5, 0, 1)[..., None] * .35; mud += (rgb('#E8D6AE') * k - mud) * e; w_ = np.clip(d + .5, 0, 1)[..., None]; im = im * (1 - w_) + mud * w_
    return np.clip(im, 0, 255).astype(np.uint8)


@functools.lru_cache(12)
def _beam(w, L, dx, seed):
    """One soft shaft of light as a small picture that is stretched later."""
    h = 90; W0 = 160; m = np.zeros((h, W0), np.float32); cv2.fillPoly(m, [np.int32([(40, 0), (62, 0), (120, h), (66, h)])], 1.0); m = cv2.GaussianBlur(m, (0, 0), 7); m *= np.linspace(1, 0, h, dtype=np.float32)[:, None] ** 1.2; b = np.zeros((h, W0, 4), np.uint8); b[..., 3] = np.clip(m * 255, 0, 255); b[..., :3] = (np.float32((214, 247, 255)) * m[..., None]).clip(0, 255); return b


def beams(cr, t, yw, a=.16, seed=1, dx=.36):
    """Soft light that falls into the water and moves a little."""
    r = np.random.default_rng(seed); b = _beam(1, 1, 1, 1); sf = cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, 160, 90, 640); cr.save(); cr.rectangle(0, yw, W, H); cr.clip()
    for i in range(9):
        x = r.uniform(-300, W - 100) + 30 * math.sin(t * .21 + i * 1.7); w = r.uniform(300, 760); L = r.uniform(420, 860); k = a * 1.5 * (.55 + .45 * math.sin(t * .33 + i * 2.1)); cr.save(); cr.translate(x, yw); cr.scale(w / 160, L / 90); cr.set_source_surface(sf, 0, 0); cr.get_source().set_filter(cairo.FILTER_BILINEAR); cr.paint_with_alpha(max(0, min(1, k))); cr.restore()
    cr.restore()


def surface(cr, t, yw, a=1.0, amp=5, light='day', chop=1.0):
    """The line of the waves, light on top."""
    c = hexc(SKY[light][1]); P = [(x, yw + amp * (math.sin(x / 74 * chop + t * 1.5) * .6 + math.sin(x / 31 * chop - t * 2.2) * .4)) for x in range(-10, W + 20, 9)]
    cr.set_source_rgba(*c, .55 * a); cr.set_line_width(5); poly(cr, P, False); cr.stroke(); cr.set_source_rgba(*c, .20 * a); cr.set_line_width(16); poly(cr, [(x, y + 11) for x, y in P], False); cr.stroke(); return P


def over(cr, x0, x1, yw, light='day', a=.72, t=0.0):
    """Water in front of a floating hull."""
    s0, s1, _ = [hexc(h) for h in SEA[light]]; g = cairo.LinearGradient(0, yw, 0, yw + 150); g.add_color_stop_rgba(0, *s0, a * .85); g.add_color_stop_rgba(.42, *mix(s0, s1, .22), min(1, a * 1.15)); g.add_color_stop_rgba(1, *mix(s0, s1, .4), 0); cr.set_source(g); cr.move_to(x0, yw); [cr.line_to(x, yw + 3.2 * math.sin(x / 41 + t * 1.7) + 1.8 * math.sin(x / 17 - t * 2.3)) for x in np.arange(x0, x1 + 1, 8)]; cr.line_to(x1, yw + 150); cr.line_to(x0, yw + 150); cr.close_path(); cr.fill()
    cr.set_source_rgba(*hexc('#F4F1E2'), .55); cr.set_line_width(3); cr.new_path(); [cr.line_to(x, yw + 3.2 * math.sin(x / 41 + t * 1.7) + 1.8 * math.sin(x / 17 - t * 2.3)) for x in np.arange(x0, x1 + 1, 8)]; cr.stroke()


@functools.lru_cache(1)
def _puff():
    y, x = np.mgrid[0:96, 0:96].astype(np.float32); r = np.hypot(x - 47.5, y - 47.5) / 47; n = fuzz((96, 96), 22, 22, 9) * .16 + fuzz((96, 96), 9, 9, 10) * .07; m = np.clip(1 - (r + n * r), 0, 1) ** 1.25; b = np.zeros((96, 96), np.uint8); b[:] = np.clip(m * 255, 0, 255); return np.ascontiguousarray(b)


def puff(cr, x, y, r, c, a, rot=0.0):
    """One soft cloud of smoke or mud."""
    if a <= 0 or r <= 0: return
    b = _puff(); sf = cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_A8, 96, 96, 96); cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(r / 48, r / 48); cr.set_source_rgba(*c, min(1, a)); cr.mask_surface(sf, -48, -48); cr.restore()


def mound(cr, x, w, yf, h, im, soft=1.0):
    """Mud banked up in front of a hull, in the colours of the floor that is already in the picture (im = the RGB stage)."""
    n = 60; X = np.linspace(x - w / 2, x + w / 2, n); u = np.linspace(-1, 1, n); top = yf + 8 - (h + 8) * np.clip(1 - np.abs(u) ** 2.6, 0, 1) + 3 * np.sin(X / 37) * (1 - u * u) + 1.6 * np.sin(X / 13); y0 = int(yf + 6); y1 = min(H, y0 + int(h + 70)); x0 = max(0, int(x - w / 2)); x1 = min(W, int(x + w / 2)); band = im[y0:y1, x0:x1]
    if band.size == 0: return
    b = np.ascontiguousarray(cv2.cvtColor(cv2.resize(band, (x1 - x0, y1 - y0 + int(h))), cv2.COLOR_RGB2BGRA)); sf = cairo.ImageSurface.create_for_data(memoryview(b), cairo.FORMAT_ARGB32, b.shape[1], b.shape[0], b.shape[1] * 4); cr.save(); cr.new_path(); cr.move_to(X[0], yf + 40); [cr.line_to(a, b_) for a, b_ in zip(X, top)]; cr.line_to(X[-1], yf + 40); cr.close_path(); cr.clip_preserve(); cr.set_source_surface(sf, x0, y0 - int(h)); cr.paint(); cr.restore(); cr.set_source_rgba(.86, .80, .62, .20); cr.set_line_width(3); cr.new_path(); [cr.line_to(a, b_) for a, b_ in zip(X[3:-3], top[3:-3])]; cr.stroke()


def motes(cr, t, yw, n=70, a=.5, seed=5):
    """Fine stuff that floats in the water."""
    r = np.random.default_rng(seed)
    for i in range(n): x, y, v = r.uniform(0, W), r.uniform(yw + 20, H), r.uniform(2, 9); cr.set_source_rgba(.92, .95, .88, a * r.uniform(.12, .5)); cr.arc((x + v * t * 1.2) % W, yw + 20 + (y - yw - 20 + 5 * math.sin(t * .6 + i)) % (H - yw - 20), r.uniform(1, 2.6), 0, 7); cr.fill()


# ---------------------------------------------------------------- ships (feet; x from the stern 0 to the bow; y up from the keel)
HULL = {'wood': ('#6B4A30', '#3E2A1C', '#2A1C13', '#C9B48C'), 'drowned': ('#59604F', '#363F37', '#232B27', '#93A08C'), 'white': ('#D9D2BF', '#A59D89', '#6E6757', '#F2ECDC'), 'shape': ('#0E1A20', '#0E1A20', '#0E1A20', '#0E1A20')}


def hull_path(cr, L=105.0, D=13.0):
    k = L / 105; cr.new_path(); cr.move_to(1.5 * k, D * .98); cr.curve_to(30 * k, D * .74, 66 * k, D * .74, 104 * k, D * 1.14); cr.curve_to(103.4 * k, D * .60, 101 * k, D * .14, 92 * k, 0); cr.line_to(9 * k, 0); cr.curve_to(7.5 * k, D * .30, 5 * k, D * .52, 0, D * .62); cr.close_path()


def schooner(cr, x, y, s, a=1.0, look='wood', L=105.0, D=13.0, top=70.0, masts=(1, 1), yards=True, sails=0.0, rot=0.0, flip=False, piv=None, rig=1.0, marks=False, inside=None, name=None, t=0.0, broken=0.0):
    """x, y = the middle of the keel on the screen, s = pixels per foot; rot in radians (the bow goes down when positive); inside = (kind, share full)."""
    if a <= 0: return
    c0, c1, c2, rail = [hexc(h) for h in HULL[look]]; k = L / 105; cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(-s if flip else s, -s); cr.translate(-L / 2, 0)
    if a < 1: cr.push_group()
    wood = mix(c0, hexc('#C79A62'), .35) if look == 'wood' else mix(c0, hexc('#A9B49C'), .3); xm = (72 * k, 38 * k)                          # front mast, main mast
    def spar(x0, y0, x1, y1, w0, w1=None):
        w1 = w1 or w0; an = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(an), math.cos(an); P = [(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2), (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)]; cr.set_source_rgb(*mix(wood, c2, .25)); poly(cr, P); cr.fill(); cr.set_source_rgba(*mix(wood, (1, 1, 1), .25), .55); cr.set_line_width(max(w0 * .28, .9 / s)); cr.move_to(x0 + nx * w0 * .22, y0 + ny * w0 * .22); cr.line_to(x1 + nx * w1 * .22, y1 + ny * w1 * .22); cr.stroke()
    def rope(P, w=.16, al=.75): cr.set_source_rgba(*mix(c2, rail, .25), al * rig); cr.set_line_width(max(w, .9 / s)); poly(cr, P, False); cr.stroke()
    if masts[0] or masts[1] or rig > 0:
        for i, mx in enumerate(xm):
            if not masts[i]: continue
            h1 = D * .8 + (top - D * .8) * .64; rake = -.9 * i - .4
            for dx in (-5.2, -3.2, 3.0, 4.6): rope([(mx + dx * k, D * .86), (mx + rake * .6, h1 - 1)], .13, .55)
            spar(mx, D * .5, mx + rake, h1 + 3, 1.55, 1.15); spar(mx + rake + .9, h1 - 3.5, mx + rake * 1.4 + .9, top - (0 if i == 0 else 2.5), .85, .38)
        if masts[0]: rope([(126 * k, D * 1.52), (xm[0] - .3, D * .8 + (top - D * .8) * .62)]); rope([(118 * k, D * 1.36), (xm[0] - .3, D * .8 + (top - D * .8) * .60)]); rope([(130 * k, D * 1.60), (xm[0] + .3, top - 1)], .12, .6)
        if masts[0] and masts[1]: rope([(xm[0] - .4, top * .70), (xm[1] + .2, top * .71)], .12, .6)
        if masts[1]: rope([(2 * k, D), (xm[1] - 1.2, top * .72)], .12, .5)
        spar(98 * k, D * .98, 131 * k, D * 1.62, 1.5, .55)
        if masts[1] and sails <= 0: spar(xm[1] - 1.5, D * 1.12, 1 * k, D * 1.40, .8, .5)
        if masts[0] and sails <= 0: spar(xm[0] - 1.5, D * 1.12, 42 * k, D * 1.34, .75, .5)
        if yards and masts[0]:
            for yy, w in ((top * .66, 15), (top * .83, 11)): spar(xm[0] - w * .36, yy - .4, xm[0] + w * .36, yy + .4, .62, .62)
    if sails > 0:
        b = 1.2 * math.sin(t * 1.3); cs = mix(rail, (1, 1, 1), .35)
        for P, sh in (([(xm[1] - 1.6, D * 1.18), (-3 * k, D * 1.45), (12 * k, top * .80), (xm[1] - 1.8, top * .64)], .0), ([(xm[0] - 1.6, D * 1.18), (43 * k, D * 1.36), (50 * k, top * .78), (xm[0] - 1.8, top * .63)], .06), ([(xm[1] - 2, top * .66), (14 * k, top * .82), (xm[1] - 1.4, top * .96)], .1), ([(128 * k, D * 1.56), (xm[0] + 4, D * 1.5), (xm[0] + .6, top * .66)], .05), ([(116 * k, D * 1.36), (xm[0] + 3, D * 1.35), (xm[0] + .6, top * .56)], .12), ([(xm[0] - 6, top * .66), (xm[0] + 7, top * .66), (xm[0] + 5, top * .83), (xm[0] - 4.4, top * .83)], .02)):
            cr.save(); cr.move_to(*P[0]); n = len(P)
            for i in range(n): p, q = P[i], P[(i + 1) % n]; mxy = ((p[0] + q[0]) / 2 + b * .25 + (1.3 if i % 2 else -.6), (p[1] + q[1]) / 2 - .5); cr.curve_to(p[0] * .6 + mxy[0] * .4, p[1] * .6 + mxy[1] * .4, q[0] * .6 + mxy[0] * .4, q[1] * .6 + mxy[1] * .4, *q)
            g = cairo.LinearGradient(P[0][0], 0, P[1][0], 0); g.add_color_stop_rgba(0, *mix(cs, c1, .10 + sh), sails); g.add_color_stop_rgba(1, *mix(cs, c1, .30 + sh), sails); cr.set_source(g); cr.fill_preserve(); cr.set_source_rgba(*c2, .45 * sails); cr.set_line_width(max(.14, .8 / s)); cr.stroke(); cr.restore()
    # hull
    if broken > 0:                                                          # the stern has come off and lies behind her
        cr.save(); cr.translate(-7 * broken * k, 0); cr.rotate(.16 * broken); cr.rectangle(-10, -10, 10 + 21 * k, 60); cr.clip(); _hull(cr, L, D, c0, c1, c2, rail, s, None); cr.restore(); cr.save(); cr.rectangle(22.5 * k, -10, 200, 60); cr.clip(); _hull(cr, L, D, c0, c1, c2, rail, s, inside); cr.restore()
    else: _hull(cr, L, D, c0, c1, c2, rail, s, inside)
    if marks:
        cr.set_source_rgba(*hexc('#F1EAD6'), .9)
        for i in range(6): cr.rectangle(97.2 * k - i * .25, 1.6 + i * 1.7, 1.5, .42); cr.fill()
    if a < 1: cr.pop_group_to_source(); cr.paint_with_alpha(a)
    cr.restore()


def _hull(cr, L, D, c0, c1, c2, rail, s, inside):
    k = L / 105; hull_path(cr, L, D); g = cairo.LinearGradient(0, D * 1.1, 0, 0); g.add_color_stop_rgb(0, *c0); g.add_color_stop_rgb(.45, *c1); g.add_color_stop_rgb(1, *c2); cr.set_source(g); cr.fill_preserve(); cr.save(); cr.clip()
    if inside:                                                              # look into her: ribs, and mud or firewood in the hold
        kind, share = inside; cr.set_source_rgb(*mix(c2, (0, 0, 0), .35)); cr.new_path(); cr.move_to(8 * k, 1.2); cr.line_to(94 * k, 1.2); cr.line_to(100 * k, D * .92); cr.curve_to(66 * k, D * .62, 30 * k, D * .62, 5 * k, D * .82); cr.close_path(); cr.fill_preserve(); cr.save(); cr.clip()
        if kind == 'mud' and share > 0:
            h = 1.2 + (D * .82 - 1.2) * share; cr.set_source_rgb(*hexc('#8E7A5C')); cr.move_to(0, h); [cr.line_to(q, h + .35 * math.sin(q / 5) + .2 * math.sin(q / 1.9)) for q in range(0, int(L) + 2)]; cr.line_to(L, 0); cr.line_to(0, 0); cr.close_path(); cr.fill(); r = np.random.default_rng(4)
            for _ in range(260): cr.set_source_rgba(*hexc('#5E4E3A'), .45); q = (r.uniform(4, L), r.uniform(.8, max(1, h - .5))); cr.arc(*q, r.uniform(.12, .34), 0, 7); cr.fill()
        if kind == 'wood':
            r = np.random.default_rng(9); hx = 11 * k
            while hx < 92 * k:
                w = 9.2 * k
                for row in range(int((D * .60 - 1.2) / 1.02)):
                    for col in range(int(w / 1.06) - 1):
                        c = mix(hexc('#B98A54'), hexc('#6A4728'), r.uniform(0, .75)); cr.set_source_rgb(*c); cr.arc(hx + .6 + col * 1.06 + (row % 2) * .5, 1.8 + row * 1.0, .50, 0, 7); cr.fill(); cr.set_source_rgba(*hexc('#3A2616'), .8); cr.set_line_width(.10); cr.arc(hx + .6 + col * 1.06 + (row % 2) * .5, 1.8 + row * 1.0, .50, 0, 7); cr.stroke(); cr.arc(hx + .6 + col * 1.06 + (row % 2) * .5, 1.8 + row * 1.0, .22, 0, 7); cr.stroke()
                hx += w + .4
        cr.restore(); cr.new_path(); cr.set_source_rgba(*c0, .9); cr.set_line_width(.45)
        for q in range(12, 98, 7): cr.move_to(q * k, .9); cr.line_to(q * k, D * .80); cr.stroke()
    else:
        cr.set_line_width(max(.10, .7 / s)); cr.new_path()
        for i in range(1, 9): f = i / 9; cr.set_source_rgba(*(c2 if i % 2 else mix(c0, (1, 1, 1), .10)), .55 if i % 2 else .25); y = D * f; cr.move_to(0, y * .96 + D * .0); cr.curve_to(30 * k, y * .74, 66 * k, y * .74, 104 * k, y * 1.14); cr.stroke()
        r = np.random.default_rng(2)
        for _ in range(26): q, h = r.uniform(4, 100) * k, r.uniform(.12, .8) * D; cr.set_source_rgba(*c2, .35); cr.set_line_width(max(.10, .7 / s)); cr.move_to(q, h); cr.line_to(q, h + 1.1); cr.stroke()
    cr.restore(); cr.new_path(); cr.set_source_rgb(*rail); cr.set_line_width(max(.62, 1.6 / s)); cr.move_to(1.5 * k, D * .98); cr.curve_to(30 * k, D * .74, 66 * k, D * .74, 104 * k, D * 1.14); cr.stroke(); cr.set_source_rgba(*c2, .9); cr.set_line_width(max(.45, 1.4 / s)); hull_path(cr, L, D); cr.stroke()


def steamer(cr, x, y, s, a=1.0, look='white', L=79.0, rot=0.0, flip=False, cabins=True, t=0.0, smoke=False, rudder=True, inside=False):
    """The Hackley from the side: hull, two rows of cabin windows, pilothouse in front, one funnel."""
    if a <= 0: return
    c0, c1, c2, rail = [hexc(h) for h in HULL[look]]; W0, W1, W2, WR = [hexc(h) for h in (HULL['white'] if look != 'drowned' else HULL['drowned'])]; cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(-s if flip else s, -s); cr.translate(-L / 2, 0); D = 9.5
    if a < 1: cr.push_group()
    if cabins:
        def house(x0, x1, y0, y1): g = cairo.LinearGradient(0, y1, 0, y0); g.add_color_stop_rgb(0, *mix(W0, (1, 1, 1), .3)); g.add_color_stop_rgb(1, *W1); cr.set_source(g); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.fill(); cr.set_source_rgb(*mix(W2, c2, .4)); cr.rectangle(x0 - .8, y1 - .1, x1 - x0 + 1.6, .55); cr.fill()
        house(9, 68, D * .8, 15.5); house(20, 62, 15.8, 21.5); house(56, 63.5, 21.8, 28); cr.set_source_rgb(*hexc('#31424A'))
        for q in np.arange(12, 66, 4.1): cr.rectangle(q, 10.6, 1.7, 2.6); cr.fill()
        for q in np.arange(22.5, 55, 4.1): cr.rectangle(q, 17.2, 1.7, 2.3); cr.fill()
        for q in (57, 59.3, 61.6): cr.rectangle(q, 23.8, 1.5, 2.4); cr.fill()
        cr.set_source_rgb(*hexc('#2C2722')); cr.rectangle(33, 21.8, 4.4, 14.5); cr.fill(); cr.set_source_rgb(*hexc('#A8432C')); cr.rectangle(33, 32.5, 4.4, 1.6); cr.fill(); cr.set_source_rgb(*mix(c2, W2, .4)); cr.set_line_width(.7); cr.move_to(66, 15.8); cr.line_to(66, 42); cr.stroke(); cr.move_to(14, 15.8); cr.line_to(14, 34); cr.stroke(); cr.set_line_width(.35)
        for q in range(2, 78, 3): cr.move_to(q, D * .86); cr.line_to(q, D * .86 + 3); cr.stroke()
        cr.move_to(1, D * .86 + 3); cr.line_to(78, D * .95 + 3); cr.stroke()
    if inside: cr.set_source_rgb(*hexc('#23180F')); cr.rectangle(14, 2, 48, 7); cr.fill()
    _hull(cr, L, D, c0, c1, c2, rail, s, None)
    if rudder: cr.set_source_rgb(*mix(c1, c2, .5)); cr.rectangle(-2.6, .2, 5.2, 5.6); cr.fill()
    if a < 1: cr.pop_group_to_source(); cr.paint_with_alpha(a)
    cr.restore()


def freighter(cr, x, y, s, a=1.0, L=140.0, rot=0.0, cabins=True):
    """A wooden freight steamer of 1880 from the side (the W. L. Brown: 140 feet, two masts): cabin and funnel at the back, pilothouse near the bow, open deck between."""
    D = 14.0; k = L / 105; c0, c1, c2, rail = [hexc(h) for h in ('#7B4A33', '#4A2C1E', '#2C1A12', '#D9C49A')]; cr.save(); cr.translate(x, y); cr.rotate(rot); cr.scale(s, -s); cr.translate(-L / 2, 0)
    for mx in (96, 50): cr.set_source_rgb(*hexc('#8A6440')); cr.set_line_width(1.5); cr.move_to(mx, D * .7); cr.line_to(mx - .8, 62); cr.stroke(); cr.set_source_rgba(*c2, .6); cr.set_line_width(max(.2, .9 / s)); [(cr.move_to(mx + q, D * .8), cr.line_to(mx - .6, 56)) for q in (-9, 9)]; cr.stroke()
    if cabins:
        def house(x0, x1, y0, y1): cr.set_source_rgb(*hexc('#E3D8BE')); cr.rectangle(x0, y0, x1 - x0, y1 - y0); cr.fill(); cr.set_source_rgb(*hexc('#8B3A28')); cr.rectangle(x0 - .8, y1, x1 - x0 + 1.6, .9); cr.fill()
        house(8, 38, D * .78, 19.5); house(14, 30, 20.4, 26); house(108, 120, D * .9, 21); house(109.5, 118.5, 21.9, 27.5); cr.set_source_rgb(*hexc('#2C3D45')); [cr.rectangle(q, 14.4, 2.2, 2.8) for q in range(11, 36, 5)]; [cr.rectangle(q, 22.2, 2, 2.4) for q in (16, 20.5, 25)]; [cr.rectangle(q, 23.4, 1.8, 2.6) for q in (111, 114, 117)]; cr.fill(); cr.set_source_rgb(*hexc('#24211E')); cr.rectangle(20, 26.9, 5.2, 17); cr.fill()
    _hull(cr, L, D, c0, c1, c2, rail, s, None); cr.set_source_rgb(*mix(c1, c2, .5)); cr.rectangle(-3, .3, 6, 8); cr.fill(); cr.restore()


def galleon(cr, x, y, s, a=1.0, c='#FBF3E2'):
    """A sign for a big old warship: high stern, three masts (the Vasa)."""
    cr.save(); cr.translate(x, y); cr.scale(s, s); cr.set_source_rgba(*hexc(c), a); cr.move_to(-62, -34); cr.line_to(-44, -30); cr.line_to(-30, -10); cr.line_to(34, -8); cr.line_to(52, -18); cr.line_to(78, -30); cr.line_to(56, -4); cr.line_to(46, 16); cr.line_to(-46, 16); cr.line_to(-56, -6); cr.close_path(); cr.fill(); cr.set_line_width(2.8)
    for mx, h in ((-34, 62), (0, 84), (34, 70)): cr.move_to(mx, -8); cr.line_to(mx, -h); [(cr.move_to(mx - w, -h * f), cr.line_to(mx + w, -h * f)) for f, w in ((.55, 15), (.80, 10))]; cr.stroke()
    cr.restore()


def chain(cr, x0, y0, x1, y1, w=5, c='#C9B892', a=1.0, sag=0.0):
    """A steel cable or a rope."""
    P = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)) for u in np.linspace(0, 1, 24)]
    for wd, col, al in ((w + 3, hexc('#15120E'), .55), (w, hexc(c), 1), (w * .35, (1, 1, 1), .35)): cr.set_source_rgba(*col, al * a); cr.set_line_width(wd); cr.set_line_cap(cairo.LINE_CAP_ROUND); poly(cr, P, False); cr.stroke()
