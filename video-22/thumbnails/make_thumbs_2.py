"""New formats for video 22 (1 January 2027, the owner: "we are basically still using same thumbnail format"). Every older thumbnail is one painting with big white and yellow words.
  thumb-3: one car, half new (painting 013, mirrored), half wreck (painting 058), a white line through the wheel, two small labels.
  thumb-4: the real photo of 3 December 1924 (negative 5) with a paper tag from the court.
    python3 video-22/thumbnails/make_thumbs_2.py"""
import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; F2 = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
new = cv2.flip(cv2.imread(os.path.join(D, '../images/013.jpg')), 1); old = cv2.imread(os.path.join(D, '../images/058.jpg'))
sx, sy = 1.20, 1.32; A = np.float32([[sx, 0, 803 - 796 * sx], [0, sy, 600 - 536 * sy]])                # the new car laid on the old one: wheel on wheel
s, x0, y0 = 1.255, 255, 168; V = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s], [0, 0, 1]]); AA = (V @ np.vstack([A, [0, 0, 1]]))[:2]
n = cv2.warpAffine(new, np.float32(AA), (1280, 720), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255; o = cv2.warpAffine(old, V[:2], (1280, 720), flags=cv2.INTER_CUBIC).astype(np.float32) / 255
y, x = np.mgrid[0:720, 0:1280].astype(np.float32); cx = (803 - x0) * s
hsv = cv2.cvtColor(n, cv2.COLOR_BGR2HSV); hsv[..., 1] = np.clip(hsv[..., 1] * 1.45, 0, 1); n = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR); n = np.clip((n - .05) * 1.20, 0, 1)
k = np.exp(-(((x - 850) / 420) ** 2 + ((y - 380) / 300) ** 2))[..., None]; o = np.clip(o * (1 - k) + ((o - .05) * 1.95 + .03) * np.float32((.86, 1, 1.1)) * k, 0, 1)
m = (x < cx).astype(np.float32)[..., None]; c = n * m + o * (1 - m); c = np.clip(c, 0, 1)
im = Image.fromarray((cv2.cvtColor(c.astype(np.float32), cv2.COLOR_BGR2RGB) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.6, 50, 3)); d = ImageDraw.Draw(im); d.rectangle((cx - 5, 0, cx + 5, 720), fill='white')
def tab(d, t, X, Y, z, bg, fg, al):
    f = ImageFont.truetype(F, z); w = d.textlength(t, font=f); X = X - w - 44 if al == 'r' else X; b = f.getbbox(t); h = b[3] - b[1]; d.rectangle((X, Y, X + w + 44, Y + h + 40), fill=bg); d.text((X + 22, Y + 20 - b[1]), t, font=f, fill=fg)
tab(d, '1924', 0, 0, 104, '#FFFFFF', '#14181C', 'l'); tab(d, 'TODAY', 1280, 0, 104, '#C4261D', '#FFFFFF', 'r')
def ill(d, t, X=24): f = ImageFont.truetype(F2, 17); w = d.textlength(t, font=f); d.rounded_rectangle((X, 680, X + w + 20, 708), 5, fill=(8, 10, 16)); d.text((X + 10, 684), t, font=f, fill='#FFFFFF')
ill(d, 'ILLUSTRATION'); im.save(os.path.join(D, 'thumb-3-half-new-half-wreck.jpg'), quality=94)
p = cv2.imread(os.path.join(D, '../real/neg05.jpg')); H, W = p.shape[:2]; print(W, H); w = .80 * W; h = w * 9 / 16; X, Y = .075 * W, .262 * H
q = cv2.resize(p[int(Y):int(Y + h), int(X):int(X + w)], (1280, 720), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY).astype(np.float32); lo, hi = np.percentile(g, (1, 99)); g = np.clip((g - lo) / (hi - lo), 0, 1) ** .95
q = (np.stack([g * .93, g * .98, g], -1) * 255).astype(np.uint8); im = Image.fromarray(cv2.cvtColor(q, cv2.COLOR_BGR2RGB)).convert('RGBA')
t = Image.new('RGBA', (660, 300), (0, 0, 0, 0)); e = ImageDraw.Draw(t); e.polygon([(70, 20), (640, 20), (640, 280), (70, 280), (10, 200), (10, 100)], fill='#EBCB8B', outline='#7A5A1E', width=5); e.ellipse((36, 120, 96, 180), fill='#B5382A'); e.ellipse((55, 139, 77, 161), fill='#2A1D12')
for s_, yy, zz in (('NEW CARS', 38, 92), ('INSIDE', 148, 92)): e.text((120, yy), s_, font=ImageFont.truetype(F, zz), fill='#1B1512')
t = t.rotate(5, expand=True, resample=Image.BICUBIC); sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 190), (566, 392), t.split()[3]); im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(t, (552, 376)); im = im.convert('RGB'); ill(ImageDraw.Draw(im), 'REAL PHOTO, DECEMBER 3, 1924'); im.save(os.path.join(D, 'thumb-4-real-photo-tag.jpg'), quality=94)
