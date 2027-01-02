"""thumb-6 (2 January 2027): click rate 2.8% with the car alone. The picture shows no ship and no lake, so people who like shipwrecks may take it for a film about cars.
Here both: the ship going down in 1924 on top (painting 030), her cars on the bottom today (painting 059), one waterline between them.
    python3 video-22/thumbnails/make_thumbs_3.py"""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; F2 = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
R = lambda n: cv2.imread(os.path.join(D, '../images/%s.jpg' % n)); W = lambda a, s, x0, y0: cv2.warpAffine(a, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (1280, 720), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
y, x = np.mgrid[0:720, 0:1280].astype(np.float32); L = 335                                     # the waterline
top = W(R('030'), .935, 4, 100); hsv = cv2.cvtColor(top, cv2.COLOR_BGR2HSV); hsv[..., 1] = np.clip(hsv[..., 1] * 1.5, 0, 1); top = np.clip((cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR) - .5) * 1.18 + .5, 0, 1)
s = 1.20; bot = W(R('059'), s, 120, 250 - L / s); k = np.exp(-(((x - 760) / 560) ** 2 + ((y - 560) / 230) ** 2))[..., None]; bot = np.clip(bot * (1 + .15) * (1 - k) + ((bot - .05) * 2.0 + .04) * np.float32((.88, 1, 1.08)) * k, 0, 1)
w = L + 9 * np.sin(x / 75) + 5 * np.sin(x / 31 + 1); m = np.clip((w - y) / 2 + .5, 0, 1)[..., None]; c = top * m + bot * (1 - m)
g = np.exp(-((y - w) / 5.5) ** 2)[..., None]; c = c * (1 - g) + np.float32((1, .98, .93)) * g; h = (np.clip(1 - (y - w) / 120, 0, 1) * (y > w))[..., None]; c = np.clip(c + h * np.float32((.16, .13, .02)), 0, 1)
im = Image.fromarray((cv2.cvtColor(c.astype(np.float32), cv2.COLOR_BGR2RGB) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 55, 3)); d = ImageDraw.Draw(im)
def tab(t, Y, z, bg, fg):
    f = ImageFont.truetype(F, z); w = d.textlength(t, font=f); X = 1280 - w - 40; b = f.getbbox(t); h = b[3] - b[1]; d.rectangle((X, Y, X + w + 40, Y + h + 36), fill=bg); d.text((X + 20, Y + 18 - b[1]), t, font=f, fill=fg)
tab('1924', 0, 92, '#FFFFFF', '#14181C'); tab('TODAY', 372, 92, '#C4261D', '#FFFFFF')
f = ImageFont.truetype(F2, 17); d.rectangle((24, 680, 158, 708), fill=(8, 10, 16)); d.text((34, 684), 'ILLUSTRATION', font=f, fill='#FFFFFF')
im.save(os.path.join(D, 'thumb-6-ship-and-cars.jpg'), quality=94)
