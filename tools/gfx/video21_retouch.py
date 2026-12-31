"""Video 21: small repairs to the owner's pictures, so that they fit the facts, then twice the size (2752 x 1536).

Fake signatures and lettering go away, two of the seven windows have all their glass, the third star of the Walter B. Allen is only a pale mark,
nobody walks on the deck of the Hamilton, the sign in picture 60 says DO NOT TOUCH, picture 14 exists a second time without the jet (014b),
because they never did find it, and picture 25 with more light on the diver (025b). The paintings of wrecks get more light, for small screens.
Picture 21 has one standing mast and one that lies over the cabin (the report of 2010); 021b is the owner's painting with both masts, for the words "still has it standing". 033b = the empty name board, very close.
    python3 tools/gfx/video21_retouch.py SOURCE_DIR [number ...]      reads CH01_SHOT001.jpg ... (1376 x 768), writes video-21/images/001.jpg ...
"""
import os, sys, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from video20_retouch import W, H, mask, strokes, cover, slide, patch, big as painted
FONT = 'cinzel-700.ttf'; OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'video-21', 'images'); rng = np.random.default_rng(21)
MODEL = {6, 11, 14, 15, 16, 17, 18, 22, 23, 24, 29, 30, 38, 39, 40, 42, 43, 44, 45, 46, 47, 48, 49, 50, 54}                     # photographs of models: no canvas
SIGN = {32: (1250, 734, 1376, 768)}


WRECK = {1, 3, 4, 5, 7, 13, 19, 20, 21, 25, 26, 28, 31, 33, 37, 52, 53, 58, 60}                                                  # these are looked at with a flashlight on a phone: more light
LIGHT = {2: 38, 8: 48, 9: 36, 10: 42, 12: 38, 32: 34, 59: 40, 41: 40, 14: 38, 16: 40, 17: 44, 24: 44, 38: 44, 40: 40, 44: 40, 45: 40, 46: 36, 48: 44, 49: 38}


def quiet(im):
    """Dark, empty parts (water, night) lose the colour patches and steps of the JPEG file; everything with a line in it stays as it is. Gives numbers with fractions, 0 to 255."""
    a = im.astype(np.float32); G = lambda x, q: cv2.GaussianBlur(x, (0, 0), q); y = a @ np.float32((.114, .587, .299)); dark = np.clip((46 - G(y, 5)) / 26, 0, 1)[..., None]; c = a - y[..., None]
    c = c * (1 - dark) + G(c, 16) * dark; d = np.abs(G(y, 1.0) - G(y, 6)); flat = np.clip(1.6 - G(cv2.dilate(d, np.ones((5, 5))), 2.5) / 1.5, 0, 1)[..., None] * dark; y2 = (y[..., None] * (1 - flat) + G(y, 7)[..., None] * flat); return y2 + c


def tone(im, goal):
    """More light in the dark parts until the mean brightness is 'goal'; black stays black, colours stay strong."""
    a = np.clip(quiet(im), 0, 255) / 255; g0 = a @ np.float32((.114, .587, .299))
    if g0.mean() * 255 >= goal: return a * 255
    lo, hi = .5, 1.0
    for _ in range(20): g = (lo + hi) / 2; m = (np.maximum(g0 - .008, 0) ** g).mean() * 255; lo, hi = (g, hi) if m > goal else (lo, g)
    y = np.maximum(g0, 1e-3); k = (np.maximum(y - .008, 0) ** g) / y; k = cv2.GaussianBlur(k, (0, 0), 1.2)[..., None]; o = a * k; gy = o @ np.float32((.114, .587, .299)); o = gy[..., None] + (o - gy[..., None]) * 1.06; return np.clip(o * 255, 0, 255)


