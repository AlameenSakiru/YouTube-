"""The Great Lakes Shipwreck Atlas: one map per lake, sized for a home printer.

    python3 build_lake_maps.py OUT.pdf WIDTH_IN HEIGHT_IN     (five pages, landscape)
    python3 build_lake_maps.py OUT.png WIDTH_IN HEIGHT_IN PX [LAKE]   (preview of one lake)
"""
import csv, math, os, sys
import cairo
from build_map import *
from build_map import Sheet

# lake -> (title, bounds lat0 lat1 lon0 lon1, where the list goes, lake-name label (lat, lon, size, angle))
LAKES = [
    ('Superior', 'Lake Superior', (46.25, 49.15, -92.45, -84.15), 'below', (47.95, -86.9, 0.9, 2)),
    ('Huron', 'Lake Huron', (42.9, 46.45, -84.95, -79.65), 'side', (44.3, -82.35, 0.9, -62)),
    ('Michigan', 'Lake Michigan', (41.5, 46.2, -88.35, -84.55), 'side', (43.4, -86.85, 0.9, -84)),
    ('Erie', 'Lake Erie', (41.25, 43.0, -83.7, -78.7), 'below', (42.42, -80.75, 0.8, -20)),
    ('Ontario', 'Lake Ontario', (43.05, 44.45, -80.0, -75.85), 'below', (43.68, -77.9, 0.8, -8)),
]
WAYS = [('shore', 'from shore'), ('kayak', 'kayak'), ('snorkel', 'snorkel'), ('glass-bottom', 'tour boat'),
        ('recreational dive', 'dive'), ('technical dive', 'technical dive'), ('museum', 'in a museum')]


def ways(r):
    h = r['how_to_see']
    if r['status'].startswith('not found'): return 'Never found.'
    if 'no wreck visible' in h: return 'Memorial on shore only.'
    parts = [w.split('(')[0].split('[')[0].strip().lower() for w in h.split(';')]
    out = [lab for key, lab in WAYS if any(p.startswith(key) for p in parts)]
    return ('See it: ' + ', '.join(out) + '.') if out else 'Not open to visitors.'


def wrap(S, t, width):
    out, cur = [], ''
    for w in t.split():
        if S.width((cur + ' ' + w).strip()) > width and cur: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + [cur]


def fit(S, rows, width, cols, room):
    """The largest story type size at which every column of the list fits, and the height of each entry."""
    per = math.ceil(len(rows) / cols)
    for fs in (10.2, 9.8, 9.4, 9.0, 8.6):
        S.font(SANS, fs); hs = [29 + len(wrap(S, r['hook'], width - 34)) * fs * 1.24 + 9 for r in rows]
        if max(sum(hs[c * per:(c + 1) * per]) for c in range(cols)) <= room: return fs, hs
    return None, []


