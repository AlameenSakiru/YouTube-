"""Views per hour since the last check, against the check before, and over 24 hours (reads tracker/public-stats.csv).

    python3 -I tools/monitor/compare.py
"""
import csv, datetime as dt, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = {}
for r in csv.reader(open(os.path.join(ROOT, 'tracker', 'public-stats.csv'))):
    if len(r) == 6 and r[0][:2] == '20': S.setdefault(r[0], {})[r[2]] = (int(r[4]), r[3], r[1])
f = dt.datetime.fromisoformat; T = sorted(S, key=f); z, a, b = T[-3:]
hrs = lambda x, y: (f(y) - f(x)).total_seconds() / 3600
h, hp = hrs(a, b), hrs(z, a); d = min(T[:-1], key=lambda x: abs(hrs(x, b) - 24)); tot = [0, 0, 0]
print(b, '| %.2f h since the last check | subscribers' % h, S[a][next(iter(S[a]))][2], '->', S[b][next(iter(S[b]))][2])
for k, v in sorted(S[b].items(), key=lambda x: -(x[1][0] - S[a].get(x[0], (x[1][0],))[0])):
    n = v[0] - S[a].get(k, (0,))[0]; p = S[a].get(k, (0,))[0] - S[z].get(k, (0,))[0]; q = v[0] - S[d].get(k, (0,))[0]
    tot = [tot[0] + n, tot[1] + p, tot[2] + q]
    print('%8d  %+5d (%4.0f/h, before %4.0f/h)  24h %+6d | %s' % (v[0], n, n / h, p / hp, q, v[1][:64]))
print('ALL %.0f/h now, %.0f/h before, 24h %+d' % (tot[0] / h, tot[1] / hp, tot[2]))
