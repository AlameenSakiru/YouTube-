"""The Great Lakes Shipwreck Atlas: the guidebook (letter size, one page per wreck).

    python3 build_guide.py OUT.pdf            (the whole book)
    python3 build_guide.py OUT.png PAGE [PX]  (preview of one page, counted from 1)

Reads wrecks.csv and guide.json (story, how to see it, what is unsure, sources) beside this file.
"""
import csv, json, math, os, sys
import cairo, qrcode
from build_map import *
from build_map import Sheet
from build_lake_maps import LAKES, ways

W, H, M = 850.0, 1100.0, 78.0          # 100 units to the inch
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
VIDEO_LINKS = {   # wreck id -> (video title, link)
    'GL01': ("Something About the Edmund Fitzgerald's Wreck No Longer Makes Sense", 'https://youtu.be/aWo0gVdwdH8'),
    'GL02': ('A Ship Vanished in Lake Superior in 1913. It Was Found 100 Years Later', 'https://youtu.be/kaMXB_y4msU'),
    'GL13': ('A Freighter Sank Near the Mackinac Bridge. Her Captain Took the Blame', 'https://youtu.be/6ok4PligU7U'),
    'GL15': ('A Ship From 1894, Perfectly Preserved at the Bottom of Lake Huron', 'https://youtu.be/_dqsqXgBJXs'),
    'GL25': ('The Lake Michigan Shipwreck That Proved Two Survivors Right', 'https://youtu.be/oGEILwCFGCc'),
}
CHANNEL = 'https://www.youtube.com/@GreatLakesFiles'


def date(d):
    """1902-11-21 -> November 21, 1902; 1885-09 -> September 1885; a note in brackets is kept: (last seen)."""
    note = ''
    if ' (' in d: d, note = d.split(' (', 1); note = ' (' + note
    p = d.split('-')
    if len(p) == 3 and all(x.isdigit() for x in p): return '%s %d, %s' % (MONTHS[int(p[1]) - 1], int(p[2]), p[0]) + note
    if len(p) == 2 and all(x.isdigit() for x in p): return '%s %s' % (MONTHS[int(p[1]) - 1], p[0]) + note
    return d + note


def cap(s): return s[:1].upper() + s[1:]


def wrap(S, t, width):
    out, cur = [], ''
    for w in t.split():
        if cur and S.width(cur + ' ' + w) > width: out.append(cur); cur = w
        else: cur = (cur + ' ' + w).strip()
    return out + ([cur] if cur else [])


def para(S, t, x, y, width, size, face=SERIF, col=INK, a=1.0, lead=1.42, bold=False, italic=False):
    S.font(face, size, bold=bold, italic=italic)
    for line in wrap(S, t, width):
        S.text(line, x, y, col, a); y += size * lead
    return y


def qr(S, link, x, y, size):
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(link); q.make(fit=True)
    m = q.get_matrix(); n = len(m); c = size / n; cr = S.cr
    cr.new_path(); cr.rectangle(x - 6, y - 6, size + 12, size + 12); cr.set_source_rgb(1, 1, 1); cr.fill()
    cr.set_source_rgb(*INK)
    for j, row in enumerate(m):
        for i, v in enumerate(row):
            if v: cr.rectangle(x + i * c, y + j * c, c + 0.05, c + 0.05)
    cr.fill()


def header(S, left, n):
    cr = S.cr; cr.set_source_rgb(1, 1, 1); cr.paint()
    S.font(SANS, 11.5); S.text(left.upper(), M, 54, COAST, 1, tracking=2.6)
    S.text('THE GREAT LAKES SHIPWRECK ATLAS', W - M, 54, MUTED, 1, 'right', tracking=2.6)
    cr.new_path(); cr.move_to(M, 66); cr.line_to(W - M, 66); cr.set_source_rgba(*INK, 0.7); cr.set_line_width(1.1); cr.stroke()
    S.font(SANS, 11.5); S.text(str(n), W / 2, H - 46, MUTED, 1, 'center')


