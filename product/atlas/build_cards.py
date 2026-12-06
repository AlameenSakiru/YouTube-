"""The Great Lakes Shipwreck Atlas: printable wreck cards (letter size, nine to a page, 2.5 x 3.5 inches).

    python3 build_cards.py OUT.pdf
    python3 build_cards.py OUT.png PAGE [PX]
"""
import csv, math, os, sys
import cairo
from build_map import *
from build_map import Sheet
from build_lake_maps import LAKES
from build_guide import wrap, date, qr, CHANNEL

W, H = 850.0, 1100.0; CW, CH = 250.0, 350.0; X0, Y0 = (W - 3 * CW) / 2, (H - 3 * CH) / 2


def card(S, x, y, r, lake, mine):
    cr = S.cr; cat = category(r); col = CAT[cat]; n = int(r['id'][2:])
    kind = 'exact' if r['lat'] else ('lost' if r['status'].startswith('not found') else 'area')
    cr.new_path(); cr.rectangle(x, y, CW, CH); cr.set_source_rgb(*PAPER); cr.fill()
    cr.new_path(); cr.rectangle(x, y, CW, 34); cr.set_source_rgb(*col); cr.fill()
    S.font(SANS, 9.4, bold=True); S.text(lake[1].upper(), x + 16, y + 22, PAPER, 1, tracking=2)
    S.text('No. %d' % n, x + CW - 16, y + 22, PAPER, 1, 'right')
    S.font(SERIF, 23, bold=True); yy = y + 64
    if len(wrap(S, r['name'], CW - 32)) > 2: print('   card %s: name cut' % r['id'])
    for line in wrap(S, r['name'], CW - 32)[:2]:
        S.text(line, x + 16, yy, INK); yy += 25
    S.font(SERIF, 11.5, italic=True); S.text(r['vessel_type'].split('(')[0].strip().capitalize(), x + 16, yy - 6, INK, 0.85); yy += 6
    S.font(SERIF, 23, bold=True); mh_ = 84 if len(wrap(S, r['name'], CW - 32)) > 1 else 104     # a two-line name leaves less room
    rect = (x + 16, yy, CW - 32, mh_); Sm = Sheet(cr, W, H, rect, lake[2])
    base(Sm, z=0.4, regions=False, lake_labels=[], cities=[], thin=7)
    for it in wreck_items(Sm, [r]):
        if kind != 'exact':
            cr.new_path(); cr.arc(it['x'], it['y'], 15, 0, 2 * math.pi); cr.set_source_rgba(*col, 0.2); cr.fill()
        marker(Sm, it['x'], it['y'], 7.5, cat, kind, n)
    cr.new_path(); cr.rectangle(*rect); cr.set_source_rgba(*INK, 0.8); cr.set_line_width(0.8); cr.stroke(); yy += mh_ + 18
    lost = r['lives_lost'].split(' (')[0].strip()
    dl = date(r['date_lost'])
    facts = [(('LAST SEEN', dl.replace(' (last seen)', '')) if '(last seen)' in dl else ('LOST', dl)), ('DEPTH', (r['depth_ft'].replace('-', '–') + ' ft') if r['depth_ft'].strip() else ('never found' if kind == 'lost' else '')),
             ('LENGTH', (r['length_ft'] + ' ft') if r['length_ft'].strip() else ''), ('LIVES LOST', '' if lost in ('unknown', 'not recorded') else lost)]
    facts = [(k, v) for k, v in facts if v]; fw = (CW - 32) / 2
    for i, (k, v) in enumerate(facts):
        fx = x + 16 + (i % 2) * fw; fy = yy + (i // 2) * 27
        fs_ = 10.4
        S.font(SANS, fs_, bold=True)
        while S.width(v) > fw - 6 and fs_ > 7.4: fs_ -= 0.3; S.font(SANS, fs_, bold=True)
        if S.width(v) > fw - 6: print('   card %s: %s value too wide: %r' % (r['id'], k, v))
        S.font(SANS, 6.8); S.text(k, fx, fy, COAST, 1, tracking=1.3); S.font(SANS, fs_, bold=True); S.text(v, fx, fy + 12.5, INK)
    yy += math.ceil(len(facts) / 2) * 27 + 8
    for fs in (9.6, 9.0, 8.4, 7.8, 7.4):
        S.font(SANS, fs); lines = wrap(S, r['hook'], CW - 32)
        if yy + len(lines) * fs * 1.3 < y + CH - 22: break
    if yy + len(lines) * fs * 1.3 >= y + CH - 22: print('   card %s: story does not fit' % r['id'])
    for line in lines:
        S.text(line, x + 16, yy, INK, 0.92); yy += fs * 1.3
    S.font(SANS, 6.6); S.text('THE GREAT LAKES SHIPWRECK ATLAS', x + CW / 2, y + CH - 10, MUTED, 1, 'center', tracking=1.2)


def extra(S, x, y, which):
    cr = S.cr; cr.new_path(); cr.rectangle(x, y, CW, CH); cr.set_source_rgb(*PAPER); cr.fill()
    if which == 'title':
        S.font(SERIF, 10); S.text('THE GREAT LAKES', x + CW / 2, y + 96, INK, 0.9, 'center', tracking=5)
        S.font(SERIF, 34, bold=True); S.text('Shipwreck', x + CW / 2, y + 140, INK, 1, 'center'); S.text('Atlas', x + CW / 2, y + 176, INK, 1, 'center')
        S.font(SERIF, 13, italic=True); S.text('The fifty wreck cards', x + CW / 2, y + 214, INK, 0.9, 'center')
        S.font(SANS, 7); S.text('GREAT LAKES FILES  ·  2026 EDITION', x + CW / 2, y + CH - 28, MUTED, 1, 'center', tracking=1.6)
    elif which == 'key':
        S.font(SERIF, 17, bold=True); S.text('The colors', x + 16, y + 44, INK); yy = y + 76
        for cat, kind, t in (('see', 'exact', 'Can be seen without diving'), ('dive', 'exact', 'For divers only'),
                             ('none', 'area', 'General area only: a grave, protected or not open'), ('lost', 'lost', 'Never found')):
            marker(S, x + 26, yy - 4, 9, cat, kind, ''); S.font(SANS, 9.6)
            for line in wrap(S, t, CW - 64): S.text(line, x + 44, yy, INK, 0.92); yy += 12.5
            yy += 14
        S.font(SANS, 9.2); yy += 6
        for line in wrap(S, 'The number on each card matches the wall map, the lake maps and the guidebook. Facts and sources are in the guidebook.', CW - 32):
            S.text(line, x + 16, yy, INK, 0.9); yy += 12.4
    elif which == 'rules':
        S.font(SERIF, 17, bold=True); S.text('Look, do not take', x + 16, y + 44, INK); yy = y + 72; S.font(SANS, 9.6)
        for t in ('Shipwrecks in the Great Lakes are protected by law. Removing or damaging anything is illegal.',
                  'Many wrecks are graves. Treat them as you would a cemetery.',
                  'These cards are not for navigation or dive planning. Check the rules for each site before you visit.'):
            for line in wrap(S, t, CW - 32): S.text(line, x + 16, yy, INK, 0.92); yy += 12.8
            yy += 10
    else:
        S.font(SERIF, 17, bold=True); S.text('The stories on video', x + 16, y + 44, INK)
        qr(S, CHANNEL, x + CW / 2 - 60, y + 78, 120)
        S.font(SANS, 9.6); yy = y + 232
        for line in wrap(S, 'Great Lakes Files tells these stories as short documentaries. Point your phone camera at the square.', CW - 32):
            S.text(line, x + 16, yy, INK, 0.92); yy += 12.8
        S.font(SANS, 8.4); S.text(CHANNEL.replace('https://www.', ''), x + 16, yy + 8, MUTED)


def build(out, page=None, px=None):
    rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8')))
    slots = [('extra', 'title')] + [('card', r) for r in rows] + [('extra', 'key'), ('extra', 'rules'), ('extra', 'video')]
    surf, cr = surface(out, 8.5, 11, W, px); S = Sheet(cr, W, H, (0, 0, W, H), (41, 49.3, -93, -75.5))
    lakes = {l[0]: l for l in LAKES}
    for p in range(math.ceil(len(slots) / 9)):
        if page and p + 1 != page: continue
        cr.set_source_rgb(1, 1, 1); cr.paint()
        for i, sl in enumerate(slots[p * 9:(p + 1) * 9]):
            x, y = X0 + (i % 3) * CW, Y0 + (i // 3) * CH
            if sl[0] == 'card':
                lake = lakes[sl[1]['lake'].split()[-1] if sl[1]['lake'].split()[-1] in lakes else sl[1]['lake']]
                card(S, x, y, sl[1], lake, rows)
            else: extra(S, x, y, sl[1])
        cr.set_source_rgba(0, 0, 0, 0.45); cr.set_line_width(0.5); cr.set_dash([3, 3])       # cut lines
        for i in range(4):
            cr.new_path(); cr.move_to(X0 + i * CW, Y0 - 14); cr.line_to(X0 + i * CW, Y0 + 3 * CH + 14); cr.stroke()
            cr.new_path(); cr.move_to(X0 - 14, Y0 + i * CH); cr.line_to(X0 + 3 * CW + 14, Y0 + i * CH); cr.stroke()
        cr.set_dash([])
        if out.endswith('.pdf'): cr.show_page()
    if out.endswith('.png'): surf.write_to_png(out)
    surf.finish(); print('card pages', math.ceil(len(slots) / 9))


if __name__ == '__main__':
    build(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None, int(sys.argv[3]) if len(sys.argv) > 3 else None)
