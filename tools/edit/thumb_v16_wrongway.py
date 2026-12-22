"""Video 16 replacement thumbnail (22 Dec 2026): the owner's own thumbnail (CC0 bridge photo) with WRONG WAY? in place of
AT THE SAME TIME?, the lower (return) arrow brought forward and the top arrow pushed back. Goes with the title
"A Hidden Current Near the Mackinac Bridge Runs Backward in Summer". No lake names, so the arrows make no compass claim."""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = '/home/user/YouTube-/video-16/thumbnails/'
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
src = cv2.imread(D + 'thumb-0-user-at-the-same-time.jpg')
H, W = src.shape[:2]

# 1. take the old words out: mask = the lettering plus its shadow, then fill from the sky around it
m = np.zeros((H, W), np.uint8); m[22:350, 40:850] = 255
# the sky is a smooth ramp: per row, blend the colour left of the words into the colour right of them
L = src[:, 4:34].mean(1); R = np.median(src[:, 856:930], 1)
x = np.clip((np.arange(W) - 30) / 850.0, 0, 1)[None, :, None]
ramp = L[:, None] * (1 - x) + R[:, None] * x
a = cv2.GaussianBlur(m, (0, 0), 7).astype(np.float32)[..., None] / 255
im = src * (1 - a) + ramp * a
# the far shore: the ramp smears it, so lay in a mirrored piece of the real shore from the right of the near tower
y0, y1 = 262, 352; n = 330; x1 = 944                                  # x1 = left edge of the near tower
patch = src[y0:y1, 1030:1030 + n][:, ::-1].astype(np.float32)
patch = np.concatenate([patch[:, ::-1], patch], 1)                    # twice as long, joined on its own edge
w = patch.shape[1]; xs = x1 - w
patch += (ramp[y0:y0 + 6, xs:x1].mean((0, 1)) - patch[:6].mean((0, 1)))[None, None] * np.linspace(1, 0, y1 - y0)[:, None, None]
al = np.ones((y1 - y0, w), np.float32)
al *= np.clip(np.arange(w) / 90, 0, 1)[None] * np.clip(np.arange(y1 - y0) / 14, 0, 1)[:, None] * np.clip((y1 - y0 - 1 - np.arange(y1 - y0)) / 14, 0, 1)[:, None]
al *= a[y0:y1, xs:x1, 0]                                              # only where the old words were
im[y0:y1, xs:x1] = im[y0:y1, xs:x1] * (1 - al[..., None]) + patch * al[..., None]

# 2. push the top arrow back, lift the lower one
yy = np.arange(H, dtype=np.float32)[:, None]
top = np.clip((yy - 585) / 20, 0, 1) * np.clip((838 - yy) / 12, 0, 1)
grey = im.mean(2, keepdims=True)
k = (0.50 * top)[..., None]
im = im * (1 - k) + (grey * 0.42 + np.array([46, 34, 14])) * k
low = np.clip((yy - 800) / 20, 0, 1)[..., None]
im = im * (1 + 0.10 * low)
im = Image.fromarray(im.clip(0, 255).astype(np.uint8)[..., ::-1]).convert('RGBA')

# 3. new words, two lines, bigger than the old ones
def line(txt, y, size, col, xl=58, shear=0.10):
    f = ImageFont.truetype(FONT, size); b = f.getbbox(txt)
    pad = 60; w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad
    t = Image.new('L', (w + 80, h), 0); ImageDraw.Draw(t).text((pad - b[0], pad - b[1]), txt, font=f, fill=255)
    t = t.transform(t.size, Image.AFFINE, (1, shear, -shear * h * 0.6, 0, 1, 0), Image.BICUBIC)
    sh = t.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(5))
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0))
    lay.paste(Image.new('RGBA', t.size, (0, 8, 20, 255)), (xl - pad + 7, y - pad + 9), sh)
    lay.paste(Image.new('RGBA', t.size, col + (255,)), (xl - pad, y - pad), t)
    im.alpha_composite(lay)
line('WRONG', 48, 212, (255, 255, 255))
line('WAY?', 222, 232, (255, 212, 0))
out = im.convert('RGB'); out.save(D + 'thumb-4-wrong-way.jpg', quality=92, optimize=True)
p = Image.new('RGB', (1280 + 360, 720), (24, 24, 24)); p.paste(out.resize((1280, 720), Image.LANCZOS), (0, 0)); p.paste(out.resize((336, 189), Image.LANCZOS), (1292, 40)); p.paste(out.resize((168, 94), Image.LANCZOS), (1292, 260))
p.save('/tmp/claude-0/s/729602691736/scratchpad/ww.jpg', quality=88)