def small_map(S0, rect, bounds, rows, focus=None, thin=5, labels=False):
    cr = S0.cr; S = Sheet(cr, W, H, rect, bounds)
    base(S, z=0.5, regions=False, lake_labels=[], cities=CITIES if labels else [], city_size=10.5, thin=thin)
    items = wreck_items(S, rows)
    for it in items:
        if focus and it['r']['id'] == focus: continue
        cr.new_path(); cr.arc(it['x'], it['y'], 3.4, 0, 2 * math.pi); cr.set_source_rgba(*INK, 0.42); cr.fill()
    for it in items:
        if focus and it['r']['id'] == focus:
            if it['kind'] != 'exact':
                cr.new_path(); cr.arc(it['x'], it['y'], 30, 0, 2 * math.pi); cr.set_source_rgba(*CAT[it['cat']], 0.16); cr.fill()
            marker(S, it['x'], it['y'], 13, it['cat'], it['kind'], it['n'])
    cr.new_path(); cr.rectangle(*rect); cr.set_source_rgb(*INK); cr.set_line_width(1.2); cr.stroke()
    return S, items


def wreck_page(S, r, g, rows, pageno, lake):
    cr = S.cr; header(S, lake[1], pageno); n = int(r['id'][2:]); cat = category(r)
    kind = 'exact' if r['lat'] else ('lost' if r['status'].startswith('not found') else 'area')
    marker(S, M + 24, 122, 24, cat, kind, n)
    S.font(SERIF, 46, bold=True); S.text(r['name'], M + 62, 138, INK)
    S.font(SERIF, 19, italic=True)
    dl = date(r['date_lost'])
    lost_txt = ('last seen ' + dl.replace(' (last seen)', '')) if '(last seen)' in dl else ('lost ' + dl)
    kind = r['vessel_type'].split('(')[0].strip(); kind = kind[:1].upper() + kind[1:]   # keep capitals inside, as in "German U-boat"
    S.text(kind + '  ·  ' + lost_txt, M + 62, 168, INK, 0.85)
    # map and facts
    top = 194; mw, mh = 340, 262
    mine = [x for x in rows if x['lake'].startswith(lake[0])]
    small_map(S, (M, top, mw, mh), lake[2], mine, focus=r['id'])
    S.font(SANS, 10); note = {'exact': 'Shown at the published position', 'area': 'General area only: not a position', 'lost': 'Never found: where she was last seen'}[kind]
    S.text(note, M, top + mh + 16, MUTED)
    fx = M + mw + 28; fw = W - M - fx; y = top + 12; lab = 104
    lost = r['lives_lost'].strip()
    facts = [('Built', r['year_built']), ('Lost', cap(date(r['date_lost']))), ('Cause', cap(r['cause'])),
             ('Length', (r['length_ft'] + ' ft') if r['length_ft'].strip() else ''),
             ('Depth', (r['depth_ft'].replace('-', '–') + ' ft of water') if r['depth_ft'].strip() else ''),
             ('Where', r['nearest_place'][:1].upper() + r['nearest_place'][1:]), ('Protected', r['protected_area']),
             ('Lives lost', 'Unknown' if lost in ('unknown', 'not recorded') else cap(lost)),
             ('Survivors', cap(r['survivors'].strip()) if r['survivors'].strip() not in ('', '0', 'unknown') else ''),
             ('The wreck', {'not found': 'Never found'}.get(r['status'], cap(r['status'])))]
    for k, v in facts:
        v = v.strip()
        if k == 'Depth' and not v and kind == 'lost': continue
        if not v or (k == 'Lives lost' and v == 'Unknown'): v = 'Not recorded in the sources read' if k in ('Lives lost', 'Length', 'Depth', 'Built') else ''
        if not v: continue
        S.font(SANS, 9.6); S.text(k.upper(), fx, y, COAST, 1, tracking=1.6)
        y = para(S, v, fx + lab, y, fw - lab, 12.6, SANS, INK, 0.95, 1.28) + 7.5
        cr.new_path(); cr.move_to(fx, y - 15); cr.line_to(fx + fw, y - 15); cr.set_source_rgba(*COAST, 0.22); cr.set_line_width(0.8); cr.stroke()
    y = max(top + mh + 46, y + 14)
    # sources block height is known first, so the text can be fitted above it
    src = g.get('sources') or [{'name': u.split('/')[2], 'url': u} for u in (r['source1_url'], r['source2_url']) if u.startswith('http')]
    vid = VIDEO_LINKS.get(r['id']); qs = 84
    sw = W - 2 * M - (qs + 300 if vid else 0)              # width left for the sources beside a video link
    S.font(SANS, 10.8, bold=True); names = [wrap(S, s_['name'], sw) for s_ in src]
    fy = H - 84 - sum(len(x) for x in names) * 15
    if vid: fy = min(fy, H - 84 - qs)
    blocks = [('The story', g.get('story') or r['hook'], False), ('How to see it', g.get('see') or ways(r), False)]
    if g.get('unsure'): blocks.append(('What the sources do not agree on', g['unsure'], True))
    tw = W - 2 * M; avail = fy - 26 - y
    for size in (17.0, 16.3, 15.6, 15.0, 14.4, 13.8, 13.2, 12.6, 12.0):
        need = 0
        for h_, t, it_ in blocks:
            S.font(SERIF, size * (0.95 if it_ else 1), italic=it_); need += 32 + len(wrap(S, t, tw)) * size * (0.95 if it_ else 1) * 1.4 + 12
        if need <= avail: break
    for h_, t, it_ in blocks:
        S.font(SERIF, 20, bold=True); S.text(h_, M, y, INK)
        cr.new_path(); cr.move_to(M, y + 8); cr.line_to(W - M, y + 8); cr.set_source_rgba(*COAST, 0.7); cr.set_line_width(1); cr.stroke()
        y = para(S, t, M, y + 32, tw, size * (0.95 if it_ else 1), italic=it_, a=0.9 if it_ else 1, lead=1.4) + 12
    if need > avail: print('   page %d (%s): text does not fit even at the smallest size' % (pageno, r['name']))
    wreck_page.size = size
    # sources (and a video link) at the foot
    if vid:
        qr(S, vid[1], W - M - qs, H - 80 - qs, qs)
        S.font(SANS, 10.5); S.text('WATCH THE STORY', W - M - qs - 16, H - 80 - qs + 14, COAST, 1, 'right', tracking=1.8)
        yy = H - 80 - qs + 32; S.font(SANS, 11.5)
        for line in wrap(S, vid[0], 250): S.text(line, W - M - qs - 16, yy, INK, 0.9, 'right'); yy += 15
        S.text(vid[1].replace('https://', ''), W - M - qs - 16, yy + 2, MUTED, 1, 'right')
    S.font(SANS, 10.5); S.text('SOURCES', M, fy, COAST, 1, tracking=1.8); fy += 17
    for s_, ln in zip(src, names):
        S.font(SANS, 10.8, bold=True)
        for part in ln[:-1]: S.text(part, M, fy, INK, 0.9); fy += 15
        S.text(ln[-1], M, fy, INK, 0.9); nw = S.width(ln[-1])
        S.font(SANS, 9.6); u = s_['url'].replace('https://', '').replace('http://', '')
        maxw = sw - nw - 10
        while S.width(u) > maxw and len(u) > 12: u = u[:-2]
        if u != s_['url'].replace('https://', '').replace('http://', ''): u += '…'
        if maxw > 90: S.text(u, M + nw + 10, fy, MUTED)
        fy += 15
    return y


