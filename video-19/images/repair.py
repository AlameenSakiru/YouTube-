"""Repairs on the owner's pictures of video 19 where they didn't match the facts. Everything is painted from the owner's own pictures.

    python3 -I video-19/images/repair.py FOLDER [001 007 015 016 022 028]     -> video-19/images/NNN.jpg

001: the owner's second version; rudder and propeller stood under the back part, but she lies upside down: they go on top, mud comes up her side
007: the wooden model had four pieces, the sonar man's drawing has three: one block is taken away
015: the stern stood the right way up: turned over, new water and lake bed, robot in front, no mussels (she had been down for six months)
016: the bow stood half out of the water: all of it under water
022: two modern divers in the background taken out
028: the ship hung in the air with people on deck and onlookers: under water, nobody on her
"""
import glob, os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(os.path.abspath(__file__)); IN = sys.argv[1]
src = lambda k: cv2.imread(glob.glob(os.path.join(IN, f'{k - 1:03d}__*'))[0])


def large(i):
    z = cv2.resize(i, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(z, (0, 0), 2.4); z = cv2.addWeighted(z, 1.55, b, -.55, 0); r = np.random.default_rng(19).normal(0, 2.2, z.shape[:2]).astype(np.float32); r = cv2.GaussianBlur(r, (0, 0), .8) * 1.6
    return np.clip(z.astype(np.float32) + r[..., None], 0, 255).astype(np.uint8)


def poly(shape, P, soft=0):
    m = np.zeros(shape[:2], np.float32); cv2.fillPoly(m, [np.round(np.array(P) * 16).astype(np.int32)], 1.0, cv2.LINE_AA, 4); return cv2.GaussianBlur(m, (0, 0), soft) if soft else m


def curve(P, n=16):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for u in np.linspace(0, 1, n, endpoint=False): o.append(.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3))
    return np.vstack(o + [P[-1]])


def ragged(P, amp, seed):
    """An edge as a brush makes it."""
    q = curve(P, 40); r = np.random.default_rng(seed); n = cv2.GaussianBlur(r.normal(0, 1, (len(q), 1)).astype(np.float32), (1, 41), 0)[:, 0]; q[:, 1] += amp * n / (n.std() + 1e-6); return q


def over(base, top, mask): m = np.clip(mask, 0, 1)[..., None]; return np.clip(base * (1 - m) + top * m, 0, 255)


def p001():
    b = cv2.imread(os.path.join(OUT, 'alt', '001-b.png')).astype(np.float32); H, W = b.shape[:2]
    # rudder and propeller: everything there that isn't water
    zone = poly(b.shape, [(56, 398), (130, 398), (128, 418), (152, 414), (180, 440), (178, 500), (160, 516), (124, 514), (120, 534), (72, 546), (60, 500)]); B, G, R = cv2.split(b); solid = (((R - B) > -22) & ~((np.indices(R.shape)[1] > 160) & (G - B < 22))).astype(np.float32) * zone
    solid = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats((solid > .5).astype(np.uint8)); solid = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 60]).astype(np.float32); keep = poly(b.shape, [(56, 402), (128, 402), (124, 440), (180, 436), (180, 520), (60, 548)]); solid = cv2.GaussianBlur(solid * keep, (0, 0), .7)
    base_y, foot = 402, 338; top = np.zeros_like(b); m = np.zeros((H, W), np.float32)
    for y in range(402, 546):
        t = foot - (y - base_y)
        if 0 <= t < H: top[t] = b[y]; m[t] = solid[y]
    M = np.float32([[1, 0, 10], [0, 1, 0]]); top = cv2.warpAffine(top, M, (W, H)); m = cv2.warpAffine(m, M, (W, H)); o = b.copy()
    # mud against her side: painted with this picture's own lake bed
    P = cv2.resize(b[560:765, 0:520], (760, 250), interpolation=cv2.INTER_CUBIC); mud = b.copy(); mud[388:388 + 250, 0:760] = P; mud = np.clip(mud * np.array([1.02, 1.0, .97], np.float32), 0, 255); line = ragged([(-20, 470), (40, 428), (78, 398), (130, 392), (190, 404), (260, 424), (340, 442), (420, 452), (500, 462)], 3.2, 3)
    mm = poly(b.shape, list(map(tuple, line)) + [(500, 560), (430, 575), (300, 590), (150, 600), (-20, 600)], 1.0); fade = np.ones((H, W), np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); fade *= np.clip((592 - yy) / 60, 0, 1) * np.clip((500 - xx) / 90, 0, 1) * np.clip((xx + 6) / 66 + np.clip((yy - 470) / 70, 0, 1), 0, 1); mm = mm * np.clip(fade, 0, 1)
    sh = np.interp(xx[0], line[:, 0], line[:, 1])[None]; dark = 1 - .34 * np.exp(-np.clip(yy - sh, 0, None) / 16) * (xx > 60); o = over(o, mud * dark[..., None], mm)
    # their shadow on the plating, then the rudder and the propeller
    shd = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, 16], [0, .16, foot * .84 + 4]]), (W, H)), (0, 0), 3) * .42; hull = poly(b.shape, [(60, 350), (100, 306), (160, 284), (260, 262), (260, 354), (120, 358)]); o = o * (1 - (shd * hull)[..., None]); o = over(o, top, m)
    return o


