"""Video 19 thumbnails (28 Dec 2026), made from the owner's Flow paintings.
1 WHERE'S THE REST?  the ship on a sunny day (032), but only her two ends, and a yellow tape measure across the hole
2 UPSIDE DOWN        her stern (015) with the name standing on its head, the robot's lamps on it
Small ILLUSTRATION label; the lower right corner stays free for YouTube's time.   python3 thumb_v19.py FOLDER_WITH_THE_32_PICTURES"""
import os, sys, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W, H = 1920, 1080
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')) + '/'; O = R + 'video-19/thumbnails/'; F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; YEL, WHI = (255, 212, 0), (255, 255, 255)


def up(i, s): z = cv2.resize(i, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(z, (0, 0), 2.2); return np.clip(cv2.addWeighted(z, 1.6, b, -.6, 0), 0, 255).astype(np.uint8)
def pil(i, bright=1.0, contrast=1.0, sat=1.0): im = Image.fromarray(cv2.cvtColor(i, cv2.COLOR_BGR2RGB)); return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(bright)).enhance(contrast)).enhance(sat).convert('RGBA')


def words(im, parts, y, size, stroke=13, x=None):
    f = ImageFont.truetype(F, size); d = ImageDraw.Draw(im); w = sum(d.textlength(t, font=f) for t, _ in parts); x = (W - w) / 2 if x is None else x; lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); g = ImageDraw.Draw(lay); q = x
    for t, c in parts: g.text((q + 8, y + 12), t, font=f, fill=(0, 0, 0, 235), stroke_width=stroke, stroke_fill=(0, 0, 0, 235)); q += d.textlength(t, font=f)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10))); q = x
    for t, c in parts: ImageDraw.Draw(im).text((q, y), t, font=f, fill=c, stroke_width=stroke, stroke_fill=(6, 10, 16)); q += d.textlength(t, font=f)


def label(im, xy):
    f = ImageFont.truetype('/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', 26); d = ImageDraw.Draw(im); w = d.textlength('ILLUSTRATION', font=f); d.rounded_rectangle((xy[0], xy[1], xy[0] + w + 28, xy[1] + 44), 6, fill=(8, 14, 22, 215)); d.text((xy[0] + 14, xy[1] + 7), 'ILLUSTRATION', font=f, fill=WHI)