def page(cr, W, H, rows, lake, title, bounds, where, lab):
    mine = [r for r in rows if r['lake'].startswith(lake)]
    cr.set_source_rgb(1, 1, 1); cr.paint()
    M, top = 34.0, 92.0
    if where == 'below':
        nrow = math.ceil(len(mine) / 3); lh = 26 + nrow * 33 + 12
        rect = (M, top, W - 2 * M, H - top - lh - M - 26); lrect = (M, rect[1] + rect[3] + 10, W - 2 * M, lh); cols = 3
    else:
        # one column beside the map; on the wide 11 x 17 page, where that is too short for the stories, two columns
        T = Sheet(cr, W, H, (M, top, 100, 100), bounds)
        for cols, frac in ((1, 0.50 if lake == 'Michigan' else 0.43), (2, 0.54)):
            lw = W * frac; fs, heights = fit(T, sorted(mine, key=lambda r: r['id']), lw / cols, cols, (H - top - M - 26 - 16) * (1.05 if cols == 1 else 1))      # the 5% comes out of the space between entries
            if fs: break
        else: raise SystemExit('lake map %s: the list does not fit' % lake)
        rect = (M, top, W - 2 * M - lw - 12, H - top - M - 26); lrect = (M + rect[2] + 12, top, lw, rect[3])
    S = Sheet(cr, W, H, rect, bounds)
    q = 0.62
    base(S, z=0.6, regions=False, lake_labels=[(title.upper(), lab[0], lab[1], lab[2], lab[3])], city_size=10.5, lake_size=34)
    items = wreck_items(S, mine)
    place(S, items, city_boxes(S, size=10.5), R=10.5, name_size=11.5, sub_size=9.2, nfixed=0)
    cr.new_path(); cr.rectangle(*rect); cr.set_source_rgb(*INK); cr.set_line_width(1.4); cr.stroke()
    # title
    S.font(SERIF, 40, bold=True); S.text(title, M, 58, INK)
    tw = S.width(title); S.font(SERIF, 17, italic=True)
    S.text('%d wrecks from the Great Lakes Shipwreck Atlas' % len(mine), M + tw + 18, 58, INK, 0.85)
    S.font(SANS, 9.5); S.text('GREAT LAKES FILES  ·  2026 EDITION', W - M, 54, MUTED, 1, 'right', tracking=2)
    cr.new_path(); cr.move_to(M, 72); cr.line_to(W - M, 72); cr.set_source_rgb(*INK); cr.set_line_width(1.6); cr.stroke()
    # list
    x0, y0, lw_, lh_ = lrect; cw = lw_ / cols

    order = sorted(items, key=lambda t: t['n']); hooks = {}
    if where == 'side':                                   # room for each wreck's story in a sentence
        S.font(SANS, fs); hooks = {it['n']: wrap(S, it['r']['hook'], cw - 34) for it in order}
        per = math.ceil(len(order) / cols); pos = []
        for c in range(cols):
            hs = heights[c * per:(c + 1) * per]; gap = min(14, (lh_ - 16 - sum(hs)) / max(1, len(hs) - 1))
            pos += [(x0 + c * cw + 4, y0 + 22 + sum(hs[:i]) + gap * i) for i in range(len(hs))]
    else:
        per = math.ceil(len(order) / cols); fs = 0
        pos = [(x0 + (i // per) * cw + 4, y0 + 26 + (i % per) * 33) for i in range(len(order))]
    for it, (x, y) in zip(order, pos):
        r = it['r']; marker(S, x + 10, y - 4, 9.5, it['cat'], it['kind'], it['n'])
        S.font(SANS, 12.2, bold=True); S.text(r['name'], x + 26, y, INK)
        nw = S.width(r['name']); S.font(SANS, 10.2)
        S.text('  ·  '.join(t for t in (year(r), short(r)) if t), x + 26 + nw + 7, y, MUTED)
        lim = cw - 30; line = r['vessel_type'].split('(')[0].strip().capitalize() + '.  ' + ways(r); ls = 10.2; S.font(SANS, ls)
        while S.width(line) > lim and ls > 8.7: ls -= 0.15; S.font(SANS, ls)                   # a long line gets slightly smaller letters
        if S.width(line) > lim: print('   lake list %s: line too long' % r['id'])
        S.text(line, x + 26, y + 13.5, MUTED)
        S.font(SANS, 12.2, bold=True); w1 = S.width(r['name']); S.font(SANS, 10.2)
        if w1 + 7 + S.width('  ·  '.join(t for t in (year(r), short(r)) if t)) > lim: print('   lake list %s: name line too long' % r['id'])
        for j, line in enumerate(hooks.get(it['n'], [])):
            S.font(SANS, fs); S.text(line, x + 26, y + 13.5 + (j + 1) * fs * 1.24 + 1.5, INK, 0.9)
    # key and footer
    y = H - M + 2; x = M
    for cat, kind, t in (('see', 'exact', 'can be seen without diving'), ('dive', 'exact', 'divers only'),
                         ('none', 'area', 'ring: general area only'), ('lost', 'lost', 'never found')):
        marker(S, x + 7, y - 3.5, 6.5, cat, kind, ''); S.font(SANS, 9.2); S.text(t, x + 18, y, INK, 0.9); x += 26 + S.width(t) + 14
    S.font(SANS, 8.6)
    S.text('Not for navigation or dive planning. Wrecks are protected by law: look, do not take. Sources for every wreck are in the Atlas guidebook.', W - M, y, MUTED, 1, 'right')


def build(out, Wi, Hi, px=None, only=None):
    rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8')))
    W = max(1100.0, 850.0 * Wi / Hi); H = W * Hi / Wi      # wide pages (11 x 17, A4, A3) get the same height as letter, so the same list fits
    surf, cr = surface(out, Wi, Hi, W, px)
    for lake in LAKES:
        if only and lake[0] != only: continue
        page(cr, W, H, rows, *lake)
        if out.endswith('.pdf'): cr.show_page()
    if out.endswith('.png'): surf.write_to_png(out)
    surf.finish()


if __name__ == '__main__':
    out, Wi, Hi = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    build(out, Wi, Hi, int(sys.argv[4]) if len(sys.argv) > 4 else None, sys.argv[5] if len(sys.argv) > 5 else None)