def model(im):
    """Twice the size for the photographs of models: a little crisper, fine film grain."""
    a = cv2.resize(im, (2 * W, 2 * H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); a = a + .55 * (a - cv2.GaussianBlur(a, (0, 0), 1.6)) + .14 * (a - cv2.GaussianBlur(a, (0, 0), 5)); g = cv2.GaussianBlur(rng.normal(0, 1, (2 * H, 2 * W)).astype(np.float32), (0, 0), .8); return np.clip(a + (g / g.std() * 1.5)[..., None], 0, 255).astype(np.uint8)


def shade(im, P, k, soft):
    """A part of the picture steps back into the dark."""
    m = mask(P, soft)[..., None]; return np.clip(im * (1 - m * (1 - k)), 0, 255).astype(np.uint8)


def gone(im, box, rad=7, grain=1.4):
    """The box is filled from its surroundings (for dark, quiet places)."""
    x0, y0, x1, y1 = box; m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = 255; o = cv2.inpaint(im, m, rad, cv2.INPAINT_TELEA).astype(np.float32); s = cv2.GaussianBlur(o, (0, 0), 3); f = cv2.GaussianBlur((m / 255).astype(np.float32), (0, 0), 1.5)[..., None]; r = np.random.default_rng(5).normal(0, grain, (H, W, 1)).astype(np.float32); return np.clip(im * (1 - f) + (s + r) * f, 0, 255).astype(np.uint8)


def over(im, P, M, soft=5):
    """A neighbouring piece of the picture (moved and bent by M) lies over the polygon P."""
    s = cv2.warpAffine(im, np.float32(M), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32); m = mask([P], soft)[..., None]; b = lambda a: cv2.GaussianBlur(a.astype(np.float32), (0, 0), 26); g = np.clip(b(im) / np.maximum(b(s), 1), .7, 1.5) * .5 + .5; return np.clip(im * (1 - m) + s * g * m, 0, 255).astype(np.uint8)


def stern(im):
    """Picture 28: no brass porthole on the rail, and the third star is only a pale mark where it used to be."""
    o = over(im, cv2.ellipse2Poly((877, 231), (70, 62), 0, 0, 360, 6), [[1, 0, 127], [.075, 1, 3 - .075 * 690]], 5)
    f = over(o, cv2.ellipse2Poly((872, 345), (37, 36), 0, 0, 360, 6), [[1, 0, 72], [0, 1, -52]], 5); k = mask([cv2.ellipse2Poly((872, 345), (36, 35), 0, 0, 360, 6)], 4)[..., None] * .40; return np.clip(f * (1 - k) + im * k, 0, 255).astype(np.uint8)


def nojet(im):
    """Picture 14 without the jet: two wires with nothing on them."""
    o = gone(im, (392, 84, 652, 172), 5, 1.0); a = o.astype(np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); base = np.median(im[20:80, 420:460].reshape(-1, 3), 0).astype(np.float32); bg = im[176:182, 392:652].mean(0)[None] * .5 + im[74:80, 392:652].mean(0)[None] * .5; bg = cv2.GaussianBlur(np.repeat(bg, 88, 0).astype(np.float32), (0, 0), 14); m = cv2.GaussianBlur((mask([[(396, 88), (648, 88), (648, 168), (396, 168)]], 0)), (0, 0), 3)[84:172, 392:652, None]; a[84:172, 392:652] = a[84:172, 392:652] * (1 - m) + (bg + np.random.default_rng(4).normal(0, 1.6, (88, 260, 1))) * m
    a = np.clip(a, 0, 255).astype(np.uint8)
    for x0, x1, yb in ((476.5, 477.5, 150), (580.5, 580.5, 138)):                                 # the wires go on a little and end in a loose curl
        t = np.linspace(0, 1, 60); P = [(x0 + (x1 - x0) * u + (3.5 * np.sin(u * 5) * u ** 2), 76 + (yb - 76) * u) for u in t]; cv2.polylines(a, [np.int32(np.array(P) * 8)], False, (66, 70, 72), 1, cv2.LINE_AA, 3)
    return a


def bright(im, P, k, soft, lift=0):
    """A part of the picture gets more light."""
    m = mask(P, soft)[..., None]; a = im.astype(np.float32); return np.clip(a * (1 - m) + (a * k + lift) * m, 0, 255).astype(np.uint8)


def empty_deck(im):
    """Picture 52: nobody walks on her deck, and the other ship is a little easier to see."""
    x0, y0, x1, y1 = 768, 408, 848, 504; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); m = np.zeros((H, W), np.uint8)
    for P in ([(797, 428), (812, 428), (816, 438), (816, 456), (809, 470), (809, 494), (799, 496), (795, 478), (788, 490), (778, 488), (784, 470), (782, 466), (790, 450), (791, 434)], [(824, 414), (838, 414), (842, 424), (841, 444), (836, 450), (838, 474), (830, 474), (822, 460), (818, 484), (808, 484), (814, 462), (816, 444), (814, 440), (822, 430)]): cv2.fillPoly(m, [np.int32(P)], 255)
    m = cv2.dilate(m, np.ones((5, 5), np.uint8)); o = cv2.inpaint(im, m, 4, cv2.INPAINT_TELEA).astype(np.float32); t = cv2.warpAffine(im, np.float32([[1, 0, -118], [0, 1, 62]]), (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32); tex = t - cv2.GaussianBlur(t, (0, 0), 6); f = cv2.GaussianBlur((m / 255).astype(np.float32), (0, 0), 1.2)[..., None]; im = np.clip(im * (1 - f) + (o + .7 * tex) * f, 0, 255).astype(np.uint8)
    return bright(im, [(60, 110), (540, 110), (540, 330), (60, 330)], 1.9, 40)


def sign(o):
    """Picture 60, twice the size: DO NOT TOUCH engraved in the brass; the mussels sit on the letters."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', FONT), 76); h = cv2.cvtColor(cv2.GaussianBlur(o, (0, 0), 1.6), cv2.COLOR_BGR2HSV); m = ((h[..., 0] > 9) & (h[..., 0] < 36) & (h[..., 1] > 62) & (h[..., 2] > 62)).astype(np.uint8) * 255; box = np.zeros(m.shape, np.uint8); cv2.fillPoly(box, [np.int32([(1390, 572), (1864, 464), (1884, 742), (1408, 822)])], 255); m = cv2.medianBlur(m & box, 15); m = cv2.GaussianBlur(cv2.erode(m, np.ones((5, 5))).astype(np.float32) / 255, (0, 0), 1.2)
    L = np.zeros(m.shape, np.float32)
    for t, x, y in (('DO NOT', 1684, 598), ('TOUCH', 1640, 690)):
        q = Image.new('L', (700, 200), 0); d = ImageDraw.Draw(q); d.text((350, 100), t, font=f, fill=255, anchor='mm'); q = np.asarray(q.rotate(11.5, resample=Image.BICUBIC)).astype(np.float32) / 255; L[y - 100:y + 100, x - 350:x + 350] = np.maximum(L[y - 100:y + 100, x - 350:x + 350], q)
    a = o.astype(np.float32); hi = np.roll(L, (3, 3), (0, 1)) * (1 - L) * m; a = a * (1 - .55 * hi[..., None]) + np.float32((150, 214, 240)) * .55 * hi[..., None]; k = (L * m * .86)[..., None]; return np.clip(a * (1 - k) + (a * .10 + np.float32((8, 16, 24))) * k, 0, 255).astype(np.uint8)


def nocliff(im):
    """Picture 24: there is no lighthouse on a cliff off Manitowoc. Snow, night and lake behind the two ships."""
    a = im.astype(np.float32); cliff = mask([[(652, 356), (656, 338), (690, 326), (700, 318), (708, 290), (735, 280), (772, 276), (792, 246), (838, 244), (846, 226), (890, 222), (893, 165), (898, 112), (936, 112), (944, 218), (958, 200), (1049, 194), (1049, 398)], [(815, 118), (905, 118), (905, 172), (815, 162)]], 0)
    q_ = lambda L: [(u / 2.608 + 560, v / 2.608 + 60) for u, v in L]                             # outlines, read from a copy 2.6 times the size
    men = mask([q_(L) for L in ([(302, 690), (310, 670), (332, 667), (344, 685), (342, 705), (362, 712), (377, 770), (374, 798), (412, 845), (403, 869), (385, 862), (345, 824), (333, 838), (329, 869), (294, 868), (291, 853), (312, 843), (304, 800), (317, 775), (311, 730), (302, 710)],
        [(465, 712), (470, 697), (487, 692), (505, 700), (508, 718), (503, 730), (518, 740), (532, 775), (543, 813), (534, 822), (528, 826), (512, 838), (522, 868), (546, 893), (541, 905), (518, 917), (508, 890), (490, 852), (447, 882), (411, 864), (418, 852), (470, 830), (479, 806), (463, 814), (453, 802), (476, 778), (480, 735), (467, 726)],
        [(655, 772), (656, 752), (668, 745), (688, 744), (698, 758), (695, 782), (694, 792), (706, 808), (723, 868), (713, 880), (700, 848), (690, 884), (692, 905), (706, 962), (700, 975), (678, 978), (680, 955), (655, 885), (592, 910), (566, 890), (574, 882), (642, 852), (645, 824), (590, 824), (581, 806), (612, 802), (660, 787)],
        [(618, 958), (660, 960), (735, 982), (742, 945), (766, 938), (772, 985), (788, 940), (786, 916), (740, 916), (733, 902), (782, 884), (778, 862), (784, 841), (803, 835), (822, 846), (824, 868), (836, 884), (846, 884), (840, 864), (855, 853), (878, 858), (880, 884), (924, 930), (934, 916), (924, 912), (940, 894), (936, 806), (944, 802), (998, 806), (1004, 748), (1022, 734), (1078, 754), (1082, 798), (1110, 800), (1108, 778), (1110, 740), (1086, 738), (1086, 730), (1112, 716), (1112, 688), (1126, 679), (1142, 686), (1143, 706), (1154, 760), (1156, 776), (1186, 784), (1206, 690), (1216, 622), (1232, 614), (1240, 600), (1248, 562), (1268, 566), (1275, 600), (1275, 1840), (590, 1840)])], 0)
    m = np.clip(cv2.dilate(cliff, np.ones((9, 9))) - men, 0, 1); known = np.clip(1 - np.maximum(cv2.dilate(m, np.ones((7, 7))), cv2.dilate(men, np.ones((7, 7)))), 0, 1); known[:, :600] = 0; known[:, 1046:] = 0; known[430:] = 0; known[:44] = 0; num = np.zeros_like(a); den = np.zeros((H, W, 1), np.float32); smooth = cv2.medianBlur(im, 9).astype(np.float32)
    for q in (9, 22, 55, 110): b = cv2.GaussianBlur(known, (0, 0), q)[..., None]; num += cv2.GaussianBlur(smooth * known[..., None], (0, 0), q) / q ** 2.4; den += b / q ** 2.4
    f = cv2.GaussianBlur(num / np.maximum(den, 1e-7), (0, 0), 8); r = np.random.default_rng(24); y, x = np.mgrid[0:H, 0:W].astype(np.float32); f *= (1 - .38 * np.clip((x - 760) / 290, 0, 1))[..., None]; c = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=34, sigmaY=11); f *= (1 + .13 * c / c.std())[..., None]
    sn = np.zeros((H, W), np.float32)
    for _ in range(210): q = r.uniform(.8, 2.6); cv2.circle(sn, (int(r.uniform(690, 1046) * 8), int(r.uniform(112, 372) * 8)), int(q * 8), float(r.uniform(.25, 1)), -1, cv2.LINE_AA, 3)
    f += (cv2.GaussianBlur(sn, (0, 0), 1.1) * 62)[..., None] * np.float32((.92, .97, 1.0)) + r.normal(0, 1.5, (H, W, 1)).astype(np.float32); k = np.clip(cv2.GaussianBlur(m, (0, 0), 3.0) * (1 - cv2.GaussianBlur(men, (0, 0), .7)), 0, 1)[..., None]; return np.clip(a * (1 - k) + f * k, 0, 255).astype(np.uint8)


def fallen(im):
    """Picture 21: the second mast doesn't stand any more (the report of 2010); the long timber over the cabin and the rail is what is left of it."""
    a = im.astype(np.float32); G = lambda x, q: cv2.GaussianBlur(x, (0, 0), q); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    mast = mask([[(842, 184), (864, 178), (870, 198), (880, 206), (877, 222), (886, 232), (882, 240), (900, 254), (898, 268), (899, 290), (884, 286), (866, 262), (856, 300), (843, 362), (833, 420), (826, 452), (824, 462), (819, 456), (815, 464), (809, 454), (805, 463), (800, 458), (801, 440), (811, 396), (823, 338), (834, 282), (835, 268), (838, 250), (816, 240), (818, 230), (836, 236), (839, 231), (828, 228), (832, 220), (843, 224), (846, 204)]], 0)
    zone = mask([[(824, 456), (838, 380), (852, 300), (862, 244), (900, 244), (906, 280), (1068, 436), (1056, 446), (1012, 452), (985, 455), (930, 464), (880, 470), (826, 474)]], 0); keep = mask([[(830, 477), (880, 468), (930, 460), (985, 451), (1015, 448), (1064, 443), (1200, 426), (1330, 410), (1330, 540), (826, 540)]], .8)[..., None]; thin = np.maximum(cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))), cv2.morphologyEx(g, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))); m = np.maximum(mast, ((thin > 2) & (zone > .5)).astype(np.float32)); m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5))), np.ones((5, 5)))
    water = mask([[(700, 150), (1090, 150), (1090, 420), (1066, 432), (1010, 440), (930, 454), (832, 462), (780, 466), (700, 470)]], 0); known = np.clip(water - cv2.dilate(m, np.ones((5, 5))), 0, 1); num = np.zeros_like(a); den = np.zeros((H, W, 1), np.float32); smooth = cv2.medianBlur(im, 5).astype(np.float32)
    for q in (5, 11, 24, 50): b = G(known, q)[..., None]; num += G(smooth * known[..., None], q) / q ** 2.6; den += b / q ** 2.6
    f = G(num / np.maximum(den, 1e-8), 7) + np.random.default_rng(21).normal(0, 1.1, (H, W, 1)).astype(np.float32); k = np.clip(G(m, 1.6) * 1.25, 0, 1)[..., None] * (1 - keep); return np.clip(a * (1 - k) + f * k, 0, 255).astype(np.uint8)


