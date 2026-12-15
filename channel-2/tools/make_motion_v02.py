"""Motion clips for Last Sounding video 02 (3840x2160, 30 fps, H.264).

usage: python3 make_motion_v02.py OUT_DIR
Writes OUT_DIR/motion/v01_sounding-line_22s.mp4: the opening. A sounding line
drops through dark water to the seabed, nearly forty metres down, as the
narration opens. No diver, no wreck and no re-enactment: the depth is the only
fact it shows ("nearly forty metres", from the script's sources).
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import W, H, OX, SERIF, COND, COND_M, font, draw_text, text_width, sounding_x
from make_motion import Clip, ease, FPS

PALE = (236, 228, 210)
DIM = (150, 160, 160)
TOP, BED = 300, 1890          # y of the surface and of 40 m
SEABED_M = 38.6               # where the weight lands: "nearly forty metres"
LINE_X = W * 0.70


def y_of(m):
    return TOP + (BED - TOP) * m / 40


def water():
    """Dark water: lighter under the surface, near black at depth, faint sediment at the bottom."""
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array((44, 70, 78), np.float32)
    deep = np.array((10, 16, 22), np.float32)
    k = np.clip((yy * H - TOP) / (BED - TOP), 0, 1) ** 0.7
    img = top * (1 - k[..., None]) + deep * k[..., None]
    img = np.broadcast_to(img, (H, W, 3)).copy()
    above = (np.arange(H) < TOP)[:, None]
    img[np.broadcast_to(above, (H, W))] = (58, 86, 94)
    rng = np.random.default_rng(5)
    sb = int(y_of(SEABED_M))
    n = rng.normal(0, 1, (H - sb) // 8 + 1)
    ridge = (np.convolve(n, np.ones(40) / 40, mode="same") * 30).astype(int)
    xs = np.arange(W)
    surf = sb + np.interp(xs, np.linspace(0, W, len(ridge)), ridge) * 0.6
    mask = np.arange(H)[:, None] >= surf[None, :]
    sed = np.array((40, 38, 32), np.float32)
    img[mask] = img[mask] * 0.35 + sed * 0.65
    noise = rng.normal(0, 3.0, (H, W, 1)).astype(np.float32)
    img += noise
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(out)
    d.line([(0, TOP), (W, TOP)], fill=(150, 176, 180), width=4)
    return out


def rays():
    lay = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(9)
    for _ in range(7):
        x = rng.uniform(300, W - 300)
        w = rng.uniform(80, 220)
        d.polygon([(x - w, TOP), (x + w, TOP), (x + w * 3 + 500, H * 0.8), (x - w + 300, H * 0.8)], fill=int(rng.uniform(16, 30)))
    return lay.filter(ImageFilter.GaussianBlur(70))


def scale_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = 300
    d.line([(x, TOP), (x, BED)], fill=DIM + (200,), width=4)
    f = font(COND_M, 48)
    for m in range(0, 41, 5):
        y = y_of(m)
        L = 46 if m % 10 == 0 else 24
        d.line([(x, y), (x + L, y)], fill=DIM + (220,), width=4)
        if m % 10 == 0:
            draw_text(d, x - 30, y + 17, f"{m} M", f, DIM + (230,), tracking=4, align="r")
    draw_text(d, x + 70, TOP - 36, "SURFACE", font(COND, 40), DIM + (220,), tracking=8)
    draw_text(d, W - 150, H - 110, "ILLUSTRATION", font(COND, 38), DIM + (200,), tracking=8, align="r")
    return lay


def text_layer(lines, x, y):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for txt, f, col, tr, dy in lines:
        draw_text(d, x, y + dy, txt, f, col, tracking=tr)
    return lay


def with_alpha(lay, a):
    if a >= 1:
        return lay
    r, g, b, al = lay.split()
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * a))))


def sounding_line(out, dur=22.5):
    bg = water()
    ray = rays()
    scale = scale_layer()
    card = text_layer([("Banten Bay, Java, Indonesia", font(SERIF, 150), PALE, 0, 0),
                       ("10 JUNE 2014", font(COND, 66), (200, 190, 170), 14, 120)], 620, 640)
    land = text_layer([("NEARLY 40 METRES", font(COND, 56), PALE, 12, 0)], LINE_X + 120, y_of(SEABED_M) - 130)
    name = text_layer([("USS HOUSTON (CA-30)", font(COND, 72), PALE, 14, 0),
                       ("LOST 1 MARCH 1942", font(COND_M, 50), (200, 190, 170), 10, 80)],
                      LINE_X + 120, y_of(SEABED_M) - 330)
    rng = np.random.default_rng(3)
    N = 130
    px, py = rng.uniform(0, W, N), rng.uniform(TOP, y_of(SEABED_M), N)
    ps, pa, ph = rng.uniform(1.5, 4, N), rng.uniform(18, 60, N), rng.uniform(0, 6.28, N)
    vy = rng.uniform(6, 22, N)
    clip = Clip(os.path.join(out, "motion", "v01_sounding-line_22s.mp4"))
    t_drop0, t_drop1 = 2.0, 12.0
    for i in range(int(dur * FPS)):
        t = i / FPS
        k = 0.5 + 0.5 * math.sin(t * 0.5)
        img = Image.composite(Image.new("RGB", (W, H), (110, 140, 145)), bg, ray.point(lambda v: int(v * (0.6 + 0.4 * k))))
        img = img.convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        # marine snow
        yy = (py + vy * t - TOP) % (y_of(SEABED_M) - TOP) + TOP
        xx = px + 18 * np.sin(t * 0.4 + ph)
        for x, y, s, a in zip(xx, yy, ps, pa):
            d.ellipse([x - s, y - s, x + s, y + s], fill=(200, 210, 205, int(a)))
        img.alpha_composite(scale)
        # the line and the lead
        p = ease((t - t_drop0) / (t_drop1 - t_drop0))
        y = TOP - 160 + (y_of(SEABED_M) - 90 - (TOP - 160)) * p
        d = ImageDraw.Draw(img, "RGBA")
        d.line([(LINE_X, 0), (LINE_X, y)], fill=PALE + (235,), width=6)
        d.polygon([(LINE_X - 24, y), (LINE_X + 24, y), (LINE_X + 17, y + 90), (LINE_X - 17, y + 90)], fill=PALE)
        # depth marker on the scale follows the lead
        m = max(0.0, (y + 90 - TOP) / (BED - TOP) * 40)
        ym = y_of(min(m, 40))
        d.polygon([(300 + 60, ym), (300 + 90, ym - 16), (300 + 90, ym + 16)], fill=OX)
        # landing: the channel's X, then the labels
        if t > t_drop1:
            a = ease((t - t_drop1) / 0.35)
            sounding_x(d, LINE_X, y_of(SEABED_M) + 40, 44 * a + 1, OX + (int(255 * a),), width=16)
            img.alpha_composite(with_alpha(land, ease((t - t_drop1 - 0.3) / 0.8)))
        if t > 13.2:
            img.alpha_composite(with_alpha(name, ease((t - 13.2) / 1.0)))
        img.alpha_composite(with_alpha(card, ease((t - 0.6) / 1.4)))
        img = img.convert("RGB")
        if t < 1.0:
            img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, ease(t / 1.0))
        clip.add(img)
    clip.close()


if __name__ == "__main__":
    sounding_line(sys.argv[1])
