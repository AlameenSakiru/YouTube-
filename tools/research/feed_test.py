#!/usr/bin/env python3
"""Test an idea about uploads or titles on many channels of our niche, before it becomes a rule.

    python3 -I tools/research/feed_test.py read FEEDS.json [SECONDS]     read public channel feeds (15 newest films each); repeat until all are in
    python3 -I tools/research/feed_test.py gap FEEDS.json                does the time since the last upload matter?
    python3 -I tools/research/feed_test.py words FEEDS.json 'regex' ...  how do films with these title words do against the same channel's normal?
    python3 -I tools/research/feed_test.py rank FEEDS.json ['regex'] [MIDDLE]  which small channels win again and again (last 45 days, regex on titles, middle film at least MIDDLE)

Channels: research/data/niche-channels.csv (1,000 to 50,000 subscribers first). A film counts from day 5 to day 150.
"Normal" is the middle film of the same channel; a hit has at least 3 times that. Stops at the first sign of a rate limit.
"""
import concurrent.futures as cf, csv, datetime as D, html, json, math, os, random, re, statistics as st, sys, threading, time, urllib.error, urllib.request
from pathlib import Path
ROWS = list(csv.DictReader(open(Path(__file__).resolve().parents[2] / 'research/data/niche-channels.csv', encoding='utf8')))
SUBS = {r['channel_id']: int(r['subscribers_24_dec_2026'] or 0) for r in ROWS}
NAME = {r['channel_id']: r.get('name') or '?' for r in ROWS}
OURS, H3 = 'UC_sXYTwobEsuT4-k_RU9DzQ', math.log2(3)


def read(out, limit):
    res = json.load(open(out)) if os.path.exists(out) else {}
    stop, t0 = threading.Event(), time.time()

    def one(c):
        if c in res or stop.is_set() or time.time() - t0 > limit: return
        try:
            q = urllib.request.Request('https://www.youtube.com/feeds/videos.xml?channel_id=' + c, headers={'User-Agent': 'research-script/1.0'})
            s = urllib.request.urlopen(q, timeout=15).read().decode('utf8', 'replace')
        except urllib.error.HTTPError as e:
            if e.code == 429: stop.set()
            else: res[c] = []
            return
        except Exception: return
        r = []
        for e in re.findall(r'<entry>.*?</entry>', s, re.S):
            g = lambda p: (re.search(p, e, re.S) or [None, ''])[1]
            r.append([g(r'<yt:videoId>(.*?)<'), g(r'<published>(.*?)<'), html.unescape(g(r'<title>(.*?)<')), int(g(r'views="(\d+)"') or 0), '/shorts/' in e])
        res[c] = r; time.sleep(.15)
    with cf.ThreadPoolExecutor(6) as x: list(x.map(one, SUBS))
    json.dump(res, open(out, 'w')); print(len(res), 'of', len(SUBS), 'channels read; stopped by a limit:', stop.is_set())


def films(feeds, lo=1000, hi=50000):
    """(channel, title, hours since the film before, log2 of views against the channel's middle film)"""
    F = json.load(open(feeds)); now = D.datetime.fromtimestamp(os.path.getmtime(feeds), D.timezone.utc); rows = []
    for c, v in F.items():
        if c == OURS or not lo <= SUBS.get(c, 0) <= hi: continue
        x = sorted((D.datetime.fromisoformat(p), n, t) for i, p, t, n, s in v if p and not s and '#short' not in t.lower())
        ok = [(k, y) for k, y in enumerate(x) if 5 <= (now - y[0]).total_seconds() / 86400 <= 150]
        if len(ok) < 6: continue
        m = st.median(y[1] for _, y in ok)
        if m < 30: continue
        for k, (p, n, t) in ok: rows.append((c, t, (p - x[k - 1][0]).total_seconds() / 3600 if k else None, math.log2((n + 5) / (m + 5))))
    return rows


def line(name, y, rows, has):
    B = {}
    for r in rows: B.setdefault(r[0], ([], []))[0 if has(r) else 1].append(r[3])
    d = [st.mean(a) - st.mean(b) for a, b in B.values() if len(a) >= 2 and len(b) >= 2]; s = 'too few channels for a comparison'
    if len(d) >= 12:
        random.seed(2); bs = sorted(st.mean(random.choices(d, k=len(d))) for _ in range(1500))
        s = f'same channel: x{2 ** st.mean(d):.2f} (95%: {2 ** bs[37]:.2f} to {2 ** bs[1462]:.2f}), better on {sum(z > 0 for z in d) / len(d):.0%} of {len(d)}'
    print(f'{name[:34]:34} {len(y):5} films  hits {sum(r[3] >= H3 for r in y) / len(y):4.0%}  under a third {sum(r[3] <= -H3 for r in y) / len(y):4.0%}  {s}')


def rank(feeds, regex='.', middle=8000):
    F = json.load(open(feeds)); now = D.datetime.fromtimestamp(os.path.getmtime(feeds), D.timezone.utc); out = []
    for c, v in F.items():
        x = [(n, t) for i, p, t, n, s in v if p and not s and 2 <= (now - D.datetime.fromisoformat(p)).total_seconds() / 86400 <= 45]
        if len(x) < 5 or SUBS.get(c, 0) > 60000: continue
        m, fit = st.median(n for n, _ in x), sum(bool(re.search(regex, t, re.I)) for _, t in x) / len(x)
        if m >= middle and fit >= .4: out.append((m, sum(n >= 10000 for n, _ in x), len(x), c, max(x)))
    for m, h, k, c, b in sorted(out, reverse=True): print(f'{NAME.get(c, "?")[:28]:28} {c} subs {SUBS.get(c, 0):6,}  middle {int(m):9,}  over 10,000: {h}/{k}  best {b[0]:,} {b[1][:70]}')


if __name__ == '__main__':
    what, f = sys.argv[1], sys.argv[2]
    if what == 'rank': rank(f, sys.argv[3] if len(sys.argv) > 3 else '.', float(sys.argv[4]) if len(sys.argv) > 4 else 8000); sys.exit()
    if what == 'read': read(f, float(sys.argv[3]) if len(sys.argv) > 3 else 45); sys.exit()
    R = films(f); print(f'{len(R)} films on {len(set(r[0] for r in R))} channels; hits {sum(r[3] >= H3 for r in R) / len(R):.0%}, under a third {sum(r[3] <= -H3 for r in R) / len(R):.0%}')
    if what == 'gap':
        R = [r for r in R if r[2] is not None]
        for h in (24, 48, 72): line(f'less than {h} hours after the last', [r for r in R if r[2] < h], R, lambda r: r[2] < h)
    else:
        for p in sys.argv[3:]:
            y = [r for r in R if re.search(p, r[1], re.I)]
            line(p, y, R, lambda r: bool(re.search(p, r[1], re.I))) if y else print(p, 'no film')