def build(out, page=None, px=None):
    rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8')))
    gp = os.path.join(HERE, 'guide.json'); guide = json.load(open(gp, encoding='utf-8')) if os.path.exists(gp) else {}
    pages = [('cover',), ('use',), ('visit',), ('overview',), ('contents',)]
    for lake in LAKES:
        pages.append(('lake', lake))
        pages += [('wreck', r, lake) for r in rows if r['lake'].startswith(lake[0])]
    pages += [('videos',), ('credits',)]
    num = {}
    for i, p in enumerate(pages):
        if p[0] == 'wreck': num[p[1]['id']] = i + 1
        if p[0] == 'lake': num[p[1][0]] = i + 1
        if p[0] in ('videos', 'credits'): num[p[0]] = i + 1
    surf, cr = surface(out, 8.5, 11, W, px)
    S = Sheet(cr, W, H, (0, 0, W, H), (41, 49.3, -93, -75.5)); worst = 0; sizes = []
    for i, p in enumerate(pages):
        if page and i + 1 != page: continue
        if p[0] == 'wreck':
            y = wreck_page(S, p[1], guide.get(p[1]['id'], {}), rows, i + 1, p[2]); worst = max(worst, y)
            sizes.append(wreck_page.size)
        else:
            FRONT[p[0]](S, rows, i + 1, num, *p[1:])
        if out.endswith('.pdf'): cr.show_page()
    if out.endswith('.png'): surf.write_to_png(out)
    surf.finish(); print('pages', len(pages), 'lowest text', int(worst), 'body sizes', sorted(set(sizes)), 'smallest on', sizes.count(min(sizes)) if sizes else 0, 'pages')


