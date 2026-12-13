"""Short motion clips for Last Sounding video 01 (3840x2160, 30 fps, H.264).

usage: python3 make_motion.py GFX_DIR
GFX_DIR must already hold maps/ from make_maps.py. Clips go to GFX_DIR/motion/.
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import W, H, INK, OX, SERIF, COND, font, paper, frame, draw_text, text_width, cap_height
import make_maps as mm
import make_cards as mc

FPS = 30


class Clip:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.path = path
        self.p = subprocess.Popen(
            ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
             "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
        self.n = 0

    def add(self, img, times=1):
        b = img.convert("RGB").tobytes()
        for _ in range(times):
            self.p.stdin.write(b)
            self.n += 1

    def close(self):
        self.p.stdin.close()
        self.p.wait()
        print("wrote", os.path.basename(self.path), f"{self.n / FPS:.1f}s")


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def blend(a, b, t):
    return Image.blend(a.convert("RGB"), b.convert("RGB"), ease(t))


# ------------------------------------------------------------ 1. brand sting, 3 s

def sting(out):
    bg = frame(paper())
    clip = Clip(os.path.join(out, "v01_sting_3s.mp4"))
    cx, top, bottom = W / 2, 80, 900
    title = "LAST SOUNDING"
    ft = font(SERIF, 230)
    for i in range(3 * FPS):
        t = i / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img, "RGBA")
        # the sounding line drops
        y = top + (bottom - top) * ease(t / 1.1)
        d.line([(cx, top), (cx, y)], fill=INK, width=6)
        d.polygon([(cx - 26, y), (cx + 26, y), (cx + 18, y + 90), (cx - 18, y + 90)], fill=INK)
        # the X strikes, one stroke then the other
        r = 70
        xy = (cx, bottom + 230)
        a = ease((t - 1.15) / 0.18)
        b = ease((t - 1.35) / 0.18)
        if a > 0:
            d.line([(xy[0] - r, xy[1] - r), (xy[0] - r + 2 * r * a, xy[1] - r + 2 * r * a)], fill=OX, width=26)
        if b > 0:
            d.line([(xy[0] - r, xy[1] + r), (xy[0] - r + 2 * r * b, xy[1] + r - 2 * r * b)], fill=OX, width=26)
        # title fades in
        f = ease((t - 1.7) / 0.6)
        if f > 0:
            layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            draw_text(ImageDraw.Draw(layer), cx, bottom + 560, title, ft, INK + (int(255 * f),), tracking=24,
                      align="c")
            img = img.convert("RGBA")
            img.alpha_composite(layer)
        clip.add(img)
    clip.close()


# ------------------------------------------------------------ 2. PLAN ONE, ACKNOWLEDGE, letter by letter

def plan_one(out):
    bg = frame(paper())
    text = "PLAN ONE, ACKNOWLEDGE"
    fk, fh = font(COND, 66), font(COND, 250)
    clip = Clip(os.path.join(out, "v03_plan-one_typed.mp4"))
    total_w = text_width(fh, text, 30)
    x0 = W / 2 - total_w / 2
    yb = H / 2 + cap_height(fh) / 2 + 40
    per = 0.11
    dur = 0.6 + per * len(text) + 2.0
    for i in range(int(dur * FPS)):
        t = i / FPS
        img = bg.copy()
        d = ImageDraw.Draw(img)
        draw_text(d, W / 2, H / 2 - 220, "6 APRIL 1917 · TO THE U.S. COAST GUARD", fk, OX, tracking=16, align="c")
        n = int(max(0, (t - 0.6) / per))
        shown = text[:n]
        draw_text(d, x0, yb, shown, fh, INK, tracking=30)
        if n < len(text) and int(t * 2.5) % 2 == 0:
            cx = x0 + text_width(fh, shown, 30) + (30 if shown else 0)
            d.rectangle([cx, yb + 20, cx + 110, yb + 34], fill=OX)
        clip.add(img)
    clip.close()


# ------------------------------------------------------------ 3. convoy illustration, 8 s

def convoy(out):
    bg = paper()
    clip = Clip(os.path.join(out, "v03_convoy-escort_8s.mp4"))
    n = 8 * FPS
    for i in range(n):
        clip.add(mc.convoy_still(i / (n - 1), bg=bg))
    clip.close()


# ------------------------------------------------------------ 4. finale: route from Gibraltar, peel off, X, depth

def _route_frame(base, chart, pts, upto, width):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    P = [chart.xy(*q) for q in pts]
    seg = list(zip(P[:-1], P[1:]))
    lens = [math.dist(a, b) for a, b in seg]
    total = sum(lens) * upto
    done = 0
    last = P[0]
    for (a, b), L in zip(seg, lens):
        if done >= total:
            break
        t = min(1, (total - done) / L)
        e = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        d.line([a, e], fill=OX, width=width)
        last = e
        done += L
    r = width * 0.9
    d.ellipse([last[0] - r, last[1] - r, last[0] + r, last[1] + r], fill=OX)
    clip = Image.new("L", (W, H), 0)
    ImageDraw.Draw(clip).rectangle([76, 76, W - 76, H - 76], fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(clip))))
    out = base.convert("RGBA")
    out.alpha_composite(lay)
    return out.convert("RGB")


def finale(gfx, out):
    maps = os.path.join(gfx, "maps")
    g_base = Image.open(os.path.join(maps, "m10_gibraltar-to-britain_base.png")).convert("RGB")
    c_empty = Image.open(os.path.join(maps, "m07_finale_0_empty.png")).convert("RGB")
    c_route = Image.open(os.path.join(maps, "m07_finale_a_route.png")).convert("RGB")
    c_x = Image.open(os.path.join(maps, "m07_finale_b_x.png")).convert("RGB")
    c_depth = Image.open(os.path.join(maps, "m07_finale_c_depth.png")).convert("RGB")
    g = mm.Chart(*mm.GIB)
    c = mm.Chart(*mm.CORNWALL)
    clip = Clip(os.path.join(out, "v10_finale_route-to-x.mp4"))
    # A: Gibraltar to the Western Approaches, 4 s, then a short hold
    for i in range(4 * FPS):
        clip.add(_route_frame(g_base, g, mm.HG_ROUTE, ease(i / (4 * FPS - 1)), 18))
    end_a = _route_frame(g_base, g, mm.HG_ROUTE, 1.0, 18)
    clip.add(end_a, FPS // 2)
    # B: dissolve to the Cornwall chart
    for i in range(FPS):
        clip.add(blend(end_a, c_empty, i / (FPS - 1)))
    # C: she peels off alone and the line stops, 3 s
    route = [mm.FINALE_ROUTE_START] + mm.PEEL
    for i in range(3 * FPS):
        clip.add(_route_frame(c_empty, c, route, ease(i / (3 * FPS - 1)), 20))
    clip.add(c_route, FPS)
    # D: the X, then the depth
    for i in range(int(0.6 * FPS)):
        clip.add(blend(c_route, c_x, i / (0.6 * FPS - 1)))
    clip.add(c_x, 2 * FPS)
    for i in range(int(0.6 * FPS)):
        clip.add(blend(c_x, c_depth, i / (0.6 * FPS - 1)))
    clip.add(c_depth, 4 * FPS)
    clip.close()


if __name__ == "__main__":
    gfx = sys.argv[1]
    out = os.path.join(gfx, "motion")
    which = sys.argv[2:] or ["sting", "plan_one", "convoy", "finale"]
    for w in which:
        if w == "finale":
            finale(gfx, out)
        else:
            globals()[w](out)
