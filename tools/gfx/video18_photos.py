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
    'versailles-1919': ('2005676175', .03, .06, .97, .96, 0)}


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


main(sys.argv[1])
