"""For a list of channel ids, read each public channel page: subscribers, video count and the views of its latest ~30 videos.
    python3 -I tools/research/yt_channels.py OUT.json ID ID ...
"""
import concurrent.futures as cf, json, os, re, sys, statistics as st, threading, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'monitor'))
import public_stats as p
out, ids = sys.argv[1], sys.argv[2:]
res = json.load(open(out)) if os.path.exists(out) else {}
stop = threading.Event()


def num(s):
    try: return p.number(s)
    except Exception: return 0


def one(c):
    if c in res or stop.is_set(): return
    h = p.fetch('https://www.youtube.com/channel/%s/videos' % c)
    if 'unusual traffic' in h: stop.set(); return
    d = p.initial(h)
    if not d: return
    head = []
    for k in ('pageHeaderViewModel', 'c4TabbedHeaderRenderer'): p.walk(d, k, head)
    parts = []
    for x in head[:1]:
        mp = []; p.walk(x, 'metadataParts', mp); parts += [p.txt(q.get('text', {})) for m in mp for q in m]
    subs = next((x for x in parts if 'subscriber' in x), ''); nv = next((x for x in parts if 'video' in x), '')
    m = re.search(r'"accessibilityLabel":"([\d.,]+)( thousand| million)? subscribers?(?:, ([\d.,]+)( thousand| million)? videos?)?"', h)
    if m:                                       # the page now keeps the count in a spoken label: "5.53 thousand subscribers, 16 videos"
        K = {None: 1, ' thousand': 1e3, ' million': 1e6}; f = lambda n, k: int(round(float(n.replace(',', '')) * K[k])) if n else 0
        subs, nv = str(f(m[1], m[2])), str(f(m[3], m[4]))
    lk = []; p.walk(d, 'lockupViewModel', lk); vv = []
    for l in lk:
        ti = []; p.walk(l, 'lockupMetadataViewModel', ti); mp = []; p.walk(l, 'metadataParts', mp)
        ps = [p.txt(q.get('text', {})).replace('\xa0', ' ') for m in mp for q in m]
        v = next((x for x in ps if 'view' in x), next((x for x in ps if x and 'ago' not in x), '')); a = next((x for x in ps if 'ago' in x), '')
        vv.append([l.get('contentId'), p.txt(ti[0].get('title', {})) if ti else '', num(v), a])
    old = [x[2] for x in vv if x[2] and 'hour' not in x[3] and 'minute' not in x[3]]
    res[c] = dict(subs=num(subs), videos=num(nv), median=int(st.median(old)) if old else 0, n=len(old), latest=vv)
    time.sleep(0.8)


def safe(c):
    try: one(c)
    except Exception as e: print(c, type(e).__name__)


with cf.ThreadPoolExecutor(4) as ex: list(ex.map(safe, ids))
json.dump(res, open(out, 'w'), ensure_ascii=False)
print('channels saved:', len(res), 'STOPPED' if stop.is_set() else '')