def board(im):
    """Picture 33b: very close to the stern of the ship without a name, the empty board fills the picture (2752 x 1536). Fine grain follows the planks."""
    x0, y0, w = 392, 424, 372; h = w * H / W; a = cv2.resize(tone(im, 56)[int(y0):int(y0 + h), x0:x0 + w].astype(np.float32), (2 * W, 2 * H), interpolation=cv2.INTER_CUBIC); q = 2 * W / w; a = cv2.GaussianBlur(a, (0, 0), 2.2); a = a + .9 * (a - cv2.GaussianBlur(a, (0, 0), 7)) + .35 * (a - cv2.GaussianBlur(a, (0, 0), 22))
    r = np.random.default_rng(33); n = r.normal(0, 1, (2 * H + 400, 2 * W + 400)).astype(np.float32); g = cv2.GaussianBlur(n, (0, 0), sigmaX=46, sigmaY=1.5); g = g / g.std() + .7 * (lambda v: v / v.std())(cv2.GaussianBlur(n[::-1], (0, 0), sigmaX=120, sigmaY=3.4)); g = cv2.warpAffine(g, cv2.getRotationMatrix2D((W + 200, H + 200), -5.0, 1), (2 * W + 400, 2 * H + 400), borderMode=cv2.BORDER_REFLECT)[200:200 + 2 * H, 200:200 + 2 * W]
    P = [((x - x0) * q, (y - y0) * q) for x, y in [(466, 506), (472, 494), (486, 488), (530, 488), (600, 494), (660, 503), (684, 514), (697, 534), (700, 552), (697, 563), (680, 562), (580, 552), (478, 541), (468, 524)]]; m = np.zeros((2 * H, 2 * W), np.float32); cv2.fillPoly(m, [np.int32(P)], 1.0); m = cv2.GaussianBlur(m, (0, 0), 7)[..., None]; a = a * (1 + .085 * g[..., None] * m + .022 * g[..., None] * (1 - m)); f = cv2.GaussianBlur(n[:2 * H, :2 * W], (0, 0), .9); return np.clip(a + (f / f.std() * 2.2)[..., None], 0, 255).astype(np.uint8)


