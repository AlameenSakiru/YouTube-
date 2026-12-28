"""Where does nothing move for three seconds or longer? And which shots are very long?

    VIDEO=video-20 python3 -I tools/edit/check_still.py [START STEP]     # after build.py shots; START STEP splits the work (0 4, 1 4, ...)

Video 20 had 22 drawings that stood still for 3 to 6 seconds. Remedy: PUSH in the graphics kit (the drawing comes slowly closer, the label stands still)."""
import json, os, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', os.environ.get('VIDEO', 'video-20'), 'build', ''); T = json.load(open(B + 'timeline.json'))['shots']; mm = lambda t: '%d:%02d' % (t // 60, t % 60)
S = T[int(sys.argv[1])::int(sys.argv[2])] if len(sys.argv) > 2 else T


def run(s):
    f = B + 'clips/S%04d.mp4' % s['F0']
    if not os.path.exists(f): return s, None
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-threads', '1', '-i', f, '-vf', 'fps=2,scale=160:90', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout, np.uint8); x = x[:len(x) // 14400 * 14400].reshape(-1, 90, 160).astype(np.int16)
    n = best = 0
    for q in (np.abs(np.diff(x, axis=0)).mean((1, 2)) if len(x) > 1 else []): n = n + 1 if q < .30 else 0; best = max(best, n)      # grey levels, from half second to half second
    return s, best / 2


with ThreadPoolExecutor(4) as ex: R = list(ex.map(run, S))
for s, q in R:
    if q is None: print('not rendered yet:', s['gid'])
    elif q >= 3: print('%s %s still for %.1f of %.1f s | %s' % (mm(s['T']), s['gid'], q, s['n'] / 30, s['desc'][:90]))
    if s['n'] / 30 > 15: print('%s %s long: %.1f s | %s' % (mm(s['T']), s['gid'], s['n'] / 30, s['desc'][:90]))
