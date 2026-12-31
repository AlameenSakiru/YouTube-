"""Video 22: first thumbnail idea, from the real photo of 3 December 1924 (National Archives, NAID 235900847, page 136).
    python3 video-22/thumbnails/make_idea.py"""
import importlib.util, os, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H))
s = importlib.util.spec_from_file_location('t21', os.path.join(R, 'video-21/thumbnails/make_thumbs.py')); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
from PIL import ImageDraw, ImageFont
a = cv2.imread(os.path.join(R, 'video-22/photos/exhibit-136.jpg')); print(a.shape)
x0, y0, w = 230, 330, 2150; h = int(w * 720 / 1280); a = a[y0:y0 + h, x0:x0 + w]; a = cv2.resize(a, (1280, 720), interpolation=cv2.INTER_AREA).astype(np.float32)
g = cv2.GaussianBlur(a.mean(2), (0, 0), 1.0); g = np.clip((g - 62) / (205 - 62), 0, 1) ** 1.18; g = np.clip(g + .55 * (g - cv2.GaussianBlur(g, (0, 0), 14)), 0, 1)
lo, mi, hi = np.float32((34, 22, 12)), np.float32((150, 118, 84)), np.float32((236, 226, 205)); k = g[..., None]; c = np.where(k < .5, lo + (mi - lo) * k * 2, mi + (hi - mi) * (k - .5) * 2)
yy, xx = np.mgrid[0:720, 0:1280].astype(np.float32); c *= (1 - .38 * np.clip(1 - yy / 330, 0, 1))[..., None]; im = t.rgb(c)
t.words(im, [('SUNK ON', 40, 178, 158, t.WHITE), ('PURPOSE?', 40, 700, 176, t.YEL)])
d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 24); s_ = 'REAL PHOTO, 1924'; w_ = d.textlength(s_, font=f); d.rectangle((1258 - w_ - 24, 20, 1258, 60), fill=(200, 30, 30)); d.text((1258 - w_ - 12, 26), s_, font=f, fill='white')
im.save(os.path.join(H, 'idea-1-real-photo.jpg'), quality=92, subsampling=0)
