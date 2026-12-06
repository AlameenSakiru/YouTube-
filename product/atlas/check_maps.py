"""Checks for the maps: every wreck labelled on every map, every published position in the water."""
import csv, os, sys
import numpy as np
import cairo
import build_map, build_lake_maps
from build_map import HERE, data, Sheet

rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8')))
tmp = '/tmp/claude-0/-home-user-YouTube-/5328e787-b9b0-5489-8a3b-8350a66326a6/scratchpad/review'
for wi, hi in ((36, 24), (24, 18), (33.11, 23.39), (23.39, 16.54)):
    build_map.UNLABELED.clear(); S, surf, r = build_map.build(os.path.join(tmp, 'x.png'), wi, hi, 400); build_map.overlay(S, r)
    print('wall map %sx%s: unlabelled %s' % (wi, hi, build_map.UNLABELED or 'none'))
for wi, hi in ((11, 8.5), (17, 11), (11.69, 8.27), (16.54, 11.69)):
    for lake in build_lake_maps.LAKES:
        build_map.UNLABELED.clear(); build_lake_maps.build(os.path.join(tmp, 'x.png'), wi, hi, 300, lake[0])
        if build_map.UNLABELED: print('lake map %s %sx%s: unlabelled %s' % (lake[0], wi, hi, build_map.UNLABELED))
print('lake maps checked')


def inside(pt, poly):
    x, y = pt; xs, ys = poly[:, 0], poly[:, 1]; j = np.roll(np.arange(len(poly)), 1)
    c = ((ys > y) != (ys[j] > y)) & (x < (xs[j] - xs) * (y - ys) / (ys[j] - ys + 1e-12) + xs)
    return c.sum() % 2 == 1


hd = build_map.load('gshhs', 'f'); lakes = [a for l, _, a in hd if l == 2]; isl = [a for l, _, a in hd if l == 3]
def water(la, lo):
    return any(inside((lo, la), a) for a in lakes) and not any(inside((lo, la), a) for a in isl)
def shore_dist(la, lo):
    best = 1e9; k = np.cos(np.radians(la))
    for a in lakes + isl:
        if abs(a[:, 1] - la).min() > 0.5: continue
        d = np.hypot((a[:, 0] - lo) * k, a[:, 1] - la).min() * 69.0; best = min(best, d)
    return best
for r in rows:
    if r['lat']:
        la, lo = float(r['lat']), float(r['lon']); w = water(la, lo); dist = shore_dist(la, lo)
        flag = '' if w else '   <-- ON LAND in the shoreline data'
        print('%s %-24s %8.4f %9.4f  water=%-5s  %.1f mi from shore%s' % (r['id'], r['name'], la, lo, w, dist, flag))
    else:
        la, lo = build_map.AREA[r['id']]; print('%s %-24s %8.4f %9.4f  (ring, area only) water=%s' % (r['id'], r['name'], la, lo, water(la, lo)))
