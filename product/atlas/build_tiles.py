"""The wall map cut into letter (or A4) pages to print at home and tape together.

    python3 build_tiles.py OUT.pdf MAP_W_IN MAP_H_IN COLS ROWS [PAGE_W_IN PAGE_H_IN]
"""
import csv, os, sys
import cairo
from build_map import *
from build_map import Sheet, overlay


def build(out, Wi, Hi, cols, rows_, pw=11.0, ph=8.5):
    rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8')))
    W = 3600.0; Hh = W * Hi / Wi; U = Wi * 72 / W; foot = 62.0
    tw, th = Wi * 72 / cols, Hi * 72 / rows_; ox, oy = (pw * 72 - tw) / 2, (ph * 72 - th) / 2
    assert ox >= 18 and oy >= 18, 'tiles do not fit on the page with a quarter-inch margin'
    surf = cairo.PDFSurface(out, pw * 72, ph * 72); cr = cairo.Context(surf)
    surf.set_metadata(cairo.PDFMetadata.TITLE, 'The Great Lakes Shipwreck Atlas: wall map to tape together'); surf.set_metadata(cairo.PDFMetadata.AUTHOR, 'Great Lakes Files')
    for j in range(rows_):
        for i in range(cols):
            cr.save(); cr.rectangle(ox, oy, tw, th); cr.clip(); cr.translate(ox - i * tw, oy - j * th); cr.scale(U, U)
            cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.set_line_cap(cairo.LINE_CAP_ROUND)
            S = Sheet(cr, W, Hh, (0, 0, W, Hh - foot), (40.95, 49.35, -93.1, -75.5)); S.foot = foot; S.Wi = Wi
            base(S); overlay(S, rows); cr.restore()
            cr.set_source_rgba(0, 0, 0, 0.5); cr.set_line_width(0.4)            # trim marks at the corners
            for (x, y) in ((ox, oy), (ox + tw, oy), (ox, oy + th), (ox + tw, oy + th)):
                for dx, dy in ((-14, 0), (14, 0), (0, -14), (0, 14)):
                    if ox < x + dx < ox + tw and oy < y + dy < oy + th: continue
                    cr.new_path(); cr.move_to(x + dx * 0.3, y + dy * 0.3); cr.line_to(x + dx, y + dy); cr.stroke()
            cr.select_font_face('Inter'); cr.set_font_size(7.5); cr.set_source_rgba(0, 0, 0, 0.6)
            cr.move_to(ox, oy - 8); cr.show_text('Row %d of %d, column %d of %d.  Trim to the corner marks and tape edge to edge.' % (j + 1, rows_, i + 1, cols))
            cr.new_path(); cr.show_page()
    surf.finish(); print('pages', cols * rows_)


if __name__ == '__main__':
    a = sys.argv; build(a[1], float(a[2]), float(a[3]), int(a[4]), int(a[5]), *(float(x) for x in a[6:8]))
