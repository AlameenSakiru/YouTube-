"""Extra guidebook pages for the ships in our newest films (a page is added when a film comes out).

    python3 build_extra.py        # -> out/Extra pages, ships from our newest films.pdf

The entries are in extra.json, in the same form as wrecks.csv ("row") and guide.json. The wall map keeps its fifty wrecks.
"""
import csv, json, os
import build_map, build_guide
from build_map import HERE, SANS, SERIF, INK, MUTED, Sheet, surface
from build_guide import W, H, M, LAKES, wreck_page

FILMS = {'GL51': ('A Lake Superior Shipwreck Full of New Cars. Then the Lake Froze.', 'https://youtu.be/U8PIZ1j8q7g'),
         'GL52': ('A Lake Superior Shipwreck Full of New Cars. Then the Lake Froze.', 'https://youtu.be/U8PIZ1j8q7g'),
         'GL53': ('Why Is There a German U-Boat in Lake Michigan?', 'https://youtu.be/p1uk94pxRoc')}


def main():
    rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8')))
    E = json.load(open(os.path.join(HERE, 'extra.json'), encoding='utf-8')); keys = rows[0].keys()
    for k, e in E.items():
        r = dict.fromkeys(keys, ''); r.update(e['row'], id=k); rows.append(r); build_map.AREA[k] = tuple(e['area'])
    build_guide.VIDEO_LINKS.clear(); build_guide.VIDEO_LINKS.update(FILMS)
    out = os.path.join(HERE, 'out', 'Extra pages, ships from our newest films.pdf')
    surf, cr = surface(out, 8.5, 11, W)
    for i, (k, e) in enumerate(E.items()):
        S = Sheet(cr, W, H, (0, 0, W, H), (41, 49.3, -93, -75.5)); r = next(x for x in rows if x['id'] == k)
        lake = next(l for l in LAKES if r['lake'].startswith(l[0]))
        wreck_page(S, r, e, rows, 'extra page %d' % (i + 1), lake); print(k, r['name'], 'text size', wreck_page.size); cr.show_page()
    surf.finish(); print(out)


main()
