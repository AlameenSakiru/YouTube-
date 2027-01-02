#!/usr/bin/env python3
"""Small repairs on the owner's Flow pictures of video 23.   python3 -I tools/gfx/video23_retouch.py FOLDER_WITH_ORIGINALS
Originals: CH01_SHOT001.jpg ... -> video-23/images/001.jpg ... (1376 x 768). Black bars off, made-up lettering off the hulls, foreground people of other ships off, and so on."""
import cv2, os, sys, numpy as np
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'video-23', 'images'); W, H = 1376, 768


def bars(im):
    g = im.max(2).astype(float); r = np.percentile(g, 97, axis=1); c = np.percentile(g, 97, axis=0); f = lambda v: next(k for k in range(len(v)) if v[k] > 16); return f(r), f(r[::-1]), f(c), f(c[::-1])


def crop(im, x0, y0, x1, y1):
    """A part of the picture (shares of its size) blown up to the full size, never stretched."""
    h, w = im.shape[:2]; x0, x1, y0, y1 = x0 * w, x1 * w, y0 * h, y1 * h; cw, ch = x1 - x0, y1 - y0
    if cw / ch > W / H: d = cw - ch * W / H; x0 += d / 2; x1 -= d / 2
    else: d = ch - cw * H / W; y0 += d / 2; y1 -= d / 2
    c = im[int(round(y0)):int(round(y1)), int(round(x0)):int(round(x1))]; o = cv2.resize(c, (W, H), interpolation=cv2.INTER_LANCZOS4); k = W / c.shape[1]
    return cv2.addWeighted(o, 1 + .35 * (k - 1), cv2.GaussianBlur(o, (0, 0), 1.6), -.35 * (k - 1), 0) if k > 1.1 else o


def letters(im, x0, y0, x1, y1, lift=14):
    """Takes light letters off a dark hull."""
    X0, X1, Y0, Y1 = int(x0 * W), int(x1 * W), int(y0 * H), int(y1 * H); p = im[Y0:Y1, X0:X1]; g = cv2.cvtColor(p, cv2.COLOR_BGR2GRAY).astype(np.float32); m = (g - cv2.medianBlur(p, 31).mean(2) > lift).astype(np.uint8) * 255; m = cv2.dilate(m, np.ones((5, 5), np.uint8)); M = np.zeros((H, W), np.uint8); M[Y0:Y1, X0:X1] = m; o = cv2.inpaint(im, M, 5, cv2.INPAINT_TELEA); n = np.random.default_rng(1).normal(0, 4, im.shape[:2])[..., None]; return np.where(M[..., None] > 0, np.clip(o + n, 0, 255), o).astype(np.uint8)


def patch(im, x0, y0, x1, y1, dx, dy=0.0, f=46, flip=False):
    """Covers a place with the same water from dx beside it, soft edge."""
    M = np.zeros((H, W), np.float32); M[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1; M = cv2.GaussianBlur(M, (0, 0), f / 2.5); M = np.clip(M * 1.9 - .45, 0, 1)
    if y1 >= 1: M[-60:] = np.maximum(M[-60:], M[-61:-60])
    src = np.roll(im, (int(dy * H), int(dx * W)), (0, 1)); src = src[:, ::-1] if flip else src; a, b = [cv2.GaussianBlur(q.astype(np.float32), (0, 0), 70) for q in (im, src)]; s = np.clip(src + (a - b) * .6, 0, 255); return (im * (1 - M[..., None]) + s * M[..., None]).astype(np.uint8)


def unlit(im, x0, y0, x1, y1):
    """Lamps that should be out."""
    o = im.astype(np.float32); R, B = o[..., 2], o[..., 0]; m = np.clip((R - B - 62) / 40, 0, 1) * np.clip((R - 120) / 50, 0, 1); q = np.zeros_like(m); q[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = 1; m = cv2.GaussianBlur(cv2.dilate(m * q, np.ones((7, 7))), (0, 0), 2)[..., None]; g = o.mean(2, keepdims=True) * np.float32((.42, .40, .44)); return (o * (1 - m) + g * m).astype(np.uint8)


FIX = {
    3: lambda im: im, 4: lambda im: unlit(im, .66, .2, .96, .6), 7: lambda im: letters(im, .325, .53, .43, .60), 10: lambda im: letters(im, .29, .595, .435, .655, 9), 23: lambda im: letters(im, .885, .61, .965, .665, 10),
    26: lambda im: patch(im, .80, .535, 1, 1, .36, f=22), 30: lambda im: letters(crop(im, .02, .16, .70, .84), .75, .57, .96, .65, 4), 36: lambda im: crop(im, .24, .05, .78, .59), 39: lambda im: crop(im, .18, .01, .90, .73), 43: lambda im: crop(im, .05, .10, .77, .82), 44: lambda im: crop(im, .40, .40, 1, 1), 51: lambda im: crop(im, 0, 0, .82, .82),
    65: lambda im: letters(im, .535, .59, .60, .645, 12), 70: lambda im: unlit(crop(im, .08, .28, .80, 1), 0, 0, .5, .3),
}


def mist(im):
    im = crop(im, .20, .34, .86, 1); y, x = np.mgrid[0:H, 0:W].astype(np.float32); n = cv2.GaussianBlur(np.random.default_rng(4).normal(0, 1, (H, W)).astype(np.float32), (0, 0), 60); n /= abs(n).max(); a = np.clip(1.12 - (y / H + n * .05 - .06) / .30, 0, 1) ** .8 * .97; c = np.float32((150, 166, 184)); return (im * (1 - a[..., None]) + c * a[..., None]).astype(np.uint8)


if __name__ == '__main__':
    for i in range(1, 74):
        im = cv2.imread('%s/CH01_SHOT%03d.jpg' % (SRC, i)); t, b, l, r = bars(im)
        if i == 3:                                                 # a wide black bar below: the water goes on
            im = im[t + 1:H - b - 1]; h = im.shape[0]; n = H - h; low = im[h - n:][::-1].astype(np.float32); k = np.linspace(.95, .55, n)[:, None, None]; im = np.vstack([im, np.clip(low * k, 0, 255).astype(np.uint8)]); s = h; im[s - 12:s + 12] = cv2.GaussianBlur(im, (0, 0), 5)[s - 12:s + 12]
        elif t or b or l or r: im = im[t + (2 if t else 0):H - b - (2 if b else 0), l + (2 if l else 0):W - r - (2 if r else 0)]; im = crop(im, 0, 0, 1, 1)
        im = mist(im) if i == 68 else FIX[i](im) if i in FIX else im; cv2.imwrite('%s/%03d.jpg' % (OUT, i), im, [1, 93])
