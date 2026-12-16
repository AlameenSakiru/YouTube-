"""Video 03 thumbnail, step 1: cover the 1955 poster's own lettering with its own sea, and lift the
yellowed-paper cast. usage: python3 thumb_v03_poster_clean.py WORK_DIR  (writes WORK_DIR/poster_wb.jpg)"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
A = "/home/user/YouTube-/channel-2/video-03/images/archive/"
p = Image.open(A + "loc-usl-poster-1955.jpg").convert("RGB")
PW, PH = p.size
def box(x0, y0, x1, y1): return (int(PW*x0), int(PH*y0), int(PW*x1), int(PH*y1))
def patch(dst, src):
    """cover dst with the poster's own sea taken from src (same size), feathered edges"""
    s = p.crop(src); m = Image.new("L", s.size, 0); f = 40
    ImageDraw.Draw(m).rectangle((f, f, s.width - f, s.height - f), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(f / 2))
    p.paste(s, dst[:2], m)
# "EUROPE to AMERICA" (only the AMERICA line falls inside the crop): sea from just below it
h = int(PH*0.095)
patch(box(0.0, 0.095, 0, 0), box(0.0, 0.215, 0.49, 0.215+0.13))
patch(box(0.43, 0.095, 0, 0), box(0.27, 0.095, 0.27+0.14, 0.095+0.13))
# "by": sea from its right
patch(box(0.50, 0.645, 0, 0), box(0.72, 0.645, 0.72+0.22, 0.775))

# white balance: lift the yellowed paper cast (cream deck/wake toward a warm white)
a = np.asarray(p, np.float32)
hi = np.percentile(a.reshape(-1, 3), 99.0, axis=0)
lo = np.percentile(a.reshape(-1, 3), 1.0, axis=0)
tgt_hi = np.array([244, 238, 226], np.float32); tgt_lo = np.array([22, 24, 30], np.float32)
a = (a - lo) / (hi - lo) * (tgt_hi - tgt_lo) + tgt_lo
p2 = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
p2.save(sys.argv[1] + "/poster_wb.jpg", quality=92)
print(PW, PH, hi, lo)
