"""Video 03 thumbnail, step 2: "SUNK TO SAVE HER?" on the cleaned 1955 poster.
usage: python3 thumb_v03_poster.py WORK_DIR OUT.jpg"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
D = sys.argv[1] + "/"
p = Image.open(D + "poster_wb.jpg")
W, H = 1280, 720
ship = p.crop((0, int(p.height * 0.115), p.width, int(p.height * 0.735)))
ship = ship.resize((round(ship.width * H / ship.height), H), Image.LANCZOS)
# background: the poster's own sea grey, with the scan's grain
sea = np.asarray(p.crop((int(p.width*0.02), int(p.height*0.30), int(p.width*0.20), int(p.height*0.40))), np.float32)
col = np.median(sea.reshape(-1, 3), axis=0)
rng = np.random.default_rng(1)
navy = np.array([18, 30, 50], np.float32)
xx = np.linspace(0, 1, W)[None, :, None]
k = np.clip((xx - 0.30) / 0.30, 0, 1)
bg = navy * (1 - k) + col * 0.85 * k + rng.normal(0, 4, (H, W, 1))
img = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
x0 = W - ship.width
m = Image.new("L", ship.size, 255); md = ImageDraw.Draw(m)
for i in range(160): md.line([(i, 0), (i, H)], fill=int(255 * (i / 160) ** 1.5))
img.paste(ship, (x0, 0), m)
# a gentle shade behind the words
a = np.asarray(img, np.float32); x = np.linspace(0, 1, W)[None, :, None]
a *= 1 - 0.25 * np.clip(1 - x / 0.6, 0, 1)
img = Image.fromarray(a.astype(np.uint8)).convert("RGBA")
F = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", 124)
FS = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf", 26)
CREAM = (246, 238, 222)
lines = ["SUNK TO", "SAVE HER?"]
sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
for i, l in enumerate(lines): d.text((50, 34 + i * 124), l, font=F, fill=(0, 0, 0, 210))
img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(img)
for i, l in enumerate(lines): d.text((44, 26 + i * 124), l, font=F, fill=CREAM)
d.text((48, H - 52), "SS UNITED STATES · 1955 POSTER", font=FS, fill=CREAM)
img.convert("RGB").save(sys.argv[2], quality=92)
