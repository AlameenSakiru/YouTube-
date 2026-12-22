"""Collect public YouTube search results for many queries and save them as one JSON file (one entry per video).

Reads only the public search-results page, the same way tools/monitor/public_stats.py does. Three polite workers;
stops at once if YouTube shows a bot check. Usage:
    python3 -I tools/research/yt_harvest.py OUT.json FILTER "query" "query" ...
FILTER: week | month | year | month_top | year_top | any   (the *_top ones sort by view count)
"""
import concurrent.futures as cf, json, os, re, sys, threading, time, urllib.parse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'monitor'))
import public_stats as p
SP = {'week': 'EgQIAxAB', 'month': 'EgQIBBAB', 'year': 'EgQIBRAB', 'month_top': 'CAMSBAgEEAE%3D', 'year_top': 'CAMSBAgFEAE%3D', 'any': 'EgIQAQ%3D%3D'}
out, flt, qs = sys.argv[1], sys.argv[2], sys.argv[3:]
stop = threading.Event(); lock = threading.Lock(); vids = {}


def secs(s):
    n = 0
    for x in (s or '').split(':'):
        n = n * 60 + int(x) if x.isdigit() else 0
    return n


def days(s):
    m = re.search(r'(\d+)\s*(min|h|d|w|mo|y|hour|day|week|month|year)', s or '')
    if not m: return None
    k = {'min': 1 / 1440, 'h': 1 / 24, 'hour': 1 / 24, 'd': 1, 'day': 1, 'w': 7, 'week': 7, 'mo': 30, 'month': 30, 'y': 365, 'year': 365}
    return round(int(m[1]) * k[m[2]], 2)


def one(q):
    if stop.is_set(): return q, -1
    h = p.fetch('https://www.youtube.com/results?search_query=' + urllib.parse.quote(q) + '&sp=' + SP[flt])
    if 'unusual traffic' in h or '/sorry/' in h[:3000]:
        stop.set(); return q, -1
    vr = []; p.walk(p.initial(h) or {}, 'videoRenderer', vr)
    with lock:
        for rank, v in enumerate(vr):
            i = v.get('videoId'); own = v.get('ownerText') or {}
            ch = ''
            try: ch = own['runs'][0]['navigationEndpoint']['browseEndpoint']['browseId']
            except Exception: pass
            age = p.txt(v.get('publishedTimeText')); d = days(age); n = p.number(p.txt(v.get('viewCountText')) or '')
            e = vids.setdefault(i, dict(id=i, title=p.txt(v.get('title')), views=n, age=age, days=d, len=p.txt(v.get('lengthText')), secs=secs(p.txt(v.get('lengthText'))), channel=p.txt(own), channel_id=ch, live='Streamed' in age, queries=[]))
            e['queries'].append([q, rank])
    time.sleep(1.2)
    return q, len(vr)


with cf.ThreadPoolExecutor(3) as ex:
    for q, n in ex.map(one, qs): print('%4d  %s' % (n, q))
if stop.is_set(): print('STOPPED: bot check shown')
old = {}
if os.path.exists(out): old = {v['id']: v for v in json.load(open(out))}
for i, v in vids.items():
    if i in old: v['queries'] = old[i]['queries'] + v['queries']
    old[i] = v
json.dump(sorted(old.values(), key=lambda v: -v['views']), open(out, 'w'), ensure_ascii=False, indent=0)
print(len(vids), 'videos this run;', len(old), 'in', out)
