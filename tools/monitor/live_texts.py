"""Is the text we gave the owner really live? Compares titles and descriptions in the channel's public feed with our files.

    python3 -I tools/monitor/live_texts.py FOLDER 3 4 5        # FOLDER holds video-03-description.txt ...

YouTube serves the feed from several servers, and some keep an old copy for a while (25 Dec 2026: video 5 was new at 10:10
and old again at 10:19). So the feed is read a few times and the newest copy of each video counts. "old" can still mean
"not here yet": it took up to 8 minutes that day (video 9). Before telling the owner that something is missing, ask for a look in Studio.
The feed holds the last 15 videos only."""
import difflib, html, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
CH = 'UC_sXYTwobEsuT4-k_RU9DzQ'
IDS = {3: 'aWo0gVdwdH8', 4: '58agCjwnQ4g', 5: 'IF51e2R4irs', 6: 'kaMXB_y4msU', 7: '6ok4PligU7U', 8: '7soT76xvY5U', 9: 'QX-s0dpUcSI', 10: '_dqsqXgBJXs', 11: 'FBBcBHwg0to',
       12: 'U8PIZ1j8q7g', 13: 'oGEILwCFGCc', 14: 'jcsAx-YTCMo', 15: '_I1c2pV-qSM', 16: 'DYspEW3eJsk', 17: '7KDIVwO4eqg', 18: 'p1uk94pxRoc', 19: 'Z5Df9GOtTM8', 20: 'za8JE9ly-kk', 21: 'QPNxEpIIxPw', 22: 'RbLlDL0JN-k'}


def read(k):
    time.sleep(k * .8)
    try: return urllib.request.urlopen(urllib.request.Request(f'https://www.youtube.com/feeds/videos.xml?channel_id={CH}', headers={'User-Agent': 'research-script/1.0'}), timeout=25).read().decode('utf8')
    except Exception as e: return ''


folder, nums = sys.argv[1], [int(x) for x in sys.argv[2:]]
best, copies, n_read = {}, {}, 0
want = {n: open(f'{folder}/video-{n:02d}-description.txt', encoding='utf8').read().strip() for n in nums}
for turn in range(3):                                      # stops as soon as everything asked for is live
    with ThreadPoolExecutor(5) as ex: F = [f for f in ex.map(read, range(5)) if f]
    n_read += len(F)
    for f in F:
        for e in re.findall(r'<entry>(.*?)</entry>', f, re.S):
            i, up = re.search(r'<yt:videoId>(.*?)<', e)[1], re.search(r'<updated>(.*?)<', e)[1]; copies.setdefault(i, set()).add(up)
            if i not in best or up > best[i][0]: best[i] = (up, html.unescape(re.search(r'<title>(.*?)</title>', e)[1]), html.unescape(re.search(r'<media:description>(.*?)</media:description>', e, re.S)[1]).strip())
    if all(best.get(IDS[n], (0, 0, ''))[2] == want[n] for n in nums): break
print(n_read, 'copies of the feed read')
for n in nums:
    if IDS[n] not in best: print(f'video {n}: not in the feed'); continue
    up, title, d = best[IDS[n]]; ours = want[n]
    print(f'video {n}: ' + ('LIVE, word for word' if d == ours else 'old text in every copy') + f' | {up[:16]} | {title[:70]} | {len(copies[IDS[n]])} different copies')
    if d != ours:
        for l in list(difflib.unified_diff(ours.split('\n'), d.split('\n'), lineterm='', n=0))[3:7]: print('     ', l[:130])
