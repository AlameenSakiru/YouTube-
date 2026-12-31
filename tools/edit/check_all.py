"""One look at every finished clip: empty moments, moments in which nothing moves, dark moments, very long shots, missing frames.

    VIDEO=video-21 python3 -I tools/edit/check_all.py [START STEP]     # after build.py shots; START STEP splits the work (0 4, 1 4, ...); ONLY="G59 G60" looks at these shots alone

Same limits as check_empty.py (0.8 s) and check_still.py (3 s), but every clip is read only once. Dark = mean brightness under 7 of 255 for a second or longer."""
import json, os, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', os.environ.get('VIDEO', 'video-21'), 'build', ''); T = json.load(open(B + 'timeline.json'))['shots']; mm = lambda t: '%d:%04.1f' % (t // 60, t % 60); R = 5; W, H = 192, 108
S = T[int(sys.argv[1])::int(sys.argv[2])] if len(sys.argv) > 2 else T; S = [s for s in S if s['gid'] in os.environ['ONLY'].split()] if os.environ.get('ONLY') else S; M = np.ones((H, W), bool); M[:26, :36] = False; M[94:, :90] = False


def longest(v):
    best = cur = at = 0
    for i, q in enumerate(v):
        cur = cur + 1 if q else 0
        if cur > best: best, at = cur, i - cur + 1
    return best, at


def run(s):
    f = B + 'clips/S%04d.mp4' % s['F0']
    if not os.path.exists(f): return s, None
    p = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-an', '-vf', "select='not(mod(n\\,6))',scale=%d:%d:flags=area" % (W, H), '-fps_mode', 'passthrough', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    x = np.frombuffer(p, np.uint8); x = x[:len(x) // (W * H) * W * H].reshape(-1, H, W).astype(np.int16); o = []
    if abs(len(x) - (s['n'] + 5) // 6) > 1: o.append('FRAMES %d of %d' % (len(x) * 6, s['n']))
    e = []
    for q in x: v = q[M]; md = np.median(v); e.append(max(np.percentile(v, 99.7) - md, md - np.percentile(v, .3)) < 34)
    n, at = longest(e)
    if n / R >= .8: o.append('empty %.1f s from %.1f' % (n / R, at / R))
    d = [np.abs(x[i + 3] - x[i]).mean() < .30 for i in range(len(x) - 3)]; n, at = longest(d)                        # over 0.6 s, a little stricter than check_still (0.5 s)
    if n / R + .6 >= 3 and n: o.append('still %.1f s from %.1f' % (n / R + .6, at / R))
    n, at = longest([q.mean() < 7 for q in x])
    if n / R >= 1: o.append('dark %.1f s from %.1f' % (n / R, at / R))
    if s['n'] / 30 > 15: o.append('long %.1f s' % (s['n'] / 30))
    return s, o


with ThreadPoolExecutor(4) as ex: Q = list(ex.map(run, S))
for s, o in Q:
    if o is None: print(mm(s['T']), s['gid'], 'NOT RENDERED')
    elif o: print(mm(s['T']), s['gid'], '%.1f s' % (s['n'] / 30), '|', '; '.join(o), '|', s['desc'][:80])
print(len(Q), 'clips looked at')