def h1(S, t, y, size=40):
    S.font(SERIF, size, bold=True); S.text(t, M, y, INK); return y + size * 0.55


def h2(S, t, y):
    S.font(SERIF, 21, bold=True); S.text(t, M, y, INK); return y + 30


def bullets(S, items, y, size=14.6, width=None):
    width = width or W - 2 * M - 22
    for t in items:
        S.cr.new_path(); S.cr.arc(M + 6, y - size * 0.32, 2.6, 0, 2 * math.pi); S.cr.set_source_rgb(*COAST); S.cr.fill()
        y = para(S, t, M + 22, y, width, size) + 7
    return y


def key(S, x, y, size=13.5, gap=27):
    for cat, kind, t in (('see', 'exact', 'Can be seen without diving: from shore, by kayak, snorkel or tour boat'),
                         ('dive', 'exact', 'For divers only'),
                         ('none', 'area', 'A ring: general area only. There is no public position, or the site is a grave or withheld'),
                         ('lost', 'lost', 'A dashed ring: never found. It marks roughly where she was last seen')):
        marker(S, x + 11, y - 5, 10.5, cat, kind, ''); S.font(SANS, size); S.text(t, x + 32, y, INK, 0.92); y += gap
    S.font(SANS, size * 0.92); S.text('The color of a dot or ring shows how the wreck can be seen.', x, y + 2, MUTED); y += gap
    return y


def cover(S, rows, n, num):
    cr = S.cr; cr.set_source_rgb(*PAPER); cr.paint()
    cr.new_path(); cr.rectangle(34, 34, W - 68, H - 68); cr.set_source_rgb(*INK); cr.set_line_width(2.4); cr.stroke()
    cr.new_path(); cr.rectangle(44, 44, W - 88, H - 88); cr.set_source_rgba(*INK, 0.55); cr.set_line_width(0.9); cr.stroke()
    S.font(SERIF, 25); S.text('THE GREAT LAKES', W / 2, 190, INK, 0.9, 'center', tracking=13)
    S.font(SERIF, 92, bold=True); S.text('Shipwreck Atlas', W / 2, 292, INK, 1, 'center')
    cr.new_path(); cr.move_to(W / 2 - 240, 326); cr.line_to(W / 2 + 240, 326); cr.set_source_rgba(*INK, 0.6); cr.set_line_width(1.2); cr.stroke()
    S.font(SERIF, 24, italic=True); S.text('Fifty wrecks of the five lakes: where they lie,', W / 2, 372, INK, 0.9, 'center')
    S.text('how deep, and how you can see them', W / 2, 404, INK, 0.9, 'center')
    Sm, items = small_map(S, (78, 470, W - 156, 430), (41.0, 49.3, -92.9, -75.7), [], thin=4)
    its = wreck_items(Sm, rows)
    for it in its:
        cr.new_path(); cr.arc(it['x'], it['y'], 5.2, 0, 2 * math.pi); cr.set_source_rgb(*CAT[it['cat']]); cr.fill_preserve()
        cr.set_source_rgb(*PAPER); cr.set_line_width(1.1); cr.stroke()
    S.font(SERIF, 30, bold=True); S.text('The Guidebook', W / 2, 968, INK, 1, 'center')
    S.font(SANS, 12.5); S.text('GREAT LAKES FILES  ·  2026 EDITION', W / 2, 1006, MUTED, 1, 'center', tracking=3.2)


