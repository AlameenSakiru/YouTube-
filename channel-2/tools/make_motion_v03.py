"""Motion clips for Last Sounding video 03 (3840x2160, 30 fps, H.264).

usage: python3 make_motion_v03.py OUT_DIR
Writes, under OUT_DIR/motion/:
  v01_sounding-line_22s.mp4  the opening: a sounding line drops through dark water to the seabed,
                             about 180 feet down, off Destin, Florida, on 11 November 2026.
  v10_sounding-line_10s.mp4  chapter 10: the same line drops to 180 ft and stops.
No ship, no wreck, no diver: the depth is the only fact either clip shows
("about a hundred and eighty feet", from the script's sources). Both are
labelled ILLUSTRATION. Built like video 02's opening, with a scale in feet.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import W, H, OX, SERIF, COND, COND_M, font, draw_text, sounding_x
from make_motion import Clip, ease, FPS

PALE = (236, 228, 210)
WARM = (200, 190, 170)
DIM = (150, 160, 160)
TOP, BED = 300, 1890          # y of the surface and of 200 ft
SCALE_FT = 200
SEABED_FT = 180
LINE_X = W * 0.70


def y_of(ft):
    return TOP + (BED - TOP) * ft / SCALE_FT


def water():
    """Night water: dark under the surface, near black at depth, faint sediment at the bottom."""
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array((30, 50, 60), np.float32)
    deep = np.array((8, 13, 18), np.float32)
    k = np.clip((yy * H - TOP) / (BED - TOP), 0, 1) ** 0.7
    img = top * (1 - k[..., None]) + deep * k[..., None]
    img = np.broadcast_to(img, (H, W, 3)).copy()
    above = (np.arange(H) < TOP)[:, None]
    img[np.broadcast_to(above, (H, W))] = (24, 32, 44)
    rng = np.random.default_rng(5)
    sb = int(y_of(SEABED_FT))
    n = rng.normal(0, 1, (H - sb) // 8 + 1)
    ridge = (np.convolve(n, np.ones(40) / 40, mode="same") * 30).astype(int)
    surf = sb + np.interp(np.arange(W), np.linspace(0, W, len(ridge)), ridge) * 0.6
    mask = np.arange(H)[:, None] >= surf[None, :]
    sed = np.array((36, 34, 30), np.float32)
    img[mask] = img[mask] * 0.35 + sed * 0.65
    img += rng.normal(0, 3.0, (H, W, 1)).astype(np.float32)
    out = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    ImageDraw.Draw(out).line([(0, TOP), (W, TOP)], fill=(120, 146, 152), width=4)
    return out


def rays():
    lay = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lay)
    rng = np.random.default_rng(9)
    for _ in range(7):
        x = rng.uniform(300, W - 300)
        w = rng.uniform(80, 220)
        d.polygon([(x - w, TOP), (x + w, TOP), (x + w * 3 + 500, H * 0.8), (x - w + 300, H * 0.8)],
                  fill=int(rng.uniform(8, 16)))
    return lay.filter(ImageFilter.GaussianBlur(70))


def scale_layer():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = 300
    d.line([(x, TOP), (x, BED)], fill=DIM + (200,), width=4)
    f = font(COND_M, 48)
    for ft in range(0, SCALE_FT + 1, 20):
        y = y_of(ft)
        L = 46 if ft % 40 == 0 else 24
        d.line([(x, y), (x + L, y)], fill=DIM + (220,), width=4)
        if ft % 40 == 0:
            draw_text(d, x - 30, y + 17, f"{ft} FT", f, DIM + (230,), tracking=4, align="r")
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
    return Image.merge("RGBA", (r, g, b, al.point(lambda v: int(v * max(0.0, a)))))


def sounding_line(path, dur, t_drop0, t_drop1, card=None, labels=(), card_t=0.6, fade_in=True):
    """labels: (time, layer) pairs that fade in after the landing."""
    bg = water()
    ray = rays()
    scale = scale_layer()
    rng = np.random.default_rng(3)
    N = 130
    px, py = rng.uniform(0, W, N), rng.uniform(TOP, y_of(SEABED_FT), N)
    ps, pa, ph = rng.uniform(1.5, 4, N), rng.uniform(14, 46, N), rng.uniform(0, 6.28, N)
    vy = rng.uniform(6, 22, N)
    clip = Clip(path)
    land_y = y_of(SEABED_FT)
    for i in range(int(dur * FPS)):
        t = i / FPS
        k = 0.5 + 0.5 * math.sin(t * 0.5)
        img = Image.composite(Image.new("RGB", (W, H), (90, 116, 124)), bg,
                              ray.point(lambda v: int(v * (0.6 + 0.4 * k))))
        img = img.convert("RGBA")
        d = ImageDraw.Draw(img, "RGBA")
        yy = (py + vy * t - TOP) % (land_y - TOP) + TOP
        xx = px + 18 * np.sin(t * 0.4 + ph)
        for x, y, s, a in zip(xx, yy, ps, pa):
            d.ellipse([x - s, y - s, x + s, y + s], fill=(200, 210, 205, int(a)))
        img.alpha_composite(scale)
        p = ease((t - t_drop0) / (t_drop1 - t_drop0))
        y = TOP - 160 + (land_y - 90 - (TOP - 160)) * p
        d = ImageDraw.Draw(img, "RGBA")
        d.line([(LINE_X, 0), (LINE_X, y)], fill=PALE + (235,), width=6)
        d.polygon([(LINE_X - 24, y), (LINE_X + 24, y), (LINE_X + 17, y + 90), (LINE_X - 17, y + 90)], fill=PALE)
        ft = max(0.0, (y + 90 - TOP) / (BED - TOP) * SCALE_FT)
        ym = y_of(min(ft, SCALE_FT))
        d.polygon([(360, ym), (390, ym - 16), (390, ym + 16)], fill=OX)
        if t > t_drop1:
            a = ease((t - t_drop1) / 0.35)
            sounding_x(d, LINE_X, land_y + 40, 44 * a + 1, OX + (int(255 * a),), width=16)
        for t0, lay in labels:
            if t > t0:
                img.alpha_composite(with_alpha(lay, ease((t - t0) / 0.9)))
        if card is not None:
            img.alpha_composite(with_alpha(card, ease((t - card_t) / 1.4)))
        img = img.convert("RGB")
        if fade_in and t < 1.0:
            img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, ease(t / 1.0))
        clip.add(img)
    clip.close()


def build(out):
    mdir = os.path.join(out, "motion")
    os.makedirs(mdir, exist_ok=True)
    lx, ly = LINE_X + 120, y_of(SEABED_FT)
    depth = text_layer([("ABOUT 180 FEET", font(COND, 56), PALE, 12, 0)], lx, ly - 130)
    upright = text_layer([("LANDED UPRIGHT", font(COND, 72), PALE, 14, 0)], lx, ly - 330)
    card = text_layer([("Off Destin, Florida", font(SERIF, 150), PALE, 0, 0),
                       ("11 NOVEMBER 2026", font(COND, 66), WARM, 14, 120)], 620, 640)
    # opening: follows the photo of her bow (about 8 s in), so it starts mid-scene with no fade from black.
    # The line drops as the narration says "went under" and lands on "about 180 feet down".
    sounding_line(os.path.join(mdir, "v01_sounding-line_22s.mp4"), 22.0, 0.4, 15.2, card,
                  [(15.5, depth), (18.9, upright)], card_t=0.2, fade_in=False)
    gone = text_layer([("11 NOVEMBER 2026", font(COND, 72), PALE, 14, 0),
                       ("BY ABOUT 9 P.M. LOCAL TIME", font(COND_M, 50), WARM, 10, 80)], lx, ly - 330)
    sounding_line(os.path.join(mdir, "v10_sounding-line_10s.mp4"), 10.0, 0.8, 6.5, None,
                  [(6.8, depth), (7.4, gone)])


if __name__ == "__main__":
    build(sys.argv[1])
