"""Green Bay without its water: a landscape engine for video 20 ("the walk").

The ground is NOAA's own grid of Lake Michigan (3 arc-seconds, public domain), nothing is invented: only colours, light, sky and
haze are ours. The water level can be moved, so the bay really empties from its real shores down to its real deepest place, and
the old river bed is the last water left. Depths are drawn EX times deeper than they are (the frame says so); hills are flattened.

    python3 video20_land.py make mich.grd video-20/bay.npz        once: cut the bay out of the big grid (75 m cells)
    python3 video20_land.py test OUT.jpg                          a few test views

view(cam, light, level) gives an RGB frame and a function that says where a place on the map stands in the picture.
"""
import os, sys, math, functools
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
DATA = os.path.join(ROOT, 'video-20', 'bay.npz')
CELL = 75.0; LAT0, LON0 = 46.085, -88.75; KY = 111132.0; KX = 111320.0 * math.cos(math.radians(45.25))
EX = 38.0                                            # depths are drawn this many times deeper


def xy(lat, lon): return (lon - LON0) * KX, (lat - LAT0) * KY           # metres east and north of the north-west corner


def make(src, dst, s=44.20, e=-85.62):
    sys.path.insert(0, HERE); import video19_geo as G
    V, _ = G.netcdf(src); rd = lambda k: np.fromfile(src, V[k][1], int(np.prod(V[k][0])), offset=V[k][2]).reshape(V[k][0])
    X, Y, Z = rd('x').astype(np.float64), rd('y').astype(np.float64), rd('z').astype(np.float32)
    if Y[0] > Y[-1]: Y = Y[::-1]; Z = Z[::-1]
    w = int((e - LON0) * KX / CELL); h = int((LAT0 - s) * KY / CELL)
    lon = LON0 + (np.arange(w) + .5) * CELL / KX; lat = LAT0 - (np.arange(h) + .5) * CELL / KY
    mx = np.tile(((lon - X[0]) / (X[1] - X[0])).astype(np.float32), (h, 1)); my = np.tile(((lat - Y[0]) / (Y[1] - Y[0])).astype(np.float32)[:, None], (1, w))
    gap = ~np.isfinite(Z); print('cells without a number: %.1f%%' % (100 * gap.mean())); Z = np.where(gap, 30.0, Z).astype(np.float32)      # only land far from the shore
    z = cv2.remap(Z, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); k = np.clip((X[0] - lon) * KX / CELL / 60, 0, 1).astype(np.float32); wild = 34 + 9 * noise(z.shape, 90, 5) + 5 * noise(z.shape, 28, 6)
    z = np.where(k[None] > 0, np.maximum(z, 2) * (1 - k) + np.maximum(wild, 6) * k, z).astype(np.float32)          # west of the grid (88 degrees) there is only land: drawn by us, no depths there
    z = np.where(z > 1.5, np.round(z), np.round(z * 20) / 20); np.savez_compressed(dst, z=np.round(z * 20).astype(np.int16)); print(z.shape, 'deepest %.1f m' % z.min(), os.path.getsize(dst) // 1024, 'KB')


@functools.lru_cache(1)
def ground():
    """Heights in metres (0 = the lake), and what is drawn: the lake floor EX times deeper, the hills flattened."""
    z = np.load(DATA)['z'].astype(np.float32) / 20; r0, c0 = -xy(45.2842, 0)[1] / CELL, xy(0, -86.9190)[0] / CELL; yy, xx = np.mgrid[0:13, 0:13]; i, j = int(r0) - 6, int(c0) - 6          # Pilot Island (3.7 acres) is smaller than a cell of the grid: put in by hand at its real place
    q = np.hypot(yy + i + .5 - r0, xx + j + .5 - c0); z[i:i + 13, j:j + 13] = np.maximum(z[i:i + 13, j:j + 13], np.where(q < 1.9, 4.0, -.6 - 1.1 * (q - 1.9))); z = np.where(z < 0, cv2.GaussianBlur(z, (0, 0), .7), z)
    up = np.maximum(z, 0); h = np.where(z < 0, z * EX, (13 * (1 - np.exp(-up / 13)) + .035 * up) * EX); return z, h.astype(np.float32)


def noise(shape, cell, seed):
    r = np.random.default_rng(seed); a = r.normal(0, 1, (shape[0] // cell + 3, shape[1] // cell + 3)).astype(np.float32)
    a = cv2.resize(a, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC); return a / a.std()


@functools.lru_cache(1)
def albedo():
    """Colours of the ground: October woods and fields on land; sand, silt and mud on the floor."""
    z, h = ground(); s = z.shape; n1, n2, n3, n4 = noise(s, 3, 1), noise(s, 14, 2), noise(s, 60, 3), noise(s, 2, 4); g = n1 * .55 + n2 * .42 + n3 * .34 + n4 * .45
    ramp = lambda v, xs, cs: np.dstack([np.interp(v, xs, [c[k] for c in cs]) for k in range(3)]).astype(np.float32)
    land = ramp(g, [-1.7, -.8, 0, .8, 1.7], [(38, 50, 36), (56, 66, 42), (84, 78, 46), (118, 88, 48), (150, 122, 76)])
    d = -z + 1.8 * n2 + .8 * n1; mud = ramp(d, [0, 3, 9, 20, 34, 50], [(226, 206, 160), (212, 188, 142), (186, 162, 124), (158, 138, 110), (134, 120, 101), (112, 104, 92)])
    low = cv2.GaussianBlur(z, (0, 0), 9) - z; mud *= (1 - .10 * np.clip(low / 4, -1, 1.4))[..., None]; mud *= (1 + .055 * n4 + .045 * n1 + .03 * n2)[..., None]
    gy, gx = np.gradient(z, CELL); st = np.clip(np.hypot(gx, gy) * 22, 0, 1); mud = mud * (1 - .35 * st[..., None]) + np.float32((196, 184, 160)) * (.35 * st[..., None])
    k = np.clip((z + .25) / .5, 0, 1)[..., None]; return np.clip(mud * (1 - k) + land * k, 0, 255).astype(np.float32)


# light: sun from (degrees, 90 = east), how high, colour of sun and shadow, sky from top to horizon, glow round the sun, haze, distance of haze in km
LIGHT = {
    'morning': dict(az=118, el=15, sun=(1.16, 1.0, .78), sh=(.36, .42, .52), top=(84, 122, 164), mid=(172, 192, 204), hor=(244, 220, 178), glow=(255, 224, 158), haze=(224, 208, 180), dist=130, cloud=.7),
    'noon': dict(az=190, el=34, sun=(1.04, 1.0, .92), sh=(.46, .50, .56), top=(84, 130, 180), mid=(160, 192, 214), hor=(226, 226, 214), glow=(250, 240, 214), haze=(212, 216, 212), dist=140, cloud=.7),
    'gold': dict(az=236, el=10, sun=(1.26, .95, .58), sh=(.36, .38, .50), top=(88, 116, 150), mid=(196, 180, 160), hor=(255, 206, 128), glow=(255, 214, 120), haze=(238, 200, 148), dist=115, cloud=.9),
    'dusk': dict(az=250, el=5, sun=(1.02, .62, .46), sh=(.27, .28, .42), top=(48, 56, 92), mid=(120, 98, 122), hor=(236, 146, 96), glow=(255, 176, 96), haze=(150, 116, 122), dist=95, cloud=.9),
    'night': dict(az=150, el=26, sun=(.44, .54, .74), sh=(.17, .21, .33), top=(12, 19, 42), mid=(28, 42, 74), hor=(66, 86, 122), glow=(98, 118, 154), haze=(40, 54, 86), dist=75, cloud=.35),
    'storm': dict(az=290, el=14, sun=(.66, .70, .70), sh=(.25, .29, .33), top=(44, 54, 64), mid=(96, 108, 112), hor=(156, 162, 154), glow=(176, 180, 166), haze=(124, 134, 132), dist=70, cloud=1.0),
    'smoke': dict(az=275, el=12, sun=(.86, .42, .22), sh=(.16, .12, .13), top=(30, 20, 22), mid=(84, 44, 30), hor=(214, 92, 36), glow=(255, 140, 50), haze=(110, 58, 38), dist=42, cloud=1.0),
}


@functools.lru_cache(9)
def lit(name):
    """Ground colours under this light in three sizes. Worked out once and kept in the build folder (the name has the sizes and dates of what it depends on)."""
    k = '%s-%d-%d' % (name, os.path.getmtime(os.path.abspath(__file__)), os.path.getmtime(DATA)); d = os.path.join(ROOT, 'video-20', 'build', 'light'); p = os.path.join(d, k + '.npz')
    if not os.path.exists(p): os.makedirs(d, exist_ok=True); t = p + '.%d.npz' % os.getpid(); np.savez(t, *[np.clip(q, 0, 255).astype(np.uint8) for q in _lit(name)[:3]]); os.replace(t, p)
    z = np.load(p); return [z['arr_%d' % i] for i in range(3)]


def _lit(name):
    """Ground colours under this light, with the long shadows of a low sun, and three smaller copies for the distance."""
    L = LIGHT[name]; z, h = ground(); a = math.radians(L['az']); e = math.radians(L['el']); sx, sy, sz = math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)
    hs = cv2.GaussianBlur(h, (0, 0), .9) * .55; gy, gx = np.gradient(hs, CELL); n = 1 / np.sqrt(gx * gx + gy * gy + 1); d = np.clip((-gx * sx + gy * sy + sz) * n, 0, None) / max(sz, .25) * .62
    dark = np.zeros_like(h); step = 2.2
    for i in range(1, 46):                                                       # is there higher ground towards the sun?
        q = i * step * (1 + i * .02); M = np.float32([[1, 0, -math.sin(a) * q], [0, 1, math.cos(a) * q]]); far = cv2.warpAffine(hs, M, (h.shape[1], h.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        dark = np.maximum(dark, np.clip((far - hs - q * CELL * math.tan(e) * .55) / 60, 0, 1))
    d = d * (1 - .75 * cv2.GaussianBlur(dark, (0, 0), 1.0)); f = np.float32(L['sh']) + np.float32(L['sun']) * np.clip(d, 0, 1.35)[..., None] * .82
    c = np.clip(albedo() * f, 0, 255); P = [c]
    for k in (4, 16, 64): P.append(cv2.resize(c, (c.shape[1] // k, c.shape[0] // k), interpolation=cv2.INTER_AREA))
    return P


@functools.lru_cache(8)
def sky(name, w=5760, h=900):
    """A painted sky all the way round (360 degrees wide)."""
    L = LIGHT[name]; y = np.linspace(0, 1, h)[:, None]; col = np.dstack([np.interp(y[:, 0], [0, .55, 1], [L[k][c] for k in ('top', 'mid', 'hor')]) for c in range(3)])[0].astype(np.float32); s = np.repeat(col[:, None], w, 1)
    x = np.arange(w)[None] / w * 360; dx = (x - L['az'] + 180) % 360 - 180; g = np.exp(-(dx / 38) ** 2) * np.exp(-((1 - y) / .38) ** 2); s += (np.float32(L['glow']) - s) * (.85 * g[..., None]).astype(np.float32)
    r = np.random.default_rng(7); q = np.zeros((h, w), np.float32)
    for c, amp in ((420, 1.0), (180, .7), (80, .45), (34, .28), (14, .16)):
        t = r.normal(0, 1, (h // max(4, c // 5) + 3, w // c)).astype(np.float32); t = np.concatenate([t, t[:, :2]], 1); q += amp * cv2.resize(t, (w + 2 * c, h), interpolation=cv2.INTER_CUBIC)[:, :w]
    q = q / q.std(); m = np.clip((q - .15) / 1.7, 0, 1) * L['cloud'] * np.interp(y, [0, .35, .8, 1], [.75, 1, .8, .25]); edge = np.clip(1.2 - m * 1.6, 0, 1)
    cl = np.float32(L['glow']) * (.35 + .65 * edge[..., None]) * (.55 + .45 * np.exp(-(dx / 75) ** 2))[..., None] + np.float32(L['mid']) * (.45 * (1 - edge[..., None])); s = s * (1 - .8 * m[..., None]) + cl * (.8 * m[..., None])
    if name == 'night':
        for _ in range(1500):
            a, b = int(r.integers(0, w)), int(r.integers(0, int(h * .85))); s[b, a] += (200 * r.random() ** 3 + 30) * (1 - m[b, a])
    return np.clip(s, 0, 255).astype(np.float32)


def view(cam, light='morning', level=-99.0, size=(1920, 1080), steps=1000, want=None):
    """cam: x, y (metres, see xy()), z (height in drawn metres above the lake), head (degrees, 0 = north), hor (row of the horizon, share of the height), fov."""
    W, H = size; z, h = ground(); hgt, wid = z.shape; f = W / 2 / math.tan(math.radians(cam.get('fov', 50)) / 2); a = math.radians(cam['head']); fw = (math.sin(a), math.cos(a)); rt = (math.cos(a), -math.sin(a)); hy = cam.get('hor', .30) * H
    u = ((np.arange(W) + .5 - W / 2) / f).astype(np.float32); near, far = cam.get('near', 250.0), cam.get('far', 190000.0); s = (near * (far / near) ** (np.arange(steps) / (steps - 1))).astype(np.float32)
    X = cam['x'] + s[:, None] * (fw[0] + u[None] * rt[0]); Y = cam['y'] + s[:, None] * (fw[1] + u[None] * rt[1]); mx = X / CELL - .5; my = -Y / CELL - .5
    e = cv2.remap(h, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); L = level * EX; top = np.maximum(e, L) ; row = hy + f * (cam['z'] - top) / s[:, None]
    cm = np.minimum.accumulate(row, 0); ri = np.clip(np.ceil(cm), 0, H).astype(np.int32); pr = np.vstack([np.full((1, W), H, np.int32), ri[:-1]]); ks, cs = np.nonzero(ri < pr)
    A = np.zeros((H + 1, W), np.int32); A[ri[ks, cs], cs] = ks + 1; idx = np.where(A > 0, np.arange(H + 1, dtype=np.int32)[:, None], 0); np.maximum.accumulate(idx, 0, out=idx); C = np.arange(W)[None]; K = A[idx, C][:H]
    seen = K > 0; k = np.maximum(K - 1, 0); k0 = np.maximum(k - 1, 0); r1, r0 = row[k, C], cm[k0, C]; rr = np.arange(H, dtype=np.float32)[:, None] + .5; q = np.clip((r0 - rr) / np.maximum(r0 - r1, 1e-3), 0, 1); S = s[k0] + (s[k] - s[k0]) * q
    px = (cam['x'] + S * (fw[0] + u[None] * rt[0])); py = (cam['y'] + S * (fw[1] + u[None] * rt[1])); mx = (px / CELL - .5).astype(np.float32); my = (-py / CELL - .5).astype(np.float32)
    P = lit(light); lod = np.log2(np.maximum(S / f * 2.2 / CELL, 1e-3)); out = cv2.remap(P[0], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    for i, kk in ((1, 4), (2, 16)):
        w = np.clip(lod - (i - 1) * 2 + .3, 0, 1)[..., None]
        if w.max() > 0: out += (cv2.remap(P[i], (mx + .5) / kk - .5, (my + .5) / kk - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) - out) * w
    LT = LIGHT[light]; dep = level - cv2.remap(z, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if level > -98:
        sun = np.float32(LT['sun']) + np.float32(LT['sh']); tint = np.float32((28, 84, 96)) * sun * .72; deep = np.float32((14, 52, 72)) * sun * .72; t = np.exp(-np.maximum(dep, 0) / 5.5)[..., None]; wat = out * np.float32((.62, .84, .82)) * t + (tint * .55 + deep * .45) * (1 - t)
        gr = np.clip(1 - (rr - hy) / (H * .62), 0, 1) ** 2; wat = wat + (np.float32(LT['hor']) - wat) * (.10 + .42 * gr)[..., None]; m = np.clip(dep / .35, 0, 1)[..., None]; wet = np.exp(-np.maximum(-dep, 0) / 1.6)[..., None] * (dep < 0)[..., None]
        out = out * (1 - .38 * wet * (level < -.2)) ; out = out * (1 - m) + wat * m; foam = np.exp(-(dep / .22) ** 2)[..., None] * np.clip(1.5 - S / 60000, 0, 1)[..., None]; out = out + (np.float32((255, 250, 236)) * sun * .62 - out) * (.55 * foam)
    if want is not None: want.update(depth=np.where(seen, dep, -99), dist=np.where(seen, S, 1e9))        # for stills: how deep the water is in every pixel, and how far away it is
    hz = 1 - np.exp(-(S / (LT['dist'] * 1000)) ** 1.35); out = out + (np.float32(LT['haze']) - out) * hz[..., None].astype(np.float32)
    edge = np.clip(np.minimum(np.minimum(px, wid * CELL - px), np.minimum(-py, hgt * CELL + py)) / 9000, 0, 1).astype(np.float32); edge = edge * edge * (3 - 2 * edge); out = np.float32(LT['haze']) + (out - np.float32(LT['haze'])) * edge[..., None]
    if not seen.all():
        SK = sky(light); hd = (cam['head'] + np.degrees(np.arctan(u))) % 360; sx = np.tile((hd / 360 * SK.shape[1]).astype(np.float32), (H, 1)); sy = np.tile((np.clip(1 - (hy - rr) / (f * .62), 0, 1) * (SK.shape[0] - 1)).astype(np.float32), (1, W)); SKY = cv2.remap(SK, sx, sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); b = np.exp(-np.maximum(hy + f * cam['z'] / far - rr, 0) / (f * .045))[..., None]; out = np.where(seen[..., None], out, SKY + (np.float32(LT['haze']) - SKY) * b)

    def at(lat, lon, up=0.0):
        """Where this place stands in the picture: x, y, distance in metres, and whether nothing hides it."""
        x, y = xy(lat, lon); dx, dy = x - cam['x'], y - cam['y']; d = dx * fw[0] + dy * fw[1]
        if d < near: return None
        r = dx * rt[0] + dy * rt[1]; e = max(float(cv2.remap(h, np.float32([[x / CELL - .5]]), np.float32([[-y / CELL - .5]]), cv2.INTER_LINEAR)[0, 0]), L); sx, sy = W / 2 + f * r / d, hy + f * (cam['z'] - e - up) / d
        c, q = int(round(sx)), int(round(sy)); vis = 0 <= c < W and 0 <= q < H and abs(S[min(H - 1, q + 1), c] - d) < .06 * d + 400; return sx, sy, d, vis
    return np.clip(out, 0, 255).astype(np.uint8), at


def flat(lat, lon, km, light='morning', level=-99.0, size=(1920, 1080), rot=0.0):
    """The same ground straight from above; km = width of the picture. Gives the frame and the place function."""
    W, H = size; z, h = ground(); x, y = xy(lat, lon); p = km * 1000 / W / CELL; a = math.radians(rot); c, sn = math.cos(a) * p, math.sin(a) * p; cx, cy = x / CELL - .5, -y / CELL - .5
    M = np.float32([[c, sn, cx - c * W / 2 - sn * H / 2], [-sn, c, cy + sn * W / 2 - c * H / 2]]); P = lit(light); i = 0 if p < 2.2 else 1; kk = 1 if i == 0 else 4; Mi = M.copy()
    if kk > 1: Mi = M / kk; Mi[:, 2] = (M[:, 2] + .5) / kk - .5
    out = cv2.warpAffine(P[i], Mi, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); LT = LIGHT[light]
    if level > -98:
        dep = level - cv2.warpAffine(z, M, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE); sun = np.float32(LT['sun']) + np.float32(LT['sh']); t = np.exp(-np.maximum(dep, 0) / 5.5)[..., None]
        wat = out * np.float32((.62, .84, .82)) * t + (np.float32((28, 84, 96)) * .55 + np.float32((14, 52, 72)) * .45) * sun * .72 * (1 - t); m = np.clip(dep / .35, 0, 1)[..., None]; wet = np.exp(-np.maximum(-dep, 0) / 1.6)[..., None] * (dep < 0)[..., None]
        out = out * (1 - .38 * wet * (level < -.2)); out = out * (1 - m) + wat * m; foam = np.exp(-(dep / .22) ** 2)[..., None]; out = out + (np.float32((255, 250, 236)) * sun * .62 - out) * (.5 * foam)
    inv = cv2.invertAffineTransform(M)

    def at(lat, lon, up=0.0):
        X, Y = xy(lat, lon); q = inv @ np.array([X / CELL - .5, -Y / CELL - .5, 1.0]); return float(q[0]), float(q[1]), 0.0, 0 <= q[0] < W and 0 <= q[1] < H
    return np.clip(out, 0, 255).astype(np.uint8), at


if __name__ == '__main__':
    if sys.argv[1] == 'make': make(sys.argv[2], sys.argv[3])
