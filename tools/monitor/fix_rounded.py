"""After public_stats.py: replace rounded counts (1,000 or 414,000) in the newest rows with the exact ones.

    python3 -I tools/monitor/fix_rounded.py
"""
import csv, io, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import public_stats as p

FILE = os.path.join(HERE, '..', '..', 'tracker', 'public-stats.csv')
raw = open(FILE, newline='', encoding='utf-8').read(); L = raw.split('\r\n')
newest = next(csv.reader([[x for x in L if x][-1]]))[0]; fixed = 0
for i, line in enumerate(L):
    if not line.startswith(newest): continue
    r = next(csv.reader([line])); n = int(r[4])
    if n < 1000 or n % 100: continue
    for _ in range(2):
        e = p.exact_views(r[3])
        if e is not None: break
        time.sleep(4)
    if e is None or abs(e - n) > max(1500, n * 0.02): print('not corrected:', r[3][:60], n, e); continue
    if e != n:
        r[4] = str(e); b = io.StringIO(); csv.writer(b, lineterminator='').writerow(r); L[i] = b.getvalue(); fixed += 1
    print('exact:', r[3][:60], n, '->', e)
new = '\r\n'.join(L); assert new.count('\r\n') == raw.count('\r\n')
open(FILE, 'w', newline='', encoding='utf-8').write(new); print(fixed, 'rounded counts corrected')
