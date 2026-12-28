"""Video 20: small repairs to the owner's paintings, so that they fit the facts, then twice the size (2752 x 1536).

Mountains become low shores (there are none round Green Bay), fake signatures and lettering go away, frames and canvas edges are cut off,
two canoes and one coin too many are taken out, the walker is always in yellow.
    python3 tools/gfx/video20_retouch.py SOURCE_DIR [number ...]      reads CH01_SHOT001.jpg ... (1376 x 768), writes video-20/images/001.jpg ...
"""
import os, sys, numpy as np, cv2
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'video-20', 'images'); W, H = 1376, 768
rng = np.random.default_rng(20)


def rough(n, s, seed): r = np.random.default_rng(seed); a = r.normal(0, 1, n).astype(np.float32); a = cv2.GaussianBlur(a[None], (0, 0), s)[0]; return a / (a.std() + 1e-6)


def mask(P, soft=1.2, holes=()):
    m = np.zeros((H, W), np.float32)
    for p in P: cv2.fillPoly(m, [np.int32(p)], 1.0, cv2.LINE_AA)
    for p in holes: cv2.fillPoly(m, [np.int32(p)], 0.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), soft) if soft else m


def low(im, tops, new, up=120, m=7, keep=None, seed=1, wob=2.2, haze=.35, x0=None, x1=None):
    """The hills end at the line 'new' instead of 'tops': the sky above them is stretched down to it. keep = a mask of what stands in front."""
    a = im.astype(np.float32); xs = np.arange(W, dtype=np.float32); t = np.interp(xs, *zip(*tops)) - m; n = np.interp(xs, *zip(*new)) + wob * rough(W, 9, seed) + .6 * wob * rough(W, 3, seed + 1); n = np.maximum(n, t); s0 = np.maximum(2, t - up)
    y = np.arange(H, dtype=np.float32)[:, None]; k = (t - s0) / np.maximum(n - s0, 1); src = np.where((y >= s0) & (y <= n + 2), s0 + (y - s0) * k, y).astype(np.float32); st = cv2.remap(a, np.tile(xs, (H, 1)), src, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    r = np.random.default_rng(seed + 5); g = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=2.4, sigmaY=.9); st += (g / g.std() * 2.0)[..., None]; w = np.clip(n - y + .5, 0, 1) * (y >= s0); f = np.ones(W, np.float32); x0 = tops[0][0] if x0 is None else x0; x1 = tops[-1][0] if x1 is None else x1
    if x0 > 5: f *= np.clip((xs - x0) / 40, 0, 1)
    if x1 < W - 5: f *= np.clip((x1 - xs) / 40, 0, 1)
    w = w * f
    if keep is not None: w = w * (1 - keep)
    o = a * (1 - w[..., None]) + st * w[..., None]
    if haze: d = y - n; h = np.exp(-np.clip(d, 0, None) / 16) * (d > 0) * haze * f * (1 - (keep if keep is not None else 0)); c = st[np.clip(n.astype(int) - 3, 0, H - 1), np.arange(W)][None]; c = cv2.GaussianBlur(c, (0, 0), sigmaX=14, sigmaY=.1); o = o * (1 - h[..., None]) + c * h[..., None]
    return np.clip(o, 0, 255).astype(np.uint8)


def strokes(im, box, thr=9, light=False, k=9, grow=1):
    """Thin dark (or light) strokes in a box, a signature or lettering, are painted over from their surroundings."""
    x0, y0, x1, y1 = box; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)); h = cv2.morphologyEx(g, cv2.MORPH_TOPHAT if light else cv2.MORPH_BLACKHAT, e); m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = ((h[y0:y1, x0:x1] > thr) * 255).astype(np.uint8); m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=grow); return cv2.inpaint(im, m, 4, cv2.INPAINT_TELEA)


def clone(im, box, dx, dy, soft=7):
    """Copy a neighbouring patch over a box (soft edges)."""
    x0, y0, x1, y1 = box; M = np.float32([[1, 0, -dx], [0, 1, -dy]]); s = cv2.warpAffine(im, M, (W, H), borderMode=cv2.BORDER_REFLECT); m = mask([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], soft)[..., None]; a = im.astype(np.float32); s = s.astype(np.float32); lo = lambda q: cv2.GaussianBlur(q, (0, 0), 18); s = s - lo(s) + lo(a) * .5 + lo(s) * .5; return np.clip(a * (1 - m) + s * m, 0, 255).astype(np.uint8)