def p007():
    b = src(7).astype(np.float32); H, W = b.shape[:2]; hole = poly(b.shape, [(744, 366), (752, 358), (838, 350), (874, 350), (870, 362), (870, 380), (906, 392), (908, 412), (904, 442), (892, 454), (812, 468), (795, 454), (793, 400), (776, 402), (748, 374)])
    left = poly(b.shape, [(690, 374), (727, 369), (777, 401), (791, 413), (789, 470), (690, 494)]); right = poly(b.shape, [(864, 351), (960, 338), (1010, 350), (1010, 444), (933, 442), (929, 441), (902, 425), (902, 398), (867, 373)])
    # the sand behind the block: lit in the back, in the shadow of the last piece in front; both are pieces of this painting
    lit = cv2.resize(b[352:372, 640:726], (180, 60), interpolation=cv2.INTER_CUBIC); dark = cv2.resize(b[446:476, 838:898], (180, 110), interpolation=cv2.INTER_CUBIC); f = b.copy(); f[336:396, 738:918] = lit; f2 = b.copy(); f2[372:482, 738:918] = dark
    edge = ragged([(738, 404), (790, 398), (830, 392), (870, 384), (920, 380)], 3.0, 5); m = poly(b.shape, list(map(tuple, edge)) + [(920, 490), (738, 490)], 1.2); s = over(f, f2, m); g = np.random.default_rng(7).normal(0, 1, (H, W)).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), .9); s = np.clip(s + (g / g.std() * 5)[..., None], 0, 255)
    return over(b, s, hole * (1 - left) * (1 - right))[34:732, 160:1212]


def p022():
    b = src(22).astype(np.float32); o = b.copy()
    for (x0, y0, x1, y1), dx in (((272, 84, 372, 186), 112), ((496, 84, 562, 170), -74)):
        m = np.zeros(b.shape[:2], np.float32); cv2.rectangle(m, (x0 + 6, y0 + 6), (x1 - 6, y1 - 6), 1.0, -1); m = cv2.GaussianBlur(m, (0, 0), 4); q = np.roll(b, -dx, 1); lo = cv2.GaussianBlur(b, (0, 0), 30); q = q - np.roll(lo, -dx, 1) + lo * .35 + np.roll(lo, -dx, 1) * .65; o = over(o, q, m)
    return o[34:730, 42:1334]


def water(H, W, top, mid, bot, seed=1, amp=1.0):
    """Painted water: three colors from the surface down; the brush strokes and the paper come from the water of picture 001."""
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; c = [np.array(q, np.float32)[::-1] for q in (top, mid, bot)]; g = np.where(y < .5, c[0] + (c[1] - c[0]) * (y * 2), c[1] + (c[2] - c[1]) * (y * 2 - 1))
    s = cv2.imread(os.path.join(OUT, 'alt', '001-b.png'))[4:176, 130:1010].astype(np.float32); s = cv2.resize(s, (W, int(172 * W / 880)), interpolation=cv2.INTER_CUBIC); s -= cv2.GaussianBlur(s, (0, 0), 46); s = s.mean(2, keepdims=True); s = np.vstack([s, s[::-1], s[:, ::-1], s[::-1, ::-1]])[:H]; assert len(s) == H
    r = np.random.default_rng(seed); u = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=130, sigmaY=26); return np.clip(np.broadcast_to(g, (H, W, 3)) + s * amp + (u / u.std() * 3.2)[..., None], 0, 255).astype(np.float32)