def repair(n, im):
    if n in SIGN: im = cover(im, SIGN[n])
    if n == 12: im = gone(im, (812, 272, 842, 298))
    if n == 20: im = strokes(im, (1200, 716, 1340, 760), 5, light=True, k=11, grow=2)
    if n == 34: im = strokes(im, (1276, 716, 1360, 768), 5, light=True, k=11, grow=2)
    if n == 55: im = strokes(im, (1250, 736, 1368, 768), 5, light=True, k=9, grow=1)
    if n == 3: im = strokes(im, (1214, 712, 1340, 768), 4, light=True, k=11, grow=2)
    if n == 8: im = strokes(im, (1254, 696, 1312, 742), 5, light=True, k=9, grow=1)
    if n == 13: im = strokes(im, (1232, 716, 1340, 766), 5, light=True, k=11, grow=2)
    if n == 21: im = fallen(strokes(im, (1246, 726, 1350, 764), 5, light=True, k=11, grow=2))
    if n == 38: c = cv2.morphologyEx(im, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))); c = cv2.GaussianBlur(c, (0, 0), 2.2).astype(np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); c *= (.86 + .018 * np.sin(y * 2.1 + x * .22))[..., None]; m = mask([[(991, 465), (1056, 453), (1062, 459), (1062, 464), (1056, 470), (994, 480), (990, 474)]], 1.1)[..., None]; im = np.clip(im * (1 - m) + c * m, 0, 255).astype(np.uint8)
    if n == 1: im = slide(im, [(531.5, 215.5), (550, 215.5), (550, 240), (531.5, 240)], 0, -31, .8); im = slide(im, [(555.5, 214), (574.6, 214), (574.2, 239.5), (555, 239.5)], 1, -31, .8); im = slide(im, [(777, 246), (796, 246), (796, 270), (777, 270)], 0, -31, 1.0)      # two windows aren't broken: every pane has its glass
    if n == 24: im = nocliff(im)
    if n == 28: im = stern(im)
    if n == 52: im = empty_deck(im)
    if n == 58: im = shade(im, [(570, 180), (700, 180), (700, 262), (570, 312)], .42, 9)              # her tiller is known, a wheel is not
    return im


