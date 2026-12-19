"""Video 04 thumbnail: "UP TO 95% GONE" over a drawn cruiser on the seabed.

usage: python3 thumb_v04.py OUT.jpg
All channel-drawn: dark water, a seabed, the same simplified cruiser outline the
film uses (not a plan of any ship), shown as a dashed outline with a few solid
sections left. No photo, no AI. 1280x720, drawn at 2x and reduced.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_cards_v04 import cruiser, dash_poly  # noqa: E402

W, H = 2560, 1440
CREAM = (246, 238, 222)
AMBER = (238, 176, 64)
OXB = (190, 62, 56)
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"


def water():
    rng = np.random.default_rng(4)
    yy = np.linspace(0, 1, H)[:, None, None]
    xx = np.linspace(0, 1, W)[None, :, None]
    top = np.array((22, 48, 62), np.float32)
    deep = np.array((7, 14, 20), np.float32)
    k = np.clip(yy * 1.05, 0, 1) ** 0.9
    img = top * (1 - k) + deep * k
    img = img + 10 * np.exp(-((xx - 0.72) / 0.25) ** 2) * (1 - k)     # a little light from above, right
    img = np.broadcast_to(img, (H, W, 3)).copy()
    img += rng.normal(0, 3.2, (H, W, 1))
    return img


def build(out):
    a = water()
    bed = 1180
    rng = np.random.default_rng(7)
    n = rng.normal(0, 1, W // 16 + 1)
    ridge = np.convolve(n, np.ones(30) / 30, mode="same") * 40
    surf = bed + np.interp(np.arange(W), np.linspace(0, W, len(ridge)), ridge)
    mask = np.arange(H)[:, None] >= surf[None, :]
    sand = np.array((52, 47, 40), np.float32)
    a[mask] = a[mask] * 0.2 + sand * 0.8
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

    # the ship: dashed outline where she was, a few solid sections left on the bed
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    L, x0, wl = 1900, 560, bed - 30
    cruiser(d, x0, wl, L, ink=OXB + (255,), width=13, dashed=True)
    s = L / 170
    for px, w, tilt in ((x0 + 22 * s, 9 * s, 10), (x0 + 112 * s, 7 * s, -14)):
        pts = [(px, wl - 26 + tilt), (px + w, wl - 34 - tilt), (px + w + 8, wl + 40), (px - 6, wl + 44)]
        d.polygon(pts, fill=(196, 186, 164, 255))
        d.line(pts + [pts[0]], fill=(30, 30, 30, 255), width=6)
    img = Image.alpha_composite(img, lay)

    # words
    F = ImageFont.truetype(BLACK, 330)
    FU = ImageFont.truetype(BLACK, 120)
    FS = ImageFont.truetype(BOLD, 46)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    x, y = 96, 60
    ds.text((x + 10, y + 14), "UP TO", font=FU, fill=(0, 0, 0, 220))
    ds.text((x + 10, y + 124), "95% GONE", font=F, fill=(0, 0, 0, 220))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img)
    d.text((x, y), "UP TO", font=FU, fill=CREAM)
    w95 = d.textlength("95% ", font=F)
    d.text((x, y + 110), "95%", font=F, fill=AMBER)
    d.text((x + w95, y + 110), "GONE", font=F, fill=CREAM)
    d.text((W - 96, H - 70), "DE RUYTER · JAVA · THE JAVA SEA", font=FS, fill=CREAM, anchor="rs")
    img = img.convert("RGB").resize((1280, 720), Image.LANCZOS)
    img.save(out, quality=92)
    print("wrote", out, os.path.getsize(out) // 1024, "KB")


if __name__ == "__main__":
    build(sys.argv[1])