def snug(b, P, grow=4):
    """A hand-drawn outline, fitted to the picture within a few pixels."""
    m0 = (poly(b.shape, P) > .5).astype(np.uint8); k = np.ones((3, 3), np.uint8); inn, out_ = cv2.erode(m0, k, iterations=grow), cv2.dilate(m0, k, iterations=grow); m = np.full(b.shape[:2], cv2.GC_BGD, np.uint8); m[out_ > 0] = cv2.GC_PR_BGD; m[m0 > 0] = cv2.GC_PR_FGD; m[inn > 0] = cv2.GC_FGD
    cv2.grabCut(b.astype(np.uint8), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK); f = ((m == 1) | (m == 3)).astype(np.uint8); return cv2.GaussianBlur(cv2.medianBlur(f, 3).astype(np.float32), (0, 0), .8)


SHIP28 = [(74, 498), (94, 474), (132, 458), (130, 436), (136, 420), (152, 417), (148, 400), (160, 394), (159, 372), (166, 372), (168, 392), (177, 389), (177, 373), (185, 373), (184, 388), (214, 378), (212, 320), (216, 320), (225, 384), (254, 386), (258, 414), (268, 408), (306, 428), (314, 416), (700, 280), (1038, 161), (1052, 148), (1068, 138), (1068, 126), (1072, 110), (1080, 112), (1078, 126), (1088, 128), (1090, 136), (1108, 128), (1110, 116), (1118, 118), (1126, 122), (1125, 38), (1129, 38), (1132, 118), (1140, 116), (1139, 76), (1160, 67), (1178, 72), (1178, 120), (1190, 108), (1190, 96), (1200, 96), (1204, 106), (1210, 98), (1217, 98),
          (1218, 110), (1248, 101), (1280, 99), (1294, 114), (1292, 152), (1274, 186), (1284, 190), (1286, 226), (1262, 241), (1249, 232), (1248, 238), (1200, 272), (1150, 302), (944, 392), (704, 500), (480, 592), (448, 604), (344, 614), (240, 620), (144, 619), (104, 608)]


def p028():
    b = src(28).astype(np.float32); H, W = b.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); med = lambda x0, y0, x1, y1: np.median(b[y0:y1, x0:x1].reshape(-1, 3), 0); g = np.random.default_rng(8).normal(0, 3.0, (H, W, 1)).astype(np.float32)
    def flat(P, col, soft=.8): nonlocal b; b = over(b, np.full_like(b, col) + g, poly(b.shape, P, soft))
    def ink(P, w=1.6, col=(38, 34, 40)): nonlocal b; m = np.zeros((H, W), np.uint8); cv2.polylines(m, [np.int32(np.array(P) * 16)], False, 255, max(1, int(round(w))), cv2.LINE_AA, 4); b = over(b, np.full_like(b, col), m.astype(np.float32) / 255 * .9)
    # nobody on deck: the deck's own color where people stood
    flat([(117, 487), (124, 478), (131, 472), (137, 471), (139, 480), (152, 487), (152, 498), (116, 498)], med(153, 489, 166, 495)); ink([(137, 474), (139, 480), (154, 486)]); flat([(1249, 104), (1268, 103), (1268, 127), (1253, 131), (1249, 122)], med(1271, 107, 1284, 116)); ink([(1240, 101), (1268, 99.5)]); ink([(1240, 104.5), (1268, 103.5)], 1); flat([(290, 417), (305, 418), (305, 430), (292, 437)], med(279, 428, 289, 433))
    # the part of her that the painted waterline had cut off
    tri = [(93, 566), (200, 588), (340, 604), (350, 610), (450, 603), (344, 647), (240, 690), (166, 720), (146, 722), (133, 706)]; tx = cv2.resize(b[520:596, 160:300], (420, 190), interpolation=cv2.INTER_CUBIC); q = b.copy(); q[560:750, 80:500] = tx; m = poly(b.shape, tri, .8) * np.clip((yy - 588 - (xx - 100) * .05) / 14, 0, 1); q *= (1 - .30 * np.clip((yy - 600) / 130, 0, 1))[..., None]; b = over(b, q, m); ink([(93, 566), (133, 706), (146, 722), (166, 720), (240, 690), (344, 647), (450, 603)], 2)
    P = SHIP28[:SHIP28.index((480, 592))] + [(452, 604), (344, 648), (240, 691), (166, 721), (146, 723), (132, 707), (92, 566)]; f = snug(b, P, 2); f = np.maximum(f, poly(b.shape, [(96, 560), (420, 560), (440, 604), (344, 645), (240, 688), (166, 718), (147, 720), (134, 704)], .8)) * poly(b.shape, P, .8)
    gap = (poly(b.shape, [(1247, 186), (1266, 182), (1270, 212), (1268, 240), (1248, 242), (1240, 214)]) > .5) & (b.mean(2) > 178); f = f * (1 - cv2.GaussianBlur(cv2.dilate(gap.astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), .7))
    o = water(H, W, (72, 168, 180), (32, 116, 136), (14, 62, 84), 28)
    for x, w, s in ((250, 60, .14), (420, 34, .10), (700, 80, .13), (980, 40, .10)): d = xx - (x + (yy * .22)); o += (np.exp(-(d / (w * (1 + yy / H))) ** 2) * s * 70 * np.clip(1 - yy / (H * .9), 0, 1))[..., None] * np.array([1, 1, .75], np.float32)
    s = b * np.array([.98, .96, .92], np.float32); hz = np.clip(.04 + .16 * (yy / H) ** 1.5, 0, 1)[..., None]; return over(o, s * (1 - hz) + o * hz, f)