def cover(im, box):
    """A fake signature disappears under a piece of the same painting from beside it: brush strokes stay brush strokes."""
    x0, y0, x1, y1 = box; w = x1 - x0; best = None; a = im.astype(np.float32); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32); ring = np.zeros((H, W), bool); ring[max(0, y0 - 16):y1, max(0, x0 - 16):min(W, x1 + 16)] = True; ring[y0:y1, x0:x1] = False
    for dx in list(range(-w - 330, -w - 8, 14)) + list(range(w + 8, w + 331, 14)):              # the neighbour that fits best round the edge
        for dy in (0, -14, -28, -44):
            if x0 + dx < 0 or x1 + dx > W or y0 + dy - 16 < 0: continue
            sh = cv2.warpAffine(a, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H), borderMode=cv2.BORDER_REFLECT); e = float(np.mean(np.abs(cv2.GaussianBlur(sh, (0, 0), 4)[ring] - cv2.GaussianBlur(a, (0, 0), 4)[ring])))
            if best is None or e < best[0]: best = (e, dx, dy)
    _, dx, dy = best; sh = cv2.warpAffine(a, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H), borderMode=cv2.BORDER_REFLECT); m = mask([[(x0 + 6, y0 + 8), (x1 + (40 if x1 >= W - 2 else -6), y0 + 8), (x1 + (40 if x1 >= W - 2 else -6), y1 + 40), (x0 - (40 if x0 <= 2 else -6), y1 + 40)]], 6)[..., None]; lo = lambda q: cv2.GaussianBlur(q, (0, 0), 26); sh = sh + (lo(a) - lo(sh)) * .6
    return np.clip(a * (1 - m) + sh * m, 0, 255).astype(np.uint8)


def slide(im, P, dx, dy, soft=2.2):
    """What lies dx, dy further covers the polygon P."""
    s = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT).astype(np.float32); m = mask([P], soft)[..., None]; return np.clip(im * (1 - m) + s * m, 0, 255).astype(np.uint8)