def use(S, rows, n, num):
    header(S, 'How to use this atlas', n); y = h1(S, 'How to use this atlas', 132) + 22
    y = para(S, 'This guidebook goes with the wall map and the five lake maps. Each of the fifty wrecks has a number, and the number is the same '
             'on every map and in this book.', M, y, W - 2 * M, 15.4) + 18
    y = h2(S, 'The marks on the maps', y); y = key(S, M, y + 2) + 14
    y = h2(S, 'What is on each page', y)
    y = bullets(S, ['A small map of the lake with the wreck marked. The other dots are the rest of that lake\'s wrecks.',
                    'The facts: when she was built and lost, the cause, her length, the depth of water, where she lies, who protects the site, '
                    'how many lives were lost, and when the wreck was found.',
                    'The story, in a few sentences.',
                    'How to see it: what an ordinary visitor can do today, from a walk on a beach to a museum display to a dive.',
                    'What the sources do not agree on, when they disagree.',
                    'The sources, so you can read more and check us.'], y) + 12
    y = h2(S, 'How the facts were checked', y)
    y = bullets(S, ['Every figure in this book was checked against the sources listed on its page: a national marine sanctuary, a national park, a state or '
                    'provincial preserve, a museum, a research group, a news report or Wikipedia. Wherever we could, we used two.',
                    'When two sources disagree, the page says so. When no source gives a figure, the page says "not recorded in the sources read" '
                    'instead of guessing.',
                    'Positions on the maps are the ones published by the body that looks after the wreck, a research group, or Wikipedia. A ring instead of a dot '
                    'means we show only the general area: no position has been made public, or the site is a grave or its position is withheld.',
                    'Dive levels are judged from the depth of water (deeper than about 130 feet is called technical). They are not official ratings.',
                    'Information is as of December 2026. Wrecks are still being found, and access rules change.'], y)


def visit(S, rows, n, num):
    header(S, 'Before you visit', n); y = h1(S, 'Before you visit a wreck', 132) + 22
    y = para(S, 'Most of these wrecks can be visited in some way, and that is part of why they are in this atlas. A few rules apply to all of them.',
             M, y, W - 2 * M, 15.4) + 18
    y = h2(S, 'Look, do not take', y)
    y = bullets(S, ['Shipwrecks in the Great Lakes are protected. In United States waters they belong to the state they lie in, and national marine '
                    'sanctuaries and national parks have their own rules. In Ontario they are protected by provincial law. Removing or damaging '
                    'anything, even a small piece on a beach, is against the law.',
                    'Some sites are closed to diving without a licence. This book says so where the sources say so; always check with the body that '
                    'looks after the site.',
                    'Many wrecks are graves. Treat them the way you would treat a cemetery.'], y) + 12
    y = h2(S, 'On the water and from shore', y)
    y = bullets(S, ['The lakes are cold all year and the weather turns fast. Wear a life jacket in a kayak or small boat, and check the marine '
                    'forecast before you go.',
                    'Wreckage near shore moves. Sand covers and uncovers it, and water levels rise and fall, so a wreck that showed last summer may '
                    'not show this year.',
                    'Respect private land. Use public access points, parks and boat landings.'], y) + 12
    y = h2(S, 'If you dive', y)
    y = bullets(S, ['Dive only within your training. Great Lakes diving means cold water, and many of these wrecks are deep.',
                    'Go with a local dive charter or shop. They know the site, the moorings and the current rules.',
                    'Use the mooring buoys where there are any; do not anchor into a wreck. Buoys are put out for the season and taken in for winter.'], y) + 12
    y = h2(S, 'What this atlas is not', y)
    para(S, 'It is not a chart and not a dive guide. Do not use it for navigation or to plan a dive. Depths and positions are given to tell the story '
         'and to help you find the official page for each wreck, which is listed under Sources.', M, y, W - 2 * M, 15.4)


def overview(S, rows, n, num):
    header(S, 'The fifty wrecks', n); y = h1(S, 'The fifty wrecks', 132) + 14
    rect = (M, y, W - 2 * M, 520); Sm = Sheet(S.cr, W, H, rect, (41.0, 49.3, -92.9, -75.7))
    base(Sm, z=0.5, regions=False, lake_labels=[(a, b, c, d * 0.9, e) for a, b, c, d, e in LAKE_LABELS], cities=[], lake_size=19, thin=4)
    place(Sm, wreck_items(Sm, rows), [], R=8.2, name_size=None, nfixed=0)
    S.cr.new_path(); S.cr.rectangle(*rect); S.cr.set_source_rgb(*INK); S.cr.set_line_width(1.2); S.cr.stroke()
    y = key(S, M, y + 520 + 42) + 16
    para(S, 'The numbers run lake by lake, from Lake Superior down to Lake Ontario. The same number marks the wreck on the wall map, on the lake '
         'maps and at the top of its page in this book. The full list, with page numbers, is on the next page.', M, y, W - 2 * M, 15.4)


