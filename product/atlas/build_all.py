"""Build every file of The Great Lakes Shipwreck Atlas into out/Great-Lakes-Shipwreck-Atlas/ and zip it.

    python3 build_all.py
"""
import os, shutil, zipfile
import cairo
import build_map, build_lake_maps, build_guide, build_cards, build_tiles
from build_map import HERE, SERIF, SANS, INK, MUTED, COAST, Sheet, surface, overlay
from build_guide import para, bullets, h1, h2, M, W, H

NAME = 'Great-Lakes-Shipwreck-Atlas'
ROOT = os.path.join(HERE, 'out', NAME)


def wall(path, wi, hi):
    S, surf, rows = build_map.build(path, wi, hi); overlay(S, rows); surf.finish()


def start_here(path):
    surf, cr = surface(path, 8.5, 11, W); S = Sheet(cr, W, H, (0, 0, W, H), (41, 49.3, -93, -75.5))
    cr.set_source_rgb(1, 1, 1); cr.paint()
    S.font(SANS, 11.5); S.text('THE GREAT LAKES SHIPWRECK ATLAS', M, 54, COAST, 1, tracking=2.6)
    cr.new_path(); cr.move_to(M, 66); cr.line_to(W - M, 66); cr.set_source_rgba(*INK, 0.7); cr.set_line_width(1.1); cr.stroke()
    y = h1(S, 'Start here', 132) + 20
    y = para(S, 'Thank you for buying the atlas. Everything is a PDF, so it opens on any computer, tablet or phone and prints at any size '
             'without going blurry. Here is what is in each folder and how to print it.', M, y, W - 2 * M, 15.4) + 16
    y = h2(S, '1  Wall map', y)
    y = bullets(S, ['For a print shop or an online poster printer: send wall-map-36x24in.pdf or wall-map-24x18in.pdf (A1 and A2 for metric paper). '
                    'Ask for the same size as the file name, on matte or satin poster paper. Both sizes fit standard frames.',
                    'To print at home: the two "tape-together" files cut the map into ordinary pages. Print at "actual size" (100%), not '
                    '"fit to page", trim each page to its corner marks and tape the pages edge to edge. Nine pages make the 24 x 18 inch map; '
                    'sixteen pages make the 36 x 24 inch map, which is easier to read.'], y, 14.2) + 8
    y = h2(S, '2  Lake maps', y)
    y = bullets(S, ['Five maps, one for each lake, made for a home printer. Use the letter or A4 file on ordinary paper, landscape. '
                    'The 11 x 17 inch and A3 files are the same maps, larger.'], y, 14.2) + 8
    y = h2(S, '3  Guidebook', y)
    y = bullets(S, ['62 pages, letter size, with one page for every wreck: the facts, the story, how to see it and the sources. Read it on '
                    'screen, or print it double-sided. It also prints on A4 if you choose "fit to page".'], y, 14.2) + 8
    y = h2(S, '4  Wreck cards', y)
    y = bullets(S, ['Fifty cards and four extras, nine to a page, the size of a playing card (2.5 x 3.5 inches). Print on card stock at '
                    '"actual size" and cut along the dashed lines. The file is letter size and also prints on A4 at actual size.'], y, 14.2) + 8
    y = h2(S, 'Good to know', y)
    y = bullets(S, ['The number of each wreck is the same on every map, on the cards and in the guidebook.',
                    'This atlas is not for navigation or dive planning. Wrecks are protected by law: look, do not take.',
                    'This copy is for you and your household, or for one teacher\'s classroom. Please do not share the files or sell prints.',
                    'Found a mistake? Tell us in the comments on the Great Lakes Files channel and we will correct the next edition.'], y, 14.2)
    S.font(SANS, 11.5); S.text('© 2026 GREAT LAKES FILES  ·  2026 EDITION', M, H - 60, MUTED, 1, tracking=2.2)
    cr.show_page(); surf.finish()


def main():
    if os.path.isdir(ROOT): shutil.rmtree(ROOT)
    d = {k: os.path.join(ROOT, k) for k in ('1 Wall map', '2 Lake maps', '3 Guidebook', '4 Wreck cards')}
    for p in d.values(): os.makedirs(p)
    start_here(os.path.join(ROOT, 'START HERE.pdf'))
    for name, wi, hi in (('wall-map-36x24in', 36, 24), ('wall-map-24x18in', 24, 18), ('wall-map-A1', 33.11, 23.39), ('wall-map-A2', 23.39, 16.54)):
        wall(os.path.join(d['1 Wall map'], name + '.pdf'), wi, hi)
    build_tiles.build(os.path.join(d['1 Wall map'], 'tape-together-24x18in-9-letter-pages.pdf'), 24, 18, 3, 3)
    build_tiles.build(os.path.join(d['1 Wall map'], 'tape-together-36x24in-16-letter-pages.pdf'), 36, 24, 4, 4)
    build_tiles.build(os.path.join(d['1 Wall map'], 'tape-together-A2-9-A4-pages.pdf'), 23.39, 16.54, 3, 3, 11.69, 8.27)
    for name, wi, hi in (('lake-maps-letter', 11, 8.5), ('lake-maps-11x17in', 17, 11), ('lake-maps-A4', 11.69, 8.27), ('lake-maps-A3', 16.54, 11.69)):
        build_lake_maps.build(os.path.join(d['2 Lake maps'], name + '.pdf'), wi, hi)
    build_guide.build(os.path.join(d['3 Guidebook'], 'guidebook.pdf'))
    build_cards.build(os.path.join(d['4 Wreck cards'], 'wreck-cards.pdf'))
    z = os.path.join(HERE, 'out', NAME + '.zip')
    if os.path.exists(z): os.remove(z)
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for base_, _, files in os.walk(ROOT):
            for f in sorted(files):
                p = os.path.join(base_, f); zf.write(p, os.path.relpath(p, os.path.dirname(ROOT)))
    total = 0
    for base_, _, files in os.walk(ROOT):
        for f in sorted(files):
            p = os.path.join(base_, f); total += os.path.getsize(p); print('%8.2f MB  %s' % (os.path.getsize(p) / 1e6, os.path.relpath(p, ROOT)))
    print('folder %.1f MB, zip %.1f MB' % (total / 1e6, os.path.getsize(z) / 1e6))


if __name__ == '__main__':
    main()