if __name__ == '__main__':
    src = sys.argv[1]; want = [int(q) for q in sys.argv[2:]] or range(1, 62); os.makedirs(OUT, exist_ok=True)
    for n in want:
        im = cv2.imread(os.path.join(src, 'CH01_SHOT%03d.jpg' % n)); assert im.shape == (H, W, 3), (n, im.shape); r = repair(n, im); r = tone(r, 47 if n in WRECK else LIGHT.get(n, 0)); g = (model if n in MODEL else painted)(r); cv2.imwrite(os.path.join(OUT, '%03d.jpg' % n), sign(g) if n == 60 else g, [cv2.IMWRITE_JPEG_QUALITY, 90]); n == 21 and cv2.imwrite(os.path.join(OUT, '021b.jpg'), painted(tone(strokes(im, (1246, 726, 1350, 764), 5, light=True, k=11, grow=2), 47)), [cv2.IMWRITE_JPEG_QUALITY, 90]); n == 33 and cv2.imwrite(os.path.join(OUT, '033b.jpg'), board(im), [cv2.IMWRITE_JPEG_QUALITY, 90]); n == 25 and cv2.imwrite(os.path.join(OUT, '025b.jpg'), painted(bright(r, [(960, 100), (1190, 100), (1190, 470), (1050, 470), (1040, 300), (960, 280)], 2.3, 26, 3)), [cv2.IMWRITE_JPEG_QUALITY, 90]); n == 14 and cv2.imwrite(os.path.join(OUT, '014b.jpg'), model(nojet(r)), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(n, end=' ', flush=True)
    print()
