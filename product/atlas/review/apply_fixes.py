"""Apply fact-check findings to wrecks.csv and guide.json.

    python3 review/apply_fixes.py FINDINGS.json [OVERRIDES.json]

Each finding: {"id","field","current","fix",...}. For a guide field (story, see, unsure, hook-in-CSV) the
"current" text is replaced inside the field; for a CSV column the whole value is replaced.
OVERRIDES maps "<index>" to a replacement fix text, or to null to skip that finding.
Every change is printed, and a finding whose "current" text is not found stops the run.
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
findings = json.load(open(sys.argv[1], encoding='utf-8'))
over = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 else {}
rows = list(csv.DictReader(open(os.path.join(HERE, 'wrecks.csv'), encoding='utf-8'))); cols = list(rows[0].keys())
byid = {r['id']: r for r in rows}
g = json.load(open(os.path.join(HERE, 'guide.json'), encoding='utf-8'))
for i, f in enumerate(findings):
    k = str(i)
    if k in over and over[k] is None: print('skip  %2d %s %s' % (i, f['id'], f['field'])); continue
    fix = over.get(k, f['fix']); fld = f['field']
    if fld in ('story', 'see', 'unsure'):
        cur = g[f['id']][fld]
        if f['current'] == cur: g[f['id']][fld] = fix
        elif f['current'] and f['current'] in cur: g[f['id']][fld] = cur.replace(f['current'], fix).replace('  ', ' ').strip()
        else: sys.exit('NOT FOUND %d %s %s: %r' % (i, f['id'], fld, f['current'][:80]))
    else:
        r = byid[f['id']]
        if fld not in r: sys.exit('NO COLUMN %d %s %s' % (i, f['id'], fld))
        if r[fld] != f['current'] and f['current'] not in r[fld]: sys.exit('NOT FOUND %d %s %s: %r vs %r' % (i, f['id'], fld, f['current'][:60], r[fld][:60]))
        r[fld] = fix if r[fld] == f['current'] else r[fld].replace(f['current'], fix)
    print('fixed %2d %s %-14s -> %s' % (i, f['id'], fld, fix[:110]))
with open(os.path.join(HERE, 'wrecks.csv'), 'w', encoding='utf-8', newline='') as fh:
    w = csv.DictWriter(fh, cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)
json.dump(g, open(os.path.join(HERE, 'guide.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
