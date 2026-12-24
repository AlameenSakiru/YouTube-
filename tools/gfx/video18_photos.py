"""Crop and level the Library of Congress photographs for video 18 (borders and handwriting off, nothing added or painted).

    python3 tools/gfx/video18_photos.py SOURCE_DIR   -> video-18/photos/*.jpg     (sources: video-18/photos/SOURCES.md)
"""
import os, sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'video-18', 'photos')
P = {   # name: (Library of Congress id, crop x0, y0, x1, y1, level it?)
    'uc5-banner-ny-1917': ('2014705665', .03, .125, .94, .965, 1), 'uc5-park-ny-1917': ('2014705736', .025, .11, .94, .95, 1), 'uc5-park-front-ny-1917': ('2014705738', .02, .10, .905, .955, 1),
    'uc5-sailors-ny-1917': ('2014705739', .045, .085, .93, .965, 1), 'uc5-christening-ny-1917': ('2014705740', .03, .10, .94, .955, 1), 'uc5-crowd-ny-1917': ('2014705743', .02, .10, .955, .955, 1),
    'uc5-afloat-1916': ('2014704994', .03, .075, .975, .97, 1), 'u118-hastings-1919': ('93510146', .055, .16, .955, .915, 1), 'victory-loan-parade-ny-1919': ('2025163024', .07, .115, .93, .88, 1),
    'lusitania-ny-1907': ('2002721370', .025, .04, .955, .815, 1), 'lusitania-bow-ny-1914': ('2002721377', .012, .065, .98, .985, 1), 'eastland-1915': ('2014699553', .035, .095, .965, .965, 1),
    'milwaukee-harbor-1890s': ('2016801987', .062, .085, .925, .925, 1), 'harbor-beach-1890s': ('2016801764', .072, .085, .92, .925, 1), 'field-museum-etching-1919': ('2003672699', .06, .035, .955, .915, 0),
    'victory-loan-poster-1919': ('00652370', .084, .272, .888, .772, 0), 'grant-park-1910s': ('2016818717', .06, .08, .93, .93, 1), 'michigan-boulevard-1910s': ('2016815540', .06, .08, .93, .93, 1), 
    'versailles-1919': ('2005676175', .03, .06, .97, .96, 0), 'great-lakes-station-1917': ('2007664114', .012, .085, .988, .90, 1)}


OURS = {   # pictures already in research/video-18/pictures: (file, crop, curve): darker for the bleached postcards, lighter for the coarse newspaper prints
    'detroit-bow-1919': ('detroit-1919-bow-3379.jpg', (.135, .05, .965, .80), 'dark'), 'detroit-side-1919': ('detroit-1919-side-3064.jpg', (.04, .05, .975, .80), 'dark'), 'detroit-deck-1919': ('detroit-1919-deck-3062.jpg', (.06, .10, .97, .93), 'dark'),
    'detroit-flags-1919': ('detroit-1919-flags-3380.jpg', (.045, .07, .955, .90), 'dark'), 'herald-tow-1921': ('herald-1921-06-19-uc97-under-tow.jpg', (.02, .135, .985, .97), 'light'), 'herald-gunners-1921': ('herald-1921-06-19-gunners.jpg', (.03, .055, .962, .80), 'light')}


def ours():
    import cv2
    src = os.path.join(os.path.dirname(OUT), '..', 'research', 'video-18', 'pictures')
    for n, (f, (x0, y0, x1, y1), k) in OURS.items():
        a = cv2.imread(os.path.join(src, f), 0).astype(np.float32); h, w = a.shape; a = a[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
        if k == 'dark':
            lo, hi = np.percentile(a, .4), np.percentile(a, 99.8); a = np.clip((a - lo) / (hi - lo), 0, 1); m = np.median(a); a = a ** np.clip(np.log(.50) / np.log(np.clip(m, .1, .93)), 1.0, 1.6); a = .055 + .845 * a
        else:
            b = cv2.GaussianBlur(a, (0, 0), 1.6); lo, hi = np.percentile(b, 1), np.percentile(b, 99.5); a = np.clip((b - lo) / (hi - lo), 0, 1); a = .10 + .86 * a ** .62; c = cv2.createCLAHE(2.0, (6, 6)).apply((a * 255).astype(np.uint8)) / 255; a = .6 * a + .4 * c
        cv2.imwrite(os.path.join(OUT, n + '.jpg'), np.dstack([(np.clip(a, 0, 1) * 255).astype(np.uint8)] * 3), [cv2.IMWRITE_JPEG_QUALITY, 92]); print(n, a.shape)
    p = os.path.join(OUT, 'milwaukee-harbor-1890s.jpg'); a = cv2.imread(p)          # one long scratch in the glass plate, on the right
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32); h, w = g.shape; d = g - cv2.GaussianBlur(g, (0, 0), 14); m = np.zeros((h, w), np.uint8); x0, x1, y0, y1 = int(.74 * w), int(.83 * w), int(.36 * h), int(.82 * h); m[y0:y1, x0:x1] = (d[y0:y1, x0:x1] > 9); m = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=2); cv2.imwrite(p, cv2.inpaint(a, m, 7, cv2.INPAINT_TELEA), [cv2.IMWRITE_JPEG_QUALITY, 92])


def main(src):
    os.makedirs(OUT, exist_ok=True)
    for n, (i, x0, y0, x1, y1, lev) in P.items():
        f = next((os.path.join(src, i + e) for e in ('.tif', '.jpg') if os.path.exists(os.path.join(src, i + e))), None)
        if not f: print('missing', n, i); continue
        im = Image.open(f)
        if im.mode.startswith('I'): im = im.point(lambda v: v / 256).convert('L')
        im = im.convert('RGB'); w, h = im.size; im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
        if im.width > 3000: im = im.resize((3000, round(im.height * 3000 / im.width)), Image.LANCZOS)
        if lev:
            a = np.asarray(im.convert('L'), np.float32); lo, hi = np.percentile(a, .6), np.percentile(a, 99.3); a = np.clip((a - lo) / max(1, hi - lo), 0, 1); m = np.median(a); g = np.clip(np.log(.47) / np.log(max(.05, min(.95, m))), .72, 1.45); im = Image.fromarray((255 * a ** g).astype(np.uint8)).convert('RGB')
        im.save(os.path.join(OUT, n + '.jpg'), quality=91); print(n, im.size)


main(sys.argv[1]); ours()
