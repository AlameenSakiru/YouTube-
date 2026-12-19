"""Motion clip for Last Sounding video 04 (3840x2160, 30 fps, H.264).

usage: python3 make_motion_v04.py OUT_DIR
Writes OUT_DIR/motion/v01_sounding-line_14s.mp4: the opening. A sounding line
drops through dark water to the seabed, "more than sixty metres down" in the
Java Sea. No ship, no wreck, no diver: the depth is the only fact the clip
shows. Labelled ILLUSTRATION. Same drawing as video 03's opening, with a scale
in metres.
"""
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ls_style import W, H, SERIF, COND, COND_M, font, draw_text
import make_motion_v03 as mv

mv.SCALE_FT = 80      # the scale is in metres here; the names are kept from video 03
mv.SEABED_FT = 66     # "more than sixty metres down"


def scale_layer_m():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x = 300
    d.line([(x, mv.TOP), (x, mv.BED)], fill=mv.DIM + (200,), width=4)
    f = font(COND_M, 48)
    for m in range(0, mv.SCALE_FT + 1, 5):
        y = mv.y_of(m)
        L = 46 if m % 20 == 0 else 24
        d.line([(x, y), (x + L, y)], fill=mv.DIM + (220,), width=4)
        if m % 20 == 0:
            draw_text(d, x - 30, y + 17, f"{m} M", f, mv.DIM + (230,), tracking=4, align="r")
    draw_text(d, x + 70, mv.TOP - 36, "SURFACE", font(COND, 40), mv.DIM + (220,), tracking=8)
    draw_text(d, W - 150, H - 110, "ILLUSTRATION", font(COND, 38), mv.DIM + (200,), tracking=8, align="r")
    return lay


mv.scale_layer = scale_layer_m


def build(out):
    mdir = os.path.join(out, "motion")
    os.makedirs(mdir, exist_ok=True)
    lx, ly = mv.LINE_X + 120, mv.y_of(mv.SEABED_FT)
    depth = mv.text_layer([("MORE THAN 60 METRES", font(COND, 56), mv.PALE, 12, 0)], lx, ly - 130)
    card = mv.text_layer([("The Java Sea", font(SERIF, 150), mv.PALE, 0, 0),
                          ("NOVEMBER 2016", font(COND, 66), mv.WARM, 14, 120)], 620, 640)
    # the film's first frame: fades up from black. Timed to the recorded voice: the clip runs under
    # the first four lines (about 14 s) and the line lands as the narration reaches
    # "more than sixty metres down" (12.0 s)
    mv.sounding_line(os.path.join(mdir, "v01_sounding-line_14s.mp4"), 14.0, 0.6, 11.9, card,
                     [(12.1, depth)], card_t=0.8, fade_in=True)


if __name__ == "__main__":
    build(sys.argv[1])
