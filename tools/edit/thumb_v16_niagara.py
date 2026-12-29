"""New thumbnail for video 16: the real bridge (HAER MI-329-2, Library of Congress, public domain) in a storm, water from the owner's paintings. 14 TIMES NIAGARA:
on 1 November 1973 about 85,000 cubic meters a second ran through the Straits; the Niagara River carries 5,987 on average from March to August (IJC): 14.2 times."""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; F2 = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'; W, H = 1280, 720
rd = lambda p: cv2.imread(os.path.join(R, p)).astype(np.float32)[..., ::-1] / 255; y, x = np.mgrid[0:H, 0:W].astype(np.float32)
b = rd('research/video-16-mackinac/pictures/loc-haer-mi-329-2-bridge-looking-south-2000.jpg'); x0, w = 1010, 1780; h = w * 9 / 16; y0 = 1510 - .60 * h; b = cv2.resize(b[int(y0):int(y0 + h), x0:x0 + w], (W, H), interpolation=cv2.INTER_AREA).mean(2); b = np.clip(b / .80, 0, 1)
s = rd('video-20/images/016.jpg'); s = cv2.resize(s[0:int(s.shape[0] * .22), int(s.shape[1] * .30):int(s.shape[1] * .70)][:, ::-1], (W, 470), interpolation=cv2.INTER_AREA); s = np.vstack([s, np.repeat(s[-1:], H - 470, 0)]); s = cv2.GaussianBlur(s, (0, 0), .8)
sky = np.clip(s * 2.3 + .03, 0, 1) * np.float32((.80, 1.0, 1.10)); glow = np.exp(-((x - 880) / 380) ** 2 - ((y - 330) / 260) ** 2)[..., None]; sky = np.clip(cv2.GaussianBlur(sky.astype(np.float32), (0, 0), 2) + glow * np.float32((.62, .64, .60)), 0, 1); top = sky * (b ** 2.9)[..., None]
sea = rd('video-19/images/027.jpg'); sh, sw = sea.shape[:2]; sea = cv2.resize(sea[int(.60 * sh):, int(.02 * sw):int(.98 * sw)], (W, H - 408), interpolation=cv2.INTER_CUBIC); sea = np.clip((sea - .30) * 1.35 + .33, 0, 1) * np.float32((.72, 1.02, 1.16)); sea = np.vstack([np.zeros((408, W, 3), np.float32), sea]); sea += np.exp(-((x - 860) / 330) ** 2 - ((y - 430) / 120) ** 2)[..., None] * np.float32((.24, .24, .20)) * (y > 408)[..., None]
m = np.clip((y - 424 - 7 * np.sin(x / 47) - 5 * np.sin(x / 19 + 1)) / 14, 0, 1)[..., None]; o = top * (1 - m) + sea * m
r = np.random.default_rng(16); rain = np.zeros((H, W), np.float32)
for _ in range(520): px, py, l = r.uniform(-60, W), r.uniform(-20, H), r.uniform(14, 40); cv2.line(rain, (int(px), int(py)), (int(px + l * .5), int(py + l)), float(r.uniform(.10, .34)), 1, cv2.LINE_AA)
o = np.clip(o + cv2.GaussianBlur(rain, (0, 0), .7)[..., None] * .55, 0, 1); v = 1 - .42 * np.clip(np.hypot((x - 760) / 900, (y - 380) / 520) - .5, 0, 1); o = np.clip(o * v[..., None], 0, 1)
im = Image.fromarray((o * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 110, 2)).convert('RGBA')
def words(im, L, x, y, size, gap=.93):
    f = ImageFont.truetype(F, size); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    for i, (l, _) in enumerate(L): d.text((x + 5, y + i * size * gap + 7), l, font=f, fill=(0, 0, 0, 235), stroke_width=9, stroke_fill=(0, 0, 0, 235))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(7))); d = ImageDraw.Draw(im)
    for i, (l, q) in enumerate(L): d.text((x, y + i * size * gap), l, font=f, fill=q, stroke_width=4, stroke_fill='#0B1016')
    return im
im = words(im, [('14 TIMES', '#FFFFFF'), ('NIAGARA', '#FFD21F')], 34, 10, 138); d = ImageDraw.Draw(im); f = ImageFont.truetype(F2, 17); d.rounded_rectangle((24, 678, 158, 706), 5, fill=(8, 10, 16, 215)); d.text((34, 682), 'ILLUSTRATION', font=f, fill='#FFFFFF')
im.convert('RGB').save(os.path.join(R, 'video-16/thumbnails/thumb-5-14-times-niagara.jpg'), quality=93)
