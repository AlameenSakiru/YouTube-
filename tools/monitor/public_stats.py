"""Log the channel's public numbers: subscribers and each video's views.

Reads only the public channel page (what anyone sees at youtube.com/@GreatLakesFiles/videos)
and appends one row per video to tracker/public-stats.csv. Watch time, click rate and
retention are private and only visible in YouTube Studio.

    python3 tools/monitor/public_stats.py            # log a row and print the change since last time
    python3 tools/monitor/public_stats.py --dry-run  # print only
"""
import csv, datetime, json, os, re, subprocess, sys

HANDLE = os.environ.get('HANDLE', '@GreatLakesFiles')
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG = os.path.join(ROOT, 'tracker', 'public-stats.csv')
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
FIELDS = ['time_utc', 'subscribers', 'video_id', 'title', 'views', 'age']


def fetch(url):
    r = subprocess.run(['curl', '-sS', '-L', '-m', '40', '-H', 'Accept-Language: en-US,en;q=0.9',
                        '-H', 'Cookie: SOCS=CAI; PREF=hl=en&gl=US', '-A', UA, url], capture_output=True)
    return r.stdout.decode('utf8', 'replace')


def initial(html):
    m = re.search(r'var ytInitialData = (\{.*?\});</script>', html, re.S)
    return json.loads(m.group(1)) if m else None


def walk(o, key, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key: out.append(v)
            walk(v, key, out)
    elif isinstance(o, list):
        for v in o: walk(v, key, out)


def txt(o):
    if not o: return ''
    if 'simpleText' in o: return o['simpleText']
    if 'runs' in o: return ''.join(r.get('text', '') for r in o['runs'])
    return o.get('content', '')


def number(s):
    """'1.2K views' -> 1200, 'No views' -> 0, '15 views' -> 15."""
    s = s.replace(',', '').replace('\xa0', ' ')
    m = re.search(r'([\d.]+)\s*([KMB]?)', s)
    if not m: return 0
    return int(round(float(m.group(1)) * {'': 1, 'K': 1e3, 'M': 1e6, 'B': 1e9}[m.group(2)]))


def read():
    page = fetch('https://www.youtube.com/%s/videos' % HANDLE)
    d = initial(page)
    if not d:  # now and then YouTube sends a page without data: wait and ask once more
        import time
        time.sleep(8); page = fetch('https://www.youtube.com/%s/videos' % HANDLE); d = initial(page)
    if not d: sys.exit('Could not read the channel page.')
    head = []
    for h in ('pageHeaderViewModel', 'c4TabbedHeaderRenderer'): walk(d, h, head)
    parts = []
    for h in head[:1]:
        mp = []; walk(h, 'metadataParts', mp)
        parts += [txt(p.get('text', {})) for m in mp for p in m]
    subs = next((p for p in parts if 'subscriber' in p), '')
    videos = []
    lk = []; walk(d, 'lockupViewModel', lk)
    for l in lk:
        ti = []; walk(l, 'lockupMetadataViewModel', ti)
        mp = []; walk(l, 'metadataParts', mp)
        ps = [txt(p.get('text', {})).replace('\xa0', ' ') for m in mp for p in m]
        views = next((p for p in ps if 'view' in p), next((p for p in ps if p and 'ago' not in p), ''))
        age = next((p for p in ps if 'ago' in p), '')
        title = txt(ti[0].get('title', {})) if ti else ''
        n = number(views)
        if re.search(r'\d\s*[KMB]', views.replace('\xa0', ' ')):
            try: n = exact_views(title) or n
            except Exception: pass
        videos.append(dict(video_id=l.get('contentId'), title=title, views=n, age=age))
    if not subs:                                  # since Dec 2026 the page keeps it in a spoken label: "5.53 thousand subscribers, 16 videos"
        m = re.search(r'"accessibilityLabel":"([\d.,]+)( thousand| million)? subscribers?\b', page)
        if m: subs = m.group(1) + {None: '', ' thousand': 'K', ' million': 'M'}[m.group(2)] + ' subscribers'
    if not subs or 'subscriber' not in subs:
        try: subs = subs_from_search() or subs
        except Exception: pass
    return number(subs) if subs and 'No subscriber' not in subs else 0, videos


def subs_from_search():
    """Fallback when the channel page header has no subscriber count: the channel's entry in search results."""
    import urllib.parse
    d = initial(fetch('https://www.youtube.com/results?search_query=' + urllib.parse.quote('Great Lakes Files') + '&sp=EgIQAg%3D%3D'))
    cr = []; walk(d or {}, 'channelRenderer', cr)
    for c in cr:
        if txt(c.get('title')) == 'Great Lakes Files':
            for k in ('videoCountText', 'subscriberCountText'):
                t = txt(c.get(k))
                if 'subscriber' in t: return t
    return ''


def exact_views(title):
    """The channel page rounds big counts ('1.2K views'); search results show the exact number."""
    import urllib.parse
    d = initial(fetch('https://www.youtube.com/results?search_query=' + urllib.parse.quote(title + ' Great Lakes Files')))
    vr = []; walk(d or {}, 'videoRenderer', vr)
    for v in vr:
        if txt(v.get('title')) == title and 'Great Lakes Files' in txt(v.get('ownerText')):
            return number(txt(v.get('viewCountText')))
    return None


def last_rows():
    if not os.path.exists(LOG): return {}
    out = {}
    for r in csv.DictReader(open(LOG)): out[r['video_id']] = r
    return out


def main():
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
    subs, videos = read()
    prev = last_rows()
    print('%s  subscribers: %d' % (now.strftime('%Y-%m-%d %H:%M UTC'), subs))
    rows = []
    for v in videos:
        line = '  %-72s %7d views  (%s)' % (v['title'][:72], v['views'], v['age'])
        p = prev.get(v['video_id'])
        if p:
            hours = (now - datetime.datetime.fromisoformat(p['time_utc'])).total_seconds() / 3600
            gained = v['views'] - int(p['views'])
            if hours > 0: line += '  +%d in %.1f h = %.0f per hour' % (gained, hours, gained / hours)
        print(line)
        rows.append(dict(time_utc=now.isoformat(), subscribers=subs, **v))
    if '--dry-run' in sys.argv: return
    new = not os.path.exists(LOG)
    with open(LOG, 'a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new: w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    main()
