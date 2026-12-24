"""Video 18: small repairs to five of the owner's illustrations, so that they fit the facts.

003, 021, 022: hills, woods and houses behind the ships (there are none thirty miles off Chicago) become haze and open water.
009, 014: lettering on a ferry and a crane is taken off.    python3 tools/gfx/video18_retouch.py SOURCE_DIR   (reads and writes 1376 x 768)
"""
import os, sys, numpy as np, cv2
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'video-18', 'images'); SRC = sys.argv[1]
rd = lambda n: cv2.imread(os.path.join(SRC, n)).astype(np.float32)
wr = lambda n, a: cv2.imwrite(os.path.join(OUT, n), np.clip(a, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
lum = lambda a: cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
step = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
rng = np.random.default_rng(18)


def poly(shape, *P, soft=1.2):
    m = np.zeros(shape[:2], np.float32)
    for p in P: cv2.fillPoly(m, [np.array(p, np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), soft)


def grain(a, s=2.0): return a + cv2.GaussianBlur(rng.normal(0, 1, a.shape[:2]).astype(np.float32), (0, 0), .8)[..., None] * s * 1.6


def mix(a, b, m): return a * (1 - m[..., None]) + b * m[..., None]


def ex(a, y0, y1): return cv2.GaussianBlur(a[y0:y1].mean(0, keepdims=True), (0, 0), sigmaX=70, sigmaY=.1)     # one smooth row of colour


# ---- 003: morning mist where the woods were
a = rd('CH01_SHOT003 (1).jpg'); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32); sky = ex(a, 60, 100); L = lum(a)
haze = np.repeat(sky, h, 0) * 1.01 + 3; haze = haze * (1 - .10 * step(y, 180, 330)[..., None]) + np.array([6, 4, 2], np.float32) * step(y, 180, 330)[..., None]
top = np.interp(x[0], [0, 690, 780, 860, 1000, 1080, 1376], [205, 200, 170, 120, 110, 70, 50])[None]; m = step(y, top, top + 45) * (1 - step(y, 318, 470 + 170 * step(x, 820, 1150)) * .96)
hull = poly(a.shape, [(190, 420), (205, 404), (400, 394), (520, 382), (740, 367), (846, 361), (850, 281), (936, 283), (941, 290), (962, 291), (958, 360), (1000, 354), (1130, 346), (1168, 360), (1168, 388), (1120, 408), (900, 460), (740, 492), (560, 506), (240, 640), (150, 640)])
rail = ((y > 250) & (y < 292) & (x > 856) & (x < 968)) * step(L, 118, 150); rail = np.maximum(rail, ((y > 318) & (y < 366) & (x > 776) & (x < 1004)) * step(L, 125, 165) * .8)
wr('003.jpg', mix(a, grain(haze, 1.2), np.clip(m * (1 - np.maximum(hull, rail)), 0, 1)))

# ---- 021: an open horizon behind the shells
a = rd('CH01_SHOT021.jpg'); L = lum(a); s0, w0 = ex(a, 140, 158), ex(a, 222, 232); hz = 212.; f = step(y, 150, hz)[..., None]; fill = np.repeat(s0, h, 0) * (1 - .45 * f) + np.repeat(w0, h, 0) * .45 * f + 5 * f
below = step(y, hz - 1.5, hz + 1.5); fill = mix(fill, np.repeat(w0, h, 0), below); m = step(y, 150, 164) * (1 - step(y, 214, 222)); bright = step(cv2.GaussianBlur(L, (0, 0), .8), 128, 172); keep = np.maximum(bright, ((x > 484) & (x < 512)) * 1.0); keep = np.maximum(keep, step(x, 600, 560) * step(x, 130, 165) * step(L, 118, 150) if False else keep)
wr('021.jpg', mix(a, grain(fill, 1.6), np.clip(m * (1 - keep), 0, 1)))

# ---- 022: the same for the sinking
a = rd('CH01_SHOT022.jpg'); L = lum(a); sky = ex(a, 120, 150); wat = ex(a, 312, 330); hz = 272.; f = step(y, 120, hz)[..., None]; fill = np.repeat(sky, h, 0) * (1 - .30 * f) + np.repeat(wat, h, 0) * .30 * f + 6 * f
refl = a[np.clip(2 * 303 - np.arange(h), 303, h - 1).astype(int)]; rm = (.6 * (1 - step(x, 850, 880) * step(x, 1030, 1000)))[..., None]; near = cv2.GaussianBlur(np.where((x[:1, :, None] > 850), a[299:305].mean(0, keepdims=True), wat), (0, 0), sigmaX=26, sigmaY=.1); fill = mix(fill, refl * rm + np.repeat(near, h, 0) * (1 - rm), step(y, hz - 1.5, hz + 1.5)); shore = np.interp(x[0], [0, 345, 850, 1000, 1376], [274, 274, 283, 292, 303])[None]
m = step(y, 128, 168) * (1 - step(y, shore, shore + 6)); m = np.where((x > 346) & (x < 512), m * (1 - step(y, 268, 271)), m)
el = lambda cx, cy, rx, ry: [(cx + rx * np.cos(u), cy + ry * np.sin(u)) for u in np.linspace(0, 6.28, 24)]
ship = poly((h * 4, w * 4), *[[(px * 4, py * 4) for px, py in q] for q in (
    [(348, 281), (372, 284), (511, 284), (511, 275), (519, 271), (585, 273.5), (688, 273), (720, 273), (736, 273), (800, 273), (803, 279.5), (847, 275), (849, 306), (780, 311), (380, 311), (350, 296)],
    [(526, 263), (570, 263), (568, 270), (560, 274), (536, 274), (528, 269)], [(582, 207), (595, 205), (597, 221), (600.5, 274), (585.5, 274), (583, 222)], [(632, 205), (645, 204), (647, 221), (651.5, 274), (636.5, 274), (634, 222)],
    el(625, 255, 5, 6), [(622, 258), (628, 258), (628.5, 274), (621.5, 274)], el(663, 254, 5, 6), [(660, 258), (666, 258), (666.5, 274), (659.5, 274)], [(632, 261), (636, 261), (636, 274), (632, 274)], [(643, 268), (678, 267.5), (679, 274), (643, 274)], [(604, 267), (609, 262.5), (617, 263), (619, 274), (604, 274)],
    [(687, 251), (718, 250), (719, 268), (720, 274), (688, 274), (686, 262)], [(486.5, 118), (490, 118), (494, 196), (497, 215), (503, 272), (505, 285), (499, 285), (497, 272), (492, 215), (490.5, 196)], [(460, 184), (462, 184), (494.5, 209), (493, 211)],
    [(718.5, 118), (722.5, 118), (727, 180), (729, 195), (731.5, 215), (739, 284), (733, 284), (726, 215), (724.5, 195), (723, 180)], [(727, 184), (732.5, 184), (732.5, 192), (727, 192)])], soft=1.6)
ship = cv2.resize(ship, (w, h), interpolation=cv2.INTER_AREA)
b = mix(a, grain(fill, 1.4), np.clip(m * (1 - ship), 0, 1))
tube = poly((h, w), [(643, 470), (649, 470), (673.5, 496), (671, 500.5), (666.5, 501), (643, 476)], soft=1.0)     # the film says her periscopes were taken out: the tube on the tower becomes water
wr('022.jpg', mix(b, np.roll(b, (-3, 31), (0, 1)), np.clip(tube, 0, 1)))

# ---- 009 and 014: no lettering
def unletter(n, src, boxes, shapes=()):
    a = cv2.imread(os.path.join(SRC, src)); g = lum(a); m = np.zeros(a.shape[:2], np.uint8)
    for q in shapes: cv2.fillPoly(m, [np.array(q, np.int32)], 1)
    for x0, y0, x1, y1, dark in boxes: b = g[y0:y1, x0:x1]; md = np.median(b); m[y0:y1, x0:x1] = ((b < md - 14) if dark else (b > md + 12)).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=1); cv2.imwrite(os.path.join(OUT, n), cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA), [cv2.IMWRITE_JPEG_QUALITY, 95])


unletter('009.jpg', 'CH01_SHOT009 (1).jpg', [(150, 374, 304, 400, True)]); unletter('014.jpg', 'CH01_SHOT014 (1).jpg', [], [[(1293, 377), (1342, 376), (1342, 393), (1293, 395)], [(1137, 284), (1146, 284), (1171, 311), (1171, 317), (1163, 322), (1137, 294)]])
print('five pictures repaired')