def contents(S, rows, n, num):
    header(S, 'Contents', n); h1(S, 'Contents', 132)
    colx = [M, W / 2 + 14]; yy = [178, 178]; cw = W / 2 - M - 14
    for li, lake in enumerate(LAKES):
        c = 0 if li < 2 else 1; x = colx[c]
        S.font(SERIF, 17, bold=True); S.text(lake[1].upper(), x, yy[c], COAST, 1, tracking=3.6)
        S.font(SANS, 12); S.text(str(num[lake[0]]), x + cw, yy[c], COAST, 1, 'right')
        S.cr.new_path(); S.cr.move_to(x, yy[c] + 8); S.cr.line_to(x + cw, yy[c] + 8); S.cr.set_source_rgba(*COAST, 0.6); S.cr.set_line_width(1); S.cr.stroke()
        yy[c] += 31
        for r in rows:
            if not r['lake'].startswith(lake[0]): continue
            kind = 'exact' if r['lat'] else ('lost' if r['status'].startswith('not found') else 'area')
            marker(S, x + 11, yy[c] - 5, 10.5, category(r), kind, int(r['id'][2:]))
            S.font(SANS, 14, bold=True); S.text(r['name'], x + 30, yy[c], INK); nw = S.width(r['name'])
            S.font(SANS, 11.5); S.text(year(r), x + 30 + nw + 8, yy[c], MUTED)
            S.font(SANS, 12.5); S.text(str(num[r['id']]), x + cw, yy[c], INK, 0.9, 'right'); yy[c] += 27.5
        yy[c] += 20
    x = colx[0]; y = yy[0] + 6
    for t, k in (('The stories on video', 'videos'), ('Sources and credits', 'credits')):
        S.font(SERIF, 17, bold=True); S.text(t.upper(), x, y, COAST, 1, tracking=3.6)
        S.font(SANS, 12); S.text(str(num[k]), x + cw, y, COAST, 1, 'right'); y += 30