def save(im, n):
    os.makedirs(O, exist_ok=True); im = im.convert('RGB'); q = 92
    while True:
        im.save(O + n, quality=q, optimize=True)
        if os.path.getsize(O + n) < 1_900_000 or q < 60: break
        q -= 4
    print(n, os.path.getsize(O + n) // 1024, 'KB')


def torn(x, y0, y1, amp, seed, n=9):
    """A torn edge: uneven teeth, some long, some short."""
    r = np.random.default_rng(seed); ys = np.sort(np.r_[y0, y1, r.uniform(y0 + 3, y1 - 3, n)]); return [(x + (r.uniform(.3, 1) if k % 2 else -r.uniform(.1, .7)) * amp, y) for k, y in enumerate(ys)]


def ends():
    """1: two ends of the ship, nothing between them."""
    b = cv2.imread(glob.glob(os.path.join(sys.argv[1], '031__*'))[0]).astype(np.float32); y0, y1 = 212, 597; L, R_, gap = (58, 430), (938, 1314), 146; n = (L[1] - L[0]) + gap + (R_[1] - R_[0]); s = W / n; hh = int(np.ceil(H / s))
    # sky and water without the ship: the strip between her houses, the hull painted over with the water above it
    v = cv2.GaussianBlur(b, (1, 0), sigmaX=.01, sigmaY=22); u = np.linspace(0, 1, 84)[None, :, None]; b[:, 646:730] -= v[:, 646:730] - (v[:, 636:646].mean(1, keepdims=True) * (1 - u) + v[:, 730:740].mean(1, keepdims=True) * u); c = b[:, 300:930].copy()   # the fold of the paper goes
    wave = c[508:592] - cv2.GaussianBlur(c[508:592], (0, 0), sigmaX=60, sigmaY=14); u = np.linspace(0, 1, 104)[:, None, None]; top, bot = cv2.GaussianBlur(c[384:398].mean(0, keepdims=True), (61, 1), 0), cv2.GaussianBlur(c[502:512].mean(0, keepdims=True), (61, 1), 0); c[398:502] = top * (1 - u) + bot * u + np.vstack([wave[::-1], wave])[:104, ::-1] * (.45 + .55 * u); q = np.linspace(0, 1, 12)[:, None, None]; c[392:404] = cv2.GaussianBlur(c[392:404], (0, 0), sigmaX=1, sigmaY=3) * .6 + c[392:404] * .4
    v = cv2.GaussianBlur(c, (0, 0), sigmaX=3, sigmaY=30); c = np.clip(c - (v - cv2.GaussianBlur(v, (0, 0), sigmaX=90, sigmaY=1)), 0, 255)                      # the fold of the paper goes
    bg = np.hstack([c, c[:, ::-1]])[:, 90:90 + n]; low = bg[508:592]; end = cv2.GaussianBlur(bg[580:597].mean(0, keepdims=True), (201, 1), 0); w2 = low - cv2.GaussianBlur(low, (0, 0), sigmaX=60, sigmaY=14); bg = np.vstack([bg[y0:y1], end + np.vstack([w2[::-1], w2, w2[::-1]])[:max(0, hh - (y1 - y0))]])[:hh]
    # her two ends: everything that isn't blue
    B, G, R1 = cv2.split(cv2.GaussianBlur(b, (0, 0), .6)); ship = np.clip((34 - (B - R1)) / 16, 0, 1); yy, xx = np.mgrid[0:768, 0:1376].astype(np.float32); ship[:322] *= ((np.abs(xx[:322] - 217) < 5) | (np.abs(xx[:322] - 1139) < 9)); ship[:250] = 0; ship[:304, 700:] = 0; ship[390:414, 1016:1040] = 0; ship[:, 60:112] *= (yy[:, 60:112] > 440); hull = np.zeros(b.shape[:2], np.uint8)
    cv2.fillPoly(hull, [np.int32([(112, 393), (300, 412), (930, 412), (1110, 424), (1277, 412), (1277, 430), (1255, 455), (1180, 470), (900, 479), (600, 482), (330, 486), (200, 484), (130, 470), (112, 462)])], 1); ship = np.maximum(ship, hull); ship[486:] *= np.clip((512 - yy[486:]) / 26, 0, 1)
    refl = np.clip((yy - 478) / 8, 0, 1) * np.clip((566 - yy) / 50, 0, 1) * .85; canvas, o = bg.copy(), None
    for (a, z), x0, side, sd in ((L, 0, 1, 11), (R_, n - (R_[1] - R_[0]), -1, 23)):
        w = z - a; e = z - 34 if side > 0 else a + 34; P = torn(e, 409, 487, 24 * side, sd, 7); far = torn(e + 20 * side, 414, 480, 14 * side, sd + 1, 6); back = a - 5 if side > 0 else z + 5; m, m2 = np.zeros(b.shape[:2], np.uint8), np.zeros(b.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.int32(np.array([(back, 200)] + [(P[0][0], 200)] + P + [(P[-1][0], 600), (back, 600)]) * 16)], 255, cv2.LINE_AA, 4); cv2.fillPoly(m2, [np.int32(np.array([(e - 30 * side, 414)] + far + [(e - 30 * side, 480)]) * 16)], 255, cv2.LINE_AA, 4); m, m2 = m.astype(np.float32) / 255, m2.astype(np.float32) / 255
        S = slice(x0, x0 + w); C = lambda q: q[y0:y1, a:z]; f = np.clip((e - xx) * side / 60, 0, 1); q = canvas[:y1 - y0, S]; r = C(refl * f)[..., None]; q[:] = q * (1 - r) + C(b) * r
        ins = np.zeros_like(b) + np.array([26, 30, 52], np.float32); [cv2.line(ins, (int(e - 40), y_), (int(e + 40), y_), (52, 62, 104), 2) for y_ in (432, 455)]; r = C(m2)[..., None]; q[:] = q * (1 - r) + C(ins) * r; r = C(ship * m)[..., None]; q[:] = q * (1 - r) + C(b) * r
    im = up(np.clip(canvas, 0, 255).astype(np.uint8), s)[:H, :W]; im = pil(im, 1.05, 1.15, 1.32); xa, xb, ty, th = (L[1] - L[0] - 82) * s, (n - (R_[1] - R_[0]) + 82) * s, (436 - y0) * s, 23 * s
    t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t); d.rectangle((xa + 8, ty + 12, xb + 8, ty + th + 12), fill=(0, 0, 0, 130)); im.alpha_composite(t.filter(ImageFilter.GaussianBlur(6))); t = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(t); d.rectangle((xa, ty, xb, ty + th), fill=(255, 206, 0, 255), outline=(20, 20, 20, 255), width=5); step = (xb - xa) / 20
    for i in range(1, 20): d.line((xa + i * step, ty, xa + i * step, ty + th * (.60 if i % 5 == 0 else .36)), fill=(20, 20, 20, 255), width=7 if i % 5 == 0 else 5)
    for x in (xa, xb): d.rectangle((x - 9, ty - 12, x + 9, ty + th + 12), fill=(214, 218, 222, 255), outline=(20, 20, 20, 255), width=4)
    im.alpha_composite(t); g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).rectangle((0, 760, W, H), fill=140); im.paste(Image.new('RGBA', (W, H), (4, 18, 44, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(80)))
    words(im, [('WHERE\u2019S ', WHI), ('THE REST?', YEL)], 800, 180); label(im, (34, 28)); save(im, 'thumb-1-wheres-the-rest.jpg')


def upside():
    """2: her stern, the name on its head."""
    b = cv2.imread(R + 'video-19/images/015.jpg'); h, w = b.shape[:2]; c = b[int(.17 * h):int(.965 * h), int(.17 * w):int(.965 * w)]; c = cv2.resize(c, (W, H), interpolation=cv2.INTER_AREA); im = pil(c, 1.12, 1.16, 1.28); words(im, [('UPSIDE ', WHI), ('DOWN', YEL)], 20, 190, x=52); label(im, (34, 1008)); save(im, 'thumb-2-upside-down.jpg')


if __name__ == '__main__': ends(); upside()