def patch(im, P, dx, dy):
    """The same with colours that melt into the surroundings."""
    s = cv2.warpAffine(im, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(P)], 255); x, y, w, h = cv2.boundingRect(m); return cv2.seamlessClone(s, im, m, (x + w // 2, y + h // 2), cv2.NORMAL_CLONE)


def crop(im, x0, y0, x1, y1): a = im[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]; return cv2.resize(a, (W, H), interpolation=cv2.INTER_CUBIC)


def yellow(im, P, k=1.25, soft=1.6):
    """The walker's coat is yellow."""
    m = mask([P], soft)[..., None]; a = im.astype(np.float32); l = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]; c = np.clip(l * k * np.float32((.22, .80, 1.12)) + np.float32((0, 10, 22)), 0, 255); return np.clip(a * (1 - m) + c * m, 0, 255).astype(np.uint8)


def big(im):
    """Twice the size, a little crisper, with a fine canvas grain so that it stays a painting when the camera goes in."""
    a = cv2.resize(im, (2 * W, 2 * H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); a = a + .75 * (a - cv2.GaussianBlur(a, (0, 0), 1.6)) + .22 * (a - cv2.GaussianBlur(a, (0, 0), 5)); n = rng.normal(0, 1, (2 * H, 2 * W)).astype(np.float32); g = cv2.GaussianBlur(n, (0, 0), sigmaX=1.7, sigmaY=.5) + cv2.GaussianBlur(n, (0, 0), sigmaX=.5, sigmaY=1.7); return np.clip(a + (g / g.std() * 1.9)[..., None], 0, 255).astype(np.uint8)


SIGN = {5: (1255, 712, 1376, 768), 8: (0, 718, 110, 768), 10: (1240, 708, 1376, 768), 13: (20, 706, 160, 768), 14: (1240, 708, 1376, 768), 17: (1255, 712, 1376, 768), 18: (1240, 706, 1376, 768), 27: (1240, 700, 1376, 768), 28: (1200, 704, 1340, 768), 32: (1245, 704, 1376, 768), 33: (1250, 700, 1376, 768), 37: (1255, 706, 1376, 768), 40: (1215, 704, 1376, 768), 52: (1225, 706, 1376, 768), 56: (1235, 704, 1376, 768)}


def repair(n, im):
    if n in SIGN: im = cover(im, SIGN[n])
    if n == 1:
        im = low(im, [(748, 243), (830, 231), (920, 226), (1010, 214), (1050, 200), (1085, 186), (1130, 184), (1240, 183), (1270, 168), (1376, 164)], [(748, 247), (900, 246), (1100, 243), (1376, 240)], up=110, seed=3); im = low(im, [(0, 212), (100, 212), (150, 222), (262, 226), (272, 230)], [(0, 244), (272, 247)], up=100, seed=4, x1=272)
    if n == 2: im = crop(im, .047, .046, .953, .952)
    if n == 3: im = crop(im, .166, .03, .986, .85)
    if n == 9: im = crop(im, .072, .066, .930, .924)
    if n == 11: im = low(im, [(0, 188), (40, 172), (90, 148), (130, 174), (160, 163), (195, 180), (225, 151), (275, 139), (320, 149), (360, 178), (400, 161), (470, 178), (500, 208), (560, 204), (620, 206), (700, 217), (760, 230), (830, 252), (880, 258)], [(0, 250), (120, 252), (250, 258), (340, 268), (420, 272), (520, 270), (640, 262), (880, 262)], up=130, seed=5, haze=.5)
    if n == 13: im = low(im, [(545, 392), (640, 390), (760, 396), (850, 388), (940, 378), (985, 362), (1050, 354), (1100, 360), (1160, 376), (1230, 362), (1290, 357), (1376, 356)], [(545, 418), (700, 424), (900, 424), (1376, 418)], up=95, seed=6, haze=.25)
    if n == 19:
        keep = np.maximum(mask([[(884, 372), (900, 372), (928, 398), (945, 398), (948, 470), (1018, 478), (1012, 510), (850, 510), (850, 470), (884, 460)]], 1.5), mask([[(440, 492), (446, 440), (480, 432), (520, 428), (560, 430), (600, 436), (604, 492)]], 2))
        im = low(im, [(0, 298), (110, 298), (180, 312), (230, 284), (300, 290), (340, 316), (380, 360), (420, 372), (470, 360), (540, 366), (585, 398), (625, 420), (650, 428)], [(0, 398), (120, 396), (260, 420), (330, 440), (400, 456), (650, 456)], up=130, seed=7, haze=.45, keep=keep)
        im = low(im, [(690, 454), (740, 424), (800, 398), (865, 386), (900, 338), (1000, 322), (1040, 302), (1100, 306), (1200, 345), (1260, 340), (1290, 322), (1376, 314)], [(690, 458), (860, 452), (1050, 446), (1130, 424), (1220, 402), (1376, 392)], up=130, seed=8, haze=.45, keep=keep)
        a = im.astype(np.float32); y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.random.default_rng(3); al = np.zeros((H, W), np.float32)
        for i in range(120): u = i / 119; cx, cy = 938 + 400 * u + r.normal(0, 4 + 10 * u), 401 - 128 * u ** .85 + r.normal(0, 2 + 10 * u); s = 6 + 30 * u; al += .20 * (1 - u) ** 1.1 * np.exp(-((x - cx) ** 2 + 2.0 * (y - cy) ** 2) / (2 * s * s)) * r.uniform(.4, 1.3)
        q = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=9, sigmaY=5); al = np.clip(al * (1 + .22 * q / q.std()), 0, .74) * (1 - keep); im = np.clip(a * (1 - al[..., None]) + np.float32((58, 60, 63)) * al[..., None], 0, 255).astype(np.uint8)
    if n == 21: im = strokes(im, (862, 268, 1010, 300), 5, light=True, k=11, grow=2)
    if n == 8: im = slide(im, [(270, 540), (300, 540), (350, 552), (420, 552), (474, 545), (474, 586), (440, 587), (400, 585), (374, 580), (360, 566), (352, 564), (342, 573), (270, 566)], 0, -36, 1.4); im = slide(im, [(270, 563), (343, 571), (340, 588), (300, 592), (270, 582)], -8, 25, 2.5)
    if n == 22:                                                                                   # the crate: planks run on over the lettering
        for x0, x1, d in ((694, 736, 128), (730, 772, 92), (768, 816, 50)): im = slide(im, [(x0, 516 + .2 * (x0 - 694)), (x1, 516 + .2 * (x1 - 694)), (x1, 584 + .2 * (x1 - 694)), (x0, 584 + .2 * (x0 - 694))], d, .2 * d)
        im = strokes(im, (820, 532, 874, 552), 7, k=7); im = slide(im, [(900, 572), (962, 560), (962, 592), (900, 604)], 0, -14); im = slide(im, [(694, 618), (800, 638), (800, 660), (694, 640)], 74, 13)
    if n == 29:
        keep = np.maximum(mask([[(830, 412), (900, 404), (905, 316), (910, 316), (912, 396), (952, 396), (954, 352), (994, 352), (996, 398), (1044, 400), (1047, 326), (1054, 326), (1058, 406), (1120, 420), (1120, 462), (830, 462)]], 1.0), mask([[(955, 356), (1050, 330), (1060, 344), (990, 366)]], 4) * .7)
        im = low(im, [(630, 402), (700, 382), (750, 364), (800, 360), (860, 362), (1000, 352), (1060, 326), (1110, 306), (1180, 320), (1240, 308), (1300, 296), (1376, 302)], [(630, 418), (900, 420), (1376, 416)], up=120, seed=9, haze=.5, keep=keep); im = strokes(im, (1106, 396, 1130, 426), 8, k=9)
    if n == 31: im = low(im, [(0, 316), (60, 313), (120, 308), (180, 299), (230, 312), (280, 328), (350, 328), (420, 350), (520, 360), (600, 367), (646, 370)], [(0, 368), (300, 372), (646, 376)], up=120, seed=10, haze=.3, x1=646)
    if n == 32:
        keep = mask([[(790, 372), (838, 330), (880, 306), (904, 284), (918, 302), (944, 296), (946, 242), (964, 222), (982, 244), (984, 292), (1010, 276), (1024, 266), (1040, 286), (1066, 286), (1078, 300), (1100, 326), (1126, 340), (1160, 348), (1196, 382), (1218, 398), (1262, 424), (790, 424)]], 1.6)
        im = low(im, [(1060, 326), (1100, 312), (1150, 288), (1190, 272), (1230, 264), (1270, 252), (1320, 258), (1376, 246)], [(1060, 392), (1220, 394), (1376, 390)], up=130, seed=21, haze=.3, keep=keep); im = low(im, [(0, 326), (60, 322), (120, 318), (170, 326), (215, 338), (262, 346)], [(0, 378), (262, 380)], up=110, seed=22, haze=.3, x1=262)
        im = yellow(im, [(533, 520), (560, 520), (566, 545), (564, 585), (530, 585), (528, 545)], 1.5)
    if n == 38: im = crop(im, .013, 0, .987, .974)
    if n == 40: im = low(im, [(600, 332), (700, 318), (750, 292), (800, 271), (880, 266), (930, 280), (980, 241), (1020, 231), (1080, 206), (1140, 216), (1180, 236), (1240, 246), (1290, 231), (1330, 226), (1376, 210)], [(600, 340), (900, 341), (1376, 338)], up=130, seed=11, haze=.4)
    if n == 41: m = mask([[(610, 130), (700, 98), (860, 110), (1000, 96), (1180, 118), (1262, 170), (1262, 330), (1180, 372), (980, 372), (690, 345), (606, 300)]], 16)[..., None]; im = np.clip(im * (1 - .52 * m), 0, 255).astype(np.uint8)
    if n == 42:                                                                                   # nobody saw her go: no bystanders on the shore
        im = slide(im, [(158, 604), (340, 604), (342, 664), (300, 667), (258, 666), (250, 655), (158, 652)], 172, -4, 2.2); y, x = np.mgrid[0:H, 0:W].astype(np.float32); st = cv2.remap(im, x, np.where((y > 648) & (y < 692), 685 + .18 * (y - 650), y).astype(np.float32), cv2.INTER_CUBIC); m = mask([[(140, 656), (200, 653), (250, 655), (266, 667), (262, 690), (136, 690)]], 3)[..., None]; im = np.clip(im * (1 - m) + st * m, 0, 255).astype(np.uint8)
    if n == 44: im = hose(im)
    if n == 45: im = repair45(im)
    if n == 50: im = low(im, [(850, 128), (880, 112), (910, 110), (940, 97), (975, 97), (1000, 118), (1025, 104), (1060, 116), (1085, 74), (1106, 78), (1124, 84), (1156, 84), (1180, 104), (1226, 106)], [(850, 140), (1000, 139), (1226, 136)], up=60, seed=12, haze=.15, x1=1226, wob=1.6)
    if n == 53: im = crop(im, 0, .012, .872, .884)                                                 # nobody watches the fire: who was there is not known
    if n == 56:
        keep = np.maximum(mask([[(424, 330), (440, 324), (500, 344), (546, 360), (546, 404), (424, 404)]], 1.5), mask([[(222, 358), (238, 358), (250, 392), (244, 446), (214, 446), (210, 392)]], 1.2))
        im = low(im, [(0, 320), (60, 317), (140, 314), (200, 320), (280, 324), (330, 338), (420, 342), (560, 344), (700, 340), (850, 336), (930, 320), (1000, 306), (1060, 310), (1130, 320), (1200, 330), (1250, 318), (1300, 311), (1376, 305)], [(0, 368), (700, 371), (1376, 367)], up=110, seed=13, haze=.35, keep=keep); im = yellow(im, [(224, 361), (237, 361), (248, 392), (245, 418), (214, 418), (212, 392)], 1.55)
    return im


def hose(im):
    """Their pipe was eight inches wide: the big iron drum goes away, the hose ends in an open mouth in front of the shovel."""
    a = im.astype(np.float32); drum = mask([cv2.ellipse2Poly((470, 414), (90, 112), 0, 0, 360, 4)], 0, ()); drum[522:] = 0; drum = np.maximum(drum, mask([[(560, 470), (440, 520), (430, 470), (540, 440)]], 0) * (np.mgrid[0:H, 0:W][0] < 492)); up = [(424, 404), (450, 405), (480, 408), (510, 416), (540, 428), (566, 439), (610, 454)]; dn = [(610, 490), (566, 478), (540, 467), (510, 456), (480, 447), (450, 443), (424, 442)]
    pipe = mask([up + dn], .8); man = mask([[(560, 300), (700, 220), (900, 400), (900, 700), (640, 640), (590, 520), (500, 560), (490, 520), (580, 500), (600, 440)]], 0); drum = drum * (1 - (man > .5)); drum = cv2.dilate(drum, np.ones((5, 5))); known = ((drum < .5) & (pipe < .3) & (man < .5)).astype(np.float32); known[:, 700:] = 0
    num = np.zeros_like(a); den = np.zeros((H, W, 1), np.float32)
    for q in (10, 24, 60): b = cv2.GaussianBlur(known, (0, 0), q)[..., None]; num += cv2.GaussianBlur(a * known[..., None], (0, 0), q) / q ** 2.2; den += b / q ** 2.2
    fill = num / np.maximum(den, 1e-6); fill = cv2.GaussianBlur(fill, (0, 0), 9); src = a[110:300, 430:600]; tex = src - cv2.GaussianBlur(src, (0, 0), 9); tex = np.tile(np.concatenate([np.concatenate([tex, tex[::-1]], 0), np.concatenate([tex, tex[::-1]], 0)[:, ::-1]], 1), (3, 5, 1))[:H, :W]; fill = fill + tex * .9
    r = np.random.default_rng(44); y, x = np.mgrid[0:H, 0:W].astype(np.float32); m = cv2.GaussianBlur(drum, (0, 0), 3.5)[..., None]; o = a * (1 - m) + fill * m; o = o * (1 - pipe[..., None]) + a * 1.06 * pipe[..., None]
    lay = np.zeros((H, W), np.float32)
    for i in range(34): cx, cy = 432 + 78 * r.uniform(0, 1) ** 1.2, 470 + r.normal(0, 14); s_ = r.uniform(4, 13); lay += .20 * np.exp(-((x - cx) ** 2 + 1.7 * (y - cy) ** 2) / (2 * s_ * s_))   # mud on its way into the mouth
    wob = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=7, sigmaY=3); wob2 = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6); lay = np.clip(lay * (1 + .55 * wob / wob.std()), 0, .62)[..., None]; o = o * (1 - lay) + (np.float32((62, 82, 97)) + (12 * wob2 / wob2.std())[..., None]) * lay; o = np.clip(o, 0, 255).astype(np.uint8)
    cv2.ellipse(o, (425, 424), (12, 22), 4, 0, 360, (50, 70, 80), -1, cv2.LINE_AA); cv2.ellipse(o, (424, 424), (12, 22), 4, 250, 330, (92, 122, 134), 2, cv2.LINE_AA); cv2.ellipse(o, (423, 424), (9, 18), 4, 0, 360, (14, 19, 25), -1, cv2.LINE_AA)
    k = mask([cv2.ellipse2Poly((425, 424), (22, 32), 0, 0, 360, 6)], 3)[..., None]; g = cv2.GaussianBlur(o, (0, 0), .8).astype(np.float32); return np.clip(o * (1 - k) + g * k, 0, 255).astype(np.uint8)


def repair45(im):
    """Three pennies, not four."""
    im = slide(im, [(797, 640), (822, 638), (838, 629), (847, 625), (860, 640), (858, 658), (832, 667), (806, 659), (792, 646)], 46, -4, 2.4); return slide(im, [(800, 646), (850, 640), (856, 660), (830, 668), (804, 660)], -96, 16, 5)


if __name__ == '__main__':
    S = sys.argv[1]; N = [int(q) for q in sys.argv[2:]] or range(1, 58); os.makedirs(OUT, exist_ok=True)
    for n in N:
        im = cv2.imread(os.path.join(S, 'CH01_SHOT%03d.jpg' % n)); assert im is not None and im.shape[:2] == (H, W), n; cv2.imwrite(os.path.join(OUT, '%03d.jpg' % n), big(repair(n, im)), [1, 93])