def lake_page(S, rows, n, num, lake):
    mine = [r for r in rows if r['lake'].startswith(lake[0])]
    header(S, lake[1], n); y = h1(S, lake[1], 142, 54) + 4
    S.font(SERIF, 19, italic=True); S.text('%d wrecks, numbers %d to %d' % (len(mine), int(mine[0]['id'][2:]), int(mine[-1]['id'][2:])), M, y + 6, INK, 0.85)
    rect = (M, y + 30, W - 2 * M, 470); Sm = Sheet(S.cr, W, H, rect, lake[2])
    base(Sm, z=0.55, regions=False, lake_labels=[], cities=CITIES, city_size=10.5, thin=2)
    place(Sm, wreck_items(Sm, mine), city_boxes(Sm, size=10.5), R=10.5, name_size=11.5, sub_size=9.2, nfixed=0)
    S.cr.new_path(); S.cr.rectangle(*rect); S.cr.set_source_rgb(*INK); S.cr.set_line_width(1.2); S.cr.stroke()
    y = rect[1] + rect[3] + 44; per = math.ceil(len(mine) / 2); cw = (W - 2 * M) / 2
    for i, r in enumerate(mine):
        x = M + (i // per) * cw; yy = y + (i % per) * 39
        kind = 'exact' if r['lat'] else ('lost' if r['status'].startswith('not found') else 'area')
        marker(S, x + 11, yy - 5, 10.5, category(r), kind, int(r['id'][2:]))
        S.font(SANS, 14, bold=True); S.text(r['name'], x + 30, yy, INK); nw = S.width(r['name'])
        S.font(SANS, 11.5); kindname = r['vessel_type'].split('(')[0].strip().capitalize(); sub = [t for t in (year(r), short(r)) if t]
        room = cw - 24 - S.width('page %d' % num[r['id']]) - 12 - (30 + nw + 8)
        if len(sub) > 1 and S.width('  ·  '.join(sub)) > room: kindname += '  ·  ' + sub.pop()      # a long name: the depth moves to the second line
        S.text('  ·  '.join(sub), x + 30 + nw + 8, yy, MUTED); S.text(kindname, x + 30, yy + 15, MUTED)
        S.text('page %d' % num[r['id']], x + cw - 24, yy, INK, 0.85, 'right')


def videos(S, rows, n, num):
    header(S, 'The stories on video', n); y = h1(S, 'The stories on video', 132) + 22
    y = para(S, 'Great Lakes Files tells these stories as short documentaries on YouTube. Five of the wrecks in this atlas have a film of their own. '
             'Point your phone camera at a square to watch.', M, y, W - 2 * M, 15.4) + 26
    names = {r['id']: r['name'] for r in rows}
    step = min(158, (H - 70 - 34 - y) / (len(VIDEO_LINKS) + 1)); q = min(112, step - 24)
    for wid, (title, link) in VIDEO_LINKS.items():
        qr(S, link, M + 6, y, q)
        S.font(SANS, 10.5); S.text(('WRECK %d  ·  ' % int(wid[2:])) + names[wid].upper() + '  ·  PAGE %d' % num[wid], M + 150, y + 24, COAST, 1, tracking=1.8)
        yy = para(S, title, M + 150, y + 54, W - 2 * M - 150, 20, bold=True, lead=1.3)
        S.font(SANS, 12.5); S.text(link.replace('https://', ''), M + 150, yy + 6, MUTED); y += step
    S.cr.new_path(); S.cr.move_to(M, y); S.cr.line_to(W - M, y); S.cr.set_source_rgba(*COAST, 0.7); S.cr.set_line_width(1); S.cr.stroke(); y += 34
    qr(S, CHANNEL, M + 6, y, q)
    S.font(SANS, 10.5); S.text('THE CHANNEL', M + 150, y + 24, COAST, 1, tracking=1.8)
    yy = para(S, 'New Great Lakes stories, told from the records', M + 150, y + 54, W - 2 * M - 150, 20, bold=True, lead=1.3)
    S.font(SANS, 12.5); S.text(CHANNEL.replace('https://www.', ''), M + 150, yy + 6, MUTED)


def credits(S, rows, n, num):
    header(S, 'Sources and credits', n); y = h1(S, 'Sources and credits', 132) + 22
    y = h2(S, 'Where the facts come from', y)
    y = para(S, 'The sources for each wreck are listed at the foot of its page. The ones this atlas leans on most are:', M, y, W - 2 * M, 15.4) + 8
    y = bullets(S, ['NOAA Office of National Marine Sanctuaries: Thunder Bay, Wisconsin Shipwreck Coast and Lake Ontario sanctuaries',
                    'The U.S. National Park Service: Isle Royale, Pictured Rocks and Sleeping Bear Dunes',
                    'Parks Canada: Fathom Five National Marine Park and national historic site records',
                    'Wisconsin Shipwrecks (Wisconsin Historical Society and Wisconsin Sea Grant)',
                    'The Straits of Mackinac Shipwreck Preserve',
                    'The Great Lakes Shipwreck Historical Society and the Minnesota Historical Society',
                    'Michigan Shipwreck Research Association and Cleveland Underwater Explorers (CLUE)',
                    'Wikipedia, and reports from Wisconsin Public Radio, Great Lakes Now, PBS and Canadian Geographic'], y, 14) + 12
    y = h2(S, 'The maps', y)
    y = para(S, 'Shorelines are drawn from the GSHHG shoreline database (Wessel and Smith). The maps are simplified and are not charts. Wrecks shown '
             'with a ring are placed from a written description of the area and are not positions.', M, y, W - 2 * M, 15.4) + 16
    y = h2(S, 'How this atlas was made', y)
    y = para(S, 'This atlas was researched, written and designed with the help of AI tools. Every fact was then checked against the pages listed as '
             'sources, and anything that could not be confirmed was left out. If you find a mistake, tell us in the comments on the channel and '
             'we will correct the next edition.', M, y, W - 2 * M, 15.4) + 16
    y = h2(S, 'Your copy', y)
    y = para(S, 'This copy is for you and your household, or for one teacher\'s classroom. Print it as often as you like for those uses. Please do not '
             'share the files or sell prints.', M, y, W - 2 * M, 15.4) + 22
    S.font(SANS, 11.5); S.text('© 2026 GREAT LAKES FILES  ·  2026 EDITION, DECEMBER 2026', M, y, MUTED, 1, tracking=2.2)


FRONT = dict(cover=cover, use=use, visit=visit, overview=overview, contents=contents, lake=lake_page, videos=videos, credits=credits)

if __name__ == '__main__':
    out = sys.argv[1]
    build(out, int(sys.argv[2]) if len(sys.argv) > 2 else None, int(sys.argv[3]) if len(sys.argv) > 3 else None)