HULL16 = [(412, 300), (620, 232), (700, 196), (796, 166), (846, 226), (846, 300), (822, 420), (806, 596), (758, 684), (640, 606), (520, 536), (430, 440)]
HOUSE16 = [(502, 140), (512, 118), (541, 84), (560, 76), (640, 72), (700, 76), (728, 84), (742, 108), (731, 128), (732, 152), (782, 168), (690, 186), (640, 206), (501, 250), (424, 246), (436, 220), (462, 200)]


SHIP16 = [(291, 399), (303, 393), (303, 381), (334, 381), (335, 384), (345, 379), (346, 370), (353, 366), (366, 364), (369, 354), (373, 354), (375, 361), (377, 349), (402, 330), (399, 318), (403, 303), (406, 283), (412, 278), (440, 262), (600, 204), (700, 188), (798, 163), (838, 202), (852, 238), (852, 246), (841, 297), (848, 309), (834, 316), (835, 326), (828, 372), (822, 412), (806, 596), (758, 690), (640, 616), (520, 546), (430, 450), (297, 446)]


def p016():
    b = src(16); H, W = b.shape[:2]; q = cv2.medianBlur(b, 5); mk = np.zeros((H + 2, W + 2), np.uint8)
    for s in ((60, 60), (1300, 60), (60, 700), (1320, 700), (700, 30), (300, 720), (350, 690)): cv2.floodFill(q, mk, s, (0, 0, 0), (26, 26, 26), (26, 26, 26), 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8))
    cream = cv2.dilate(mk[1:-1, 1:-1], np.ones((3, 3), np.uint8)) > 0; B, G, R = [c.astype(np.float32) for c in cv2.split(b)]; wet = (B - R > 52) & (G - R > 40); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); ship = poly(b.shape, SHIP16) > .5; house = (poly(b.shape, HOUSE16) > .5) | (poly(b.shape, [(591, 20), (597, 20), (598, 80), (590, 80)]) > .5)
    f = (~(cream | wet | ((yy > 440) & (xx < 700) & (R > 176) & (G > 170))) & ((yy < 306) | (yy > 440)) & (xx > 229) & (xx < 1144)) | ship | house; robot = (poly(b.shape, [(828, 500), (900, 470), (1030, 500), (1036, 590), (980, 602), (900, 596), (826, 560)]) > .5); f = cv2.morphologyEx(f.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); f[ship | house] = 1; f[(yy < 306) & ~house & ~ship & (xx > 858)] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(f); f = np.isin(lab, [k for k in range(1, n) if st[k, 4] > 150]).astype(np.uint8); inv = 1 - f; n, lab, st, _ = cv2.connectedComponentsWithStats(inv); [f.__setitem__(lab == k, 1) for k in range(1, n) if st[k, 4] < 120]
    # the painted waterline goes: above and below it the plating is joined, column by column
    c = b.astype(np.float32).copy()
    def join(x0, x1, y0, y1, k=5):
        a, z = c[y0 - k:y0, x0:x1].mean(0), c[y1:y1 + k, x0:x1].mean(0); u = np.linspace(0, 1, y1 - y0, dtype=np.float32)[:, None, None]; tx = c[y1 + 4:y1 + 4 + (y1 - y0), x0:x1]; c[y0:y1, x0:x1] = np.clip((a[None] * (1 - u) + z[None] * u) + (tx - cv2.GaussianBlur(tx, (0, 0), 4)), 0, 255)
    join(404, 600, 312, 344); c[312:344, 396:404] = c[312:344, 404:412][:, ::-1]; join(801, 836, 317, 328, 3)
    o = water(H, W, (66, 164, 180), (38, 136, 156), (20, 94, 114), 16)
    bed = cv2.imread(os.path.join(OUT, 'alt', '001-b.png'))[590:768, 880:1376].astype(np.float32); bed = (bed - bed.mean((0, 1))) * 1.15 + np.array([112, 116, 110], np.float32); bed = cv2.resize(np.hstack([bed[:, ::-1], bed]), (W, 330), interpolation=cv2.INTER_CUBIC); g = np.zeros_like(o); g[438:768] = bed; g[:438] = bed[:1]
    top = ragged([(-10, 500), (90, 506), (190, 512), (300, 540), (420, 600), (560, 650), (760, 684), (860, 676), (960, 668), (1100, 672), (1240, 664), (1390, 670)], 5, 16); gm = poly(b.shape, list(map(tuple, top)) + [(1390, 780), (-10, 780)], 1.0); far = np.clip((yy - 500) / 120, .45, 1)[..., None]; o = over(o, g * far + o * (1 - far), gm)
    y = np.clip((420 - yy) / 170, 0, 1)[..., None]; s = c * (1 - y * (1 - np.array([.96, .93, .78], np.float32))); s = s * (1 - .12 * y) + o * .12 * y; fm = cv2.GaussianBlur(f.astype(np.float32), (0, 0), .8); L = ragged([(228, 452), (240, 470), (250, 500), (244, 540), (262, 580), (250, 640), (256, 768)], 0.1, 4); el = np.interp(yy[:, 0], L[:, 1], L[:, 0])[:, None] + (np.sin(yy * .55) * 5 + np.sin(yy * .23 + 2) * 7); fm = np.where((yy > 445) & (xx < 300), fm * np.clip((xx - el) / 9, 0, 1), fm); fm = np.where((yy > 440) & (xx > 1000) & ~robot, fm * np.clip((1130 - xx) / 90, 0, 1), fm); return over(o, s, fm)[40:716, 176:1376]


def lettering(o, text, C, size, color, a=.85):
    """Words upside down along a curve on the plating: C = points of the line they stand on, from the right to the left."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(OUT))), 'YouTube-', 'tools', 'gfx', 'fonts', 'jost-700.ttf') if os.path.basename(os.path.dirname(os.path.dirname(OUT))) != 'YouTube-' else os.path.join(os.path.dirname(os.path.dirname(OUT)), 'tools', 'gfx', 'fonts', 'jost-700.ttf'), 120)
    q = curve(C, 40); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; W_ = [f.getlength(c) + 12 for c in text]; k = d[-1] / sum(W_); x = 0; H, W = o.shape[:2]; m = np.zeros((H, W), np.float32)
    for c, w in zip(text, W_):
        s = (x + w / 2) * k; px, py = np.interp(s, d, q[:, 0]), np.interp(s, d, q[:, 1]); e = 2.0; ax, ay = np.interp(s + e, d, q[:, 0]) - np.interp(s - e, d, q[:, 0]), np.interp(s + e, d, q[:, 1]) - np.interp(s - e, d, q[:, 1]); an = np.arctan2(ay, ax); x += w
        if c == ' ': continue
        im = Image.new('L', (200, 200), 0); ImageDraw.Draw(im).text((100, 142), c, font=f, fill=255, anchor='ms'); g = np.asarray(im, np.float32) / 255; ca, sa = np.cos(an) * k, np.sin(an) * k; v = size / 86.0; na, nb = np.cos(an) * v, np.sin(an) * v
        M = np.float32([[ca, -nb, px - ca * 100 + nb * 142], [sa, na, py - sa * 100 - na * 142]]); m = np.maximum(m, cv2.warpAffine(g, M, (W, H), flags=cv2.INTER_AREA))
    r = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6); m = m * np.clip(.86 + r / r.std() * .16, .35, 1); return over(o, np.full_like(o, color), cv2.GaussianBlur(m, (0, 0), .5) * a)


def smooth(b, P, bad, s, keep=1.0):
    """Inside an outline: the painting without the marked spots; their places take the color around them."""
    m = poly(b.shape, P) > .5; ok = (m & ~bad).astype(np.float32); w = cv2.GaussianBlur(ok, (0, 0), s); lo = cv2.GaussianBlur(b * ok[..., None], (0, 0), s) / np.maximum(w, 1e-4)[..., None]; w2 = cv2.GaussianBlur(ok, (0, 0), s * 3); lo2 = cv2.GaussianBlur(b * ok[..., None], (0, 0), s * 3) / np.maximum(w2, 1e-4)[..., None]; far = (b * ok[..., None]).sum((0, 1)) / max(1.0, float(ok.sum())); q2 = np.clip(w2 / .06, 0, 1)[..., None]; lo2 = lo2 * q2 + far * (1 - q2); k = np.clip(w / .12, 0, 1)[..., None]; lo = lo * k + lo2 * (1 - k)
    d = cv2.GaussianBlur(ok, (0, 0), 1.6)[..., None] * (ok[..., None]) * keep; return over(b, lo + (b - lo) * d, poly(b.shape, P, .8))


def p015():
    b = src(15); H, W = b.shape[:2]; cab = np.zeros((H, W), np.uint8); cv2.polylines(cab, [np.int32(curve([(1236, -10), (1200, 50), (1172, 110), (1158, 170), (1152, 240), (1140, 290), (1100, 344), (1046, 388), (1030, 420), (1026, 462)]))], False, 255, 11); b = cv2.inpaint(b, cab, 5, cv2.INPAINT_TELEA).astype(np.float32); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(15)
    HU = [(216, -20), (216, 72), (230, 90), (252, 150), (278, 202), (322, 258), (378, 302), (452, 354), (534, 420), (534, 640), (610, 636), (724, 618), (920, 584), (1100, 548), (1238, 522), (1238, 410), (1205, 370), (1170, 338), (1128, 310), (1085, 262), (1040, 216), (1000, 182), (950, 136), (903, 96), (850, 60), (800, 22), (768, -20)]
    BL = {'A': [(652, 440), (647, 410), (640, 372), (641, 350), (650, 340), (665, 336), (685, 338), (705, 348), (718, 365), (722, 385), (715, 405), (700, 425), (680, 445), (668, 455)], 'B': [(670, 465), (690, 452), (715, 442), (740, 437), (755, 438), (768, 445), (776, 460), (780, 480), (777, 500), (768, 520), (755, 532), (735, 534), (715, 528), (700, 518), (685, 500), (670, 485)], 'C': [(658, 490), (665, 520), (675, 545), (685, 570), (688, 585), (680, 600), (665, 606), (645, 603), (625, 592), (610, 575), (602, 555), (604, 535), (615, 515), (640, 500)], 'D': [(634, 442), (625, 415), (612, 397), (598, 386), (585, 383), (570, 388), (562, 400), (561, 420), (565, 440), (575, 450), (600, 452), (620, 450)]}
    BL = {k: curve(list(P) + [P[0]], 8)[:-1] for k, P in BL.items()}
    allbl = sum((poly(b.shape, P) for P in BL.values())) > .5; hub = poly(b.shape, [(534, 428), (560, 440), (600, 448), (620, 442), (640, 436), (664, 440), (676, 462), (672, 488), (652, 500), (628, 494), (600, 492), (560, 494), (534, 500)]) > .5
    med = cv2.medianBlur(np.clip(b, 0, 255).astype(np.uint8), 31).astype(np.float32); rg, mrg, lu, ml = b[:, :, 2] - b[:, :, 1], med[:, :, 2] - med[:, :, 1], b.mean(2), med.mean(2); odd = (rg < mrg - 7) | (lu > ml + 17) | (lu < ml - 20); dust = poly(b.shape, [(560, 570), (620, 610), (690, 560), (730, 536), (776, 500), (778, 440), (736, 420), (742, 320), (820, 320), (900, 400), (1000, 424), (1260, 420), (1260, 660), (560, 660)]) > .5; low = poly(b.shape, [(700, 330), (820, 270), (880, 330), (900, 440), (700, 440)]) > .5
    near = cv2.dilate((allbl | hub).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0; hole = poly(b.shape, [(562, 500), (572, 488), (606, 494), (622, 506), (606, 530), (600, 560), (560, 562)]) > .5; dark = poly(b.shape, [(560, 290), (640, 330), (640, 440), (560, 386)]) > .5
    bad = cv2.dilate(odd.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; h = smooth(b, HU, bad | dust | near | hole | dark | (xx < 562) & (yy > 270) | (yy < 6) | low & bad, 13, .9)
    # long strokes of the brush along the plating, and her seams
    n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=30, sigmaY=1.1); M = cv2.getRotationMatrix2D((W / 2, H / 2), -24, 1.25); n = cv2.warpAffine(n, M, (W, H), borderMode=cv2.BORDER_REFLECT); h = np.clip(h * (1 + (n / n.std() * .035)[..., None] * poly(b.shape, HU)[..., None]), 0, 255); se = np.zeros((H, W), np.uint8)
    for Q in ([(300, 150), (420, 96), (560, 84), (720, 116), (900, 206), (1080, 316), (1230, 428)], [(330, 236), (460, 190), (600, 188), (760, 232), (920, 320), (1080, 420), (1226, 490)], [(420, 312), (540, 290), (680, 310), (840, 390), (1000, 476), (1140, 530)]): cv2.polylines(se, [np.int32(curve(Q) * 16)], False, 255, 1, cv2.LINE_AA, 4)
    h = np.clip(h * (1 - (se.astype(np.float32) / 255 * .34)[..., None]), 0, 255); c = h.copy()
    # aperture, post, stern tube, rudder, blades: each cleaned by itself
    ap = poly(b.shape, [(560, 320), (600, 330), (646, 352), (690, 440), (700, 520), (660, 612), (560, 626)], 1.2); c = over(c, np.full_like(c, (44, 36, 34)) + r.normal(0, 2, (H, W, 1)).astype(np.float32), ap * .93)
    post = np.full_like(c, (44, 52, 74)) * (1 + .30 * np.clip((552 - xx) / 14, -1, 1))[..., None] + (n / n.std() * 2)[..., None]; c = over(c, post, poly(b.shape, [(536, 286), (562, 292), (562, 640), (536, 640)], .8)); sole = np.full_like(c, (46, 52, 70)) + (n / n.std() * 2)[..., None]; c = over(c, sole, poly(b.shape, [(536, 612), (700, 606), (740, 600), (740, 640), (536, 640)], .8))
    tube = np.array([52, 74, 104], np.float32) * (1.12 - .55 * np.abs((yy - (462 + (xx - 540) * .06)) / 30))[..., None] + (n / n.std() * 2)[..., None]; c = over(c, tube, poly(b.shape, [(540, 432), (600, 446), (626, 444), (626, 494), (600, 492), (540, 496)], .8)); keep = smooth(b, [(618, 446), (640, 436), (664, 440), (676, 462), (672, 488), (652, 500), (628, 494), (618, 488)], bad & (rg < 26), 4, 1.0); c = over(c, keep, poly(b.shape, [(618, 446), (640, 436), (664, 440), (676, 462), (672, 488), (652, 500), (628, 494), (618, 488)], .8))
    R1, R2 = [(452, 354), (533, 424), (533, 628), (500, 637), (470, 632), (455, 602)], [(450, 296), (466, 285), (520, 289), (533, 300), (533, 424), (452, 354)]; full = smooth(smooth(b, R1, bad & ((rg < 34) | (lu < 60)), 12, .9), R2, bad & (rg < 16), 9, .9); full = np.where((xx > 512)[..., None] & (poly(b.shape, R1) > .5)[..., None], np.roll(full, 26, 1), full); c = over(c, full, np.maximum(poly(b.shape, R1, .8), poly(b.shape, R2, .8))); ln = np.zeros((H, W), np.uint8); cv2.polylines(ln, [np.int32([(534, 288), (535, 638)])], False, 255, 3, cv2.LINE_AA); [cv2.line(ln, a_, b_, 200, 1, cv2.LINE_AA) for a_, b_ in (((456, 408), (532, 414)), ((458, 520), (532, 520)))]; c = np.clip(c * (1 - (ln.astype(np.float32) / 255 * .6)[..., None]), 0, 255)
    for k in 'DACB':
        P = BL[k]; one = smooth(b, P, cv2.dilate(((lu > ml + 26) | (lu < ml - 34) | (rg < mrg - 9) & (b[:, :, 0] > 70)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0, 8, .85); c = over(c, one, poly(b.shape, P, .7)); e = np.zeros((H, W), np.uint8); cv2.polylines(e, [np.int32(np.array(P[8:-8]) * 16)], False, 255, 1, cv2.LINE_AA, 4); e = cv2.GaussianBlur(e.astype(np.float32) / 255, (0, 0), .7) * 1.5; c = over(c, np.full_like(c, (92, 136, 158) if k != 'D' else (60, 82, 92)), np.clip(e, 0, 1) * (.55 if k != 'D' else .4)); c = np.clip(c * (1 - (poly(b.shape, P, .7) * .34 * np.clip(1 - np.hypot(xx - 650, yy - 466) / 74, 0, 1))[..., None]), 0, 255)
    m = np.maximum(poly(b.shape, HU, .8), np.maximum(poly(b.shape, R1, .8), poly(b.shape, R2, .8))); m = np.maximum(m, poly(b.shape, BL['C'], .8)); m = m * (1 - cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1) * 0); s, m = np.rot90(c, 2).copy(), np.rot90(m, 2).copy(); dy = 30; s = np.vstack([s[:1].repeat(dy, 0), s[:-dy]]); m = np.vstack([np.zeros((dy, W), np.float32), m[:-dy]]); o = water(H, W, (60, 160, 178), (30, 122, 146), (14, 82, 106), 15)
    lg = 1.04 + .50 * np.clip((460 - yy) / 330, 0, 1); s = np.clip(s * lg[..., None], 0, 255); hz = np.clip((470 - xx) / 380, 0, 1)[..., None] ** 1.2 * .86; s = s * (1 - hz) + o * hz * .92; o = over(o, s, m)
    # her name, upside down, near the deck; the home port above it
    o = lettering(o, 'EDMUND FITZGERALD', [(1078, 590), (1010, 628), (930, 648), (840, 652), (752, 640)], 27, (188, 198, 200), .82); o = lettering(o, 'MILWAUKEE', [(1010, 566), (950, 592), (890, 604), (828, 604)], 19, (184, 194, 196), .82)
    # the lake bed and its dust
    w0 = src(15)[640:768, 0:790].astype(np.float32); w0 = cv2.resize(w0, (1040, 190), interpolation=cv2.INTER_CUBIC); k = np.clip((np.arange(W, dtype=np.float32) - 880) / 150, 0, 1)[None, :, None]; b1, b2 = np.zeros((190, W, 3), np.float32), np.zeros((190, W, 3), np.float32); b1[:, :1040] = w0; b2[:, W - 660:] = w0[:, 150:810]; bed = (b1 * (1 - k) + b2 * k) * np.array([1.12, 1.16, 1.20], np.float32); q = o.copy(); q[578:768] = bed; top = ragged([(-10, 648), (140, 652), (320, 662), (520, 676), (720, 688), (900, 690), (1040, 678), (1120, 652), (1240, 640), (1390, 646)], 5, 15); bm = poly(b.shape, list(map(tuple, top)) + [(1390, 780), (-10, 780)], 1.4); dk = 1 - .34 * np.exp(-np.clip(yy - np.interp(xx[0], top[:, 0], top[:, 1])[None], 0, None) / 14) * ((xx > 260) & (xx < 1130)); far = np.clip((yy - 640) / 60, .5, 1)[..., None]; o = over(o, (q * dk[..., None]) * far + o * (1 - far), bm)
    # the robot, its lamps on the letters
    w = src(15).astype(np.float32); rob = np.maximum(poly(b.shape, [(914, 482), (1026, 457), (1030, 452), (1111, 456), (1123, 555), (1033, 591), (924, 584)], .7), poly(b.shape, [(926, 582), (888, 540), (852, 586), (834, 592), (834, 572), (854, 560), (884, 526), (896, 530), (932, 564)], .7)); dx, dY = 230, -36; Mv = np.float32([[1, 0, dx], [0, 1, dY]]); r2, m2 = cv2.warpAffine(w, Mv, (W, H)), cv2.warpAffine(rob, Mv, (W, H))
    beam = poly(b.shape, [(1170, 468), (1224, 464), (900, 690), (700, 650), (820, 520)], 30) * np.clip((xx - 690) / 420, 0, 1); o = np.clip(o + beam[..., None] * np.array([62, 84, 88], np.float32) * .55, 0, 255); oo = o.astype(np.uint8).copy(); cv2.polylines(oo, [np.int32(curve([(1258, 426), (1262, 378), (1292, 300), (1320, 200), (1324, 90), (1342, -10)]) * 8)], False, (34, 32, 26), 3, cv2.LINE_AA, 3); return over(oo.astype(np.float32), r2, m2)


JOBS = {'015': p015, '001': p001, '007': p007, '016': p016, '022': p022, '028': p028}
if __name__ == '__main__':
    for k in (sys.argv[2:] or JOBS): cv2.imwrite(os.path.join(OUT, k + '.jpg'), large(np.clip(JOBS[k](), 0, 255).astype(np.uint8)), [1, 93]); print(k)
